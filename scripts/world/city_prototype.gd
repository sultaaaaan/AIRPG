extends "res://scripts/game.gd"
## Isolated launch target. Reuse Game's player, spells, cameras and session services.
const Map = preload("res://scripts/world/city_map.gd")
var city := Map.new()
var flags := OS.get_cmdline_user_args()
var status := Label.new()
var overview := Camera3D.new()
var walking := 0
var goal := 0
var elapsed := 0.0
var distance := 0.0
var last := Vector3.ZERO
var blocked := 0
var places: Array[Vector3] = []
var started := Time.get_ticks_msec()
var crowd_time := 0.0
const AXES := [&"move_left",&"move_right",&"move_forward",&"move_back"]

class CitySession extends SessionSaveService:
	func path_for(slot: String) -> String:
		return super("city_v3_" + slot.get_file().validate_filename())

	func _build_snapshot(game: Node) -> Dictionary:
		var snapshot := super(game)
		snapshot["city_door"] = game.city.door_open
		return snapshot

	func _apply_snapshot(game: Node, snapshot: Dictionary) -> Dictionary:
		var result := super(game,snapshot)
		if result.ok:
			game.set_door.rpc(bool(snapshot.get("city_door",false)))
		return result

func _enter_tree() -> void:
	super()
	$SessionSaveService.set_script(CitySession)
	for child in get_children():
		if child is StaticBody3D or child is WaterVolume or child is ItemPickup or child.name in [
			"Elder","ElvenWanderer","TrainingDummy","NightLights","SecretCache","Chest1","Chest2"
		] or str(child.name).begins_with("Challenge"):
			remove_child(child)
			child.free()
	if "city-host" in flags:
		var peer := ENetMultiplayerPeer.new()
		peer.set_bind_ip("127.0.0.1")
		if peer.create_server(NetworkManager.PORT,2)!=OK:
			get_tree().quit(2)
			return
		multiplayer.multiplayer_peer = peer
		NetworkManager.players[1] = "Запад"
	elif "city-client" in flags:
		if NetworkManager.join_game("Восток","127.0.0.1")!=OK:
			get_tree().quit(2)
			return
	elif not NetworkManager.is_online():
		NetworkManager.players[1] = "Путник"

func _ready() -> void:
	add_child(city)
	city.assemble()
	places = [city.shop.to_global(Vector3(8.52,.12,0)),city.path[0],city.path[-1],
		city.at(1449,1389,.15),city.arena.position,city.get_node("Hall561").position,
		Vector3(741,52,3),city.at(584,975),city.shop.to_global(Vector3(0,6.42,0))]
	super()
	add_child(overview)
	overview.position = Vector3(0,1820,91)
	overview.rotation.x = -PI/2
	overview.projection = Camera3D.PROJECTION_ORTHOGONAL
	overview.size = 1510
	overview.far = 3500
	var overlay := CanvasLayer.new()
	add_child(overlay)
	overlay.add_child(status)
	status.set_anchors_preset(Control.PRESET_CENTER_TOP)
	status.grow_horizontal = Control.GROW_DIRECTION_BOTH
	status.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	status.add_theme_color_override("font_color",Color("#ffe2ac"))
	status.add_theme_constant_override("outline_size",6)
	status.position.y = 39
	status.add_theme_font_size_override("font_size",13)
	status.mouse_filter = Control.MOUSE_FILTER_IGNORE
	print("CITY ready ms=",Time.get_ticks_msec()-started," houses=",city.data.houses.size())
	if "city-walk" in flags:
		walk(1)
	if "city-check" in flags or "city-frames" in flags or "city-net" in flags:
		var test := preload("res://tools/city_smoke.gd").new()
		add_child(test)
		test.run.call_deferred(self)

func _announce_ready() -> void:
	if multiplayer.multiplayer_peer.get_connection_status() == MultiplayerPeer.CONNECTION_CONNECTING:
		await multiplayer.connected_to_server
	super()

func _spawn_player_node(data: Dictionary) -> Node:
	if data.get("character",{}).is_empty() or "city-net" in flags:
		var draft := CharacterDraft.new()
		draft.character_name = data.nickname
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
		data.character = draft.to_payload()
	var hero := super(data) as PlayerCharacter
	hero.ready.connect(func(): hero.position = places[0]+Vector3(0,.1,hero.slot*1.5))
	return hero

func is_in_camp(_position: Vector3) -> bool:
	return false

func _add_merchant() -> void:
	pass

func _add_camp_marker() -> void:
	pass

func _process(delta: float) -> void:
	super(delta)
	crowd_time += delta
	for i in city.actors.size():
		var wave := sin(crowd_time*.31+i*1.6)
		city.actors[i].position = city.at(1754+(i%3)*1.3+wave*16,1338+(i%12)*.75,.71)
	if not is_instance_valid(_local_player):
		return
	var pos := _local_player.global_position
	if pos.y < -22 and not _local_player.in_combat:
		jump_to(places[0])
	city.cutaway(overview.position if overview.current else (master_camera.position if master_mode else pos))
	status.text = "В3  ·  Alt + 1 Лавка   2 Запад   3 Восток   4 Мост   5 Арена   6 Погреб   7 Остров   8 Рёбра   9 Крыша\n"
	status.text += "F6 Дверь / окно / люк    F7 Переход    F8 Мастер    F9 Карта    F10 Скрыть подсказку"
	if overview.current:
		status.text = "В3    •    ЗАПАД  —  БОЛЬШОЙ РЫНОК  —  МОСТ 2  —  ВОСТОК    |    F9 Вернуться"
	if walking:
		status.text += "\n%d м    %d с    •    %d / %d" % [distance,elapsed,goal+1,city.path.size()]

func _input(event: InputEvent) -> void:
	super(event)
	if not event is InputEventKey or not event.pressed or event.echo or not is_instance_valid(_local_player):
		return
	if get_viewport().gui_get_focus_owner() is LineEdit:
		return
	if event.keycode == KEY_F10:
		status.visible = not status.visible
	elif event.keycode == KEY_F9:
		if overview.current:
			_active_camera().current = true
		else:
			overview.current = true
	elif event.keycode == KEY_F8:
		walk(0)
		set_master_mode(not master_mode)
	elif _local_player.in_combat or master_mode or get_tree().paused:
		return
	elif event.keycode == KEY_F7:
		walk(0 if walking else (-1 if event.shift_pressed else 1))
	elif event.keycode == KEY_F6:
		interact.rpc_id(1)
	elif event.alt_pressed and event.physical_keycode >= KEY_1 and event.physical_keycode <= KEY_9:
		walk(0)
		jump_to(places[event.physical_keycode-KEY_1])
	else:
		return
	get_viewport().set_input_as_handled()

func jump_to(pos: Vector3) -> void:
	_local_player.position = pos+Vector3.UP*.08
	_local_player.velocity = Vector3.ZERO
	arena_camera.current = true

@rpc("any_peer","call_local","reliable")
func interact() -> void:
	if not multiplayer.is_server():
		return
	var id := multiplayer.get_remote_sender_id()
	var hero := players_root.get_node_or_null(str(id if id else 1)) as PlayerCharacter
	if not hero or hero.in_combat:
		return
	var local := city.shop.to_local(hero.position)
	if absf(local.z-5)<.92 and absf(local.x-6.32)<1.85 and absf(local.y)<.65:
		var dest := city.shop.to_global(Vector3(5.15 if local.x>6.32 else 7.56,.12,5))
		hero.master_teleport_at.rpc(dest)
		return
	if city.shutter.global_position.distance_to(hero.position)<3.4:
		set_door.rpc(not city.door_open)
		return
	for pair in [["Hall16","Lower16"],["Hall561","Lower561"]]:
		for j in 2:
			var source := city.get_node(pair[j]) as Node3D
			if hero.position.distance_to(source.position)<1.95:
				hero.master_teleport_at.rpc(city.get_node(pair[1-j]).position+Vector3.UP*.12)
				return

@rpc("authority","call_local","reliable")
func set_door(open: bool) -> void:
	city.door_open = open
	city.shutter.visible = not open
	city.shutter.collision_layer = 0 if open else 1

func walk(direction: int) -> void:
	walking = direction
	for action in AXES:
		Input.action_release(action)
	if direction:
		goal = 0 if direction>0 else city.path.size()-1
		jump_to(city.path[goal])
		goal += direction
		distance = 0
		elapsed = 0
		last = _local_player.position
		blocked = 0

func _physics_process(delta: float) -> void:
	if not walking:
		return
	if not is_instance_valid(_local_player):
		walk(0)
		return
	var now := _local_player.position
	var moved := now.distance_to(last)
	distance += moved
	elapsed += delta
	last = now
	blocked = blocked+1 if moved<.01 else 0
	if blocked>90 or elapsed>450 or _local_player.in_combat:
		print("CITY blocked ",goal," at ",now+Map.ORIGIN," elapsed ",elapsed)
		walk(0)
		if "city-walk" in flags:
			get_tree().quit(2)
		return
	var dir: Vector3 = city.path[goal]-now
	dir.y = 0
	if dir.length()<.24:
		goal += walking
		if goal<0 or goal>=city.path.size():
			print("CITY route ",walking," m=",distance," s=",elapsed," speed=",_local_player.move_speed)
			var reverse := walking==1 and "city-walk" in flags
			walk(-1 if reverse else 0)
			if not reverse and "city-walk" in flags:
				get_tree().quit()
			return
	# The movement keys follow the camera.
	dir = dir.normalized().rotated(Vector3.UP, -_camera_focus.yaw)
	var values := [-dir.x,dir.x,-dir.z,dir.z]
	for i in 4:
		if values[i]>0:
			Input.action_press(AXES[i],values[i])
		else:
			Input.action_release(AXES[i])

