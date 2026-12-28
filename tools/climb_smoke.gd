extends Node
## Headless check of climbing on the real mountain of Game.tscn.
##
##   godot --headless --path . res://tools/ClimbSmoke.tscn
##
## Drives the actual input actions: ground to summit, hang, climb down, let go,
## combat budget, magic climb speed, camera and the remote is_climbing() flag.

const SOUTH_FOOT := Vector3(-15.0, 0.05, 22.5)
const TERRACE_Y := 12.0
const SUMMIT_Y := 18.0
const NET_PORT := 47613

var _failures := 0
var _game: Node = null
var _local: PlayerCharacter = null


func _ready() -> void:
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	var draft := _fighter_draft()
	PlayerProfile.draft = draft
	NetworkManager.players = {1: "Тест"}
	NetworkManager.characters = {1: draft.to_payload()}

	_game = (load("res://scenes/Game.tscn") as PackedScene).instantiate()
	add_child(_game)
	await _frames(3)
	_local = _game._local_player
	if _local == null:
		_fail("Game did not spawn the local player")
		_finish()
		return
	_expect(_local.climb_speed_ft(), 0, "the hero has no magic climb speed")

	await _check_no_accidental_climb()
	if await _check_ascent():
		await _check_descent()
		await _check_hang_and_let_go()
		await _check_every_face()
		await _check_combat_budget()
		await _check_magic_speed()
		await _check_remote_flag()
	_finish()


func _check_no_accidental_climb() -> void:
	# Walking into the cliff without Space only stops at the wall.
	await _place(SOUTH_FOOT)
	Input.action_press("move_forward")
	await _frames(60)
	_expect(_climbing(), false, "walking into the cliff does not climb")
	_release()

	# A jump in the open and a jump against a 2 m crate stay jumps.
	for spot: Vector3 in [Vector3(0.0, 0.05, 12.0), Vector3(-6.0, 0.05, 4.6)]:
		await _place(spot)
		Input.action_press("move_forward")
		await _frames(15)
		Input.action_press("jump")
		var climbed := false
		var top := 0.0
		for _index in 50:
			await _frames(1)
			climbed = climbed or _climbing()
			top = maxf(top, _local.global_position.y)
		_release()
		_expect(climbed, false, "jump at %s does not climb" % spot)
		_expect(top > 0.9, true, "jump at %s still jumps (%.2f)" % [spot, top])
	# Walking off is an ordinary fall, not a climb.
	await _frames(20)


func _check_ascent() -> bool:
	await _place(SOUTH_FOOT)
	var hp := _local.current_hp
	Input.action_press("move_forward")
	await _frames(40)
	Input.action_press("jump")
	var terrace := await _until(func() -> bool: return _local.global_position.y > 11.9 \
		and _local.is_on_floor(), 9.0)
	_expect(terrace, true, "ground to terrace (y %.2f)" % _local.global_position.y)
	if not terrace:
		_release()
		return false
	_expect(_climbing(), false, "standing on the terrace is not climbing")
	Input.action_release("jump")
	await _frames(40)
	Input.action_press("jump")
	var summit := await _until(func() -> bool: return _local.global_position.y > 17.9 \
		and _local.is_on_floor(), 6.0)
	_release()
	_expect(summit, true, "terrace to summit (y %.2f)" % _local.global_position.y)
	await _frames(30)
	_expect(absf(_local.global_position.y - SUMMIT_Y) < 0.1, true, "stays on the summit")
	_expect(_local.current_hp, hp, "climbing up does not hurt")
	_expect(_game.arena_camera.global_position.y > SUMMIT_Y + 8.0, true, "camera follows up")
	return summit


func _check_descent() -> void:
	var hp := _local.current_hp
	Input.action_press("move_back")
	_shift(true)
	var climbed := [false]
	var terrace := await _until(func() -> bool:
		climbed[0] = climbed[0] or _climbing()
		return absf(_local.global_position.y - TERRACE_Y) < 0.1 and _local.is_on_floor(), 7.0)
	_expect(terrace, true, "summit to terrace (y %.2f)" % _local.global_position.y)
	var ground := await _until(func() -> bool:
		return _local.global_position.y < 0.1 and _local.is_on_floor(), 9.0)
	_release()
	_expect(ground, true, "terrace to ground (y %.2f)" % _local.global_position.y)
	_expect(climbed[0], true, "going over the edge with Shift climbs down")
	await _frames(5)
	_expect(_climbing(), false, "the climb ends on the ground")
	_expect(_local.current_hp, hp, "climbing down does not hurt")


func _check_hang_and_let_go() -> void:
	await _grab(SOUTH_FOOT, "move_forward")
	await _frames(100)
	_release()
	await _frames(3)
	var start := _local.global_position
	_expect(start.y > 3.0, true, "climbed before hanging (%.2f)" % start.y)
	await _frames(60)
	_expect(_climbing(), true, "still climbing while hanging")
	_expect(_local.global_position.distance_to(start) < 0.02, true, "hangs without sliding")

	Input.action_press("move_right")
	await _frames(30)
	Input.action_release("move_right")
	_expect(_local.global_position.x > start.x + 0.5, true, "moves sideways on the wall")
	_expect(_climbing(), true, "sideways movement keeps the grip")
	_local.global_position.x = -8.4
	Input.action_press("move_right")
	await _frames(60)
	Input.action_release("move_right")
	_expect(_climbing(), true, "the corner does not drop the hero")

	Input.action_press("move_back")
	await _frames(10)
	var lower := _local.global_position.y
	_expect(lower < start.y, true, "pulling away climbs down")
	var hp := _local.current_hp
	Input.action_press("jump")
	await _frames(3)
	_release()
	_expect(_climbing(), false, "away + Space lets go")
	var landed := await _until(func() -> bool: return _local.is_on_floor(), 3.0)
	_expect(landed, true, "the hero falls after letting go")
	await _frames(3)
	_expect(_local.current_hp < hp, true, "a fall after letting go follows the usual rules")
	_heal()


func _check_every_face() -> void:
	var faces := {
		"move_back": Vector3(-15.0, 0.05, 5.5),
		"move_left": Vector3(-6.5, 0.05, 14.0),
		"move_right": Vector3(-23.5, 0.05, 14.0),
	}
	for action: String in faces:
		await _grab(faces[action], action)
		var up := await _until(func() -> bool: return _local.global_position.y > 11.9 \
			and _local.is_on_floor(), 7.0)
		_expect(up, true, "face climbed with %s (y %.2f)" % [action, _local.global_position.y])
		_release()
	# Behind the mountain the camera must still show the hero.
	await _place(Vector3(-15.0, 0.05, 6.4))
	await _frames(50)
	var mesh := _game.get_node("Mountain").find_children(
		"*", "MeshInstance3D", true, false
	)[0] as MeshInstance3D
	_expect(_window(mesh) > 0.0, true, "the mountain opens a window when it hides the hero")
	await _place(Vector3(0.0, 0.05, 12.0))
	await _frames(50)
	_expect(is_zero_approx(_window(mesh)), true, "the mountain is solid again")


## Size of the see-through window around the hero, 0 while the mesh is solid.
func _window(mesh: MeshInstance3D) -> float:
	var material := mesh.get_active_material(0) as ShaderMaterial
	var size: Variant = material.get_shader_parameter(&"window_size") if material != null else null
	return float(size) if size != null else 0.0


func _check_combat_budget() -> void:
	var gained := await _combat_climb()
	var expected := _local.movement_budget_units() * 0.5
	_expect(absf(gained - expected) < 0.35, true,
		"ordinary climbing costs double: %.2f of %.2f" % [gained, expected])
	_expect(is_zero_approx(_local.movement_left), true, "the budget is spent")
	var held := _local.global_position.y
	await _frames(40)
	_expect(_climbing(), true, "hangs with no movement left")
	_expect(absf(_local.global_position.y - held) < 0.02, true, "no free climbing")
	_local.end_combat_turn()
	await _frames(30)
	_expect(absf(_local.global_position.y - held) < 0.02, true, "hangs on enemy turns")
	_local.begin_combat_turn()
	await _frames(30)
	_expect(_local.global_position.y > held + 0.5, true, "climbs on next turn")
	_release()
	_local.leave_combat()


func _check_magic_speed() -> void:
	_local.apply_climb_speed(_local.speed_ft, 120.0)
	await _grab(SOUTH_FOOT, "move_forward")
	var start := _local.global_position.y
	await _frames(60)
	var magic := _local.global_position.y - start
	_expect(magic > float(_local.speed_ft) * 0.2 * 0.85, true, "magic climbs at full speed (%.2f)" % magic)
	_release()
	var gained := await _combat_climb()
	_expect(absf(gained - _local.movement_budget_units()) < 0.4, true,
		"magic climbing costs one for one (%.2f)" % gained)
	_release()
	_local.leave_combat()
	_local.clear_climb_speed()


## Two peers in one process: the flag must reach the remote copy.
func _check_remote_flag() -> void:
	var players: Array[PlayerCharacter] = []
	var peers: Array[ENetMultiplayerPeer] = []
	for index in 2:
		var branch := Node3D.new()
		branch.name = "Peer%d" % index
		add_child(branch)
		var api := SceneMultiplayer.new()
		get_tree().set_multiplayer(api, branch.get_path())
		var peer := ENetMultiplayerPeer.new()
		var error := peer.create_server(NET_PORT) if index == 0 \
			else peer.create_client("127.0.0.1", NET_PORT)
		if error != OK:
			_fail("could not open the test peer: %s" % error)
			return
		api.multiplayer_peer = peer
		peers.append(peer)
	var connected := await _until(func() -> bool: return peers[1].get_connection_status() \
		== MultiplayerPeer.CONNECTION_CONNECTED, 3.0)
	_expect(connected, true, "test peers connect")
	await _frames(5)
	for index in 2:
		var player := (load("res://scenes/Player.tscn") as PackedScene).instantiate() as PlayerCharacter
		player.name = "1"
		get_node("Peer%d" % index).add_child(player)
		# After _ready(), which switches processing on.
		player.set_physics_process(false)
		players.append(player)
	for value: bool in [true, false]:
		players[0]._set_climbing(value)
		await _frames(10)
		_expect(players[1].is_climbing(), value, "remote is_climbing() is %s" % value)
	for index in 2:
		get_node("Peer%d" % index).free()
		peers[index].close()


# --- helpers ----------------------------------------------------------------

func _combat_climb() -> float:
	await _place(SOUTH_FOOT)
	Input.action_press("move_forward")
	await _frames(40)
	_local.begin_combat_turn()
	var start := _local.global_position.y
	Input.action_press("jump")
	await _until(func() -> bool: return _local.movement_left <= 0.001, 4.0)
	await _frames(3)
	return _local.global_position.y - start


func _grab(foot: Vector3, action: String) -> void:
	await _place(foot)
	Input.action_press(action)
	await _frames(40)
	Input.action_press("jump")
	await _frames(2)
	_expect(_climbing(), true, "Space at the cliff grabs it (%s)" % action)


func _place(point: Vector3) -> void:
	_release()
	_local.master_teleport_at(point)
	await _frames(4)


func _heal() -> void:
	_local.revive_at(_local.global_position, _local.max_hp)


func _climbing() -> bool:
	return _local.is_climbing()


func _shift(pressed: bool) -> void:
	var event := InputEventKey.new()
	event.keycode = KEY_SHIFT
	event.physical_keycode = KEY_SHIFT
	event.pressed = pressed
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func _release() -> void:
	for action in ["move_forward", "move_back", "move_left", "move_right", "jump"]:
		Input.action_release(action)
	_shift(false)


func _frames(count: int) -> void:
	for _index in count:
		await get_tree().physics_frame


func _until(condition: Callable, seconds: float) -> bool:
	for _index in int(seconds * Engine.physics_ticks_per_second):
		if condition.call():
			return true
		await get_tree().physics_frame
	return condition.call()


func _fighter_draft() -> CharacterDraft:
	var draft := CharacterDraft.new()
	draft.character_name = "Боец"
	draft.class_data = ClassRepository.find(&"fighter")
	draft.background = BackgroundRepository.find(&"soldier")
	draft.species = SpeciesRepository.find(&"dwarf")
	draft.apply_standard_array({
		&"strength": 15, &"dexterity": 12, &"constitution": 14,
		&"intelligence": 8, &"wisdom": 10, &"charisma": 13,
	})
	draft.background_targets = [&"strength", &"dexterity", &"constitution"]
	draft.skill_choices = [&"athletics", &"perception"]
	draft.select_option(&"fighting_style", &"dueling")
	return draft


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s: expected %s, got %s" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("Climb smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	_release()
	if _failures == 0:
		print("Climb smoke OK — ground to summit, hang, descent, combat budget and sync")
	get_tree().quit(0 if _failures == 0 else 1)
