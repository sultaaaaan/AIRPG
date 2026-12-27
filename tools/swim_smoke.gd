extends Node
## Headless end-to-end check of swimming in the real Game.tscn pond.
##
##   godot --headless --path . res://tools/SwimSmoke.tscn
##
## Drives the hero with real input only: walk in, float, dive, surface and climb
## out on every side. Then breath, the combat movement budget and remote copies.

const SHORE_Y: float = 0.0

var _failures := 0
var _hero: PlayerCharacter
var _water: WaterVolume


func _ready() -> void:
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	NetworkManager.players = {1: "Тест"}
	var game: Node = (load("res://scenes/Game.tscn") as PackedScene).instantiate()
	add_child(game)
	await get_tree().process_frame
	await get_tree().physics_frame
	_hero = game._local_player
	_water = game.get_node_or_null("WaterVolume") as WaterVolume
	if _hero == null or _water == null:
		_fail("Game.tscn has no local player or water")
		_finish()
		return
	if not _hero.has_method("is_swimming"):
		_fail("PlayerCharacter has no is_swimming()")
		_finish()
		return
	Engine.time_scale = 2.0
	Engine.physics_ticks_per_second = 120

	await _check_walk_in_and_float()
	await _check_dive_and_surface()
	await _check_shores()
	await _check_breath()
	await _check_combat_budget()
	await _check_remote_and_sight(game)
	_finish()


func _check_walk_in_and_float() -> void:
	await _place(Vector3(_water.global_position.x, 0.05, -3.0))
	_expect(_hero.is_on_floor(), true, "hero starts on the shore")
	_expect(_hero.is_swimming(), false, "hero on the shore does not swim")
	Input.action_press("move_forward")
	var entered := await _wait_until(func() -> bool: return _hero.is_swimming(), 3.0)
	_expect(entered, true, "walking into the pond starts swimming")
	await _check_strokes()
	Input.action_release("move_forward")
	await _seconds(1.0)
	_expect_floating("without input the hero floats")
	var before := _hero.global_position
	Input.action_press("move_right")
	await _seconds(0.5)
	Input.action_release("move_right")
	_expect(_hero.global_position.x > before.x + 1.0, true, "D swims to the right")
	_expect(_hero._breath_left, PlayerCharacter.BREATH_SECONDS, "floating does not spend breath")
	await _place(_water.global_position + Vector3(0.0, _water.size.y * 0.5 - 1.35, 0.0))
	Input.action_press("jump")
	await _seconds(1.0)
	_expect_floating("Space does not throw the hero out of the water")
	Input.action_release("jump")


## Each moving hand leaves its sound at the contact point on the surface.
func _check_strokes() -> void:
	var heard := {}
	var sides := []
	# FxSound filters duplicates in real time. Pace this audio check even when
	# --fixed-fps advances the animation faster than the audio mixer.
	var start_ms := Time.get_ticks_msec()
	for frame in 60:
		await get_tree().physics_frame
		var due_ms := start_ms + roundi(1000.0 * (frame + 1) / Engine.physics_ticks_per_second)
		var wait_ms := due_ms - Time.get_ticks_msec()
		if wait_ms > 0:
			OS.delay_msec(wait_ms)
		for voice in get_tree().get_nodes_in_group(FxSound.GROUP):
			if voice.get_meta(&"sound") != "stroke" or heard.has(voice.get_instance_id()):
				continue
			heard[voice.get_instance_id()] = true
			_expect(is_equal_approx(voice.pitch_scale, 1.0), true, "strokes keep their speed")
			_expect(is_equal_approx(voice.global_position.y, _water.surface_y()), true,
				"stroke at the water surface")
			sides.append(signf(voice.global_position.x - _hero.global_position.x))
	_expect(sides.size() >= 2, true, "both arms make a stroke")
	for index in range(1, sides.size()):
		_expect(sides[index] * sides[index - 1] < 0, true, "left and right alternate")


func _check_dive_and_surface() -> void:
	_press_shift(true)
	await _seconds(1.0)
	_expect(_depth() > 2.5, true, "Shift dives to the bed")
	_expect(_hero.is_swimming(), true, "the hero swims on the bed")
	_expect(_hero._breath_left < PlayerCharacter.BREATH_SECONDS, true, "diving spends breath")
	_press_shift(false)
	var deep := _depth()
	Input.action_press("jump")
	await _seconds(0.3)
	_expect(_depth() < deep - 0.5, true, "Space rises")
	await _seconds(0.7)
	Input.action_release("jump")
	_expect_floating("Space brings the hero to the surface")
	_press_shift(true)
	await _seconds(1.0)
	_press_shift(false)
	await _seconds(3.0)
	_expect_floating("the hero surfaces without input too")
	_expect(_hero._breath_left, PlayerCharacter.BREATH_SECONDS, "surfacing restores breath")


func _check_shores() -> void:
	for action: String in ["move_forward", "move_back", "move_left", "move_right"]:
		await _place(_water.global_position + Vector3(0.7, 0.0, 0.7))
		await _seconds(1.5)
		_expect_floating("floats before leaving by %s" % action)
		var hp := _hero.current_hp
		Input.action_press(action)
		var out := await _wait_until(func() -> bool:
			return _hero.body_water() == null and _hero.is_on_floor(), 5.0)
		await _seconds(0.3)
		Input.action_release(action)
		_expect(out, true, "climbs out by %s" % action)
		_expect(absf(_hero.global_position.y - SHORE_Y) < 0.1, true, "stands on land after %s" % action)
		_expect(_hero.is_swimming(), false, "stops swimming after %s" % action)
		_expect(_hero.current_hp, hp, "leaving by %s does not hurt" % action)


func _check_breath() -> void:
	await _place(_water.global_position)
	_press_shift(true)
	await _seconds(1.0)
	# The bare test hero has few hit points; one drowning tick must not drop it.
	_hero.max_hp = 50
	_hero.current_hp = 50
	_hero._breath_left = 0.1
	var hp := _hero.current_hp
	await _seconds(0.5)
	_expect(_hero.current_hp < hp, true, "drowning hurts without breath")
	_press_shift(false)
	Input.action_press("jump")
	await _seconds(1.0)
	Input.action_release("jump")
	_expect(_hero._breath_left, PlayerCharacter.BREATH_SECONDS, "breath returns at the surface")


func _check_combat_budget() -> void:
	await _place(_water.global_position)
	await _seconds(1.5)
	_hero.in_combat = true
	_hero.is_current_turn = true
	_hero.movement_left = 3.0
	await _seconds(0.3)
	_expect(is_equal_approx(_hero.movement_left, 3.0), true, "floating spends no movement")
	var from := _hero.global_position
	Input.action_press("move_left")
	await _seconds(2.0)
	Input.action_release("move_left")
	var swum := from.x - _hero.global_position.x
	_expect(swum > 1.2 and swum < 1.8, true, "swimming costs double movement (swam %.2f of 3)" % swum)
	_expect(_hero.movement_left, 0.0, "the movement budget runs out")
	_expect_floating("a hero without movement keeps floating")
	_hero.in_combat = false
	_hero.is_current_turn = false


func _check_remote_and_sight(game: Node) -> void:
	var remote: PlayerCharacter = game._spawn_player_node({"id": 2, "nickname": "Друг", "slot": 1})
	game.players_root.add_child(remote)
	await get_tree().physics_frame
	_expect(remote.is_swimming(), false, "remote hero on land does not swim")
	var floating := _water.global_position
	floating.y = _water.surface_y() - PlayerCharacter.SWIM_FLOAT_DEPTH
	remote._sync_state(floating, 0.0)
	await _seconds(1.5)
	_expect(remote.is_swimming(), true, "remote copy swims by its synced position")

	var service: VisibilityService = game.get_node("VisibilityService")
	await _place(Vector3(0.0, 0.05, -12.0))
	_expect(service._has_line_of_sight(_hero, remote), true, "a swimmer is seen from the shore")
	_expect(service._has_line_of_sight(remote, _hero), true, "a swimmer sees the shore")
	_expect(
		WaterVolume.ground_or_surface(remote, -3.0), _water.surface_y(),
		"flyers hover over the surface, not the bed"
	)
	_expect(WaterVolume.ground_or_surface(_hero, 0.0), 0.0, "dry ground is unchanged")
	remote.queue_free()


# --- helpers ----------------------------------------------------------------

func _depth() -> float:
	return _water.surface_y() - _hero.global_position.y


func _place(point: Vector3) -> void:
	_hero.global_position = point
	_hero.velocity = Vector3.ZERO
	await _seconds(0.3)


## Waits game time, counted in physics ticks.
func _seconds(duration: float) -> void:
	for _index in ceili(duration * 60.0):
		await get_tree().physics_frame


func _wait_until(condition: Callable, timeout: float) -> bool:
	for _index in ceili(timeout * 60.0):
		if condition.call():
			return true
		await get_tree().physics_frame
	return bool(condition.call())


func _press_shift(pressed: bool) -> void:
	var event := InputEventKey.new()
	event.keycode = KEY_SHIFT
	event.physical_keycode = KEY_SHIFT
	event.pressed = pressed
	Input.parse_input_event(event)
	Input.flush_buffered_events()


func _expect_floating(message: String) -> void:
	_expect(_hero.is_swimming(), true, message + " (swimming)")
	if absf(_depth() - PlayerCharacter.SWIM_FLOAT_DEPTH) > 0.1:
		_fail("%s: feet are %.2f below the surface" % [message, _depth()])


func _expect(actual: Variant, expected: Variant, message: String) -> void:
	if actual != expected:
		_fail("%s: expected %s, got %s" % [message, expected, actual])


func _fail(message: String) -> void:
	printerr("Swim smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Swim smoke OK")
	await preload("res://tools/sounds/mixer.gd").drain(get_tree())
	get_tree().quit(0 if _failures == 0 else 1)
