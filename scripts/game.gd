extends Node3D
## 3D arena. The server owns spawning; MultiplayerSpawner replicates players.
## A single top-down camera follows the local player (Hades-style) and turns
## around them while the right mouse button is held.

const PLAYER_SCENE: PackedScene = preload("res://scenes/Player.tscn")
const PICKUP_SCENE: PackedScene = preload("res://scenes/ItemPickup.tscn")
const MERCHANT_SCENE: PackedScene = preload("res://scenes/Merchant.tscn")
## Preserve the framing of the player at a 56 degree downward pitch.
const CAMERA_OFFSET := Vector3(0.0, 11.23474, 7.79684)
## Mouse wheel zoom: a multiplier of CAMERA_OFFSET, larger is farther away.
const CAMERA_ZOOM_MIN := 0.6
const CAMERA_ZOOM_MAX := 2.0
const CAMERA_ZOOM_STEP := 1.1
const CAMERA_FOLLOW_SPEED := 8.0
## Long rest is only available inside this camp circle.
const CAMP_POSITION := Vector3(-14.0, 0.0, 0.0)
const CAMP_RADIUS := 3.5
const MASTER_CAMERA_SPEED := 18.0
const MASTER_CAMERA_MIN_HEIGHT := 6.0
const MASTER_CAMERA_MAX_HEIGHT := 70.0

@export_group("Arena Graphics")
## Local visual settings for Game.tscn only, not for inherited world maps.
@export var arena_ssao_enabled: bool = true
@export var arena_soft_shadows_enabled: bool = true
@export_enum("Off", "2x", "4x") var arena_msaa: int = Viewport.MSAA_4X
## Accumulates multiple frames to smooth shading and shadow-filter noise.
@export var arena_taa_enabled: bool = true
## Higher resolution and more PCSS filter samples for character self-shadows.
@export var arena_high_quality_shadows: bool = true

var _graphics := MapGraphics.new()

var master_mode: bool = false
var master_camera: Camera3D = null
var _camera_zoom: float = 1.0
## Eased zoom including the aiming one, and eased ground level plus aim pan.
var _view_zoom: float = 1.0
var _view_shift: Vector3 = Vector3.ZERO
## Ground level the follow camera is measured from; see _camera_ground_level().
var _camera_ground_y: float = 0.0
var _camera_focus := CameraFocus.new()
var _occluder_fade := OccluderFade.new()
var spell_template: SpellTemplate = null
var ranged_aim: RangedAim = null

@onready var spawner: MultiplayerSpawner = $MultiplayerSpawner
@onready var players_root: Node3D = $Players
@onready var dropped_items: Node3D = $DroppedItems
@onready var arena_camera: Camera3D = $ArenaCamera
@onready var combat_log_panel: CombatLogPanel = $HUD/CombatLogPanel
@onready var interact_hint: Label = $HUD/InteractHint
@onready var nearby_panel: NearbyPanel = $HUD/NearbyPanel
@onready var ability_bar: AbilityBar = $HUD/AbilityBar
@onready var combat_hud: CombatHUD = $HUD/CombatHUD
@onready var combat_manager: CombatManager = $CombatManager
@onready var summon_service: SummonService = $SummonService
@onready var world_master: WorldMasterService = $WorldMasterService
@onready var master_panel: MasterPanel = $MasterPanel
@onready var spell_panel: SpellPanel = $SpellPanel
@onready var session_save: SessionSaveService = $SessionSaveService
@onready var visibility: VisibilityService = $VisibilityService
@onready var encounter_service: EncounterService = $EncounterService
@onready var dialogue_service: DialogueService = $DialogueService
@onready var dialogue_panel: DialoguePanel = $DialoguePanel
@onready var sending_stone_panel: SendingStonePanel = $SendingStonePanel
@onready var spell_storing_panel: SpellStoringPanel = $SpellStoringPanel
@onready var inventory_panel: InventoryPanel = $InventoryPanel
@onready var level_up_panel: LevelUpPanel = $LevelUpPanel
@onready var inventory_button: Button = $HUD/TopRightMenu/InventoryButton
@onready var level_up_button: Button = $HUD/TopRightMenu/LevelUpButton

var _next_slot: int = 0
var _next_drop_id: int = 1
var _next_water_id: int = 1
var _next_rod_id: int = 1
## owner node name -> spawned rod node name.
var _rods_by_owner: Dictionary = {}
var _ready_peers: Dictionary = {}
var _local_player: PlayerCharacter = null
var _stats_player: PlayerCharacter = null
var _nearest_interactable: Node = null
var _static_pickup_names: Array[String] = []


func _enter_tree() -> void:
	# Runs before children _ready(), so server-owned chests and pickups allocate
	# runtime UIDs from a clean counter.
	if not NetworkManager.is_online() or NetworkManager.is_host():
		ItemInstance.reset_uid_counter()


func _ready() -> void:
	get_tree().paused = false
	if scene_file_path == "res://scenes/Game.tscn":
		_apply_arena_graphics()
	# PlayerCharacter.view_position() smooths physics steps and needs exact ticks.
	Engine.physics_jitter_fix = 0.0
	spawner.spawn_function = _spawn_player_node
	# Hades-style start: 56 degrees down, no yaw.
	arena_camera.basis = _camera_focus.view_basis()
	_ensure_master_camera()
	spell_template = SpellTemplate.new()
	spell_template.name = "SpellTemplate"
	add_child(spell_template)
	ranged_aim = RangedAim.new()
	ranged_aim.name = "RangedAim"
	add_child(ranged_aim)
	master_panel.bind(self)
	dialogue_panel.bind(dialogue_service)
	_add_spell_button()
	NetworkManager.players_updated.connect(_on_players_updated)
	NetworkManager.disconnected.connect(_on_network_disconnected)
	# Opening a panel cancels targeting. Closing one may start a new spell or item.
	for panel in get_children():
		if panel is CanvasLayer and panel != $HUD:
			panel.visibility_changed.connect(_on_panel_visibility_changed.bind(panel))
	ability_bar.action_pressed.connect(_cancel_targeting)
	inventory_panel.toggled.connect(_on_inventory_toggled)
	inventory_button.pressed.connect(_toggle_inventory)
	level_up_button.pressed.connect(_on_level_up_button_pressed)
	level_up_button.disabled = true
	_add_camp_marker()
	_add_merchant()
	_capture_static_pickups()

	if NetworkManager.is_online() and not NetworkManager.is_host():
		# Client: tell the server this scene (and its spawner) exists.
		_announce_ready()
	else:
		# Server, or a standalone headless run with no ENet peer.
		_ready_peers[1] = true
		_try_spawn_all()


## The test arena shares its base scene with other maps. Keep its experimental
## render settings local and leave their inherited environment untouched.
func _apply_arena_graphics() -> void:
	_graphics.ssao = arena_ssao_enabled
	_graphics.soft_shadows = arena_soft_shadows_enabled
	_graphics.msaa = arena_msaa as Viewport.MSAA
	_graphics.taa = arena_taa_enabled
	_graphics.fine_shadows = arena_high_quality_shadows
	_occluder_fade.preserve_shadows = true
	var world_environment: WorldEnvironment = $WorldEnvironment
	world_environment.environment = world_environment.environment.duplicate() as Environment
	_graphics.apply(get_viewport(), world_environment.environment, $Sun)


func _exit_tree() -> void:
	_graphics.restore()


func _process(delta: float) -> void:
	if master_mode:
		_process_master_camera(delta)
		return
	if not is_instance_valid(_local_player):
		_local_player = _find_local_player()
	if _local_player == null:
		_nearest_interactable = null
		interact_hint.text = ""
		nearby_panel.set_pickups([])
		return
	# Also handle a turn passed by the server without a local button press.
	if _local_player.in_combat and not _local_player.is_current_turn and _local_player.selected_spell_id != &"":
		_local_player.clear_spell_targeting()
	if spell_template != null and spell_template.active \
			and _local_player.selected_spell_id == &"":
		spell_template.clear()
	if _local_player != _stats_player:
		_bind_stats(_local_player)
	_refresh_level_up_button()
	_update_interaction_prompt()

	# Locked to the hero horizontally; only height, zoom and aim are eased.
	var focus := _camera_focus.update(_local_player.view_position(), delta)
	_local_player.view_yaw = _camera_focus.yaw
	var shift := ranged_aim.update_camera(_local_player, _camera_focus.yaw, _camera_zoom, delta)
	shift.y += _camera_ground_level()
	var ease_out := 1.0 - exp(-CAMERA_FOLLOW_SPEED * delta)
	_view_zoom = lerpf(_view_zoom, _camera_zoom + ranged_aim.extra_zoom, ease_out)
	_view_shift = _view_shift.lerp(shift, ease_out)
	arena_camera.basis = _camera_focus.view_basis()
	arena_camera.global_position = focus + _view_shift + camera_arm() * _view_zoom
	_occluder_fade.update(arena_camera, _local_player)


## From the ground under the hero to the unzoomed camera, turned with the view.
func camera_arm() -> Vector3:
	var tilt := deg_to_rad(_camera_focus.pitch + 56.0)
	return Basis.from_euler(Vector3(tilt, _camera_focus.yaw, 0.0)) * CAMERA_OFFSET


## Wheel up brings the camera closer, wheel down moves it away. Over a panel the
## wheel belongs to that panel.
func _try_camera_zoom(event: InputEvent) -> bool:
	var button := event as InputEventMouseButton
	if button == null or not button.pressed \
			or button.button_index not in [MOUSE_BUTTON_WHEEL_UP, MOUSE_BUTTON_WHEEL_DOWN] \
			or get_viewport().gui_get_hovered_control() != null:
		return false
	var closer := button.button_index == MOUSE_BUTTON_WHEEL_UP
	_camera_zoom = clampf(
		_camera_zoom / CAMERA_ZOOM_STEP if closer else _camera_zoom * CAMERA_ZOOM_STEP,
		CAMERA_ZOOM_MIN, CAMERA_ZOOM_MAX
	)
	return true


## Holding the middle button lets go of the hero: the mouse then moves the view.
func _try_camera_look(event: InputEvent) -> bool:
	var button := event as InputEventMouseButton
	if button == null or not button.pressed or button.button_index != MOUSE_BUTTON_MIDDLE:
		return false
	_camera_focus.looking = true
	return true


## Not _unhandled_input: the cursor may cross HUD panels while looking around.
func _input(event: InputEvent) -> void:
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_RIGHT and not event.pressed:
		# A click without a turn cancels the selected action or spell.
		if _camera_focus.release_turn() and not master_mode and _cancel_targeting():
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseMotion and not master_mode:
		if _camera_focus.looking:
			_look_around(event.relative)
		if arena_camera.current:
			_camera_focus.turn(event.relative)


func _look_around(motion: Vector2) -> void:
	_camera_focus.look(motion, arena_camera, CAMERA_OFFSET.length() * _camera_zoom)


## Standing or climbing height of the local player. In the air the level stays
## put until the player is more than a jump away from it.
func _camera_ground_level() -> float:
	var height := _local_player.global_position.y
	if _local_player.is_on_floor() or _local_player.is_climbing():
		_camera_ground_y = height
	else:
		_camera_ground_y = clampf(_camera_ground_y, height - 2.0, height + 2.0)
	return _camera_ground_y


func _find_local_player() -> PlayerCharacter:
	for child in players_root.get_children():
		if child is PlayerCharacter and child.is_multiplayer_authority():
			return child
	return null


# --- master mode ------------------------------------------------------------

## Only the host (or a local/offline run) may become the master.
func _can_be_master() -> bool:
	return not NetworkManager.is_online() or NetworkManager.is_host()


func is_master_mode() -> bool:
	return master_mode


## Toggles the invisible-director camera and the master overlay.
func set_master_mode(enabled: bool) -> bool:
	if enabled and not _can_be_master():
		return false
	master_mode = enabled
	_ensure_master_camera()
	if master_camera != null:
		master_camera.current = enabled
	if not enabled and arena_camera != null:
		arena_camera.current = true

	if _local_player == null or not is_instance_valid(_local_player):
		_local_player = _find_local_player()
	if is_instance_valid(_local_player):
		_local_player.control_locked = enabled
		if enabled:
			master_camera.global_position = _local_player.global_position + Vector3(0.0, 24.0, 14.0)

	if master_panel != null:
		if enabled:
			master_panel.open()
		else:
			master_panel.close()
	if visibility != null:
		visibility.set_master_override(enabled)
	if encounter_service != null:
		encounter_service.set_markers_visible(enabled)
	return true


func _ensure_master_camera() -> void:
	if master_camera != null and is_instance_valid(master_camera):
		return
	master_camera = Camera3D.new()
	master_camera.name = "MasterCamera"
	master_camera.fov = 55.0
	master_camera.far = 400.0
	master_camera.rotation_degrees = Vector3(-62.0, 0.0, 0.0)
	add_child(master_camera)
	master_camera.global_position = Vector3(0.0, 24.0, 14.0)
	master_camera.current = false


func _process_master_camera(delta: float) -> void:
	if master_camera == null:
		return
	var direction := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var speed := MASTER_CAMERA_SPEED
	if Input.is_key_pressed(KEY_SHIFT):
		speed *= 2.0
	var position := master_camera.global_position
	position.x += direction.x * speed * delta
	position.z += direction.y * speed * delta
	if Input.is_key_pressed(KEY_Q):
		position.y -= speed * delta
	if Input.is_key_pressed(KEY_E):
		position.y += speed * delta
	position.y = clampf(position.y, MASTER_CAMERA_MIN_HEIGHT, MASTER_CAMERA_MAX_HEIGHT)
	master_camera.global_position = position


func _active_camera() -> Camera3D:
	if master_mode and master_camera != null:
		return master_camera
	return arena_camera


## Point under the master camera's screen centre, used for spawn and teleport.
func master_target_point() -> Vector3:
	_ensure_master_camera()
	var viewport_size := get_viewport().get_visible_rect().size
	var centre := viewport_size * 0.5
	var from := master_camera.project_ray_origin(centre)
	var to := from + master_camera.project_ray_normal(centre) * 300.0
	var query := PhysicsRayQueryParameters3D.create(from, to, 1)
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	if not hit.is_empty():
		var point: Vector3 = hit.get("position", Vector3.ZERO)
		return point + Vector3(0.0, 0.1, 0.0)
	var fallback := master_camera.global_position
	return Vector3(fallback.x, 0.1, fallback.z + 6.0)


## Host-only: spawns a monster from the catalog at the camera centre.
func master_spawn(monster_id: String) -> Dictionary:
	if not master_mode:
		return {"ok": false, "text": "Сначала включите режим мастера (M)."}
	var result := world_master.spawn_creature(monster_id, master_target_point())
	if bool(result.get("ok", false)):
		var creature: Variant = result.get("creature")
		if creature is Creature and master_panel != null:
			master_panel.select_creature(creature)
	return result


func master_select_at(screen_position: Vector2) -> Creature:
	var creature := _pick_creature_at(screen_position)
	if creature != null and master_panel != null:
		master_panel.select_creature(creature)
	return creature


func is_in_camp(position: Vector3) -> bool:
	var flat := Vector2(
		position.x - CAMP_POSITION.x,
		position.z - CAMP_POSITION.z
	)
	return flat.length() <= CAMP_RADIUS


func _add_camp_marker() -> void:
	var marker := Node3D.new()
	marker.name = "Camp"
	marker.position = CAMP_POSITION
	add_child(marker)

	var ring := MeshInstance3D.new()
	var mesh := TorusMesh.new()
	mesh.inner_radius = CAMP_RADIUS - 0.06
	mesh.outer_radius = CAMP_RADIUS
	mesh.rings = 64
	mesh.ring_segments = 4
	ring.mesh = mesh
	ring.position = Vector3(0.0, 0.03, 0.0)
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.85, 0.58, 0.28, 0.5)
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ring.material_override = material
	marker.add_child(ring)

	var label := Label3D.new()
	label.text = "ЛАГЕРЬ"
	label.position = Vector3(0.0, 1.4, 0.0)
	label.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	label.font_size = 48
	label.outline_size = 12
	label.modulate = Color(1.0, 0.85, 0.4)
	marker.add_child(label)


func _add_merchant() -> void:
	var merchant := MERCHANT_SCENE.instantiate()
	merchant.name = "Merchant"
	merchant.position = CAMP_POSITION + Vector3(2.0, 0.0, 0.0)
	add_child(merchant)


# --- UI binding --------------------------------------------------------------

func _bind_stats(hero: PlayerCharacter) -> void:
	if _stats_player == hero:
		return
	if is_instance_valid(_stats_player):
		if _stats_player.combat_message.is_connected(_on_combat_message):
			_stats_player.combat_message.disconnect(_on_combat_message)
	_stats_player = hero
	if not hero.combat_message.is_connected(_on_combat_message):
		hero.combat_message.connect(_on_combat_message)
	inventory_panel.bind_player(hero)
	inventory_panel.bind_level_up(level_up_panel)
	spell_panel.bind_player(hero)
	sending_stone_panel.bind_player(hero)
	spell_storing_panel.bind_player(hero)
	ability_bar.bind_player(hero)
	combat_hud.bind_player(hero)
	combat_hud.bind_combat(combat_manager)
	combat_log_panel.clear()


func _on_inventory_toggled(open: bool) -> void:
	if is_instance_valid(_local_player):
		_local_player.inventory_open = open


func _toggle_inventory() -> void:
	if inventory_panel.visible:
		inventory_panel.close()
	else:
		inventory_panel.open_nearby()


## Keeps the HUD shortcut in sync with the same rules as the inventory button:
## no level-up during combat, and nothing to do at the level cap.
func _refresh_level_up_button() -> void:
	if not is_instance_valid(level_up_button):
		return
	var draft := PlayerProfile.draft
	var can_level := draft != null and draft.can_level_up()
	var in_combat := _local_player != null and _local_player.in_combat
	level_up_button.disabled = not can_level or in_combat
	if draft == null:
		level_up_button.tooltip_text = "Персонаж недоступен."
	elif not can_level:
		level_up_button.tooltip_text = "Максимальный уровень."
	elif in_combat:
		level_up_button.tooltip_text = "Нельзя повышать уровень в бою."
	else:
		level_up_button.tooltip_text = "Открыть редактор: %d → %d уровень." % [
			draft.level, draft.level + 1,
		]


func _on_level_up_button_pressed() -> void:
	if inventory_panel.request_level_up():
		return
	var text := "Повышение уровня недоступно."
	if _local_player != null and _local_player.in_combat:
		text = "Нельзя повышать уровень в бою."
	combat_log_panel.add_message(text, false)


## Esc priority: close the open interface window before opening the pause menu.
func try_close_top_ui() -> bool:
	if master_mode:
		set_master_mode(false)
		return true
	if spell_panel != null and spell_panel.visible:
		spell_panel.close()
		return true
	if dialogue_panel != null and dialogue_panel.visible:
		dialogue_panel.close()
		return true
	if sending_stone_panel != null and sending_stone_panel.visible:
		sending_stone_panel.close()
		return true
	if spell_storing_panel != null and spell_storing_panel.visible:
		spell_storing_panel.close()
		return true
	if level_up_panel.visible:
		level_up_panel.close()
		return true
	if inventory_panel.visible:
		inventory_panel.close()
		return true
	return _cancel_targeting()


func _on_panel_visibility_changed(panel: CanvasLayer) -> void:
	if panel.visible:
		_cancel_targeting()


func _cancel_targeting() -> bool:
	if not is_instance_valid(_local_player):
		return false
	if _local_player.selected_spell_id == &"" and _local_player.selected_action == &"":
		return false
	_local_player.select_action(&"")
	spell_template.clear()
	return true


func _update_interaction_prompt() -> void:
	var pickups: Array = []
	var best: Node = null
	var best_distance := INF
	for node in get_tree().get_nodes_in_group("interactables"):
		if not node.has_method("is_available") or not node.is_available():
			continue
		var distance: float = _local_player.global_position.distance_to(node.global_position)
		if node is LootChest:
			if distance > LootChest.REACH:
				continue
		elif node is Merchant:
			if distance > Merchant.REACH:
				continue
		elif node is SkillChallenge:
			if distance > SkillChallenge.REACH:
				continue
		elif node is DialogueNpc:
			if distance > 3.0:
				continue
		else:
			if distance > 3.0:
				continue
			pickups.append(node)
		if distance < best_distance:
			best = node
			best_distance = distance

	inventory_panel.set_nearby(pickups)
	nearby_panel.set_pickups([] if inventory_panel.visible else pickups)
	_nearest_interactable = best

	if inventory_panel.visible:
		interact_hint.text = ""
	elif best == null or _local_player.is_climbing():
		interact_hint.text = _local_player.climb_hint()
	elif best is LootChest or best is Merchant or best is SkillChallenge or best is DialogueNpc:
		interact_hint.text = str(best.prompt_text())
	else:
		interact_hint.text = "E — предметы рядом (%d)" % pickups.size()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("master_mode") and _can_be_master():
		set_master_mode(not master_mode)
		get_viewport().set_input_as_handled()
		return

	if master_mode:
		if event is InputEventMouseButton and event.pressed \
				and event.button_index == MOUSE_BUTTON_LEFT:
			if master_select_at(event.position) != null:
				get_viewport().set_input_as_handled()
			return
		return

	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_RIGHT:
		_camera_focus.press_turn()
		get_viewport().set_input_as_handled()
		return

	if _try_camera_zoom(event) or _try_camera_look(event):
		get_viewport().set_input_as_handled()
		return

	if is_instance_valid(_local_player) and _local_player.selected_spell_id != &"" \
			and _local_player.selected_spell_is_area:
		if event is InputEventMouseMotion:
			_update_area_preview(event.position)
			return
		if event is InputEventMouseButton and event.pressed \
				and event.button_index == MOUSE_BUTTON_LEFT:
			if _try_area_spell_click(event.position):
				get_viewport().set_input_as_handled()
			return

	if event is InputEventMouseButton and event.pressed \
			and event.button_index == MOUSE_BUTTON_LEFT:
		if is_instance_valid(_local_player) and _local_player.selected_spell_id != &"":
			if _try_spell_click(event.position):
				get_viewport().set_input_as_handled()
				return
		if _try_combat_click(event.position):
			get_viewport().set_input_as_handled()
			return

	if not event.is_action_pressed("interact"):
		return
	if inventory_panel.visible:
		inventory_panel.close()
		get_viewport().set_input_as_handled()
		return
	if _nearest_interactable == null:
		return

	if _nearest_interactable is LootChest:
		var chest := _nearest_interactable as LootChest
		chest.request_open()
		inventory_panel.open_container(chest)
	elif _nearest_interactable is Merchant:
		var merchant := _nearest_interactable as Merchant
		merchant.request_open()
		inventory_panel.open_merchant(merchant)
	elif _nearest_interactable is SkillChallenge:
		var challenge := _nearest_interactable as SkillChallenge
		challenge.request_attempt()
	elif _nearest_interactable is DialogueNpc:
		var npc := _nearest_interactable as DialogueNpc
		npc.request_dialogue()
	else:
		# Near ground items: open the two-column screen, left side lists them.
		inventory_panel.open_nearby()
	get_viewport().set_input_as_handled()


## Turn-based targeting: an action must be selected, then LMB a creature.
func _try_combat_click(screen_position: Vector2) -> bool:
	if not is_instance_valid(_local_player) or _local_player.selected_action == &"":
		return false
	if combat_manager.active and not _local_player.is_current_turn:
		return false
	var creature := _pick_creature_at(screen_position)
	if ranged_aim.is_aiming() and (creature == null or creature == _local_player):
		creature = ranged_aim.pick_near(screen_position)
		if creature == null:
			_on_combat_message("Под курсором нет видимой цели.", false)
	if creature == null:
		return false
	_local_player.execute_selected_action(creature)
	return true


## Spell targeting: the spell panel sets selected_spell_id, then LMB a creature.
func _try_spell_click(screen_position: Vector2) -> bool:
	var creature := _pick_creature_at(screen_position)
	if creature == null:
		return false
	_local_player.cast_selected_spell(creature)
	return true


func _update_area_preview(screen_position: Vector2) -> void:
	if spell_template == null or not is_instance_valid(_local_player):
		return
	var point: Variant = _ground_point_at(screen_position)
	if point == null:
		return
	var ability := _local_player.abilities.find(_local_player.selected_spell_id)
	spell_template.show_for(ability, _local_player.global_position, point)


func _try_area_spell_click(screen_position: Vector2) -> bool:
	var point: Variant = _ground_point_at(screen_position)
	if point == null or not is_instance_valid(_local_player):
		return false
	_local_player.cast_selected_area(point)
	if spell_template != null:
		spell_template.clear()
	return true


## Ground point under the cursor, or null when the ray hits nothing.
func _ground_point_at(screen_position: Vector2) -> Variant:
	var camera := _active_camera()
	var from := camera.project_ray_origin(screen_position)
	var to := from + camera.project_ray_normal(screen_position) * 300.0
	var query := PhysicsRayQueryParameters3D.create(from, to, 1)
	var hit := camera.get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return null
	var point: Vector3 = hit.get("position", Vector3.ZERO)
	return point + Vector3(0.0, 0.1, 0.0)


func _add_spell_button() -> void:
	var menu := get_node_or_null("HUD/TopRightMenu")
	if menu == null or menu.get_node_or_null("SpellButton") != null:
		return
	var button := Button.new()
	button.name = "SpellButton"
	button.text = "ЗАКЛИНАНИЯ"
	button.pressed.connect(_toggle_spell_panel)
	menu.add_child(button)
	menu.move_child(button, 0)


func _toggle_spell_panel() -> void:
	if spell_panel == null:
		return
	if spell_panel.visible:
		spell_panel.close()
	else:
		spell_panel.open()


func _pick_creature_at(screen_position: Vector2) -> Creature:
	var camera := _active_camera()
	var from := camera.project_ray_origin(screen_position)
	var to := from + camera.project_ray_normal(screen_position) * 100.0
	var query := PhysicsRayQueryParameters3D.create(from, to, 2 | 4)
	query.collide_with_areas = false
	var hit := camera.get_world_3d().direct_space_state.intersect_ray(query)
	if hit.is_empty():
		return null
	var collider: Variant = hit.get("collider")
	var creature := collider as Creature
	if creature != null and not creature.visible:
		return null
	return creature


func _on_combat_message(text: String, hit: bool) -> void:
	combat_log_panel.add_message(text, hit)


func _spawn_player_node(data: Dictionary) -> Node:
	var player := PLAYER_SCENE.instantiate()
	player.name = str(int(data.get("id", 1)))
	player.set_multiplayer_authority(int(data.get("id", 1)))
	player.nickname = str(data.get("nickname", "Игрок"))
	player.slot = int(data.get("slot", 0))
	player.character = data.get("character", {})
	if int(data.get("id", 1)) == multiplayer.get_unique_id():
		_local_player = player as PlayerCharacter
	return player


## Server-only: creates a ground item from a player's drop request.
func spawn_dropped_item(instance: ItemInstance, position: Vector3) -> void:
	if instance == null or instance.quantity <= 0:
		return
	if NetworkManager.is_online() and not multiplayer.is_server():
		return
	var drop_id := _next_drop_id
	_next_drop_id += 1
	_spawn_dropped_item.rpc(drop_id, instance.to_dict(), position)


@rpc("authority", "call_local", "reliable")
func _spawn_dropped_item(drop_id: int, data: Dictionary, position: Vector3) -> void:
	_next_drop_id = maxi(_next_drop_id, drop_id + 1)
	var node_name := "Dropped%d" % drop_id
	if dropped_items.get_node_or_null(node_name) != null:
		return
	var pickup := PICKUP_SCENE.instantiate()
	pickup.name = node_name
	pickup.setup_instance(ItemInstance.from_dict(data))
	dropped_items.add_child(pickup)
	pickup.global_position = position


# --- item-made world objects ------------------------------------------------

## Server-only: the Decanter of Endless Water pours a water body into the scene.
func spawn_water_volume(position: Vector3, size: Vector3) -> void:
	if NetworkManager.is_online() and not multiplayer.is_server():
		return
	var water_id := _next_water_id
	_next_water_id += 1
	_spawn_water_volume.rpc(water_id, position, size)


@rpc("authority", "call_local", "reliable")
func _spawn_water_volume(water_id: int, position: Vector3, size: Vector3) -> void:
	_next_water_id = maxi(_next_water_id, water_id + 1)
	var root := _world_root("WaterBodies")
	var node_name := "Water%d" % water_id
	if root.get_node_or_null(node_name) != null:
		return
	var water := WaterVolume.new()
	water.name = node_name
	water.size = size
	root.add_child(water)
	water.global_position = position
	var mesh_instance := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size
	mesh_instance.mesh = box
	mesh_instance.material_override = CastleAtlas.shared("water")
	water.add_child(mesh_instance)


## Server-only: fix or release the Immovable Rod for `owner_key`.
## The returned text is folded into the item-use notification.
func toggle_immovable_rod(owner_key: String, anchor: Vector3) -> Dictionary:
	if NetworkManager.is_online() and not multiplayer.is_server():
		return {"ok": false, "text": "Только сервер управляет миром."}
	var existing := str(_rods_by_owner.get(owner_key, ""))
	if not existing.is_empty():
		var rods := get_node_or_null("Rods")
		if rods != null and rods.get_node_or_null(existing) != null:
			_rods_by_owner.erase(owner_key)
			_remove_world_node.rpc(existing, "Rods")
			return {"ok": true, "text": "стержень освобождён"}
		_rods_by_owner.erase(owner_key)
	var rod_id := _next_rod_id
	_next_rod_id += 1
	var node_name := "Rod%d" % rod_id
	_rods_by_owner[owner_key] = node_name
	_spawn_rod.rpc(rod_id, anchor)
	return {"ok": true, "text": "стержень зафиксирован в воздухе"}


@rpc("authority", "call_local", "reliable")
func _spawn_rod(rod_id: int, position: Vector3) -> void:
	_next_rod_id = maxi(_next_rod_id, rod_id + 1)
	var root := _world_root("Rods")
	var node_name := "Rod%d" % rod_id
	if root.get_node_or_null(node_name) != null:
		return
	var rod := StaticBody3D.new()
	rod.name = node_name
	var mesh_instance := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = Vector3(1.2, 0.12, 0.12)
	mesh_instance.mesh = mesh
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.55, 0.5, 0.35)
	material.metallic = 0.7
	material.roughness = 0.35
	mesh_instance.material_override = material
	rod.add_child(mesh_instance)
	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = Vector3(1.2, 0.12, 0.12)
	collision.shape = shape
	rod.add_child(collision)
	root.add_child(rod)
	rod.global_position = position


@rpc("authority", "call_local", "reliable")
func _remove_world_node(node_name: String, root_name: String) -> void:
	var root := get_node_or_null(root_name)
	if root == null:
		return
	var node := root.get_node_or_null(node_name)
	if node != null:
		node.queue_free()


func _world_root(root_name: String) -> Node3D:
	var root := get_node_or_null(root_name) as Node3D
	if root == null:
		root = Node3D.new()
		root.name = root_name
		add_child(root)
	return root


# --- sphere of annihilation --------------------------------------------------

const SPHERE_ROOT := "AnnihilationSpheres"

## Server-only: true once the item has deployed the sphere into this scene.
func has_annihilation_sphere() -> bool:
	var root := get_node_or_null(SPHERE_ROOT)
	return root != null and root.get_child_count() > 0


func annihilation_sphere_position() -> Vector3:
	var root := get_node_or_null(SPHERE_ROOT)
	if root == null or root.get_child_count() == 0:
		return Vector3.ZERO
	return (root.get_child(0) as Node3D).global_position


func place_annihilation_sphere(position: Vector3) -> void:
	if NetworkManager.is_online() and not multiplayer.is_server():
		return
	if has_annihilation_sphere():
		return
	_place_annihilation_sphere.rpc(position)


@rpc("authority", "call_local", "reliable")
func _place_annihilation_sphere(position: Vector3) -> void:
	var root := _world_root(SPHERE_ROOT)
	if root.get_child_count() > 0:
		return
	var sphere := AnnihilationSphere.new()
	sphere.name = "Sphere"
	root.add_child(sphere)
	sphere.global_position = position


## Server-only: the item effect already resolved the control check.
func move_annihilation_sphere(direction: Vector3, distance_units: float) -> void:
	if NetworkManager.is_online() and not multiplayer.is_server():
		return
	if not has_annihilation_sphere():
		return
	_move_annihilation_sphere.rpc(direction, distance_units)


@rpc("authority", "call_local", "reliable")
func _move_annihilation_sphere(direction: Vector3, distance_units: float) -> void:
	var root := get_node_or_null(SPHERE_ROOT)
	if root == null or root.get_child_count() == 0:
		return
	var sphere := root.get_child(0) as AnnihilationSphere
	if sphere != null:
		sphere.move_by(direction, distance_units)


## Test/debug helper.
func clear_annihilation_sphere() -> void:
	var root := get_node_or_null(SPHERE_ROOT)
	if root == null:
		return
	for child in root.get_children():
		child.queue_free()


## The host may still be loading its scene and miss the first call, so repeat it
## until our hero appears.
func _announce_ready() -> void:
	while is_inside_tree() and _find_local_player() == null \
			and NetworkManager.is_online() and not NetworkManager.is_host():
		notify_game_ready.rpc_id(1)
		await get_tree().create_timer(0.5).timeout


@rpc("any_peer", "reliable")
func notify_game_ready() -> void:
	if not NetworkManager.is_host():
		return
	_ready_peers[multiplayer.get_remote_sender_id()] = true
	_try_spawn_all()


func _try_spawn_all() -> void:
	for peer_id in NetworkManager.players:
		if not _ready_peers.has(int(peer_id)):
			return
	_on_players_updated(NetworkManager.players)


func _spawn_peer(peer_id: int) -> void:
	if players_root.get_node_or_null(str(peer_id)) != null:
		return
	spawner.spawn({
		"id": peer_id,
		"nickname": str(NetworkManager.players.get(peer_id, "Игрок")),
		"slot": _next_slot,
		"character": NetworkManager.characters.get(peer_id, {}),
	})
	_next_slot += 1


func _on_players_updated(players: Dictionary) -> void:
	if NetworkManager.is_online() and not NetworkManager.is_host():
		return

	# Despawn peers that left (MultiplayerSpawner mirrors this on clients).
	for child in players_root.get_children():
		if not players.has(int(str(child.name))):
			child.queue_free()

	# Someone may leave while others are still loading: spawning now would
	# replicate heroes to a client whose arena does not exist yet.
	for peer_id in players:
		if not _ready_peers.has(int(peer_id)):
			return
	for peer_id in players:
		if players_root.get_node_or_null(str(int(peer_id))) == null:
			_spawn_peer(int(peer_id))


func _on_network_disconnected() -> void:
	if NetworkManager.last_message.is_empty():
		NetworkManager.last_message = "Соединение с сервером потеряно."
	NetworkManager.last_message_is_error = true
	get_tree().paused = false
	get_tree().change_scene_to_file(NetworkManager.MENU_SCENE)


# --- session save / load ----------------------------------------------------

func _capture_static_pickups() -> void:
	_static_pickup_names.clear()
	for child in get_children():
		if child is ItemPickup:
			_static_pickup_names.append(str(child.name))


func export_static_pickups() -> Array:
	var out: Array = []
	for node_name in _static_pickup_names:
		var pickup := get_node_or_null(node_name) as ItemPickup
		if pickup != null and not pickup.taken:
			out.append({"name": node_name, "quantity": pickup.quantity})
	return out


func restore_static_pickups(present: Variant) -> void:
	var present_set := {}
	if present is Array:
		for entry in present:
			if entry is Dictionary:
				present_set[str(entry.get("name", ""))] = int(entry.get("quantity", 1))
			else:
				# Older saves list only the names.
				present_set[str(entry)] = -1
	for node_name in _static_pickup_names:
		var pickup := get_node_or_null(node_name) as ItemPickup
		if pickup == null:
			continue
		var quantity := int(present_set.get(node_name, 0))
		pickup.restore_quantity(pickup.quantity if quantity < 0 else quantity)


func export_dropped_items() -> Array:
	var out: Array = []
	for child in dropped_items.get_children():
		if not (child is ItemPickup):
			continue
		var pickup := child as ItemPickup
		if pickup.instance == null or pickup.taken or pickup.is_queued_for_deletion():
			continue
		out.append({
			"data": pickup.instance.to_dict(),
			"position": [
				pickup.global_position.x,
				pickup.global_position.y,
				pickup.global_position.z,
			],
		})
	return out


func clear_dropped_items() -> void:
	_clear_dropped_items.rpc()


@rpc("authority", "call_local", "reliable")
func _clear_dropped_items() -> void:
	for child in dropped_items.get_children():
		child.queue_free()


func restore_dropped_items(records: Array) -> void:
	for record in records:
		if not (record is Dictionary):
			continue
		var data: Variant = record.get("data", null)
		if not (data is Dictionary):
			continue
		var point := Vector3.ZERO
		var raw_position: Variant = record.get("position", null)
		if raw_position is Array and raw_position.size() == 3:
			point = Vector3(float(raw_position[0]), float(raw_position[1]), float(raw_position[2]))
		var instance := ItemInstance.from_dict(data as Dictionary)
		if instance != null:
			instance.uid = ItemInstance.allocate_uid()
			spawn_dropped_item(instance, point)


func find_player_by_nickname(nickname: String) -> PlayerCharacter:
	for child in players_root.get_children():
		if not (child is PlayerCharacter):
			continue
		var player := child as PlayerCharacter
		if player.nickname == nickname or player.get_display_name() == nickname:
			return player
	return null


func save_session(slot: String = SessionSaveService.DEFAULT_SLOT) -> Dictionary:
	var result := session_save.save_session(slot)
	if combat_log_panel != null:
		combat_log_panel.add_message(str(result.get("text", "")), bool(result.get("ok", false)))
	return result


func load_session(slot: String = SessionSaveService.DEFAULT_SLOT) -> Dictionary:
	var result := session_save.load_session(slot)
	if combat_log_panel != null:
		combat_log_panel.add_message(str(result.get("text", "")), bool(result.get("ok", false)))
	if bool(result.get("ok", false)) and master_panel != null and master_panel.visible:
		master_panel.refresh()
	if bool(result.get("ok", false)) and visibility != null:
		visibility.refresh_now()
	return result
