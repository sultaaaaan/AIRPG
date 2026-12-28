extends "res://scripts/game.gd"
## Launch target for the ruined castle. Players, combat, HUD and sessions are
## those of Game, the camera looks the way the reference picture does.

const PITCH := -35.264
const VIEW_HEIGHT := 22.0
## Metres from top to bottom of the reference picture.
var picture_height := 54.0
const CAMERA_BACK := 110.0
const WINDOW := 3.4

var map := _make_map()
var flags := OS.get_cmdline_user_args()
var picture := false
var overview_name := "весь замок"
var start := CastleMap.spot(985, 665, 0.3)
var _view_size := VIEW_HEIGHT
var _focus := Vector3.INF
var _shadow_size: int = ProjectSettings.get_setting("rendering/lights_and_shadows/directional_shadow/size", 4096)
var _hint := Label.new()


class CastleSession extends SessionSaveService:
	func path_for(slot: String) -> String:
		return super("castle_" + slot.get_file().validate_filename())


func _enter_tree() -> void:
	super()
	$SessionSaveService.set_script(CastleSession)
	# The arena furniture of Game does not belong here.
	for child in get_children():
		if child is StaticBody3D or child is WaterVolume or child is ItemPickup or child is DayNightCycle or child.name in [
			"Elder", "ElvenWanderer", "TrainingDummy", "NightLights", "SecretCache", "Chest1", "Chest2",
		] or str(child.name).begins_with("Challenge"):
			remove_child(child)
			child.free()
	if not NetworkManager.is_online():
		NetworkManager.players[1] = "Путник"


func _make_map() -> CastleMap:
	return CastleMap.new()


func _exit_tree() -> void:
	RenderingServer.directional_shadow_atlas_set_size(_shadow_size, true)


func _ready() -> void:
	map.name = "Castle"
	add_child(map)
	super()
	# Prepared encounters are placed for the arena and would start in these walls.
	encounter_service.set_process(false)
	_light()
	arena_camera.projection = Camera3D.PROJECTION_ORTHOGONAL
	_camera_focus.pitch = PITCH
	arena_camera.near = 20.0
	arena_camera.far = 230.0
	$ArenaCamera/PixelOutline.queue_free()
	_hint.text = "F4 — вид на " + overview_name
	_hint.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP)
	_hint.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_hint.position.y = 14.0
	_hint.add_theme_font_size_override("font_size", 13)
	_hint.add_theme_color_override("font_color", Color(0.86, 0.78, 0.62))
	_hint.add_theme_constant_override("outline_size", 5)
	_hint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	$HUD.add_child(_hint)
	for flag in flags:
		if flag.begins_with("castle-"):
			var test: Node = load("res://tools/castle_smoke.gd").new()
			add_child(test)
			test.run.call_deferred(self)
			break


func _light() -> void:
	RenderingServer.directional_shadow_atlas_set_size(8192, true)
	var sun: DirectionalLight3D = $Sun
	sun.look_at_from_position(Vector3.ZERO, Vector3(0.78, -0.62, -0.17))
	sun.light_color = Color(1.0, 0.93, 0.87)
	sun.light_energy = 2.7
	sun.light_angular_distance = 0.7
	sun.shadow_enabled = true
	sun.shadow_bias = 0.04
	sun.shadow_normal_bias = 1.0
	sun.shadow_blur = 1.2
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.directional_shadow_max_distance = 190.0
	sun.directional_shadow_fade_start = 0.95
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color(0.012, 0.012, 0.013)
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color(0.70, 0.69, 0.68)
	environment.ambient_light_energy = 0.55
	environment.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	environment.tonemap_exposure = 1.0
	environment.tonemap_white = 4.0
	environment.ssao_enabled = true
	environment.ssao_radius = 1.8
	environment.ssao_intensity = 3.2
	environment.ssao_power = 1.6
	environment.ssao_light_affect = 0.35
	environment.ssil_enabled = true
	environment.ssil_radius = 6.0
	environment.ssil_intensity = 0.8
	environment.glow_enabled = true
	environment.glow_intensity = 0.25
	environment.glow_bloom = 0.02
	environment.adjustment_enabled = true
	environment.adjustment_contrast = 1.06
	environment.adjustment_saturation = 0.96
	$WorldEnvironment.environment = environment


func _spawn_player_node(data: Dictionary) -> Node:
	if data.get("character", {}).is_empty():
		data["character"] = _default_hero(str(data.get("nickname", "Путник")))
	var hero := super(data) as PlayerCharacter
	hero.ready.connect(func() -> void: hero.position = start + Vector3(hero.slot * 1.5, 0.0, 0.0))
	return hero


## The scene can be started from the editor, without the lobby.
func _default_hero(nickname: String) -> Dictionary:
	var draft := CharacterDraft.new()
	draft.character_name = nickname
	draft.class_data = ClassRepository.find(&"fighter")
	draft.background = BackgroundRepository.find(&"soldier")
	draft.species = SpeciesRepository.find(&"human")
	draft.apply_standard_array({
		&"strength": 15, &"dexterity": 12, &"constitution": 14,
		&"intelligence": 8, &"wisdom": 10, &"charisma": 13,
	})
	draft.background_targets = [&"strength", &"dexterity", &"constitution"]
	draft.skill_choices = [&"athletics", &"perception"]
	draft.select_option(&"fighting_style", &"dueling")
	return draft.to_payload()


func is_in_camp(_position: Vector3) -> bool:
	return false


func _add_merchant() -> void:
	pass


func _add_camp_marker() -> void:
	pass


func _process(delta: float) -> void:
	super(delta)
	var focus := CastleMap.spot(960, 540, 0.0)
	var size := picture_height
	if not picture:
		if not is_instance_valid(_local_player):
			return
		if _local_player.global_position.y < -25.0 and not _local_player.in_combat:
			_local_player.position = start
			_local_player.velocity = Vector3.ZERO
		focus = _camera_focus.position + Vector3.UP * (_camera_ground_y + 0.8)
		size = VIEW_HEIGHT * _camera_zoom
	var ease_out := 1.0 - exp(-CAMERA_FOLLOW_SPEED * delta)
	if picture or not _focus.is_finite():
		_focus = focus
	else:
		_focus = Vector3(focus.x, lerpf(_focus.y, focus.y, ease_out), focus.z)
	_view_size = size if picture else lerpf(_view_size, size, ease_out)
	arena_camera.size = _view_size
	if picture:
		arena_camera.rotation_degrees = Vector3(PITCH, 0.0, 0.0)
	arena_camera.global_position = _focus + arena_camera.global_basis.z * CAMERA_BACK
	var hidden := is_instance_valid(_local_player) and not picture and not master_mode
	map.show_hero(_local_player.view_position() if hidden else Vector3.ZERO, WINDOW if hidden else 0.0)


func _input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_F4 and not event.alt_pressed:
		picture = not picture
		_hint.text = "F4 — вернуться к герою" if picture else "F4 — вид на " + overview_name
		get_viewport().set_input_as_handled()
	elif not picture or not event is InputEventMouseMotion:
		super(event)


## CameraFocus counts in perspective metres, this view is orthogonal.
func _look_around(motion: Vector2) -> void:
	var seen := 2.0 * CAMERA_OFFSET.length() * _camera_zoom * tan(deg_to_rad(arena_camera.fov) * 0.5)
	super(motion * _view_size / seen)
