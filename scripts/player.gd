class_name PlayerCharacter
extends Creature
## Networked top-down controller.
##
## The owning peer reads input and moves the body. Remote peers receive a
## low-frequency authoritative state RPC and interpolate towards it.
## Movement is aligned to the fixed Hades-style camera, so the camera never
## rotates with the player; the body turns towards the movement direction.
##
## Character stats (HP, AC, skills, speed) arrive in the spawn payload from
## CharacterDraft.to_payload() and are exposed for the HUD and future combat.

signal combat_message(text: String, hit: bool)
signal equipment_changed
signal equipment_error(message: String)
signal rest_changed
signal rest_error(message: String)
## Emitted whenever an ability state (uses, cooldown, buff) changes.
signal abilities_changed
## Dying state changed: current death save successes / failures (0..3).
signal death_saves_changed(successes: int, failures: int)
## Local UI asks to open the Sending Stones message box.
signal sending_stone_requested(uid: int)
## Local UI asks to open the Ring of Spell Storing window.
signal spell_storing_requested(uid: int)
## A Sending Stones message arrived; the panel shows it.
signal sending_message_received(sender_name: String, text: String)

@export var move_speed: float = 6.0
@export var ground_acceleration: float = 60.0
@export var air_acceleration: float = 18.0
@export var jump_velocity: float = 5.5
@export var turn_speed: float = 14.0
@export var sync_rate: float = 20.0
## How quickly a remote copy converges on the predicted position (per second).
@export var remote_smoothing: float = 12.0
## How far ahead (seconds) a remote copy may extrapolate after the last snapshot.
@export var max_extrapolation: float = 0.25
## Weight of each new snapshot when estimating remote velocity (0..1).
@export var velocity_smoothing: float = 0.35

## Golden-ratio hue step. Deriving the hue from the peer id gives every peer a
## distinct colour, unlike hashing the nickname (hashes can collide).
const HUE_STEP: float = 0.618033988749895

## Set by the spawn function before the node enters the tree.
var slot: int = 0
## Set by the game: which way the local camera looks, radians. WASD follows it.
var view_yaw: float = 0.0
## Character payload from CharacterDraft.to_payload(); empty in a bare test.
var character: Dictionary = {}

## Derived character stats, filled from `character.derived`.
var hero_class: String = ""
var passive_perception: int = 10
var _base_passive_perception: int = 10
var base_darkvision_ft: int = 0
var skills: Dictionary = {}
var ability_scores: Dictionary = {}
var proficiency_bonus_value: int = 2
var armor_training: Array = []
var weapon_training: Array = []
## Species size from the character payload; transformations may override it.
var base_size: StringName = &"medium"

## Combat state. The server owns damage and death; the owner only sends input.
const ATTACK_COOLDOWN_MS: int = 600
const RESPAWN_DELAY: float = 3.0
## A Sending Stones message is capped so a single packet cannot grow forever.
const MAX_SENDING_LENGTH: int = 280
## Food ahead is capped; one long rest spends one day.
const MAX_FOOD_DAYS: int = 7
## Dying: one death saving throw per round in combat, or every 6 s outside it.
const DEATH_SAVE_INTERVAL: float = 6.0
## A stabilized character regains 1 HP after this prototype delay.
const STABLE_RECOVERY_DELAY: float = 30.0
var weapon_id: StringName = &"unarmed"
var weapon: Dictionary = WeaponTable.get_weapon(&"unarmed")
var off_hand_id: StringName = &""
var off_hand_weapon: Dictionary = {}
var armor_id: StringName = &""
var clothing_id: StringName = &""
var head_id: StringName = &""
var cloak_id: StringName = &""
var gloves_id: StringName = &""
var boots_id: StringName = &""
var necklace_id: StringName = &""
var ring1_id: StringName = &""
var ring2_id: StringName = &""
var belt_id: StringName = &""
var unarmored_defense_ability: StringName = &""
var unarmored_defense_allows_shield: bool = true
## Runtime contents derived from the character's starting equipment.
var inventory: Inventory = Inventory.new()
## Equipped uids. The *_id fields below are a cache for combat and UI.
var equipment: EquipmentState = EquipmentState.new()
## Short/long rest timer and queued attunements.
var rest: RestController = RestController.new()
## Days of food the character has eaten ahead. A long rest spends one day.
var food_days: int = 1
## D9c timed perception. VisibilityService reads these on the server.
var x_ray_time: float = 0.0
var reveal_invisible_time: float = 0.0
var reveal_invisible_ft: int = 30
var far_sight_time: float = 0.0
var far_sight_bonus_ft: int = 0
## Oathbow: node name of the sworn enemy. Ends when the enemy dies.
var oath_target_name: String = ""
## Plate Armor of Etherealness: blocks attacks, abilities and damage while > 0.
var ethereal_time: float = 0.0
## Ammunition of Slaying resolved by the current attack.
var _slaying_active: bool = false
var _slaying_vs: Array = []
var _slaying_dice: String = ""
var _slaying_damage_type: StringName = &""
var _slaying_save_ability: StringName = &"constitution"
var _slaying_save_dc: int = 0
var _rest_start_position: Vector3 = Vector3.ZERO
var _persist_timer: float = 0.0
var _regen_timer: float = 0.0
var _animated_shield_uid: int = 0
var _loaded_persisted_state: bool = false
var _spawned_on_server: bool = false
## Falling speed after the hero ends Fly in the air: too slow to hurt on landing.
const GENTLE_DESCENT_SPEED: float = 4.0
## Local authority only: the hero ended Fly and has not landed yet.
var _gentle_descent: bool = false
## Server-only: what the current concentration spell applied and to whom.
var _concentration_target: Creature = null
var _concentration_effect: StringName = &""
## Death saving throws. A dying character has 0 HP but is still alive and
## incapacitated until three successes (stable) or three failures (dead).
var dying: bool = false
## Dialogue ids of the NPCs who told this hero their name. The server decides,
## the owner gets a copy for labels and prompts.
var known_names: Array[StringName] = []
var stable: bool = false
var death_save_successes: int = 0
var death_save_failures: int = 0
var _death_save_timer: float = 0.0
var _stable_timer: float = 0.0
## Set by the inventory panel; while open, the attack key is ignored.
var inventory_open: bool = false
## Set by the master-mode camera: the local hero stands still while the host
## directs the world.
var control_locked: bool = false
## Selected spell waiting for a target click (set by the spell panel).
var selected_spell_id: StringName = &""
var selected_spell_slot: int = 0
var selected_spell_is_area: bool = false

var _last_attack_ms: int = -ATTACK_COOLDOWN_MS
var _rng := RandomNumberGenerator.new()
const BREATH_SECONDS: float = 60.0
const DROWN_INTERVAL: float = 6.0
## Water depth above the feet at which walking turns into swimming (chest-high).
const SWIM_MIN_DEPTH: float = 1.1
## Depth of the feet when floating: head and shoulders stay above the surface.
const SWIM_FLOAT_DEPTH: float = 1.35
## Height of the mouth above the feet; breath only runs out below the surface.
const SWIM_HEAD_HEIGHT: float = 1.6
## Speed of drifting up to the surface without input, units per second.
const SWIM_BUOYANCY: float = 1.2
var _breath_left: float = BREATH_SECONDS
var _drown_timer: float = 0.0
## Cached transformation visual so per-frame status ticks do not rebuild materials.
var _visual_transform_id: StringName = &""
var _visual_alpha: float = 1.0

@onready var name_label: Label3D = $NameLabel
@onready var health_label: Label3D = $HealthLabel
@onready var body: MeshInstance3D = $Body
@onready var visor: MeshInstance3D = $Visor
@onready var abilities: AbilityComponent = $AbilityComponent
@onready var darkvision_light: OmniLight3D = $DarkvisionLight
## Local hero's position before the last physics tick; see view_position().
@onready var _tick_start: Vector3 = global_position
@onready var _label_places := {$NameLabel: $NameLabel.position, $HealthLabel: $HealthLabel.position}

var _gravity: float = float(ProjectSettings.get_setting("physics/3d/default_gravity", 9.8))
var _sync_timer: float = 0.0
var _remote_position: Vector3 = Vector3.ZERO
var _remote_velocity: Vector3 = Vector3.ZERO
var _remote_yaw: float = 0.0
var _has_remote_target: bool = false
var _last_sync_time: float = 0.0
var _time_since_sync: float = 0.0


func _ready() -> void:
	creature_kind = Creature.Kind.HUMANOID
	faction = Creature.Faction.PLAYERS
	super._ready()
	_spawned_on_server = _is_server_context()
	_rng.randomize()
	abilities.state_changed.connect(_on_ability_state_changed)
	abilities.buff_expired.connect(_on_ability_buff_expired)
	abilities.concentration_broken.connect(_on_concentration_broken)
	status_changed.connect(_on_status_changed)
	_apply_character()
	name_label.text = nickname
	# The combat HUD names the local hero; only other heroes need it overhead.
	name_label.visible = not _is_authority()
	global_position = _slot_position(slot)
	_apply_body_color()
	_update_health_label()
	if _is_server_context() and _loaded_persisted_state:
		_sync_persisted_state.call_deferred()


## Reads the validated character payload. The lobby nickname is a fallback for
## a bare character-less spawn (headless scene tests, join without a hero).
func _apply_character() -> void:
	var hero_name := str(character.get("name", "")).strip_edges()
	if not hero_name.is_empty():
		nickname = hero_name
	display_name = nickname

	var derived: Variant = character.get("derived", {})
	if not (derived is Dictionary) or derived.is_empty():
		return

	_apply_character_stats(false)
	_build_inventory(derived)
	_refresh_equipment_cache()
	_recalculate_armor_class()
	_setup_abilities()


## Rebuilds stats from the current payload without touching the runtime
## inventory or equipped items. Used by in-game level-up.
func _apply_character_stats(preserve_hp: bool = true) -> void:
	var derived: Variant = character.get("derived", {})
	if not (derived is Dictionary) or derived.is_empty():
		return

	var old_max := max_hp
	hero_class = str(character.get("class_name", ""))
	level = maxi(1, int(character.get("level", 1)))
	max_hp = maxi(1, int(derived.get("hp", 1)))
	if preserve_hp:
		current_hp = mini(max_hp, current_hp + maxi(0, max_hp - old_max))
	else:
		current_hp = max_hp
	_base_passive_perception = int(derived.get("passive_perception", 10))
	passive_perception = _base_passive_perception
	base_darkvision_ft = int(derived.get("darkvision", 0))
	speed_ft = int(derived.get("speed_ft", 30))
	initiative_bonus = int(derived.get("initiative", 0))
	move_speed = float(speed_ft) * 0.2
	proficiency_bonus_value = int(derived.get("proficiency", 2))

	var skill_value: Variant = derived.get("skills", {})
	if skill_value is Dictionary:
		skills = skill_value
	var save_value: Variant = derived.get("saves", {})
	if save_value is Dictionary:
		saves = save_value
	var scores_value: Variant = derived.get("scores", {})
	if scores_value is Dictionary:
		ability_scores = scores_value
	var armor_value: Variant = derived.get("armor_training", [])
	if armor_value is Array:
		armor_training = armor_value
	var weapons_value: Variant = derived.get("weapon_training", [])
	if weapons_value is Array:
		weapon_training = weapons_value
	unarmored_defense_ability = StringName(str(derived.get("unarmored_defense_ability", "")))
	unarmored_defense_allows_shield = bool(derived.get("unarmored_defense_allows_shield", true))
	base_size = StringName(str(derived.get("size", character.get("size", "medium"))))
	if base_size == &"":
		base_size = &"medium"

	var hero_name := str(character.get("name", "")).strip_edges()
	if not hero_name.is_empty():
		nickname = hero_name
		display_name = nickname
		if is_instance_valid(name_label):
			name_label.text = nickname

	_recalculate_armor_class()
	_setup_abilities()
	_update_health_label()
	health_changed.emit(current_hp, max_hp)


## Grants the abilities this build unlocks. The server validates the payload
## before it reaches us, so the same catalog on every peer agrees.
func _setup_abilities() -> void:
	var slots: Array[int] = []
	var derived: Variant = character.get("derived", {})
	if derived is Dictionary:
		var raw: Variant = derived.get("spell_slots_by_level", [])
		if raw is Array:
			for value in raw:
				slots.append(maxi(0, int(value)))

	var modifiers := {}
	for key in ability_scores:
		modifiers[str(key)] = ability_modifier_for(StringName(str(key)))
	abilities.setup(AbilityCatalog.for_character(character), level, slots, modifiers)


## Client -> server: re-validate and apply a changed character build (level-up).
func request_character_update(payload: Dictionary) -> void:
	if not _is_authority():
		return
	if multiplayer.is_server():
		_request_character_update(payload)
	else:
		_request_character_update.rpc_id(1, payload)


@rpc("any_peer", "reliable")
func _request_character_update(payload: Dictionary) -> void:
	if not multiplayer.is_server() or in_combat or is_transformed():
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	var safe_payload := payload.duplicate(true)
	# Pick budget from legacy migration is server-owned; never trust the client.
	safe_payload["learning_bonus"] = int(character.get("learning_bonus", 0))
	var draft := CharacterDraft.from_payload(safe_payload)
	if draft == null or not draft.validate().is_empty():
		return
	var validated := draft.to_payload()
	character = validated
	_apply_character_stats()
	_character_sync.rpc(validated)


@rpc("any_peer", "call_local", "reliable")
func _character_sync(payload: Dictionary) -> void:
	if not _rpc_from_server():
		return
	character = payload
	_apply_character_stats()


## Builds the runtime inventory from the character payload. Kept read-only for
## now: every peer derives the same contents, so no extra network state is
## needed until pickups or trading arrive.
func _build_inventory(derived: Dictionary) -> void:
	if _is_server_context() and InventoryPersistence.enabled:
		if InventoryPersistence.load(
			InventoryPersistence.path_for(nickname), inventory, equipment
		):
			_loaded_persisted_state = true
			_recalculate_capacity()
			return
	var equipment_entries: Variant = derived.get("equipment", [])
	var entries: Array = equipment_entries if equipment_entries is Array else []
	inventory.setup(
		entries,
		int(derived.get("gold", 0)),
		ItemInstance.PLAYER_UID_BASE
			+ get_multiplayer_authority() * ItemInstance.PLAYER_UID_STRIDE
	)
	_recalculate_capacity()


func _recalculate_armor_class() -> void:
	var beast := polymorph_beast()
	if beast != null:
		armor_class = beast.armor_class
	else:
		var unarmored_modifier := 0
		if unarmored_defense_ability != &"":
			unarmored_modifier = ability_modifier_for(unarmored_defense_ability)
		armor_class = equipment.armor_class(
			ability_modifier_for(&"dexterity"),
			unarmored_modifier,
			unarmored_defense_allows_shield,
			inventory,
			_equipment_context()
		)
		if is_transformed():
			armor_class += transformation_ac_bonus()
		armor_class += timed_ac_bonus()
	if is_hasted():
		armor_class += 2
	_update_health_label()


## Client -> server: drop a stack on the ground in front of the character.
func request_drop(uid: int, quantity: int) -> void:
	if not _is_authority() or not is_alive:
		return
	if multiplayer.is_server():
		_request_drop(uid, quantity)
	else:
		_request_drop.rpc_id(1, uid, quantity)


@rpc("any_peer", "reliable")
func _request_drop(uid: int, quantity: int) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return

	var game := get_tree().current_scene
	if game == null or not game.has_method("spawn_dropped_item"):
		game = get_parent().get_parent()
	if game == null or not game.has_method("spawn_dropped_item"):
		return

	var taken := server_take_uid(uid, quantity)
	if taken == null:
		return

	var forward := -global_transform.basis.z
	forward.y = 0.0
	if forward.length_squared() < 0.0001:
		forward = Vector3.FORWARD
	forward = forward.normalized()
	var drop_position := global_position + forward * 1.4
	# On the ground in front of the hero, which may be a cliff or the pond bed.
	var query := PhysicsRayQueryParameters3D.create(
		drop_position + Vector3.UP, drop_position + Vector3.DOWN * 40.0, 1
	)
	query.exclude = [get_rid()]
	var ground := get_world_3d().direct_space_state.intersect_ray(query)
	drop_position.y = (float(ground["position"].y) if not ground.is_empty() else 0.0) + 0.05
	game.spawn_dropped_item(taken, drop_position)


func _physics_process(delta: float) -> void:
	if not _is_authority():
		return
	_tick_start = global_position
	if not is_alive or is_dying() or is_stable():
		_set_climbing(false)
		_fall_when_downed(delta)
		return

	var can_move := can_move_in_combat() and not control_locked
	if _process_climbing(can_move, delta):
		_update_breath(delta, false)
		_tick_state_sync(delta)
		return
	var flying := is_flying()
	var was_on_floor := is_on_floor()
	var water := body_water()
	var in_water := water != null
	var water_surface := float(water.call("surface_y")) if water != null else global_position.y
	var water_walking := in_water and not flying and has_water_walking()
	var swimming := is_swimming()
	var submerged := not flying and _is_head_under(water)
	var current_speed := _effective_move_speed()
	if swimming:
		current_speed = _swim_speed_units()

	if water_walking:
		global_position.y = water_surface
		velocity.y = 0.0
	if flying:
		# Flight suspends gravity. Space ascends, Shift descends, otherwise hover.
		var vertical := 0.0
		if can_move:
			if Input.is_action_pressed("jump"):
				vertical = current_speed
			elif Input.is_key_pressed(KEY_SHIFT):
				vertical = -current_speed
		velocity.y = move_toward(velocity.y, vertical, ground_acceleration * delta)
	elif water_walking:
		velocity.y = 0.0
	elif swimming:
		var swim_vertical := _swim_vertical_speed(water_surface, current_speed, can_move)
		velocity.y = move_toward(velocity.y, swim_vertical, ground_acceleration * delta)
	else:
		if not is_on_floor():
			velocity.y -= _gravity * delta
			if _gentle_descent:
				velocity.y = maxf(velocity.y, -GENTLE_DESCENT_SPEED)
		if can_move and Input.is_action_just_pressed("jump") and is_on_floor():
			velocity.y = jump_velocity * jump_multiplier()

	# W always moves up the screen, A/D across it, whichever way the camera looks.
	var input_dir := Input.get_vector("move_left", "move_right", "move_forward", "move_back") if can_move else Vector2.ZERO
	var direction := Vector3(input_dir.x, 0.0, input_dir.y).rotated(Vector3.UP, view_yaw)
	var target := direction * current_speed
	var acceleration := ground_acceleration \
		if (is_on_floor() or flying or swimming or water_walking) \
		else air_acceleration

	velocity.x = move_toward(velocity.x, target.x, acceleration * delta)
	velocity.z = move_toward(velocity.z, target.z, acceleration * delta)

	# The body faces where it walks; a child node could hold a model instead.
	if direction.length_squared() > 0.0001:
		var target_yaw := atan2(-direction.x, -direction.z)
		rotation.y = lerp_angle(rotation.y, target_yaw, minf(1.0, turn_speed * delta))

	var before_move := global_position
	var landing_speed := 0.0
	if not flying and not swimming and not water_walking \
			and not was_on_floor and velocity.y < 0.0:
		landing_speed = -velocity.y
	move_and_slide()
	if in_combat:
		spend_movement(_swim_movement_cost(before_move) if swimming else _flat_distance_to(before_move))
	if not flying and not swimming and not water_walking \
			and not was_on_floor and is_on_floor() and landing_speed > 0.0:
		_request_fall_damage(landing_speed)
	if not flying and (is_on_floor() or swimming or water_walking):
		_gentle_descent = false
	_update_breath(delta, submerged)
	_tick_state_sync(delta)


func _tick_state_sync(delta: float) -> void:
	_sync_timer += delta
	if _sync_timer >= 1.0 / sync_rate:
		_sync_timer = 0.0
		_sync_state.rpc(global_position, rotation.y)


## A hero knocked out on a cliff drops to the ground instead of hanging in the air.
func _fall_when_downed(delta: float) -> void:
	velocity.x = 0.0
	velocity.z = 0.0
	if not is_alive or is_on_floor() or is_flying() or body_water() != null:
		velocity.y = 0.0
		return
	velocity.y -= _gravity * delta
	move_and_slide()
	_tick_state_sync(delta)


## Where to draw the hero this frame. The body moves only on physics ticks, 60 a
## second; on a faster screen drawing it there makes it, or the world under a
## locked camera, shake and look blurred. Remote copies already move every frame.
func view_position() -> Vector3:
	# A longer step is a teleport, not walking.
	if not _is_authority() or _tick_start.distance_to(global_position) > 1.5:
		return global_position
	return _tick_start.lerp(global_position, Engine.get_physics_interpolation_fraction())


## The same shift for child nodes, in local coordinates.
func view_shift() -> Vector3:
	return global_basis.inverse() * (view_position() - global_position)


func _process(delta: float) -> void:
	super._process(delta)
	var shift := view_shift()
	for label: Node3D in _label_places:
		label.position = _label_places[label] + shift
	_update_darkvision_light()
	if is_instance_valid(name_label) and name_label.text != get_display_name():
		name_label.text = get_display_name()
	if _is_server_context():
		_tick_rest()
		_tick_persistence(delta)
		_tick_regeneration(delta)
		_tick_death_saves(delta)
		_tick_sight(delta)
	# Only remote copies interpolate; the authority is driven by physics.
	if _is_authority() or not _has_remote_target:
		return
	_time_since_sync += delta

	# Predict a little ahead of the last snapshot so a dropped packet does not
	# make the remote body freeze. Vertical motion is not extrapolated: without
	# the jump curve it would float or dig into the ground.
	var ahead := minf(_time_since_sync, max_extrapolation)
	var predicted := _remote_position
	predicted.x += _remote_velocity.x * ahead
	predicted.z += _remote_velocity.z * ahead

	var weight := minf(1.0, remote_smoothing * delta)
	global_position = global_position.lerp(predicted, weight)
	rotation.y = lerp_angle(rotation.y, _remote_yaw, weight)


func _is_authority() -> bool:
	return multiplayer.has_multiplayer_peer() and is_multiplayer_authority()


## Darkvision is represented by a small personal light. It only turns on when
## the day/night cycle reports darkness; without a cycle (tests) it stays on
## when the character has darkvision.
func _update_darkvision_light() -> void:
	if darkvision_light == null:
		return
	var range_ft := darkvision_ft()
	var dark := true
	var cycle := get_tree().get_first_node_in_group(&"day_night")
	if cycle != null and cycle.has_method("is_dark"):
		dark = bool(cycle.is_dark())
	if range_ft > 0 and dark:
		darkvision_light.omni_range = float(range_ft) * 0.2
		darkvision_light.light_energy = 1.4
	else:
		darkvision_light.omni_range = 0.0
		darkvision_light.light_energy = 0.0


func _unhandled_input(event: InputEvent) -> void:
	if not _is_authority() or not is_alive or inventory_open or control_locked \
			or is_dying() or is_stable():
		return
	# Turn-based combat uses action selection + LMB targeting; ignore F/1-4.
	if in_combat:
		return
	if event.is_action_pressed("attack"):
		if multiplayer.is_server():
			# An RPC to yourself is rejected without call_local.
			request_attack()
		else:
			request_attack.rpc_id(1)
		get_viewport().set_input_as_handled()


# --- abilities --------------------------------------------------------------

func request_use_ability(ability_id: StringName, slot_level: int = 0) -> void:
	if not _is_authority() or not is_alive or inventory_open:
		return
	if not can_use_abilities_now():
		_notify_attacker("В этой форме нельзя использовать способности.", false)
		return
	if abilities.find(ability_id) == null:
		return
	if multiplayer.is_server():
		request_ability(ability_id, slot_level)
	else:
		request_ability.rpc_id(1, ability_id, slot_level)


## True while the hero keeps a flight spell up; using it again turns it off.
func is_sustaining_flight(ability_id: StringName) -> bool:
	if ability_id == &"" or abilities.concentration_id() != ability_id:
		return false
	var ability := abilities.find(ability_id)
	return ability != null and ability.spell_utility_kind == &"flight"


## Ends the hero's own flight spell. Letting concentration go is free: it takes
## no slot or action and works on any turn. The hero then sinks gently.
func request_end_flight(ability_id: StringName) -> void:
	if not _is_authority() or not is_alive or not is_sustaining_flight(ability_id):
		return
	_gentle_descent = true
	if multiplayer.is_server():
		_end_flight_request(ability_id)
	else:
		_end_flight_request.rpc_id(1, ability_id)


@rpc("any_peer", "reliable")
func _end_flight_request(ability_id: StringName) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	if not is_sustaining_flight(ability_id):
		return
	var ability := abilities.find(ability_id)
	abilities.break_concentration()
	_broadcast_status()
	_broadcast_ability_state()
	_notify_attacker("«%s» выключен." % ability.display_name, true)


# --- session save / load ----------------------------------------------------

func export_session_state() -> Dictionary:
	return {
		"nickname": nickname,
		"character": character,
		"position": [global_position.x, global_position.y, global_position.z],
		"hp": current_hp,
		"food_days": food_days,
		"known_names": known_names.map(func(id: StringName) -> String: return String(id)),
		"inventory": inventory.to_payload(),
		"equipment": equipment.to_payload(),
	}


## Server-only: rebuilds this character from a session record. The payload is
## re-validated, so a hand-edited save cannot grant illegal stats.
func apply_session_state(record: Dictionary) -> bool:
	if not _is_server_context():
		return false
	var payload: Variant = record.get("character", {})
	if not (payload is Dictionary):
		return false
	var draft := CharacterDraft.from_payload(payload)
	if draft == null:
		push_warning("SessionSave: null character draft")
		return false
	var problems := draft.validate()
	if not problems.is_empty():
		push_warning("SessionSave: invalid character: %s" % ", ".join(problems))
		return false
	character = draft.to_payload()
	_apply_character()

	var raw_inventory: Variant = record.get("inventory", {})
	if raw_inventory is Dictionary:
		inventory.apply_payload(raw_inventory)
	var raw_equipment: Variant = record.get("equipment", {})
	if raw_equipment is Dictionary:
		equipment.apply_payload(raw_equipment, inventory)
	ItemInstance.renumber(inventory, equipment)
	_cancel_rest(&"action")

	var point := global_position
	var raw_position: Variant = record.get("position", null)
	if raw_position is Array and raw_position.size() == 3:
		point = Vector3(
			float(raw_position[0]), float(raw_position[1]), float(raw_position[2])
		)
	current_hp = clampi(int(record.get("hp", max_hp)), 1, max_hp)
	food_days = clampi(int(record.get("food_days", food_days)), 0, MAX_FOOD_DAYS)
	var raw_names: Variant = record.get("known_names", [])
	_set_known_names(raw_names if raw_names is Array else [])
	# Reviving also clears "dying", "dead" and every condition of the old state.
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		respawn_at.rpc(point, current_hp)
		_character_sync.rpc(character)
		_inventory_sync.rpc(inventory.to_payload())
		_equipment_sync.rpc(equipment.to_payload())
	else:
		revive_at(point, current_hp)
		velocity = Vector3.ZERO
	return true


# --- names learned in dialogue ----------------------------------------------

func knows_name(dialogue_id: StringName) -> bool:
	return dialogue_id in known_names


## Server-only.
func learn_name(dialogue_id: StringName) -> void:
	if not _is_server_context() or dialogue_id == &"" or knows_name(dialogue_id):
		return
	_set_known_names(known_names + [dialogue_id])


func _set_known_names(ids: Array) -> void:
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		_known_names_sync.rpc(ids)
	else:
		_known_names_sync(ids)


@rpc("any_peer", "call_local", "reliable")
func _known_names_sync(ids: Array) -> void:
	# The node belongs to its player, so the server's word is checked by sender.
	if multiplayer.has_multiplayer_peer() and multiplayer.get_remote_sender_id() not in [0, 1]:
		return
	known_names.clear()
	for id in ids:
		known_names.append(StringName(str(id)))
	get_tree().call_group("dialogue_npcs", "refresh_name")


# --- turn-based combat intent ------------------------------------------------

## Called by the combat HUD when the player picks an action before targeting.
func select_action(action_id: StringName) -> void:
	clear_spell_targeting()
	selected_action = action_id


## Spell panel: choose a spell and wait for the player to click a target.
func begin_spell_targeting(
	spell_id: StringName, slot_level: int = 0, is_area: bool = false
) -> void:
	selected_action = &""
	selected_spell_id = spell_id
	selected_spell_slot = slot_level
	selected_spell_is_area = is_area


func clear_spell_targeting() -> void:
	selected_spell_id = &""
	selected_spell_slot = 0
	selected_spell_is_area = false


func cast_selected_spell(target: Creature) -> void:
	if selected_spell_id == &"" or selected_spell_is_area:
		return
	var spell_id := selected_spell_id
	var slot_level := selected_spell_slot
	clear_spell_targeting()
	request_spell_cast(spell_id, target, slot_level)


## Area spells are aimed at a ground point instead of a creature.
func cast_selected_area(point: Vector3) -> void:
	if selected_spell_id == &"" or not selected_spell_is_area:
		return
	var spell_id := selected_spell_id
	var slot_level := selected_spell_slot
	clear_spell_targeting()
	request_area_spell_cast(spell_id, point, slot_level)


## Casts a spell with an optional target outside combat. In combat the same
## intent goes through CombatManager, which owns the turn and action budget.
func request_spell_cast(
	spell_id: StringName, target: Creature = null, slot_level: int = 0
) -> void:
	if not _is_authority() or not is_alive:
		return
	if in_combat:
		request_combat_ability(spell_id, target, slot_level)
		return
	var target_name := str(target.name) if target != null else ""
	if multiplayer.is_server():
		_server_cast_out_of_combat(spell_id, target_name, slot_level)
	else:
		_request_spell_cast.rpc_id(1, spell_id, target_name, slot_level)


@rpc("any_peer", "reliable")
func _request_spell_cast(spell_id: StringName, target_name: String, slot_level: int) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	_server_cast_out_of_combat(spell_id, target_name, slot_level)


func _server_cast_out_of_combat(
	spell_id: StringName, target_name: String, slot_level: int
) -> void:
	if not _is_server_context() or not is_alive or in_combat:
		return
	var target: Creature = null
	if not target_name.is_empty():
		for node in get_tree().get_nodes_in_group("creatures"):
			if node is Creature and str(node.name) == target_name:
				target = node as Creature
				break
	# CombatManager makes these checks in combat; nothing else does outside it.
	var ability := abilities.find(spell_id)
	if ability == null:
		return
	if ability.requires_target and target == null:
		_notify_attacker("Нужно выбрать цель.", false)
		return
	if target != null and target != self and ability.range_ft > 0 \
			and _flat_distance_to(target.global_position) > float(ability.range_ft) * 0.2:
		_notify_attacker("Цель вне дистанции способности.", false)
		return
	_cancel_rest(&"action")
	combat_use_ability(spell_id, target, slot_level)


func request_combat_area(spell_id: StringName, point: Vector3, slot_level: int = 0) -> void:
	if not _is_authority() or not is_alive:
		return
	var manager = get_combat_manager()
	if manager == null:
		return
	if multiplayer.is_server():
		manager.request_area_spell(str(name), spell_id, point, slot_level)
	else:
		manager.request_area_spell.rpc_id(1, str(name), spell_id, point, slot_level)


func request_area_spell_cast(
	spell_id: StringName, point: Vector3, slot_level: int = 0
) -> void:
	if not _is_authority() or not is_alive:
		return
	if in_combat:
		request_combat_area(spell_id, point, slot_level)
		return
	if multiplayer.is_server():
		_server_cast_area_out_of_combat(spell_id, point, slot_level)
	else:
		_request_area_spell_cast.rpc_id(1, spell_id, point, slot_level)


@rpc("any_peer", "reliable")
func _request_area_spell_cast(spell_id: StringName, point: Vector3, slot_level: int) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	_server_cast_area_out_of_combat(spell_id, point, slot_level)


func _server_cast_area_out_of_combat(
	spell_id: StringName, point: Vector3, slot_level: int
) -> void:
	if in_combat:
		return
	var ability := abilities.find(spell_id)
	if ability != null and ability.range_ft > 0 \
			and _flat_distance_to(point) > float(ability.range_ft) * 0.2 + 1.0:
		_notify_attacker("Точка вне дистанции заклинания.", false)
		return
	_cancel_rest(&"action")
	combat_cast_area_spell(spell_id, point, slot_level)


## Server-only: spends the slot and applies a save-based area spell to every
## creature in the shape. The CombatManager spends the action in combat.
func combat_cast_area_spell(
	spell_id: StringName, point: Vector3, slot_level: int = 0
) -> bool:
	if not _is_server_context() or not is_alive:
		return false
	if not can_use_abilities_now():
		_notify_attacker("В этой форме нельзя использовать способности.", false)
		return false
	var ability := abilities.find(spell_id)
	if ability == null or ability.effect_kind != AbilityData.EffectKind.SPELL_SAVE_DAMAGE \
			or ability.spell_area_shape == SpellDefinition.AreaShape.NONE:
		return false
	var result := abilities.try_activate(spell_id, slot_level)
	if not bool(result.get("ok", false)):
		_notify_attacker(_ability_failure_text(String(result.get("reason", ""))), false)
		return false
	var used_slot := int(result.get("slot_level", slot_level))
	play_cast.rpc(point)
	var flight := _spell_delay(_show_area_fx(ability, point))
	if flight > 0.0:
		get_combat_manager().shots.schedule(
			flight, _land_area_spell.bind(ability, point, used_slot)
		)
	else:
		_land_area_spell(ability, point, used_slot)
	play_ability.rpc(ability.id)
	_broadcast_ability_state()
	return true


## Aims the effect of an area spell; returns the flight time of its projectile.
func _show_area_fx(ability: AbilityData, point: Vector3) -> float:
	var damage_type := _spell_damage_type(ability)
	var from := ArrowProjectile.chest_of(self)
	var to := point + Vector3.UP
	if ability.range_ft <= 0:
		# Cones and lines start at the caster, a cube surrounds the caster.
		to = from
		var toward := Vector3(point.x - from.x, 0.0, point.z - from.z)
		if toward.length_squared() < 0.0001:
			toward = Vector3.FORWARD
		if ability.spell_area_shape != SpellDefinition.AreaShape.CUBE:
			to += toward.normalized() * float(ability.spell_area_size_ft) * 0.2
	var seconds := FxCatalog.shot_seconds(ability.id, from.distance_to(to))
	show_fx(ability.id, damage_type, from, to, seconds)
	return seconds


func _land_area_spell(ability: AbilityData, point: Vector3, used_slot: int) -> void:
	var targets := SpellArea.creatures_in_area(
		get_tree(),
		global_position,
		point,
		ability.spell_area_shape,
		ability.spell_area_size_ft,
		ability.spell_area_width_ft,
		self,
		ability.range_ft <= 0
	)
	var total_damage := 0
	for target in targets:
		total_damage += _spell_save_damage(ability, target, used_slot)
	_notify_attacker(
		"«%s»: затронуто %d, суммарно %d урона." % [
			ability.display_name, targets.size(), total_damage,
		],
		true
	)


## LMB on a target after an action was selected.
func execute_selected_action(target: Creature) -> void:
	if selected_action == &"" or target == null:
		return
	var action := selected_action
	selected_action = &""
	var action_text := String(action)
	if action_text.begins_with("item:"):
		request_combat_item(int(action_text.trim_prefix("item:")), target)
	elif action == &"attack":
		request_combat_attack(target)
	else:
		# request_spell_cast routes to CombatManager in combat and to the
		# out-of-combat caster otherwise, so targeted abilities work in both.
		request_spell_cast(action, target)


# --- item use ---------------------------------------------------------------

## Client entry point for a consumable or charged item.
func request_use(uid: int, target: Creature = null) -> void:
	if not _is_authority() or not is_alive or is_dying() or is_stable():
		return
	# Sending Stones need typed text, so they open a message box instead of the
	# generic use path. The server still owns the charge and delivery.
	var instance := inventory.find_uid(uid)
	if instance != null and instance.def_id == &"sending_stones":
		sending_stone_requested.emit(uid)
		return
	# The ring needs a spell list and a capacity window. The panel only sends
	# requests; the server still validates the ring, slots and stored spells.
	if instance != null and instance.def_id == &"ring_of_spell_storing":
		spell_storing_requested.emit(uid)
		return
	var manager = get_combat_manager()
	if manager != null and manager.active:
		request_combat_item(uid, target)
		return
	var target_name := str(target.name) if target != null else ""
	if multiplayer.is_server():
		_request_use(uid, target_name)
	else:
		_request_use.rpc_id(1, uid, target_name)


func request_combat_item(uid: int, target: Creature) -> void:
	if not _is_authority() or not is_alive:
		return
	var manager = get_combat_manager()
	if manager == null:
		return
	var target_name := str(target.name) if target != null else ""
	if multiplayer.is_server():
		manager.request_item(str(name), uid, target_name)
	else:
		manager.request_item.rpc_id(1, str(name), uid, target_name)


@rpc("any_peer", "reliable")
func _request_use(uid: int, target_name: String) -> void:
	if not multiplayer.is_server() or not is_alive or in_combat:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	use_item(uid, _find_creature_by_name(target_name))


func request_identify(uid: int) -> void:
	if not _is_authority() or not is_alive:
		return
	if multiplayer.is_server():
		_request_identify(uid)
	else:
		_request_identify.rpc_id(1, uid)


@rpc("any_peer", "reliable")
func _request_identify(uid: int) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	var instance := inventory.find_uid(uid)
	if instance == null or instance.identified:
		return
	instance.identified = true
	instance.custom_name = ""
	_broadcast_inventory()
	_notify_attacker("Предмет опознан: «%s»." % instance.display_name(), true)


## Server-only. Applies the item's structured effects and spends charges or the
## item itself. Returns false when nothing was applied.
func use_item(uid: int, target: Creature) -> bool:
	if not _is_server_context() or not is_alive or is_dying() or is_stable():
		return false
	var instance := inventory.find_uid(uid)
	if instance == null:
		_notify_attacker("Предмет не найден.", false)
		return false
	var definition := ItemDatabase.find(instance.def_id)
	if definition == null or definition.use == null:
		_notify_attacker("Этот предмет нельзя использовать.", false)
		return false
	if not instance.identified:
		_notify_attacker("Сначала опознайте предмет.", false)
		return false
	if definition.magic != null and definition.magic.requires_attunement \
			and instance.uid not in equipment.attuned:
		_notify_attacker("Сначала настройтесь на предмет.", false)
		return false
	if instance.condition == ItemTypes.Condition.BROKEN:
		_notify_attacker("Предмет сломан.", false)
		return false

	var use := definition.use
	var resolved := target
	match use.target:
		ItemTypes.UseTarget.SELF:
			resolved = self
		ItemTypes.UseTarget.NONE:
			resolved = null
		ItemTypes.UseTarget.CREATURE:
			if resolved == null:
				_notify_attacker("Нужно выбрать цель.", false)
				return false
		_:
			_notify_attacker("Этот способ применения пока не поддерживается.", false)
			return false

	if resolved != null and resolved != self and use.range_ft > 0 \
			and _flat_distance_to(resolved.global_position) > float(use.range_ft) * 0.2:
		_notify_attacker("Цель вне дистанции предмета.", false)
		return false
	if use.requires_ground and (not is_on_floor() or is_flying()):
		_notify_attacker("Предмет нужно использовать на земле.", false)
		return false
	if use.charges_cost > 0 and instance.charges < use.charges_cost:
		_notify_attacker("У предмета не хватает зарядов.", false)
		return false

	var result: Dictionary
	if definition.random_effect != null:
		result = _use_random_effect_item(definition, instance, resolved)
	elif definition.summon != null:
		# Summoning needs the scene tree and the spawner, so it is resolved by
		# the arena service instead of the static ItemEffectResolver.
		result = _use_summon_item(definition, instance)
	else:
		result = ItemEffectResolver.apply_effects(
			definition.display_name,
			use.effects,
			self,
			resolved,
			_rng
		)
	if not bool(result.get("ok", false)):
		_notify_attacker(str(result.get("text", "Предмет не сработал.")), false)
		return false

	if use.charges_cost > 0:
		instance.charges = maxi(0, instance.charges - use.charges_cost)
		_broadcast_inventory()
	if use.consumes:
		var consumed := inventory.take_uid(uid, 1)
		if consumed == null:
			return false
		_recalculate_capacity()
		_broadcast_inventory()

	_show_item_fx(definition, resolved)
	_notify_attacker(str(result.get("text", "Предмет использован.")), true)
	if resolved != null and resolved != self:
		resolved.notify_combat(str(result.get("text", "")), false)
	return true


func _show_item_fx(definition: ItemDefinition, target: Creature) -> void:
	if definition.summon != null:
		show_fx_here(&"summon")
		return
	var fx := FxCatalog.for_item(definition.id, definition.use.effects)
	if FxCatalog.is_drink(definition.id) and fx.get("id", &"") != &"potion":
		show_fx_here(&"sip")
	if fx.is_empty():
		return
	if target == null or target == self:
		show_fx_here(fx["id"], fx["type"])
		return
	play_cast.rpc(target.global_position)
	launch_spell_fx(fx["id"], fx["type"], target, true, 3 if fx["id"] == &"magic_missile" else 1)


# --- ring of spell storing --------------------------------------------------

## Server-only. Stores one of the wearer's learned spells in the ring and spends
## the matching slot. Returns false and notifies on any failed validation.
func store_spell_in_ring(ring_uid: int, spell_id: StringName) -> bool:
	if not _is_server_context() or not is_alive:
		return false
	if in_combat:
		_notify_attacker("Кольцо настраивается вне боя.", false)
		return false
	var ring := _usable_spell_ring(ring_uid)
	if ring == null:
		return false
	var spell := SpellCatalog.find(spell_id)
	if spell == null or spell.level <= 0:
		_notify_attacker("В кольцо можно вложить заклинание 1 круга или выше.", false)
		return false
	if spell.is_area():
		_notify_attacker("Заклинания с областью пока не сохраняются.", false)
		return false
	if abilities.find(spell.id) == null:
		_notify_attacker("Это заклинание не изучено.", false)
		return false
	var free_levels := maxi(0, ring.charges)
	var spent_level := 0
	for level in range(spell.level, 10):
		if abilities.spell_slot_count(level) > 0:
			spent_level = level
			break
	if spent_level <= 0:
		_notify_attacker("Нет ячейки %d круга или выше." % spell.level, false)
		return false
	if spent_level > free_levels:
		_notify_attacker("В кольце не хватает места: свободно %d ур." % free_levels, false)
		return false
	if not abilities.spend_spell_slot_exact(spent_level):
		_notify_attacker("Нет ячейки %d круга." % spent_level, false)
		return false
	ring.stored_spells.append({"id": String(spell.id), "level": spent_level})
	ring.charges = maxi(0, ring.charges - spent_level)
	_broadcast_inventory()
	_broadcast_ability_state()
	_notify_attacker("В кольцо вложено «%s» (%d ур.). Свободно %d ур." % [
		spell.display_name, spent_level, ring.charges,
	], true)
	return true


## Server-only. Casts a stored spell without spending one of the wearer's
## slots; the stored level is the slot level. Area spells are not storable yet.
func cast_stored_spell(ring_uid: int, index: int, target: Creature = null) -> bool:
	if not _is_server_context() or not is_alive:
		return false
	if in_combat:
		_notify_attacker("Сохранённые заклинания применяются вне боя.", false)
		return false
	if not can_use_abilities_now():
		_notify_attacker("В этой форме нельзя использовать способности.", false)
		return false
	var ring := _usable_spell_ring(ring_uid)
	if ring == null:
		return false
	if index < 0 or index >= ring.stored_spells.size():
		_notify_attacker("В кольце нет такого заклинания.", false)
		return false
	var entry: Dictionary = ring.stored_spells[index]
	var spell := SpellCatalog.find(StringName(str(entry.get("id", ""))))
	var level := maxi(1, int(entry.get("level", 1)))
	if spell == null:
		_notify_attacker("Сохранённое заклинание не найдено.", false)
		return false
	var ability := SpellAdapter.to_ability(spell, Learning.class_id_of(character))
	if ability == null:
		_notify_attacker("Это заклинание пока не исполняется.", false)
		return false
	if ability.requires_target and target == null:
		_notify_attacker("Нужно выбрать цель для «%s»." % spell.display_name, false)
		return false
	if target != null and target != self and ability.range_ft > 0 \
			and _flat_distance_to(target.global_position) > float(ability.range_ft) * 0.2:
		_notify_attacker("Цель вне дистанции «%s»." % spell.display_name, false)
		return false

	ring.stored_spells.remove_at(index)
	var maximum := 0
	var definition := ItemDatabase.find(ring.def_id)
	if definition != null and definition.magic != null:
		maximum = definition.magic.charges_max
	ring.charges = mini(maximum, maxi(0, ring.charges) + level)
	_broadcast_inventory()

	if ability.spell_concentration:
		abilities.break_concentration()
	_apply_ability_result(ability, {"slot_level": level}, target)
	if ability.spell_concentration and ability.spell_duration_sec > 0.0:
		abilities.begin_concentration(ability.id, ability.spell_duration_sec)
	play_ability.rpc(ability.id)
	_broadcast_ability_state()
	_notify_attacker("Из кольца сотворено «%s» (%d ур.)." % [
		spell.display_name, level,
	], true)
	return true


func _usable_spell_ring(ring_uid: int) -> ItemInstance:
	var ring := inventory.find_uid(ring_uid)
	if ring == null or ring.def_id != &"ring_of_spell_storing":
		_notify_attacker("Кольцо хранения заклинаний не найдено.", false)
		return null
	if not equipment.is_uid_equipped(ring_uid) or not equipment.is_attuned(ring_uid):
		_notify_attacker("Кольцо нужно надеть и настроить.", false)
		return null
	if ring.charges < 0:
		var definition := ItemDatabase.find(ring.def_id)
		ring.charges = definition.magic.charges_max if definition != null \
			and definition.magic != null else 0
	return ring


func request_store_spell(ring_uid: int, spell_id: StringName) -> void:
	if not _is_authority() or not is_alive:
		return
	if multiplayer.is_server():
		store_spell_in_ring(ring_uid, spell_id)
	else:
		_request_store_spell.rpc_id(1, ring_uid, spell_id)


@rpc("any_peer", "reliable")
func _request_store_spell(ring_uid: int, spell_id: StringName) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	store_spell_in_ring(ring_uid, spell_id)


func request_cast_stored_spell(
	ring_uid: int, index: int, target: Creature = null
) -> void:
	if not _is_authority() or not is_alive:
		return
	var target_name := str(target.name) if target != null else ""
	if multiplayer.is_server():
		cast_stored_spell(ring_uid, index, target)
	else:
		_request_cast_stored_spell.rpc_id(1, ring_uid, index, target_name)


@rpc("any_peer", "reliable")
func _request_cast_stored_spell(ring_uid: int, index: int, target_name: String) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	cast_stored_spell(ring_uid, index, _find_creature_by_name(target_name))


## Talisman of the Sphere asks this when controlling the artifact.
func sphere_control_advantage() -> bool:
	return equipment.sphere_control_advantage(inventory)


# --- rod of absorption -------------------------------------------------------

## Called by spell resolution before damage is applied. A non-area spell that
## targets only this creature is cancelled and its levels go into the rod.
func try_absorb_spell(spell_level: int, is_area: bool = false) -> bool:
	if is_area or spell_level <= 0 or not is_alive:
		return false
	var rod := _absorption_rod()
	if rod == null:
		return false
	var definition := ItemDatabase.find(rod.def_id)
	if definition == null or definition.magic == null:
		return false
	var capacity := definition.magic.absorption_capacity
	var free_levels := maxi(0, capacity - rod.absorbed_levels)
	if free_levels <= 0:
		return false
	if not consume_reaction():
		return false
	var absorbed := mini(spell_level, free_levels)
	rod.absorbed_levels += absorbed
	_broadcast_inventory()
	_notify_attacker(
		"Стержень поглощения: %d ур. (запас %d/%d)." % [
			absorbed, rod.absorbed_levels, capacity,
		],
		true
	)
	return true


## Item use: converts stored energy into one temporary slot of the highest
## affordable level. Choosing a lower level explicitly is not modelled.
func convert_absorbed_levels(max_slot_level: int, energy_per_level: int) -> Dictionary:
	if energy_per_level <= 0:
		return {"ok": false, "text": "Стержень не настроен."}
	var rod := _absorption_rod()
	if rod == null:
		return {"ok": false, "text": "Нет настроенного стержня поглощения."}
	if rod.absorbed_levels < energy_per_level:
		return {"ok": false, "text": "В стержне недостаточно запаса."}
	var slot_level := mini(max_slot_level, rod.absorbed_levels / energy_per_level)
	if slot_level <= 0:
		return {"ok": false, "text": "Запаса не хватает на ячейку."}
	if not abilities.grant_temporary_slot(slot_level):
		return {"ok": false, "text": "Ячейка недоступна."}
	rod.absorbed_levels -= slot_level * energy_per_level
	_broadcast_inventory()
	_broadcast_ability_state()
	return {
		"ok": true,
		"text": "запас превращён в ячейку %d круга (осталось %d)" % [
			slot_level, rod.absorbed_levels,
		],
	}


func _absorption_rod() -> ItemInstance:
	for instance in inventory.slots:
		if instance.def_id == &"rod_of_absorption" \
				and equipment.is_attuned(instance.uid):
			return instance
	return null


# --- plate armor of etherealness --------------------------------------------

func is_ethereal() -> bool:
	return ethereal_time > 0.0


## Ethereal creatures are invisible and cannot attack, use abilities or be hurt.
## Walking through walls and the separate Ethereal Plane are not modelled.
func apply_etherealness(duration: float) -> Dictionary:
	var worn := equipment.equipped_def(ItemTypes.Slot.ARMOR, inventory)
	if worn == null or worn.id != &"plate_armor_of_etherealness":
		return {"ok": false, "text": "Доспех эфирности должен быть надет."}
	var length := maxf(0.0, duration)
	if length <= 0.0:
		return {"ok": false, "text": "Длительность эфирности нулевая."}
	ethereal_time = maxf(ethereal_time, length)
	apply_invisible(length, false, false)
	return {"ok": true, "text": "бесплотность на %.0f с" % length}


# --- sending stones ---------------------------------------------------------

## Client entry point for typed messages. Server validates the stone, the
## charge and the text, then echoes the message to every player.
func request_sending_message(uid: int, text: String) -> void:
	if not _is_authority() or not is_alive or is_dying() or is_stable():
		return
	if multiplayer.is_server():
		_server_sending_message(uid, text)
	else:
		_request_sending_message.rpc_id(1, uid, text)


@rpc("any_peer", "reliable")
func _request_sending_message(uid: int, text: String) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	_server_sending_message(uid, text)


func _server_sending_message(uid: int, text: String) -> void:
	if in_combat:
		_notify_attacker("Камни посланий нельзя использовать в бою.", false)
		return
	var instance := inventory.find_uid(uid)
	if instance == null or instance.def_id != &"sending_stones":
		_notify_attacker("Камни посланий не найдены.", false)
		return
	if instance.charges <= 0:
		_notify_attacker("Камни посланий молчат до рассвета.", false)
		return
	var message := text.strip_edges()
	if message.is_empty():
		_notify_attacker("Послание пустое.", false)
		return
	if message.length() > MAX_SENDING_LENGTH:
		_notify_attacker("Послание слишком длинное.", false)
		return
	instance.charges -= 1
	_broadcast_inventory()
	var delivered := 0
	for node in get_tree().get_nodes_in_group("players"):
		var other := node as PlayerCharacter
		if other == null:
			continue
		other._receive_sending_message.rpc(nickname, message)
		delivered += 1
	_notify_attacker("Послание отправлено (%d)." % delivered, true)


@rpc("any_peer", "call_local", "reliable")
func _receive_sending_message(sender_name: String, text: String) -> void:
	# Every hero's node gets this on every peer; only the owner shows it.
	if not _rpc_from_server() or not is_multiplayer_authority():
		return
	sending_message_received.emit(sender_name, text)
	combat_message.emit("Послание от %s: %s" % [sender_name, text], true)


## Bead of Nourishment / rations: adds days of food ahead. A long rest spends one.
func add_food_days(days: int) -> void:
	food_days = clampi(food_days + maxi(0, days), 0, MAX_FOOD_DAYS)


## Server-only. Asks the arena SummonService to create the item's ally.
## The service owns the per-item limit (`max_active`), so a bag that allows
## three creatures is not blocked after the first one.
func _use_summon_item(definition: ItemDefinition, instance: ItemInstance) -> Dictionary:
	return _request_item_summons(definition.summon, definition.id, instance.uid)


## Rolls the item's random table, applies its structured effects and, when the
## row calls for an ally, asks the arena SummonService for it.
func _use_random_effect_item(
	definition: ItemDefinition, instance: ItemInstance, target: Creature = null
) -> Dictionary:
	var resolved := definition.random_effect.resolve(_rng)
	var entry: RandomEffectEntry = resolved.get("entry")
	var roll := int(resolved.get("roll", 0))
	if entry == null:
		return {
			"ok": true,
			"text": "Боб (%d): %s" % [roll, definition.random_effect.fallback_text],
		}

	var parts := PackedStringArray(["Боб (%d): %s" % [roll, entry.text]])
	if not entry.effects.is_empty():
		var applied := ItemEffectResolver.apply_effects(
			definition.display_name, entry.effects, self, target, _rng
		)
		if not bool(applied.get("ok", false)):
			return applied
		var effect_text := str(applied.get("text", ""))
		if not effect_text.is_empty():
			parts.append(effect_text)
	if entry.summon != null:
		var summoned := _request_item_summons(entry.summon, definition.id, instance.uid)
		if bool(summoned.get("ok", false)):
			parts.append(str(summoned.get("text", "")))
		else:
			parts.append("Призыв не удался: %s" % str(summoned.get("text", "")))
	return {"ok": true, "text": "\n".join(parts)}


func _request_item_summons(
	profile: SummonProfile, item_id: StringName, source_uid: int
) -> Dictionary:
	var service := get_tree().get_first_node_in_group(SummonService.SERVICE_GROUP) as SummonService
	if service == null:
		return {"ok": false, "text": "Призыв недоступен в этой сцене."}
	if profile == null:
		return {"ok": false, "text": "У предмета нет профиля призыва."}
	var spawn_count := maxi(1, profile.spawn_count)
	var free_slots := profile.max_active - service.active_count(self, item_id)
	if free_slots < spawn_count:
		return {"ok": false, "text": "Этот призыв уже действует."}

	# One item use may create several creatures (Golden Lions). The service
	# still owns the per-item limit; this loop only asks it N times.
	var spawned: Array[Node] = []
	for _index in spawn_count:
		var result := service.request_summon(profile, self, item_id, source_uid)
		if not bool(result.get("ok", false)):
			for summon in spawned:
				service.despawn(summon, &"partial")
			return result
		var creature: Variant = result.get("summon")
		if creature is Node:
			spawned.append(creature as Node)

	if spawned.size() > 1:
		return {"ok": true, "text": "Рядом появляются союзники (%d)." % spawned.size()}
	return {"ok": true, "text": "«%s» появляется рядом с вами." % profile.display_name}


## Server-only. A long rest is the prototype's "next dawn": temporary allies
## vanish and dawn-recharge items refill.
func _despawn_summons() -> void:
	var service := get_tree().get_first_node_in_group(SummonService.SERVICE_GROUP) as SummonService
	if service != null:
		service.despawn_for_owner(self, &"long_rest")


func _find_creature_by_name(creature_name: String) -> Creature:
	if creature_name.is_empty():
		return null
	for node in get_tree().get_nodes_in_group("creatures"):
		if str(node.name) == creature_name:
			return node as Creature
	return null


# --- crafting ---------------------------------------------------------------

func request_craft(recipe_id: StringName) -> void:
	if not _is_authority() or not is_alive:
		return
	if multiplayer.is_server():
		_request_craft(recipe_id)
	else:
		_request_craft.rpc_id(1, recipe_id)


@rpc("any_peer", "reliable")
func _request_craft(recipe_id: StringName) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	var recipe := CraftingCatalog.find(recipe_id)
	if recipe.is_empty():
		return
	var check := can_craft(recipe)
	if not bool(check.get("ok", false)):
		_notify_attacker(CraftingCatalog.reason_text(StringName(str(check["reason"]))), false)
		return

	for raw in recipe.get("inputs", []):
		if raw is Dictionary:
			inventory.remove_item(
				StringName(str(raw.get("id", ""))),
				maxi(1, int(raw.get("qty", 1)))
			)

	var definition := ItemDatabase.find(StringName(str(recipe.get("output", ""))))
	if definition == null:
		return
	var quantity := maxi(1, int(recipe.get("output_qty", 1)))
	var leftover := inventory.add_instance(ItemInstance.create(definition, quantity))
	_recalculate_capacity()
	_broadcast_inventory()
	if leftover > 0:
		_notify_attacker("Не хватило места, часть материалов потеряна.", false)
	else:
		_notify_attacker("Создано: «%s» ×%d." % [definition.display_name, quantity], true)


func can_craft(recipe: Dictionary) -> Dictionary:
	if not is_alive:
		return _craft_result(false, &"dead")
	if in_combat:
		return _craft_result(false, &"in_combat")
	var tool := StringName(str(recipe.get("tool", "")))
	if tool != &"" and not inventory.has_item(tool):
		return _craft_result(false, &"no_tool")
	for raw in recipe.get("inputs", []):
		if not (raw is Dictionary):
			continue
		var input_id := StringName(str(raw.get("id", "")))
		var quantity := maxi(1, int(raw.get("qty", 1)))
		if input_id == &"" or not inventory.has_item(input_id, quantity):
			return _craft_result(false, &"no_inputs")
	var definition := ItemDatabase.find(StringName(str(recipe.get("output", ""))))
	if definition == null:
		return _craft_result(false, &"no_output")
	var output_quantity := maxi(1, int(recipe.get("output_qty", 1)))
	if inventory.total_weight() + definition.weight_lb * output_quantity \
			> carrying_capacity() + 0.001:
		return _craft_result(false, &"overweight")
	if not inventory.can_add_item(definition.id, output_quantity):
		return _craft_result(false, &"no_space")
	return _craft_result(true, &"")


func _craft_result(ok: bool, reason: StringName) -> Dictionary:
	return {"ok": ok, "reason": reason}


func request_combat_attack(target: Creature) -> void:
	if not _is_authority() or not is_alive or target == null:
		return
	var manager = get_combat_manager()
	if manager == null:
		return
	if multiplayer.is_server():
		manager.request_attack(str(name), str(target.name))
	else:
		manager.request_attack.rpc_id(1, str(name), str(target.name))


func request_combat_ability(
	ability_id: StringName, target: Creature = null, slot_level: int = 0
) -> void:
	if not _is_authority() or not is_alive:
		return
	var manager = get_combat_manager()
	if manager == null:
		return
	var target_name := str(target.name) if target != null else ""
	if multiplayer.is_server():
		manager.request_ability(str(name), ability_id, target_name, slot_level)
	else:
		manager.request_ability.rpc_id(1, str(name), ability_id, target_name, slot_level)


## Dash: spend the action on a second movement budget.
func request_dash() -> void:
	if not _is_authority():
		return
	var manager = get_combat_manager()
	if manager == null or not manager.active:
		return
	if multiplayer.is_server():
		manager.request_dash(str(name))
	else:
		manager.request_dash.rpc_id(1, str(name))


func request_end_turn() -> void:
	if not _is_authority():
		return
	select_action(&"")
	var manager = get_combat_manager()
	if manager == null or not manager.active:
		return
	if multiplayer.is_server():
		manager.request_end_turn(str(name))
	else:
		manager.request_end_turn.rpc_id(1, str(name))


## Client -> server. The server owns uses, cooldowns and the effect roll, so a
## tampered client cannot heal itself without spending a use.
@rpc("any_peer", "reliable")
func request_ability(ability_id: StringName, slot_level: int = 0) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	_cancel_rest(&"action")
	var manager = get_combat_manager()
	if manager != null and manager.active:
		return
	combat_use_ability(ability_id, null, slot_level)


## Server-side ability resolution, shared by the out-of-combat RPC and
## CombatManager (which owns the action/bonus budget and target validation).
func combat_use_ability(
	ability_id: StringName, target: Creature = null, slot_level: int = 0
) -> bool:
	if not _is_server_context() or not is_alive:
		return false
	if not can_use_abilities_now():
		_notify_attacker("В этой форме нельзя использовать способности.", false)
		return false

	var requested := abilities.find(ability_id)
	if requested == null:
		return false
	if requested.effect_kind == AbilityData.EffectKind.TURN_UNDEAD \
			and _find_turn_targets(requested).is_empty():
		_notify_attacker("В радиусе нет нежити.", false)
		return false
	if requested.effect_kind == AbilityData.EffectKind.ABJURE_FOES \
			and _find_abjure_targets(requested).is_empty():
		_notify_attacker("В радиусе нет врагов.", false)
		return false

	var result := abilities.try_activate(ability_id, slot_level)
	if not bool(result.get("ok", false)):
		_notify_attacker(_ability_failure_text(String(result.get("reason", ""))), false)
		return false

	var ability := result.get("ability") as AbilityData
	if ability == null:
		return false
	if ability.spell_concentration:
		# The previous spell ends first, so it cannot clear the new effect.
		abilities.break_concentration()
	_apply_ability_result(ability, result, target)
	if ability.spell_concentration and ability.spell_duration_sec > 0.0:
		abilities.begin_concentration(ability.id, ability.spell_duration_sec)
		_notify_attacker(
			"«%s»: концентрация до %.0f с." % [ability.display_name, ability.spell_duration_sec],
			true
		)

	play_ability.rpc(ability.id)
	_broadcast_ability_state()
	return true


func _apply_ability_result(ability: AbilityData, result: Dictionary, target: Creature = null) -> void:
	if not ability.is_spell and ability.effect_kind != AbilityData.EffectKind.DIVINE_SPARK:
		show_fx_here(ability.id)
	match ability.effect_kind:
		AbilityData.EffectKind.SELF_HEAL:
			var amount := int(result.get("heal", 0))
			# Report what was actually restored, not overhealing.
			var healed := mini(amount, maxi(0, max_hp - current_hp))
			if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
				receive_heal.rpc(healed)
			elif healed > 0:
				heal(healed)
			_notify_attacker("«%s»: восстановлено %d HP." % [ability.display_name, healed], true)
		AbilityData.EffectKind.SELF_BUFF:
			if ability.self_haste:
				apply_haste(ability.duration)
			_notify_attacker("«%s»: активно %.0f с." % [
				ability.display_name, float(result.get("duration", 0.0)),
			], true)
		AbilityData.EffectKind.SELF_SMITE:
			var slot_level := int(result.get("slot_level", ability.spell_slot_level))
			var dice := ability.smite_dice_count + maxi(0, slot_level - ability.spell_slot_level)
			_notify_attacker("«%s»: следующая рукопашная атака +%dd%d (%.0f с)." % [
				ability.display_name,
				dice,
				ability.smite_dice_faces,
				float(result.get("duration", 0.0)),
			], true)
		AbilityData.EffectKind.DIVINE_SPARK:
			_resolve_divine_spark(ability, int(result.get("amount", 0)), target)
		AbilityData.EffectKind.TURN_UNDEAD:
			_resolve_turn_undead(ability)
		AbilityData.EffectKind.ABJURE_FOES:
			_resolve_abjure_foes(ability)
		AbilityData.EffectKind.SPELL_ATTACK:
			_resolve_spell_attack(ability, target, int(result.get("slot_level", ability.spell_slot_level)))
		AbilityData.EffectKind.AUTO_DAMAGE:
			_resolve_auto_damage(ability, target, int(result.get("slot_level", ability.spell_slot_level)))
		AbilityData.EffectKind.SPELL_SAVE_DAMAGE:
			_resolve_spell_save(ability, target, int(result.get("slot_level", ability.spell_slot_level)))
		AbilityData.EffectKind.SPELL_HEAL:
			_resolve_spell_heal(ability, target, int(result.get("slot_level", ability.spell_slot_level)))
		AbilityData.EffectKind.SPELL_CONDITION:
			_resolve_spell_condition(ability, target, int(result.get("slot_level", ability.spell_slot_level)))
		AbilityData.EffectKind.SPELL_UTILITY:
			_resolve_spell_utility(ability)
		AbilityData.EffectKind.WILD_SHAPE:
			var profile := TransformationCatalog.find(ability.transform_id)
			if profile != null:
				var transformed := TransformationService.apply(self, profile, ability.duration)
				_notify_attacker(
					str(transformed.get("text", "")),
					bool(transformed.get("ok", false))
				)


## Spell attack bonus: proficiency + spellcasting ability modifier + item bonus.
func spell_attack_bonus(ability: AbilityData) -> int:
	if ability == null:
		return proficiency_bonus_value
	return proficiency_bonus_value \
		+ ability_modifier_for(ability.spell_ability) \
		+ equipment.total_bonus(&"spell_attack", inventory, _equipment_context()) \
		+ abilities.attack_bonus()


## Server-side ranged spell attack. Multi-ray spells (Scorching Ray) roll each
## ray separately; the action/slot is already spent by AbilityComponent.
func _resolve_spell_attack(ability: AbilityData, target: Creature, slot_level: int = -1) -> void:
	if target == null:
		_notify_attacker("Нужна цель заклинания.", false)
		return
	if _absorb_if_possible(target, ability, slot_level):
		return
	var base_slot := maxi(1, ability.spell_slot_level)
	var used_slot := slot_level if slot_level > 0 else base_slot
	var attacks := ability.spell_attack_count \
		+ maxi(0, used_slot - base_slot) * ability.spell_upcast_attacks
	play_cast.rpc(target.global_position)
	for index in maxi(1, attacks):
		if not target.is_alive:
			break
		_spell_attack_once(ability, target, slot_level, FxCatalog.VOLLEY_GAP * index)


## Rod of Absorption intercepts a single-target spell before any attack roll or
## save. The target owns the rod and spends its reaction.
func _absorb_if_possible(
	target: Creature, ability: AbilityData, slot_level: int
) -> bool:
	if target == null or target == self or not target.has_method("try_absorb_spell"):
		return false
	var level := slot_level if slot_level > 0 else ability.spell_slot_level
	var is_area := ability.spell_area_shape != 0
	if not bool(target.call("try_absorb_spell", level, is_area)):
		return false
	_notify_attacker(
		"«%s» поглощено стержнем «%s»." % [
			ability.display_name, target.get_display_name(),
		],
		true
	)
	return true


## Damage waits for the projectile only inside this hero's own combat turn;
## CombatManager lands it before the turn can end.
func _spell_delay(seconds: float) -> float:
	var manager = get_combat_manager()
	if in_combat and is_current_turn and manager != null and manager.active:
		return seconds
	return 0.0


func _spell_attack_once(
	ability: AbilityData, target: Creature, slot_level: int, delay: float = 0.0
) -> void:
	if is_invisible() and invisible_break_on_attack:
		break_invisibility()
	var damage_type := _spell_damage_type(ability)
	var natural := _roll_attack_d20(target)
	var total := natural + spell_attack_bonus(ability)
	var target_ac := target.armor_class_against(false) \
		+ VisibilityService.cover_from(self, target)
	var hit := natural != 1 and (natural == 20 or total >= target_ac)
	var flight := _spell_delay(
		launch_spell_fx(ability.id, damage_type, target, hit, 1, delay)
	)
	if not hit:
		_resolve_impact(flight, target, {"text": "«%s» промахивается по «%s»: %d против КД %d." % [
			ability.display_name, target.get_display_name(), total, target_ac,
		]})
		return
	var critical := natural == 20
	if critical and target.is_crit_immune():
		critical = false
	var damage := _roll_spell_damage(ability, critical, slot_level)
	damage = target.modify_incoming_damage(damage, damage_type)
	var text := "%s«%s» по «%s»: %d урона (%d против КД %d)." % [
		"Критическое попадание " if critical else "",
		ability.display_name,
		target.get_display_name(),
		damage,
		total,
		target_ac,
	]
	_resolve_impact(flight, target, {
		"text": text, "damage": damage, "damage_type": damage_type, "critical": false,
	})


## Auto-hit spells such as Magic Missile.
func _resolve_auto_damage(ability: AbilityData, target: Creature, slot_level: int = -1) -> void:
	if target == null:
		_notify_attacker("Нужна цель заклинания.", false)
		return
	if _absorb_if_possible(target, ability, slot_level):
		return
	if is_invisible() and invisible_break_on_attack:
		break_invisibility()
	var damage_type := _spell_damage_type(ability)
	play_cast.rpc(target.global_position)
	var upcast := maxi(0, slot_level - maxi(1, ability.spell_slot_level))
	var missiles := ability.spell_dice_count + upcast * ability.spell_upcast_dice
	var flight := _spell_delay(
		launch_spell_fx(ability.id, damage_type, target, true, missiles)
	)
	var damage := _roll_spell_damage(ability, false, slot_level)
	damage = target.modify_incoming_damage(damage, damage_type)
	_resolve_impact(flight, target, {
		"text": "«%s» по «%s»: %d урона." % [
			ability.display_name, target.get_display_name(), damage,
		],
		"damage": damage, "damage_type": damage_type, "critical": false,
	})


func _roll_spell_damage(ability: AbilityData, critical: bool, slot_level: int = -1) -> int:
	var total := ability.spell_flat_damage
	if ability.add_spell_modifier:
		total += ability_modifier_for(ability.spell_ability)
	var base_slot := maxi(1, ability.spell_slot_level)
	var used_slot := slot_level if slot_level > 0 else base_slot
	var upcast := maxi(0, used_slot - base_slot) * ability.spell_upcast_dice
	var rolls := (ability.spell_dice_count + upcast) * (2 if critical else 1)
	for _index in rolls:
		total += _rng.randi_range(1, maxi(1, ability.spell_dice_faces))
	return maxi(1, total)


## Saving-throw spell: the target rolls, then takes full, half or no damage.
func _resolve_spell_save(ability: AbilityData, target: Creature, slot_level: int = -1) -> void:
	if target != null:
		play_cast.rpc(target.global_position)
		launch_spell_fx(ability.id, _spell_damage_type(ability), target)
	_spell_save_damage(ability, target, slot_level)


## Shared single-target save damage; returns the damage actually applied.
func _spell_save_damage(ability: AbilityData, target: Creature, slot_level: int = -1) -> int:
	if target == null or not target.is_alive:
		return 0
	if _absorb_if_possible(target, ability, slot_level):
		return 0
	var dc := spell_save_dc_for(ability)
	var save_ability := ability.spell_save_ability
	if save_ability == &"":
		save_ability = &"dexterity"
	var save := target.roll_saving_throw(save_ability, dc, _rng, true)
	var saved := bool(save.get("success", false))
	var damage_type := _spell_damage_type(ability)
	var damage := _roll_spell_damage(ability, false, slot_level)
	if saved:
		damage = floori(damage * 0.5) if ability.spell_half_on_save else 0
	damage = target.modify_incoming_damage(damage, damage_type)
	if damage > 0:
		target.note_damage_type(damage_type)
		target.receive_damage.rpc(damage)
	_notify_attacker(
		"«%s»: «%s» — спасбросок %d против КС %d, %s, %d урона." % [
			ability.display_name, target.get_display_name(),
			int(save.get("total", 0)), dc,
			"успех" if saved else "провал", damage,
		],
		true
	)
	return damage


## Healing spell: dice + spellcasting modifier, capped by the target's maximum.
func _resolve_spell_heal(ability: AbilityData, target: Creature, slot_level: int = -1) -> void:
	var recipient := target if target != null else self
	if recipient == null or not recipient.is_alive:
		return
	recipient.show_fx_here(ability.id)
	var amount := _roll_spell_heal(ability, slot_level)
	var healed := mini(amount, maxi(0, recipient.max_hp - recipient.current_hp))
	if healed > 0:
		if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
			recipient.receive_heal.rpc(healed)
		else:
			recipient.heal(healed)
	_notify_attacker(
		"«%s»: «%s» восстанавливает %d HP." % [
			ability.display_name, recipient.get_display_name(), healed,
		],
		true
	)


func _roll_spell_heal(ability: AbilityData, slot_level: int = -1) -> int:
	var total := ability.spell_heal_flat
	if ability.add_spell_modifier:
		total += ability_modifier_for(ability.spell_ability)
	var base_slot := maxi(1, ability.spell_slot_level)
	var used_slot := slot_level if slot_level > 0 else base_slot
	var upcast := maxi(0, used_slot - base_slot) * ability.spell_upcast_dice
	var rolls := ability.spell_dice_count + upcast
	for _index in rolls:
		total += _rng.randi_range(1, maxi(1, ability.spell_dice_faces))
	return maxi(0, total)


## Condition spell: a failed save applies the condition for its duration.
func _resolve_spell_condition(ability: AbilityData, target: Creature, slot_level: int = -1) -> void:
	if target == null:
		_notify_attacker("Нужно выбрать цель.", false)
		return
	if _absorb_if_possible(target, ability, slot_level):
		return
	var dc := spell_save_dc_for(ability)
	var save_ability := ability.spell_save_ability
	if save_ability == &"":
		save_ability = &"wisdom"
	var save := target.roll_saving_throw(save_ability, dc, _rng, true)
	play_cast.rpc(target.global_position)
	launch_spell_fx(
		ability.id, _spell_damage_type(ability), target, not bool(save.get("success", false))
	)
	if bool(save.get("success", false)):
		_notify_attacker(
			"«%s»: «%s» сопротивляется (спасбросок %d против КС %d)." % [
				ability.display_name, target.get_display_name(),
				int(save.get("total", 0)), dc,
			],
			false
		)
		return
	if _apply_condition_to(target, ability.spell_condition, ability.spell_condition_duration):
		if ability.spell_concentration:
			_concentration_target = target
			_concentration_effect = ability.spell_condition
		_notify_attacker(
			"«%s»: «%s» под эффектом «%s»." % [
				ability.display_name, target.get_display_name(), ability.spell_condition,
			],
			true
		)


func _resolve_spell_utility(ability: AbilityData) -> void:
	var duration := ability.spell_duration_sec
	show_fx_here(ability.id)
	match ability.spell_utility_kind:
		&"invisible":
			apply_invisible(duration, true, false)
		&"flight":
			apply_flight(duration, ability.spell_utility_speed_ft)
		_:
			pass
	if ability.spell_concentration:
		_concentration_target = self
		_concentration_effect = ability.spell_utility_kind
	_notify_attacker("«%s»: эффект активен." % ability.display_name, true)


## Server-only: a broken or replaced concentration spell takes its effect along.
func _on_concentration_broken(_ability_id: StringName) -> void:
	var effect := _concentration_effect
	_concentration_effect = &""
	if effect == &"" or not is_instance_valid(_concentration_target):
		_concentration_target = null
		return
	var target := _concentration_target
	_concentration_target = null
	match effect:
		&"invisible":
			target.clear_invisibility()
		&"flight":
			target.clear_flight()
		&"paralyzed":
			target.clear_paralyzed()
		&"restrained":
			target.clear_restrained()
		&"poisoned":
			target.clear_poisoned()
		&"stunned":
			target.clear_stunned()
		_:
			return
	target.broadcast_status()


func _apply_condition_to(target: Creature, condition: StringName, duration: float) -> bool:
	match condition:
		&"paralyzed":
			target.apply_paralyzed(duration)
		&"restrained":
			target.apply_restrained(duration)
		&"poisoned":
			target.apply_poisoned(duration)
		&"stunned":
			target.apply_stunned(duration)
		&"frightened":
			target.apply_frightened(duration, global_position)
		&"charmed":
			target.apply_charmed(duration, self)
		_:
			return false
	return true


func _spell_damage_type(ability: AbilityData) -> StringName:
	if ability.spell_damage_type != &"":
		return ability.spell_damage_type
	return &"fire" if ability.effect_kind == AbilityData.EffectKind.SPELL_ATTACK else &"force"


## Server -> everyone. Mirrors the authoritative uses/cooldowns/buffs.
@rpc("any_peer", "call_local", "reliable")
func _ability_state_sync(data: Dictionary) -> void:
	if not _rpc_from_server():
		return
	abilities.apply_state(data)


func broadcast_ability_state() -> void:
	_broadcast_ability_state()


func _broadcast_ability_state() -> void:
	if not _is_server_context():
		return
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		_ability_state_sync.rpc(abilities.state_payload())


func _ability_failure_text(reason: String) -> String:
	match reason:
		AbilityComponent.REASON_COOLDOWN:
			return "Способность ещё перезаряжается."
		AbilityComponent.REASON_NO_USES:
			return "Больше нет применений способности."
		AbilityComponent.REASON_ALREADY_ACTIVE:
			return "Эта способность уже активна."
		_:
			return "Способность недоступна."


## Divine Spark: damage the nearest enemy in range, or heal self when alone.
## The server rolls the Spark amount in AbilityComponent and this method only
## resolves the target and the Constitution save.
func _resolve_divine_spark(ability: AbilityData, amount: int, target: Creature = null) -> void:
	if target == null:
		target = _find_nearest_combat_target(float(ability.range_ft) * 0.2)
	if target == null or target == self or not is_hostile_to(target):
		var heal_target: Creature = target if target != null else self
		heal_target.show_fx_here(&"cure_wounds")
		var healed := mini(amount, maxi(0, heal_target.max_hp - heal_target.current_hp))
		if healed > 0:
			if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
				heal_target.receive_heal.rpc(healed)
			else:
				heal_target.heal(healed)
		_notify_attacker("«%s»: восстановлено %d HP." % [ability.display_name, healed], true)
		return

	var dc := spell_save_dc_for(ability)
	var natural := _rng.randi_range(1, 20)
	var save_ability := ability.save_ability if ability.save_ability != &"" else &"constitution"
	var save_bonus := _save_bonus_for(target, save_ability)
	var total := natural + save_bonus
	var saved := natural == 20 or (natural != 1 and total >= dc)
	var damage := amount if not saved else maxi(1, int(floor(float(amount) * 0.5)))
	damage = target.modify_incoming_damage(damage, &"radiant")
	play_cast.rpc(target.global_position)
	var flight := _spell_delay(launch_spell_fx(ability.id, &"radiant", target))
	var text := "«%s» по «%s»: спасбросок Тел. %d (d20 %d %+d) против КС %d — %d урона." % [
		ability.display_name,
		target.nickname,
		total,
		natural,
		save_bonus,
		dc,
		damage,
	]
	_resolve_impact(flight, target, {
		"text": text, "damage": damage, "damage_type": &"radiant", "critical": false,
	})


func spell_save_dc_for(ability: AbilityData) -> int:
	var ability_key := ability.dc_ability if ability.dc_ability != &"" else &"wisdom"
	return 8 + proficiency_bonus_value + ability_modifier_for(ability_key) \
		+ equipment.total_bonus(&"spell_save_dc", inventory, _equipment_context())


## Every undead within the ability's range.
func _find_turn_targets(ability: AbilityData) -> Array[Creature]:
	return find_undead_in_range(float(ability.range_ft) * 0.2)


func _resolve_turn_undead(ability: AbilityData) -> void:
	var targets := _find_turn_targets(ability)
	var dc := spell_save_dc_for(ability)
	var turned := 0
	var details := PackedStringArray()
	for target in targets:
		var save_bonus := _save_bonus_for(target, ability.save_ability)
		var natural := _rng.randi_range(1, 20)
		var total := natural + save_bonus
		var saved := natural == 20 or (natural != 1 and total >= dc)
		var target_name := _turn_target_name(target)
		if saved:
			details.append("%s — спасся (%d)" % [target_name, total])
			continue
		turned += 1
		details.append("%s — обращён" % target_name)
		target.show_fx_here(&"magic_hit", &"radiant")
		if target.has_method("apply_turned"):
			target.apply_turned(ability.turn_duration, global_position)
	_notify_attacker("«%s»: обращено %d из %d. %s" % [
		ability.display_name,
		turned,
		targets.size(),
		", ".join(details),
	], turned > 0)


func _find_abjure_targets(ability: AbilityData) -> Array[Creature]:
	return find_hostiles_in_range(float(ability.range_ft) * 0.2)


func _resolve_abjure_foes(ability: AbilityData) -> void:
	var targets := _find_abjure_targets(ability)
	var dc := spell_save_dc_for(ability)
	var frightened := 0
	var details := PackedStringArray()
	for target in targets:
		var save_bonus := _save_bonus_for(target, ability.save_ability)
		var natural := _rng.randi_range(1, 20)
		var total := natural + save_bonus
		var saved := natural == 20 or (natural != 1 and total >= dc)
		var target_name := _turn_target_name(target)
		if saved:
			details.append("%s — спасся (%d)" % [target_name, total])
			continue
		frightened += 1
		details.append("%s — испуган" % target_name)
		target.show_fx_here(&"magic_hit", &"necrotic")
		if target.has_method("apply_frightened"):
			target.apply_frightened(ability.fear_duration, global_position)
	_notify_attacker("«%s»: испугано %d из %d. %s" % [
		ability.display_name,
		frightened,
		targets.size(),
		", ".join(details),
	], frightened > 0)


func _on_status_applied(turned: bool) -> void:
	super._on_status_applied(turned)
	if not turned:
		_notify_attacker("Вас сковал страх: -2 к броскам атаки.", false)


func _save_bonus_for(target: Node, ability_id: StringName) -> int:
	if target is Creature:
		return (target as Creature).get_save_bonus(ability_id)
	var saves_value: Variant = target.get("saves")
	if saves_value is Dictionary:
		return int(saves_value.get(String(ability_id), 0))
	if target.has_method("save_bonus"):
		return int(target.save_bonus(ability_id))
	return 0


func _turn_target_name(target: Node) -> String:
	if target is Creature:
		return (target as Creature).get_display_name()
	return str(target.get("nickname"))


## Server helper used by attacks and item damage. Rage halves incoming weapon
## damage; equipped magic items can grant resistance to a specific damage type.
## Resistance and Rage do not stack — the stronger half is applied once.
func modify_incoming_damage(
	amount: int, damage_type: StringName = &"", ranged: bool = false
) -> int:
	if amount <= 0 or is_ethereal():
		return 0
	var multiplier := abilities.incoming_damage_multiplier()
	var resistant := has_timed_resistance(damage_type) \
		or equipment.has_resistance(damage_type, inventory) \
		or (ranged and equipment.has_ranged_damage_resistance(inventory))
	var vulnerable := equipment.has_vulnerability(damage_type, inventory)
	if vulnerable and (resistant or multiplier <= 0.5):
		# Resistance and vulnerability cancel, including Rage resistance.
		multiplier = 1.0
	elif vulnerable:
		multiplier = 2.0
	elif resistant:
		multiplier = minf(multiplier, 0.5)
	if is_invulnerable():
		multiplier = minf(multiplier, 0.5)
	return maxi(1, ceili(float(amount) * multiplier))


## Server helper for falling. The client owns movement, so it sends the landing
## speed; the server applies the damage and keeps HP authoritative.
func _request_fall_damage(fall_speed: float) -> void:
	if fall_speed <= 0.0:
		return
	if _is_server_context():
		_apply_fall_damage(fall_speed)
	elif multiplayer.has_multiplayer_peer():
		_fall_damage_request.rpc_id(1, fall_speed)


@rpc("any_peer", "reliable")
func _fall_damage_request(fall_speed: float) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	_apply_fall_damage(fall_speed)


## 1d6 bludgeoning per 10 feet (2 world units), capped at 20d6. Feather Fall
## cancels the damage entirely; flight suspends it.
func _apply_fall_damage(fall_speed: float) -> void:
	if not _is_server_context() or not is_alive or fall_speed <= 0.0:
		return
	if is_flying():
		return
	if has_feather_fall():
		_notify_attacker("Падение смягчено.", true)
		return
	var distance := (fall_speed * fall_speed) / (2.0 * maxf(0.1, _gravity))
	var tens := mini(20, floori(distance / 2.0))
	if tens <= 0:
		return
	var total := 0
	for _index in tens:
		total += _rng.randi_range(1, 6)
	total = modify_incoming_damage(total, &"bludgeoning")
	if total <= 0:
		return
	receive_damage.rpc(total)
	_notify_attacker("Падение: %d урона." % total, false)


# --- transformations --------------------------------------------------------

## The profile currently applied, or null. Clients resolve it from the synced id.
func transformation_profile() -> TransformationProfile:
	if not is_transformed():
		return null
	return TransformationCatalog.find(transform_id)


func transformation_ac_bonus() -> int:
	var profile := transformation_profile()
	return profile.ac_bonus if profile != null else 0


## Rules size used by the game; a transformation can change it.
func resolved_size() -> StringName:
	var beast := polymorph_beast()
	if beast != null:
		return beast.size
	var profile := transformation_profile()
	return profile.size if profile != null else base_size


func transformation_damage_bonus_dice() -> String:
	var profile := transformation_profile()
	return profile.damage_bonus_dice if profile != null else ""


func can_attack_now() -> bool:
	if is_dying() or is_stable() or is_ethereal():
		return false
	var profile := transformation_profile()
	return profile == null or profile.can_attack


func can_use_abilities_now() -> bool:
	if is_dying() or is_stable() or is_ethereal():
		return false
	var profile := transformation_profile()
	return profile == null or profile.can_use_abilities


func _effective_move_speed() -> float:
	var haste := 2.0 if is_hasted() else 1.0
	var beast := polymorph_beast()
	if beast != null:
		return float(beast.speed_ft) * 0.2 * haste
	var profile := transformation_profile()
	if profile != null:
		var form_speed := profile.fly_speed_ft if profile.fly_speed_ft > 0 else profile.speed_ft
		if form_speed > 0:
			return float(form_speed) * 0.2 * haste
	var base := move_speed
	var floor_ft := equipment.speed_floor_ft(inventory)
	if floor_ft > 0:
		base = maxf(base, float(floor_ft) * 0.2)
	return base * haste


## Equipment/timed movement modes for water, climbing and darkvision.
func water_volume_at(point: Vector3) -> Node:
	for node in get_tree().get_nodes_in_group(&"water"):
		if node.has_method("contains_point") and bool(node.call("contains_point", point)):
			return node
	return null


## Water the body stands in. The second probe matters on the bed: the feet rest
## on the lower face of the volume and rounding could put them just outside.
func body_water() -> Node:
	var water := water_volume_at(global_position)
	return water if water != null else water_volume_at(global_position + Vector3.UP * 0.1)


## True while the hero swims (floating or diving), false when wading. Derived
## from the position, so it needs no extra sync and is valid on every peer.
func is_swimming() -> bool:
	if not is_alive or is_flying() or has_water_walking():
		return false
	var water := body_water()
	return water != null \
		and float(water.call("surface_y")) - global_position.y >= SWIM_MIN_DEPTH


## A swimmer looks from the head: the chest is below the shore line, so the
## ground around the pond would hide everything.
func sight_point() -> Vector3:
	if is_swimming():
		return global_position + Vector3.UP * SWIM_HEAD_HEIGHT
	return super.sight_point()


func has_water_walking() -> bool:
	return equipment.has_water_walking(inventory)


func has_water_breathing() -> bool:
	return equipment.has_water_breathing(inventory) or has_timed_water_breathing()


func swim_speed_ft() -> int:
	var gear := equipment.swim_speed_ft(speed_ft, inventory)
	if gear > 0:
		return gear
	return maxi(1, int(floor(float(speed_ft) * 0.5)))


func climb_speed_ft() -> int:
	return maxi(equipment.climb_speed_ft(speed_ft, inventory), climb_speed_boost())


func darkvision_ft() -> int:
	var bonus := equipment.darkvision_bonus_ft(inventory)
	if bonus <= 0:
		return base_darkvision_ft
	if base_darkvision_ft > 0:
		return base_darkvision_ft + bonus
	return maxi(base_darkvision_ft, bonus)


# --- perception from D9c items ---------------------------------------------

## Ring of X-Ray Vision: see creatures through walls within 30 ft.
func apply_x_ray_vision(duration: float, range_ft: int = 30) -> void:
	x_ray_time = maxf(x_ray_time, maxf(0.0, duration))


func x_ray_active() -> bool:
	return x_ray_time > 0.0


func applies_x_ray(distance_units: float) -> bool:
	return x_ray_active() and distance_units <= 30.0 * 0.2


## Lantern of Revealing: invisible creatures inside the lit radius become visible.
func apply_reveal_invisible(duration: float, range_ft: int = 30) -> void:
	reveal_invisible_ft = maxi(1, range_ft)
	reveal_invisible_time = maxf(reveal_invisible_time, maxf(0.0, duration))


func reveals_invisible(distance_units: float) -> bool:
	return reveal_invisible_time > 0.0 \
		and distance_units <= float(reveal_invisible_ft) * 0.2


## Potion of Clairvoyance: the prototype model is a longer sight radius.
func apply_far_sight(duration: float, bonus_ft: int = 60) -> void:
	far_sight_bonus_ft = maxi(far_sight_bonus_ft, maxi(0, bonus_ft))
	far_sight_time = maxf(far_sight_time, maxf(0.0, duration))


func vision_range_bonus_ft() -> int:
	return far_sight_bonus_ft if far_sight_time > 0.0 else 0


## Ring of Mind Shielding / Amulet of Proof: divination skips this creature.
func is_divination_blocked() -> bool:
	return equipment.divination_blocked(inventory)


# --- languages and disguise (D9c2) -----------------------------------------

## Fixed species languages, free picks and class secret language from the payload.
func known_languages() -> Array[StringName]:
	var out: Array[StringName] = []
	var derived: Variant = character.get("derived", {})
	var source: Variant = []
	if derived is Dictionary:
		source = derived.get("languages", [])
	if not (source is Array) or (source as Array).is_empty():
		source = character.get("languages", [])
	if source is Array:
		for value in source:
			var language := StringName(str(value))
			if language != &"" and language not in out:
				out.append(language)
	if &"common" not in out:
		out.push_front(&"common")
	return out


func understands_language(language: StringName) -> bool:
	if language == &"" or language == &"common":
		return true
	if equipment.comprehend_languages(inventory):
		return true
	return language in known_languages()


## Hat of Disguise replaces the visible name for everyone, including the wearer's
## combat log. Appearance and recognition checks are not modelled.
func get_display_name() -> String:
	if equipment.disguise_self(inventory):
		return "Неизвестный"
	return super.get_display_name()


func _tick_sight(delta: float) -> void:
	if x_ray_time > 0.0:
		x_ray_time = maxf(0.0, x_ray_time - delta)
	if reveal_invisible_time > 0.0:
		reveal_invisible_time = maxf(0.0, reveal_invisible_time - delta)
	if far_sight_time > 0.0:
		far_sight_time = maxf(0.0, far_sight_time - delta)
		if far_sight_time <= 0.0:
			far_sight_bonus_ft = 0
	if ethereal_time > 0.0:
		ethereal_time = maxf(0.0, ethereal_time - delta)


func _swim_speed_units() -> float:
	return float(swim_speed_ft()) * 0.2


## Shift dives, Space surfaces, otherwise the body drifts to the floating depth
## and stays there. Works without control too: a waiting hero does not sink.
func _swim_vertical_speed(surface: float, speed: float, can_move: bool) -> float:
	var rise := SWIM_BUOYANCY
	if can_move:
		if Input.is_action_pressed("jump"):
			rise = speed
		elif Input.is_key_pressed(KEY_SHIFT):
			return -speed
	var to_float := surface - SWIM_FLOAT_DEPTH - global_position.y
	return clampf(to_float * 6.0, -rise, rise)


## Without a swim speed every foot costs an extra foot of movement. Vertical
## distance counts only when the player asked for it, not while drifting up.
func _swim_movement_cost(from: Vector3) -> float:
	var distance := _flat_distance_to(from)
	if Input.is_action_pressed("jump") or Input.is_key_pressed(KEY_SHIFT):
		distance = global_position.distance_to(from)
	return distance * maxf(1.0, float(speed_ft) / float(swim_speed_ft()))


func _is_head_under(water: Node) -> bool:
	return water != null \
		and global_position.y + SWIM_HEAD_HEIGHT < float(water.call("surface_y"))


## Without a climb speed anybody climbs at half speed (D&D 2024: every foot of
## climbing costs one extra foot). Items and potions replace that limit.
func _climb_speed_units() -> float:
	return maxf(float(climb_speed_ft()) * 0.2, _effective_move_speed() * 0.5)


func _update_breath(delta: float, submerged: bool) -> void:
	if not submerged or has_water_breathing():
		_breath_left = BREATH_SECONDS
		_drown_timer = 0.0
		return
	_breath_left = maxf(0.0, _breath_left - delta)
	if _breath_left > 0.0:
		return
	_drown_timer -= delta
	if _drown_timer <= 0.0:
		_drown_timer = DROWN_INTERVAL
		_request_drowning_damage()


func _request_drowning_damage() -> void:
	if _is_server_context():
		_apply_drowning_damage()
	elif multiplayer.has_multiplayer_peer():
		_drowning_damage_request.rpc_id(1)


@rpc("any_peer", "reliable")
func _drowning_damage_request() -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	_apply_drowning_damage()


func _apply_drowning_damage() -> void:
	if not _is_server_context() or not is_alive:
		return
	if not _is_head_under(body_water()):
		return
	if has_water_breathing():
		return
	var damage := modify_incoming_damage(_rng.randi_range(1, 6))
	receive_damage.rpc(damage)
	_notify_attacker("Утопление: %d урона." % damage, false)


## Gaseous Form grants flight for its duration without touching the potion
## flight timer, so effects cannot cancel each other by accident.
func is_flying() -> bool:
	if super.is_flying():
		return true
	var profile := transformation_profile()
	return profile != null and profile.fly_speed_ft > 0


## Gaseous Form and other transformation profiles can raise the effective fly
## speed without setting the timed `fly_speed_ft` status field.
func flight_speed_ft() -> int:
	var profile := transformation_profile()
	if profile != null and profile.fly_speed_ft > 0:
		return profile.fly_speed_ft
	return super.flight_speed_ft()


@rpc("any_peer", "call_local", "unreliable")
func play_ability(ability_id: StringName) -> void:
	if not _rpc_from_server() or not is_alive:
		return
	var ability := abilities.find(ability_id)
	if ability == null:
		return
	acted.emit(&"cast", Vector3.INF)


func _on_ability_state_changed() -> void:
	abilities_changed.emit()


func _on_ability_buff_expired(ability: AbilityData) -> void:
	if not _is_server_context():
		return
	_broadcast_ability_state()
	_notify_attacker("«%s» закончилась." % ability.display_name, false)


# --- equipment --------------------------------------------------------------

## Called by the inventory UI. NONE means "pick the first free allowed slot".
func request_equip(uid: int) -> void:
	request_equip_slot(uid, ItemTypes.Slot.NONE)


func request_equip_slot(uid: int, slot: int) -> void:
	if not _is_authority() or not is_alive:
		return
	if multiplayer.is_server():
		_request_equip_item(uid, slot)
	else:
		_request_equip_item.rpc_id(1, uid, slot)


@rpc("any_peer", "reliable")
func _request_equip_item(uid: int, slot: int) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return

	var instance := inventory.find_uid(uid)
	if instance == null:
		_send_equipment_error(&"not_owned")
		return
	var definition := ItemDatabase.find(instance.def_id)
	if definition == null:
		_send_equipment_error(&"not_owned")
		return
	var allowed: Array[int] = []
	allowed.assign(definition.equip_slots)
	if allowed.is_empty():
		_send_equipment_error(&"wrong_slot")
		return
	if slot == ItemTypes.Slot.NONE:
		if definition.weapon != null and ItemTypes.Slot.MAIN_HAND in allowed:
			slot = ItemTypes.Slot.MAIN_HAND
		else:
			slot = equipment.first_free_slot(allowed)
	if slot == ItemTypes.Slot.NONE:
		slot = allowed[0]

	var result := equipment.equip(instance, slot, inventory, _equipment_context(), true)
	if not bool(result.get("ok", false)):
		_send_equipment_error(StringName(str(result.get("reason", &"wrong_slot"))))
		return

	_refresh_equipment_cache()
	_recalculate_armor_class()
	equipment_changed.emit()
	_equipment_sync.rpc(_equipment_payload())


func request_unequip(slot: int) -> void:
	if not _is_authority() or not is_alive:
		return
	if multiplayer.is_server():
		_request_unequip_item(slot)
	else:
		_request_unequip_item.rpc_id(1, slot)


@rpc("any_peer", "reliable")
func _request_unequip_item(slot: int) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	equipment.unequip(slot)
	_refresh_equipment_cache()
	_recalculate_armor_class()
	equipment_changed.emit()
	_equipment_sync.rpc(_equipment_payload())


@rpc("any_peer", "call_local", "reliable")
func _equipment_sync(data: Dictionary) -> void:
	if not _rpc_from_server():
		return
	_apply_equipment_payload(data)


@rpc("any_peer", "reliable")
func _equipment_error(reason: StringName) -> void:
	if not _rpc_from_server():
		return
	equipment_error.emit(EquipmentState.reason_text(reason))


func get_equipped_uid(slot: int) -> int:
	return equipment.equipped_uid(slot)


func get_equipped_id(slot: int) -> StringName:
	match slot:
		ItemTypes.Slot.HEAD: return head_id
		ItemTypes.Slot.CLOAK: return cloak_id
		ItemTypes.Slot.ARMOR: return armor_id
		ItemTypes.Slot.GLOVES: return gloves_id
		ItemTypes.Slot.BOOTS: return boots_id
		ItemTypes.Slot.NECKLACE: return necklace_id
		ItemTypes.Slot.RING_1: return ring1_id
		ItemTypes.Slot.RING_2: return ring2_id
		ItemTypes.Slot.CLOTHING: return clothing_id
		ItemTypes.Slot.BELT: return belt_id
		ItemTypes.Slot.MAIN_HAND: return weapon_id
		ItemTypes.Slot.OFF_HAND: return off_hand_id
		_: return &""


func is_item_equipped(item_id: StringName) -> bool:
	if item_id == &"":
		return false
	for slot in ItemCatalog.EQUIPMENT_SLOT_ORDER:
		if get_equipped_id(slot) == item_id:
			return true
	return false


func is_uid_equipped(uid: int) -> bool:
	return equipment.is_uid_equipped(uid)


func _refresh_equipment_cache() -> void:
	head_id = equipment.equipped_def_id(ItemTypes.Slot.HEAD, inventory)
	cloak_id = equipment.equipped_def_id(ItemTypes.Slot.CLOAK, inventory)
	armor_id = equipment.equipped_def_id(ItemTypes.Slot.ARMOR, inventory)
	gloves_id = equipment.equipped_def_id(ItemTypes.Slot.GLOVES, inventory)
	boots_id = equipment.equipped_def_id(ItemTypes.Slot.BOOTS, inventory)
	necklace_id = equipment.equipped_def_id(ItemTypes.Slot.NECKLACE, inventory)
	ring1_id = equipment.equipped_def_id(ItemTypes.Slot.RING_1, inventory)
	ring2_id = equipment.equipped_def_id(ItemTypes.Slot.RING_2, inventory)
	clothing_id = equipment.equipped_def_id(ItemTypes.Slot.CLOTHING, inventory)
	belt_id = equipment.equipped_def_id(ItemTypes.Slot.BELT, inventory)
	weapon_id = equipment.equipped_def_id(ItemTypes.Slot.MAIN_HAND, inventory)
	if weapon_id == &"":
		weapon_id = &"unarmed"
	weapon = WeaponTable.get_weapon(weapon_id)
	off_hand_id = equipment.equipped_def_id(ItemTypes.Slot.OFF_HAND, inventory)
	off_hand_weapon = WeaponTable.get_weapon(off_hand_id) \
		if WeaponTable.has_weapon(off_hand_id) else {}
	passive_perception = _base_passive_perception \
		+ equipment.total_bonus(&"passive_perception", inventory, _equipment_context())


func _equipment_context() -> Dictionary:
	var strength := int(ability_scores.get("strength", ability_scores.get(&"strength", 10)))
	return {
		"weapon_training": weapon_training,
		"armor_training": armor_training,
		"strength": strength,
		"class_id": StringName(str(character.get("class", ""))),
		"species_id": StringName(str(character.get("species", ""))),
		"level": level,
		"alignment": StringName(str(character.get("alignment", ""))),
	}


func carrying_capacity() -> float:
	var strength := int(ability_scores.get("strength", ability_scores.get(&"strength", 10)))
	return maxf(0.0, float(strength) * 15.0)


func current_weight() -> float:
	return inventory.total_weight()


func _recalculate_capacity() -> void:
	var new_capacity := Inventory.MAX_SLOTS + inventory.container_bonus()
	if inventory.capacity != new_capacity:
		inventory.capacity = new_capacity
		inventory.changed.emit()


func can_carry_instance(instance: ItemInstance) -> bool:
	if instance == null:
		return false
	return inventory.total_weight() + instance.total_weight() <= carrying_capacity() + 0.001


func _send_equipment_error(reason: StringName) -> void:
	var target := get_multiplayer_authority()
	if multiplayer.is_server() and multiplayer.get_unique_id() == target:
		equipment_error.emit(EquipmentState.reason_text(reason))
	else:
		_equipment_error.rpc_id(target, reason)


func _equipment_payload() -> Dictionary:
	return equipment.to_payload()


func _apply_equipment_payload(data: Dictionary) -> void:
	equipment.apply_payload(data, inventory)
	_refresh_equipment_cache()
	_recalculate_armor_class()
	equipment_changed.emit()


## After a deposit/pickup, clear equipment that is no longer in the backpack.
## No automatic replacement: equipping is manual.
func _revalidate_equipment() -> void:
	if equipment.revalidate(inventory):
		_refresh_equipment_cache()
		_recalculate_armor_class()
		equipment_changed.emit()
		if _is_server_context() and multiplayer.has_multiplayer_peer() \
				and not multiplayer.get_peers().is_empty():
			_equipment_sync.rpc(_equipment_payload())


# --- rest -------------------------------------------------------------------

func request_rest(kind: int) -> void:
	if not _is_authority() or not is_alive:
		return
	if multiplayer.is_server():
		_request_rest(kind)
	else:
		_request_rest.rpc_id(1, kind)


@rpc("any_peer", "reliable")
func _request_rest(kind: int) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	var check := can_start_rest(kind)
	if not bool(check.get("ok", false)):
		_send_rest_error(StringName(str(check.get("reason", &"already_resting"))))
		return
	var now := Time.get_ticks_msec()
	if not rest.start(kind, now):
		_send_rest_error(&"already_resting")
		return
	_rest_start_position = global_position
	_broadcast_rest()


func request_cancel_rest() -> void:
	if not _is_authority() or not is_alive:
		return
	if multiplayer.is_server():
		_request_cancel_rest()
	else:
		_request_cancel_rest.rpc_id(1)


@rpc("any_peer", "reliable")
func _request_cancel_rest() -> void:
	if not multiplayer.is_server():
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	if rest.is_resting():
		rest.cancel()
		_broadcast_rest()


func request_attune(uid: int) -> void:
	if not _is_authority() or not is_alive:
		return
	if multiplayer.is_server():
		_request_attune(uid)
	else:
		_request_attune.rpc_id(1, uid)


@rpc("any_peer", "reliable")
func _request_attune(uid: int) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	var check := can_attune(uid)
	if not bool(check.get("ok", false)):
		_send_rest_error(StringName(str(check.get("reason", &"not_short_rest"))))
		return
	rest.queue_attunement(uid)
	_broadcast_rest()


func can_start_rest(kind: int) -> Dictionary:
	if not is_alive:
		return _rest_result(false, &"dead")
	if is_dying() or is_stable():
		return _rest_result(false, &"dying")
	if rest.is_resting():
		return _rest_result(false, &"already_resting")
	if in_combat:
		return _rest_result(false, &"in_combat")
	if find_nearest_hostile(12.0) != null:
		return _rest_result(false, &"enemies_near")
	if kind == RestController.State.LONG:
		if rest.long_rest_used:
			return _rest_result(false, &"long_used")
		if not _in_camp():
			return _rest_result(false, &"not_in_camp")
		if food_days <= 0:
			return _rest_result(false, &"no_food")
	elif kind != RestController.State.SHORT:
		return _rest_result(false, &"already_resting")
	return _rest_result(true, &"")


func can_attune(uid: int) -> Dictionary:
	if rest.state != RestController.State.SHORT:
		return _rest_result(false, &"not_short_rest")
	var instance := inventory.find_uid(uid)
	if instance == null:
		return _rest_result(false, &"not_owned")
	if equipment.is_attuned(uid) or uid in rest.pending_attunements:
		return _rest_result(false, &"already_attuned")
	if equipment.attuned.size() + rest.pending_attunements.size() >= EquipmentState.MAX_ATTUNED:
		return _rest_result(false, &"attunement_full")
	for pending_uid in rest.pending_attunements:
		var other := inventory.find_uid(int(pending_uid))
		if other != null and other.def_id == instance.def_id:
			return _rest_result(false, &"already_attuned")
	if not equipment.can_attune(instance, inventory):
		return _rest_result(false, &"not_attunable")
	return _rest_result(true, &"")


func is_resting() -> bool:
	return rest.is_resting()


func rest_remaining_seconds() -> float:
	return rest.remaining_seconds(Time.get_ticks_msec())


func rest_duration_seconds() -> float:
	return RestController.duration_seconds(rest.state)


func long_rest_used() -> bool:
	return rest.long_rest_used


func is_attuned(uid: int) -> bool:
	return equipment.is_attuned(uid)


func is_attunable(uid: int) -> bool:
	var instance := inventory.find_uid(uid)
	if instance == null:
		return false
	var definition := ItemDatabase.find(instance.def_id)
	return definition != null and definition.magic != null \
		and definition.magic.requires_attunement


func is_attunement_pending(uid: int) -> bool:
	return uid in rest.pending_attunements


func _tick_rest() -> void:
	if not rest.is_resting():
		return
	if in_combat:
		_cancel_rest(&"in_combat")
		return
	if _flat_distance_to(_rest_start_position) > 0.5:
		_cancel_rest(&"moved")
		return
	var completed := rest.tick(Time.get_ticks_msec())
	if completed != RestController.State.NONE:
		_complete_rest(completed)


func _complete_rest(kind: int) -> void:
	if kind == RestController.State.SHORT:
		_apply_pending_attunements()
		abilities.restore_short_rest(Learning.class_id_of(character) == &"warlock")
		_restore_item_charges(true)
		_notify_attacker("Короткий отдых завершён.", true)
	else:
		if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
			receive_heal.rpc(max_hp)
		else:
			heal(max_hp)
		clear_statuses()
		clear_invisibility()
		clear_flight()
		clear_poisoned()
		clear_restrained()
		clear_paralyzed()
		clear_stunned()
		clear_temp_hp()
		clear_invulnerability()
		clear_haste()
		clear_strength_override()
		_despawn_summons()
		TransformationService.remove(self)
		abilities.reset_uses()
		_restore_item_charges(false)
		broadcast_status()
		food_days = maxi(0, food_days - 1)
		_notify_attacker("Длинный отдых завершён.", true)
	rest.clear_pending()
	_broadcast_ability_state()
	_broadcast_rest()


## Rod of Security: a safe demiplane counts as a long rest. In this prototype
## there is no separate scene, food is not consumed and the normal "one long
## rest" flag is untouched; all long-rest recovery still applies.
func apply_shelter_rest() -> Dictionary:
	if in_combat:
		return {"ok": false, "text": "Убежище нельзя открыть в бою."}
	if is_dying() or is_stable():
		return {"ok": false, "text": "Персонаж без сознания не может открыть убежище."}
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		receive_heal.rpc(max_hp)
	else:
		heal(max_hp)
	clear_statuses()
	clear_invisibility()
	clear_flight()
	clear_poisoned()
	clear_restrained()
	clear_paralyzed()
	clear_stunned()
	clear_temp_hp()
	clear_invulnerability()
	clear_haste()
	clear_strength_override()
	_despawn_summons()
	TransformationService.remove(self)
	abilities.reset_uses()
	_restore_item_charges(false)
	broadcast_status()
	_broadcast_ability_state()
	_broadcast_inventory()
	return {"ok": true, "text": "отдых в демиплане восстановил силы"}


func _cancel_rest(reason: StringName) -> void:
	if not rest.is_resting():
		return
	rest.cancel()
	_broadcast_rest()
	_send_rest_error(reason)


func _apply_pending_attunements() -> void:
	var applied := false
	for uid in rest.pending_attunements:
		var instance := inventory.find_uid(int(uid))
		if instance != null and equipment.attune(instance, inventory):
			applied = true
	if applied:
		_refresh_equipment_cache()
		_recalculate_armor_class()
		equipment_changed.emit()
		_equipment_sync.rpc(_equipment_payload())


func _restore_item_charges(short_rest: bool) -> void:
	var changed := false
	for instance in inventory.slots:
		var definition := ItemDatabase.find(instance.def_id)
		if definition == null or definition.magic == null:
			continue
		var maximum := definition.magic.charges_max
		if maximum <= 0 or instance.charges >= maximum:
			continue
		var should_restore := false
		if short_rest:
			should_restore = definition.magic.recharge == ItemTypes.Recharge.SHORT_REST
		else:
			should_restore = definition.magic.recharge == ItemTypes.Recharge.DAWN \
				or definition.magic.recharge == ItemTypes.Recharge.LONG_REST
		if should_restore:
			instance.charges = maximum
			changed = true
	if changed:
		_broadcast_inventory()


func _in_camp() -> bool:
	var scene := get_tree().current_scene
	if scene == null or not scene.has_method("is_in_camp"):
		scene = null
		var current: Node = get_parent()
		while current != null:
			if current.has_method("is_in_camp"):
				scene = current
				break
			current = current.get_parent()
	if scene != null:
		return bool(scene.is_in_camp(global_position))
	return false


func _broadcast_rest() -> void:
	if multiplayer.has_multiplayer_peer():
		_rest_sync.rpc(rest.to_payload(Time.get_ticks_msec()))
	else:
		rest_changed.emit()


@rpc("any_peer", "call_local", "reliable")
func _rest_sync(data: Dictionary) -> void:
	if not _rpc_from_server():
		return
	rest.apply_payload(data, Time.get_ticks_msec())
	rest_changed.emit()


@rpc("any_peer", "reliable")
func _rest_error(reason: StringName) -> void:
	if not _rpc_from_server():
		return
	rest_error.emit(RestController.reason_text(reason))


func _send_rest_error(reason: StringName) -> void:
	var target := get_multiplayer_authority()
	if multiplayer.is_server() and multiplayer.get_unique_id() == target:
		rest_error.emit(RestController.reason_text(reason))
	else:
		_rest_error.rpc_id(target, reason)


func _rest_result(ok: bool, reason: StringName) -> Dictionary:
	return {"ok": ok, "reason": reason}


func _on_damaged(amount: int) -> void:
	if not _is_server_context():
		return
	_cancel_rest(&"damaged")
	if not abilities.is_concentrating():
		return
	var dc := maxi(10, amount / 2)
	var save := roll_saving_throw(&"constitution", dc, _rng)
	if bool(save.get("success", false)):
		return
	var broken := abilities.concentration_id()
	abilities.break_concentration()
	_broadcast_ability_state()
	var spell := SpellCatalog.find(broken)
	_notify_attacker("Концентрация «%s» нарушена уроном." % (
		spell.display_name if spell != null else String(broken)
	), false)


# --- inventory sync ---------------------------------------------------------


## Server -> everyone: replaces the runtime inventory after a pickup/transfer.
@rpc("any_peer", "call_local", "reliable")
func _inventory_sync(data: Dictionary) -> void:
	if not _rpc_from_server():
		return
	inventory.apply_payload(data)
	_recalculate_capacity()
	_revalidate_equipment()
	_recalculate_armor_class()


## Server-only helpers used by pickups and containers.
func server_add_instance(instance: ItemInstance, equip := false) -> int:
	if not _is_server_context() or instance == null:
		return instance.quantity if instance != null else 0
	if not can_carry_instance(instance):
		_notify_attacker("Слишком тяжело: «%s»." % instance.display_name(), false)
		return instance.quantity
	var original := instance.quantity
	var equip_uid := instance.uid
	if equip and instance.stack_limit() > 1:
		# Inventory fills an existing compatible stack before opening a slot.
		for stack in inventory.slots:
			if stack.can_stack_with(instance) and stack.quantity < stack.stack_limit():
				equip_uid = stack.uid
				break
	var leftover := inventory.add_instance(instance)
	if leftover < original:
		_recalculate_capacity()
		_broadcast_inventory()
		if equip and ItemCatalog.is_equipment(instance.def_id):
			_request_equip_item(equip_uid, ItemTypes.Slot.NONE)
	return leftover


func server_take_uid(uid: int, quantity: int) -> ItemInstance:
	if not _is_server_context():
		return null
	var taken := inventory.take_uid(uid, quantity)
	if taken != null:
		_recalculate_capacity()
		_revalidate_equipment()
		_broadcast_inventory()
	return taken


func server_remove_uid(uid: int, quantity: int) -> int:
	var taken := server_take_uid(uid, quantity)
	return taken.quantity if taken != null else 0


func server_add_item(item_id: StringName, display_name: String, quantity: int) -> int:
	if not _is_server_context():
		return quantity
	var definition := ItemDatabase.find(item_id)
	var instance: ItemInstance
	if definition != null:
		instance = ItemInstance.create(definition, quantity)
	else:
		instance = ItemInstance.from_legacy(item_id, display_name, quantity)
	return server_add_instance(instance)


func server_remove_item(item_id: StringName, quantity: int) -> int:
	if not _is_server_context():
		return 0
	var removed := inventory.remove_item(item_id, quantity)
	if removed > 0:
		_recalculate_capacity()
		_revalidate_equipment()
		_broadcast_inventory()
	return removed


func server_adjust_balance(delta: int) -> int:
	if not _is_server_context():
		return inventory.balance_cp
	inventory.balance_cp = maxi(0, inventory.balance_cp + delta)
	_broadcast_inventory()
	return inventory.balance_cp


# --- durability & repair ------------------------------------------------------

## Server-only wear. Returns true when durability changed.
func server_wear_uid(uid: int, amount: int) -> bool:
	if not _is_server_context() or amount <= 0:
		return false
	var instance := inventory.find_uid(uid)
	if instance == null or instance.durability_max() <= 0:
		return false
	var before := instance.durability
	instance.set_durability(instance.durability - amount)
	if instance.durability == before:
		return false
	_revalidate_equipment()
	_recalculate_armor_class()
	_broadcast_inventory()
	return true


func _wear_equipped_weapon(amount: int) -> void:
	var uid := equipment.equipped_uid(ItemTypes.Slot.MAIN_HAND)
	if uid > 0:
		server_wear_uid(uid, amount)


func server_wear_armor(amount: int) -> void:
	var uid := equipment.equipped_uid(ItemTypes.Slot.ARMOR)
	if uid == 0:
		uid = equipment.equipped_uid(ItemTypes.Slot.OFF_HAND)
	if uid <= 0:
		return
	var instance := inventory.find_uid(uid)
	if instance == null:
		return
	var definition := ItemDatabase.find(instance.def_id)
	if definition != null and definition.armor != null:
		server_wear_uid(uid, amount)


func request_repair(uid: int) -> void:
	if not _is_authority() or not is_alive:
		return
	if multiplayer.is_server():
		_request_repair(uid)
	else:
		_request_repair.rpc_id(1, uid)


@rpc("any_peer", "reliable")
func _request_repair(uid: int) -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	var check := can_repair(uid)
	if not bool(check.get("ok", false)):
		_notify_attacker(ItemTypes.repair_reason_text(StringName(str(check["reason"]))), false)
		return
	var instance := inventory.find_uid(uid)
	var definition := ItemDatabase.find(instance.def_id)
	var requirements := _repair_requirements(definition)
	var material := StringName(str(requirements.get("material", "")))
	if material != &"":
		inventory.remove_item(material, 1)
	instance.set_durability(instance.durability_max())
	_revalidate_equipment()
	_recalculate_armor_class()
	equipment_changed.emit()
	_broadcast_inventory()
	_notify_attacker("«%s» починен." % definition.display_name, true)


func can_repair(uid: int) -> Dictionary:
	if not is_alive:
		return _repair_result(false, &"dead")
	if in_combat:
		return _repair_result(false, &"in_combat")
	var instance := inventory.find_uid(uid)
	if instance == null:
		return _repair_result(false, &"not_owned")
	var definition := ItemDatabase.find(instance.def_id)
	if definition == null or definition.durability_max <= 0:
		return _repair_result(false, &"not_repairable")
	if instance.durability >= definition.durability_max:
		return _repair_result(false, &"already_full")
	var requirements := _repair_requirements(definition)
	if requirements.is_empty():
		return _repair_result(false, &"not_repairable")
	if not inventory.has_item(StringName(str(requirements.get("tool", "")))):
		return _repair_result(false, &"no_tool")
	var material := StringName(str(requirements.get("material", "")))
	if material != &"" and not inventory.has_item(material):
		return _repair_result(false, &"no_material")
	return _repair_result(true, &"")


func _repair_requirements(definition: ItemDefinition) -> Dictionary:
	if definition == null:
		return {}
	if definition.category == ItemTypes.Category.WEAPON:
		return {"tool": &"smiths_tools", "material": &"iron_ingot"}
	if definition.category == ItemTypes.Category.ARMOR:
		if definition.subcategory == &"light":
			return {"tool": &"leatherworkers_tools", "material": &"linen"}
		return {"tool": &"smiths_tools", "material": &"iron_ingot"}
	return {}


func _repair_result(ok: bool, reason: StringName) -> Dictionary:
	return {"ok": ok, "reason": reason}


func _broadcast_inventory() -> void:
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		_inventory_sync.rpc(inventory.to_payload())


# --- persistence -------------------------------------------------------------

func _tick_persistence(delta: float) -> void:
	if not InventoryPersistence.enabled:
		return
	_persist_timer += delta
	if _persist_timer >= 5.0:
		_persist_timer = 0.0
		_save_inventory_state()


func _save_inventory_state() -> void:
	# Checked against the role at spawn: a client that lost its connection looks
	# like a server and would overwrite its own files with other players' gear.
	if not _spawned_on_server or not InventoryPersistence.enabled:
		return
	if nickname.strip_edges().is_empty():
		return
	InventoryPersistence.save(
		InventoryPersistence.path_for(nickname),
		nickname,
		inventory,
		equipment
	)


func _sync_persisted_state() -> void:
	await get_tree().create_timer(1.0).timeout
	if not _is_server_context():
		return
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		_inventory_sync.rpc(inventory.to_payload())
		_equipment_sync.rpc(_equipment_payload())


func _exit_tree() -> void:
	_save_inventory_state()


# --- combat -----------------------------------------------------------------

## Out-of-combat F attack. It only starts the encounter; the actual strike
## happens on the player's turn through CombatManager. A training dummy is hit
## at once, without a fight.
@rpc("any_peer", "reliable")
func request_attack() -> void:
	if not multiplayer.is_server() or not is_alive:
		return
	var sender := multiplayer.get_remote_sender_id()
	if sender != 0 and sender != get_multiplayer_authority():
		return
	if not can_attack_now():
		_notify_attacker("В этой форме нельзя атаковать.", false)
		return
	_cancel_rest(&"action")
	if in_combat:
		return
	var target := _find_target()
	if target != null and target.practice_target:
		practice_attack(target)
		return
	var manager = get_combat_manager()
	if manager != null and manager.active:
		return
	if target == null:
		_notify_attacker(_no_target_text(), false)
		return
	if manager != null and is_ranged_mode(attack_mode_for(target)):
		manager.request_attack(str(name), str(target.name))
	elif manager != null:
		if not manager.start_combat(self, target):
			_notify_attacker("Не удалось начать бой.", false)
	else:
		perform_attack(target)


## Server-only: one real-time attack on a training dummy, outside any fight.
func practice_attack(target: Creature) -> void:
	if not _is_server_context() or in_combat or is_incapacitated() \
			or is_dying() or is_stable():
		return
	if Time.get_ticks_msec() - _last_attack_ms < ATTACK_COOLDOWN_MS:
		return
	_cancel_rest(&"action")
	perform_attack(target, true)


## Server-side attack resolution. CombatManager validates the turn and action;
## this method handles the roll, Action Surge, Smite, Rage and damage.
## Everything is rolled now; with `deferred` the damage and text of a ranged
## attack land when the projectile arrives (see ShotResolver).
func perform_attack(target: Creature, deferred: bool = false) -> void:
	if not _is_server_context() or not is_alive or target == null or not target.is_alive:
		return
	if not can_attack_now():
		_notify_attacker("В этой форме нельзя атаковать.", false)
		return
	var problem := attack_problem(target)
	if not problem.is_empty():
		_notify_attacker(problem, false)
		return
	var beast := polymorph_beast()
	if is_invisible() and invisible_break_on_attack:
		break_invisibility()
	var mode := attack_mode_for(target)
	var attack_ranged := mode != &"melee"
	_prepare_oath_attack(target)
	if not _spend_attack_ammunition(mode, target):
		return
	# Action Surge: the next attack is free within the action economy.
	var free_attack := abilities.has_extra_attack() and beast == null
	_last_attack_ms = Time.get_ticks_msec()
	if not attack_ranged:
		play_swing.rpc(target.global_position)

	if free_attack:
		abilities.consume_extra_attack()
		_broadcast_ability_state()
	var prefix := "Всплеск действий · " if free_attack else ""

	var melee := not attack_ranged
	var target_ac := target.armor_class_against(attack_ranged) \
		+ (VisibilityService.cover_from(self, target) \
			if attack_ranged and not _is_oath_sworn(target) else 0)
	var natural := _roll_attack_d20(target, mode == &"long")
	if natural == 1 and beast == null:
		_wear_equipped_weapon(1)
	var total := natural + attack_bonus()
	var hit: bool = natural != 1 and (natural == 20 or total >= target_ac)

	var flight := _launch_shot(target, hit) if attack_ranged else 0.0
	if not deferred:
		flight = 0.0

	if not hit:
		var range_note := " (дальняя дистанция)" if mode == &"long" else ""
		_consume_thrown_weapon(mode)
		_resolve_impact(flight, target, {"text": "%sПромах по «%s»: %d против КД %d%s." % [
			prefix, target.get_display_name(), total, target_ac, range_note,
		]})
		return

	var critical := natural == 20
	# A paralyzed target is automatically critically hit by melee attacks.
	if melee and target.is_paralyzed():
		critical = true
	# Adamantine armor and similar effects turn the critical into a normal hit.
	if critical and target.is_crit_immune():
		critical = false
	# Smite is declared before the hit roll but only spends its slot on a hit.
	var smite_damage := 0
	if beast == null and melee and abilities.has_smite():
		var smite := abilities.consume_smite(critical)
		if bool(smite.get("ok", false)):
			smite_damage = int(smite.get("damage", 0))
			_broadcast_ability_state()

	var damage := roll_damage(critical)
	# Rage adds melee damage; resistance halves the final number on the target.
	if beast == null and melee:
		damage += abilities.damage_bonus()
	damage += smite_damage
	var damage_type := beast.damage_type if beast != null \
		else StringName(str(weapon.get("damage_type", "")))
	damage = target.modify_incoming_damage(damage, damage_type, attack_ranged)
	var extra_notes := PackedStringArray()
	# Effects [id, damage type] shown when the blow lands.
	var hit_fx: Array = []
	if smite_damage > 0:
		hit_fx.append([&"smite_hit", &"radiant"])
	elif critical:
		hit_fx.append([&"critical", &""])
	if beast == null:
		var oath_damage := _oathbow_bonus_damage(target)
		if oath_damage > 0:
			damage += oath_damage
			extra_notes.append("клятва +%d" % oath_damage)
		var slaying := _slaying_bonus_damage(target)
		var slaying_damage := int(slaying.get("damage", 0))
		if slaying_damage > 0:
			damage += slaying_damage
			extra_notes.append(str(slaying.get("note", "")))
		elif not str(slaying.get("note", "")).is_empty():
			extra_notes.append(str(slaying.get("note", "")))
		var bonus_damage := weapon_bonus_damage(target, critical)
		if bonus_damage > 0:
			bonus_damage = target.modify_incoming_damage(
				bonus_damage, weapon_bonus_damage_type(), attack_ranged
			)
			damage += bonus_damage
			hit_fx.append([&"magic_hit", weapon_bonus_damage_type()])
	# Charged weapon properties (Staff of Striking/Withering, Sword of Life
	# Stealing/Sharpness) add damage and may apply self-buffs such as temp HP.
	var on_hit := _apply_weapon_on_hit(
		target, natural == 20 and not target.is_crit_immune(), critical, attack_ranged
	)
	damage += int(on_hit.get("damage", 0))
	var smite_note := " (кара +%d)" % smite_damage if smite_damage > 0 else ""
	var extra_note := ""
	if not extra_notes.is_empty():
		extra_note = " (%s)" % ", ".join(extra_notes)
	var on_hit_note := str(on_hit.get("note", ""))
	if on_hit_note.is_empty():
		on_hit_note = "."
	_consume_thrown_weapon(mode)
	var text := "%s%s «%s»: %d урона%s%s%s" % [
		prefix,
		"Критическое попадание по" if critical else "Попадание по",
		target.get_display_name(),
		damage,
		smite_note,
		extra_note,
		on_hit_note,
	]
	_resolve_impact(flight, target, {
		"text": text,
		"damage": damage,
		"damage_type": damage_type,
		"critical": critical,
		"fx": hit_fx,
	})


# --- ranged attacks ----------------------------------------------------------

func is_ranged_mode(mode: StringName) -> bool:
	return mode == &"ranged" or mode == &"long" or mode == &"thrown"


## True while the held weapon can shoot or be thrown.
func has_ranged_attack() -> bool:
	return polymorph_beast() == null \
		and (bool(weapon.get("ranged", false)) or bool(weapon.get("thrown", false)))


func _ammunition_id() -> StringName:
	if not bool(weapon.get("ranged", false)) or not bool(weapon.get("ammunition", false)):
		return &""
	return StringName(str(weapon.get("ammunition_id", "")))


func _has_ammunition(target: Creature = null) -> bool:
	var ammo_id := _ammunition_id()
	return ammo_id == &"" or inventory.get_item_count(ammo_id) > 0 \
		or _find_slaying_ammo(target) != null


func _ammunition_name() -> String:
	var definition := ItemDatabase.find(_ammunition_id())
	return definition.display_name if definition != null else String(_ammunition_id())


func _no_ammunition_text() -> String:
	return "Нет боеприпасов: «%s»." % _ammunition_name()


## Why the held weapon cannot attack this target, or "" when it can.
func attack_problem(target: Creature) -> String:
	var mode := attack_mode_for(target)
	if mode == &"out":
		if target == null:
			return "Нужно выбрать цель."
		return "Цель вне дистанции атаки: до неё %d фт, оружие достаёт на %d фт." % [
			units_to_feet(shot_distance_to(target)),
			units_to_feet(_attack_reach_units()),
		]
	if mode == &"melee":
		return ""
	if not _has_ammunition(target):
		return _no_ammunition_text()
	if not VisibilityService.has_clear_shot(self, target):
		return "Нет линии выстрела: цель за укрытием."
	return ""


## A fight may be opened by walking up to a near enemy, so only a target beyond
## `near_units` is refused for distance.
func opening_attack_problem(target: Creature, near_units: float) -> String:
	if attack_mode_for(target) == &"out" and target != null \
			and _flat_distance_to(target.global_position) <= near_units:
		return ""
	return attack_problem(target)


func max_attack_range_units() -> float:
	if polymorph_beast() == null and not _has_ammunition():
		return float(WeaponTable.UNARMED["range"])
	return _attack_reach_units() + 0.2


## Nearest enemy the hero sees and can hit; F must not pick one behind a wall.
func _find_ranged_target() -> Creature:
	var sight := get_tree().get_first_node_in_group("visibility_service") as VisibilityService
	var best: Creature = null
	var best_distance := INF
	for creature in find_hostiles_in_range(_attack_reach_units()):
		var distance := _flat_distance_to(creature.global_position)
		if distance >= best_distance or not can_reach(creature) \
				or not VisibilityService.has_clear_shot(self, creature):
			continue
		if sight != null and not sight.can_see(self, creature):
			continue
		best = creature
		best_distance = distance
	return best


func _no_target_text() -> String:
	if not has_ranged_attack():
		return "В радиусе атаки никого нет."
	if not _has_ammunition():
		return _no_ammunition_text()
	return "Не видно врагов в пределах %d фт." % units_to_feet(_attack_reach_units())


## One line for the aiming label: ranges in feet and ammunition left.
func ranged_weapon_text() -> String:
	var text := "%s: до %d фт, с помехой до %d фт" % [
		str(weapon.get("name", "")),
		units_to_feet(float(weapon.get("range_normal", 0.0))),
		units_to_feet(float(weapon.get("range_long", 0.0))),
	]
	if _ammunition_id() != &"":
		text += "\n%s: %d" % [_ammunition_name(), inventory.get_item_count(_ammunition_id())]
	return text


## Shows the projectile on every peer; returns the seconds until it arrives.
func _launch_shot(target: Creature, hit: bool) -> float:
	var shot := ArrowProjectile.plan(self, target, hit)
	var kind := ArrowProjectile.kind_for(
		str(weapon.get("ammunition_id", "")), str(weapon.get("id", ""))
	)
	play_shot.rpc(
		shot["from"], shot["to"], target.global_position, float(shot["seconds"]), kind, not hit
	)
	return float(shot["impact"])


@rpc("any_peer", "call_local", "reliable")
func play_shot(
	from: Vector3, to: Vector3, aim: Vector3, seconds: float, kind: StringName, missed: bool
) -> void:
	if not _rpc_from_server():
		return
	var toward := aim - global_position
	if Vector2(toward.x, toward.z).length_squared() > 0.0001:
		rotation.y = atan2(-toward.x, -toward.z)
		_remote_yaw = rotation.y
	acted.emit(&"shoot" if kind == &"arrow" or kind == &"bolt" else &"throw", aim)
	var scene := get_tree().current_scene
	if scene == null:
		return
	ArrowProjectile.launch(scene, from, to, seconds, kind, missed)
	get_tree().call_group(RangedAim.GROUP, "follow_shot", self, aim, seconds)


func _resolve_impact(delay: float, target: Creature, impact: Dictionary) -> void:
	var manager = get_combat_manager()
	if delay > 0.0 and manager != null:
		manager.shots.schedule(
			delay, _land_attack.bind(target.get_instance_id(), impact)
		)
	else:
		_land_attack(target.get_instance_id(), impact)


## Applies an attack that was already rolled. The target is looked up by id: it
## may have been removed while the projectile was flying.
func _land_attack(target_id: int, impact: Dictionary) -> void:
	var target := instance_from_id(target_id) as Creature
	var hit := impact.has("damage")
	if hit and target != null and target.is_alive:
		for shown: Array in impact.get("fx", []):
			target.show_fx_here(shown[0], shown[1])
		target.note_damage_type(impact["damage_type"])
		target.receive_damage.rpc(int(impact["damage"]))
		if bool(impact["critical"]) and target is PlayerCharacter:
			(target as PlayerCharacter).server_wear_armor(1)
		_on_oath_target_resolved(target)
	_notify_attacker(str(impact["text"]), hit)


## Advantage from a restrained target and disadvantage from poison cancel out.
## Long range beyond the weapon's normal band also imposes disadvantage.
func _roll_attack_d20(target: Creature, long_range: bool = false) -> int:
	var first := _rng.randi_range(1, 20)
	var advantage := target != null and (target.is_restrained() or _is_oath_sworn(target))
	var disadvantage := is_poisoned() or long_range \
		or (target != null and target.has_attacker_disadvantage()) \
		or _oath_other_weapon_disadvantage()
	if advantage == disadvantage:
		return first
	var second := _rng.randi_range(1, 20)
	return maxi(first, second) if advantage else mini(first, second)


## Ammunition weapons need matching ammo. Thrown weapons are consumed after the
## attack so their cached profile stays intact during damage calculation.
## Returns false when the attack cannot happen.
func _spend_attack_ammunition(mode: StringName, target: Creature = null) -> bool:
	_clear_slaying_ammo()
	if (mode == &"ranged" or mode == &"long") \
			and bool(weapon.get("ranged", false)) and bool(weapon.get("ammunition", false)):
		# Slaying ammunition is used automatically against a matching kind; it
		# replaces the ordinary arrow for this attack and is consumed either way.
		var slaying := _find_slaying_ammo(target)
		if slaying != null:
			_load_slaying_ammo(slaying)
			server_remove_item(slaying.id, 1)
			return true
		var ammo_id := StringName(str(weapon.get("ammunition_id", "")))
		if ammo_id != &"":
			if inventory.get_item_count(ammo_id) <= 0:
				_notify_attacker(_no_ammunition_text(), false)
				return false
			server_remove_item(ammo_id, 1)
	return true


## Slaying ammunition carries its own extra dice, damage type and save.
func _find_slaying_ammo(target: Creature) -> ItemDefinition:
	if target == null:
		return null
	var kind := target.kind_key()
	for instance in inventory.slots:
		var definition := ItemDatabase.find(instance.def_id)
		if definition == null or definition.magic == null:
			continue
		var magic := definition.magic
		if magic.slaying_dice.is_empty() or kind not in magic.slaying_vs:
			continue
		return definition
	return null


func _load_slaying_ammo(definition: ItemDefinition) -> void:
	var magic := definition.magic
	_slaying_active = true
	_slaying_vs = magic.slaying_vs.duplicate()
	_slaying_dice = magic.slaying_dice
	_slaying_damage_type = magic.slaying_damage_type
	_slaying_save_ability = magic.slaying_save_ability
	_slaying_save_dc = magic.slaying_save_dc


func _clear_slaying_ammo() -> void:
	_slaying_active = false
	_slaying_vs.clear()
	_slaying_dice = ""
	_slaying_damage_type = &""
	_slaying_save_ability = &"constitution"
	_slaying_save_dc = 0


## Save-for-half extra damage from Ammunition of Slaying.
func _slaying_bonus_damage(target: Creature) -> Dictionary:
	if not _slaying_active or target == null or _slaying_dice.is_empty():
		return {"damage": 0, "note": ""}
	if target.kind_key() not in _slaying_vs:
		return {"damage": 0, "note": ""}
	var amount := _roll_dice_text(_slaying_dice)
	var note := "боеприпас убийства +%d" % amount
	if _slaying_save_dc > 0:
		var save := target.roll_saving_throw(
			_slaying_save_ability, _slaying_save_dc, _rng
		)
		if bool(save.get("success", false)):
			amount = floori(float(amount) * 0.5)
			note = "боеприпас убийства +%d (спасбросок)" % amount
	var reduced := target.modify_incoming_damage(
		amount, _slaying_damage_type, true
	)
	return {"damage": reduced, "note": note}


# --- oathbow -----------------------------------------------------------------

## First attack with an attuned Oathbow swears enmity against its target.
func _prepare_oath_attack(target: Creature) -> void:
	if target == null or weapon_id != &"oathbow" or not _oathbow_attuned():
		return
	if _oath_target_alive():
		return
	oath_target_name = str(target.name)
	_notify_attacker(
		"Клятвенный лук: «%s» становится заклятым врагом." % target.get_display_name(),
		true
	)


func _oathbow_instance() -> ItemInstance:
	for instance in inventory.slots:
		if instance.def_id == &"oathbow" and equipment.is_attuned(instance.uid):
			return instance
	return null


func _oathbow_attuned() -> bool:
	return _oathbow_instance() != null


func _oath_target_alive() -> bool:
	if oath_target_name.is_empty():
		return false
	for node in get_tree().get_nodes_in_group("creatures"):
		var creature := node as Creature
		if creature != null and str(creature.name) == oath_target_name:
			return creature.is_alive
	return false


func _is_oath_sworn(target: Creature) -> bool:
	return target != null and weapon_id == &"oathbow" and _oathbow_attuned() \
		and str(target.name) == oath_target_name and _oath_target_alive()


## While a sworn enemy lives, all other weapons are used with disadvantage.
func _oath_other_weapon_disadvantage() -> bool:
	return weapon_id != &"oathbow" and _oathbow_attuned() and _oath_target_alive()


func _oathbow_bonus_damage(target: Creature) -> int:
	if not _is_oath_sworn(target):
		return 0
	return target.modify_incoming_damage(_roll_dice_text("3d6"), &"piercing", true)


func _on_oath_target_resolved(target: Creature) -> void:
	if target == null or str(target.name) != oath_target_name:
		return
	if not target.is_alive:
		oath_target_name = ""
		_notify_attacker("Заклятый враг повержен; клятва завершена.", true)


func _consume_thrown_weapon(mode: StringName) -> void:
	if not bool(weapon.get("thrown", false)):
		return
	if mode != &"thrown" and mode != &"long":
		return
	var weapon_id := StringName(str(weapon.get("id", "")))
	if weapon_id != &"" and inventory.get_item_count(weapon_id) > 0:
		server_remove_item(weapon_id, 1)


func has_feather_fall() -> bool:
	return equipment.has_feather_fall(inventory)


func is_crit_immune() -> bool:
	return equipment.has_crit_immunity(inventory)


func get_save_bonus(ability: StringName) -> int:
	return super.get_save_bonus(ability) \
		+ equipment.total_bonus(&"saving_throws", inventory, _equipment_context())


func armor_class_against(ranged: bool) -> int:
	var value := armor_class
	if ranged:
		value += equipment.ranged_ac_bonus(inventory)
	return value


## Player saving throws add equipment bonuses, spell-save advantage,
## Evasion (Dex only) and Spell Turning metadata.
func roll_saving_throw(
	ability: StringName, dc: int, rng: RandomNumberGenerator, is_spell: bool = false
) -> Dictionary:
	var advantage := is_spell and (
		equipment.has_spell_save_advantage(inventory)
		or equipment.has_spell_turning(inventory)
	)
	var natural := rng.randi_range(1, 20)
	if advantage:
		natural = maxi(natural, rng.randi_range(1, 20))
	var total := natural + get_save_bonus(ability)
	var success := natural == 20 or (natural != 1 and total >= dc)
	var evaded := false
	if not success and ability == &"dexterity" and equipment.has_evasion(inventory):
		if consume_reaction() and _spend_evasion_charge():
			success = true
			evaded = true
	var turned := success and is_spell and equipment.has_spell_turning(inventory) \
		and total >= dc + 10
	return {
		"natural": natural,
		"total": total,
		"success": success,
		"advantage": advantage,
		"evaded": evaded,
		"turned": turned,
		"absorbed": false,
	}


func _spend_evasion_charge() -> bool:
	for slot in equipment.slots:
		var uid := equipment.equipped_uid(slot)
		var instance := inventory.find_uid(uid) if uid > 0 else null
		if instance == null:
			continue
		var definition := ItemDatabase.find(instance.def_id)
		if definition == null or definition.magic == null or not definition.magic.evasion:
			continue
		if instance.charges <= 0:
			continue
		instance.charges = maxi(0, instance.charges - 1)
		_broadcast_inventory()
		return true
	return false


func has_status_immunity(condition: StringName) -> bool:
	return super.has_status_immunity(condition) \
		or equipment.has_immunity(condition, inventory)


func has_attacker_disadvantage() -> bool:
	return equipment.has_attacker_disadvantage(inventory)


func has_initiative_advantage() -> bool:
	return equipment.has_initiative_advantage(inventory)


# --- active skill checks ----------------------------------------------------

## Bonus for one active skill check: ability modifier (or the character's
## proficiency bonus already stored in `skills`) plus equipment bonuses.
func skill_bonus(skill: StringName) -> int:
	var ability: StringName = CharacterDraft.SKILL_ABILITY.get(skill, &"")
	var base := 0
	if skills.has(String(skill)):
		base = int(skills[String(skill)])
	elif ability != &"":
		base = ability_modifier_for(ability)
	return base + equipment.skill_bonus(skill, inventory)


## Advantage comes from items (Boots of Elvenkind); disadvantage from poison,
## restraint or noisy armor (unless it is mithral).
func skill_check_advantage(skill: StringName) -> bool:
	return equipment.has_skill_advantage(skill, inventory)


func skill_check_disadvantage(skill: StringName) -> bool:
	if is_poisoned() or is_restrained():
		return true
	if skill == &"stealth" and equipment.has_stealth_disadvantage(inventory):
		return true
	return false


## Server-side active skill check. Pass an RNG for deterministic tests.
func roll_skill_check(
	skill: StringName, dc: int, rng: RandomNumberGenerator = null
) -> Dictionary:
	var generator := rng if rng != null else _rng
	var advantage := skill_check_advantage(skill)
	var disadvantage := skill_check_disadvantage(skill)
	var natural := generator.randi_range(1, 20)
	if advantage != disadvantage:
		var second := generator.randi_range(1, 20)
		natural = maxi(natural, second) if advantage else mini(natural, second)
	var guidance := 0
	if _is_server_context() and abilities.concentration_id() == &"guidance":
		guidance = generator.randi_range(1, 4)
		abilities.break_concentration()
	var total := natural + skill_bonus(skill) + guidance
	var success := natural == 20 or (natural != 1 and total >= dc)
	return {
		"skill": skill,
		"dc": dc,
		"natural": natural,
		"total": total,
		"bonus": skill_bonus(skill),
		"guidance": guidance,
		"success": success,
		"advantage": advantage and not disadvantage,
		"disadvantage": disadvantage and not advantage,
	}


## Called by CombatManager at the start of a dying character's turn.
func begin_combat_turn() -> void:
	super.begin_combat_turn()
	if _is_server_context() and is_dying():
		roll_death_save.call_deferred()


func is_dying() -> bool:
	return dying


func is_stable() -> bool:
	return stable


func is_incapacitated() -> bool:
	return super.is_incapacitated() or is_dying() or is_stable()


## Death saving throw as described in the 2024 rules: 10+ succeeds, 1 counts
## as two failures, 20 restores 1 HP. Periapt of Wound Closure raises 1..9 to 10.
func death_save_value(natural: int) -> int:
	var floor_value := equipment.death_save_floor(inventory)
	if floor_value > 0 and natural < floor_value:
		return floor_value
	return clampi(natural, 1, 20)


func roll_death_save(rng: RandomNumberGenerator = null) -> Dictionary:
	if not _is_server_context() or not is_dying():
		return {"ok": false}
	var generator := rng if rng != null else _rng
	return apply_death_save(generator.randi_range(1, 20))


## Applies a raw d20 result. Public so smoke tests can force each branch.
func apply_death_save(natural: int) -> Dictionary:
	if not _is_server_context() or not is_dying():
		return {"ok": false}
	var value := death_save_value(natural)
	if value == 20:
		_revive_from_dying(1)
		_notify_attacker("Спасбросок от смерти 20 — вы приходите в себя с 1 HP.", true)
		return {"ok": true, "natural": natural, "value": value, "revived": true}
	if value == 1:
		death_save_failures += 2
	elif value >= 10:
		death_save_successes += 1
	else:
		death_save_failures += 1

	var outcome := "успех" if value >= 10 else "провал"
	var text := "Спасбросок от смерти %d: %s (%d/%d, провалы %d/%d)." % [
		value, outcome, death_save_successes, 3, death_save_failures, 3,
	]
	if death_save_failures >= 3:
		_broadcast_death_state()
		_kill()
		_notify_attacker("Три провала спасбросков от смерти.", false)
		return {"ok": true, "natural": natural, "value": value, "dead": true}
	if death_save_successes >= 3:
		dying = false
		stable = true
		_stable_timer = STABLE_RECOVERY_DELAY
		text += " Вы стабилизированы и придёте в себя через %.0f с." % STABLE_RECOVERY_DELAY
	_broadcast_death_state()
	death_saves_changed.emit(death_save_successes, death_save_failures)
	_update_health_label()
	_notify_attacker(text, value >= 10)
	return {
		"ok": true,
		"natural": natural,
		"value": value,
		"success": value >= 10,
		"stable": stable,
	}


## Server-side entry point for other combatants (e.g. the undead skeleton).
func notify_combat(text: String, hit: bool) -> void:
	if not _is_server_context():
		return
	_notify_attacker(text, hit)


func _notify_attacker(text: String, hit: bool) -> void:
	# A headless/offline server has no remote peers; emit locally instead of
	# trying to RPC to a synthetic authority id.
	if not multiplayer.has_multiplayer_peer() or multiplayer.get_peers().is_empty():
		combat_message.emit(text, hit)
		return
	var owner_id := get_multiplayer_authority()
	if owner_id == multiplayer.get_unique_id():
		# The host's own node: call directly, an RPC to yourself is rejected.
		combat_result(text, hit)
	else:
		combat_result.rpc_id(owner_id, text, hit)


@rpc("any_peer", "reliable")
func combat_result(text: String, hit: bool) -> void:
	if not _rpc_from_server():
		return
	combat_message.emit(text, hit)


@rpc("any_peer", "call_local", "unreliable")
func play_swing(aim: Vector3) -> void:
	if not _rpc_from_server() or not is_alive:
		return
	acted.emit(&"swing", aim)


## Turns the caster toward the spell; the effects come through show_fx().
@rpc("any_peer", "call_local", "unreliable")
func play_cast(aim: Vector3) -> void:
	if not _rpc_from_server():
		return
	acted.emit(&"cast", aim)


@rpc("any_peer", "call_local", "reliable")
func respawn_at(position: Vector3, hp: int) -> void:
	if not _rpc_from_server():
		return
	revive_at(position, hp)


## World master teleport. Runs on every peer so the owner's next movement sync
## starts from the new point instead of snapping the character back.
@rpc("any_peer", "call_local", "reliable")
func master_teleport_at(position: Vector3) -> void:
	if not _rpc_from_server():
		return
	global_position = position
	velocity = Vector3.ZERO


## Telekinesis and similar forced movement. The server moves the authoritative
## body, then remote peers replay the same displacement so the owner's movement
## sync does not snap the character back.
func force_move(direction: Vector3, distance_units: float) -> float:
	var moved := super.force_move(direction, distance_units)
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		_forced_move_at.rpc(direction, distance_units)
	return moved


@rpc("any_peer", "reliable")
func _forced_move_at(direction: Vector3, distance_units: float) -> void:
	if not _rpc_from_server():
		return
	super.force_move(direction, distance_units)


func _respawn_after_delay() -> void:
	await get_tree().create_timer(RESPAWN_DELAY).timeout
	# A loaded session may have brought the hero back already.
	if not is_inside_tree() or is_alive:
		return
	respawn_at.rpc(_slot_position(slot), max_hp)


func _find_target() -> Creature:
	if has_ranged_attack():
		return _find_ranged_target()
	return find_nearest_hostile(_attack_reach_units())


## Longest distance this weapon can threaten: melee reach, thrown or ranged.
func _attack_reach_units() -> float:
	var beast := polymorph_beast()
	if beast != null:
		return float(beast.reach_ft) * 0.2
	return maxf(_melee_reach_units(), float(weapon.get("range_long", 0.0)))


func _melee_reach_units() -> float:
	return float(weapon.get("range", 2.2))


## `melee`, `thrown`, `ranged` (normal band), `long` (disadvantage) or `out`.
func attack_mode_for(target: Creature) -> StringName:
	if target == null:
		return &"out"
	var distance := shot_distance_to(target)
	var beast := polymorph_beast()
	if beast != null:
		var beast_reach := float(beast.reach_ft) * 0.2
		return &"melee" if in_melee_reach(target, beast_reach) else &"out"
	var normal := float(weapon.get("range_normal", _melee_reach_units()))
	var long := float(weapon.get("range_long", normal))
	var thrown := bool(weapon.get("thrown", false))
	var ranged := bool(weapon.get("ranged", false))
	if not ranged and not thrown:
		return &"melee" if in_melee_reach(target, _melee_reach_units()) else &"out"
	# Thrown weapons remain usable as melee weapons in close quarters.
	# Darts are ranged weapons, so they are always thrown.
	if thrown and not ranged and in_melee_reach(target, _melee_reach_units()):
		return &"melee"
	if distance <= normal + 0.2:
		return &"thrown" if thrown else &"ranged"
	if distance <= long + 0.2:
		return &"long"
	return &"out"


func can_reach(target: Creature) -> bool:
	return attack_mode_for(target) != &"out"


## Kept for tests and for abilities that should only consider player targets.
func _find_nearest_player(max_distance: float) -> PlayerCharacter:
	return _find_nearest_in_group(&"players", max_distance) as PlayerCharacter


## Nearest hostile creature, used by attacks and Divine Spark.
func _find_nearest_combat_target(max_distance: float) -> Creature:
	return find_nearest_hostile(max_distance)


func _find_nearest_in_group(group: StringName, max_distance: float) -> Node3D:
	var best: Node3D = null
	var best_distance := INF
	for node in get_tree().get_nodes_in_group(group):
		if node == self or not (node is Node3D):
			continue
		var candidate := node as Node3D
		var alive: Variant = candidate.get("is_alive")
		if alive != null and not bool(alive):
			continue
		var distance := Vector2(global_position.x, global_position.z).distance_to(
			Vector2(candidate.global_position.x, candidate.global_position.z)
		)
		if distance <= max_distance and distance < best_distance:
			best = candidate
			best_distance = distance
	return best


func ability_modifier_for(ability: StringName) -> int:
	var score := int(ability_scores.get(String(ability), 10))
	score = equipment.ability_score_override(ability, score, inventory)
	if ability == &"strength":
		score = maxi(score, strength_override())
	return floori(float(score - 10) / 2.0)


func attack_ability() -> StringName:
	if bool(weapon.get("ranged", false)):
		return &"dexterity"
	if bool(weapon.get("finesse", false)):
		var dexterity := ability_modifier_for(&"dexterity")
		var strength := ability_modifier_for(&"strength")
		return &"dexterity" if dexterity > strength else &"strength"
	return StringName(weapon.get("ability", "strength"))


func attack_bonus() -> int:
	var beast := polymorph_beast()
	if beast != null:
		return beast.attack_bonus
	var bonus := ability_modifier_for(attack_ability())
	if WeaponTable.is_proficient(weapon, weapon_training):
		bonus += proficiency_bonus_value
	bonus += equipment.total_bonus(&"attack", inventory, _equipment_context())
	bonus += abilities.attack_bonus()
	bonus += weapon_attack_bonus()
	var main_uid := equipment.equipped_uid(ItemTypes.Slot.MAIN_HAND)
	var main_instance := inventory.find_uid(main_uid) if main_uid > 0 else null
	if main_instance != null and main_instance.condition == ItemTypes.Condition.DAMAGED:
		bonus -= 1
	if frightened_time > 0.0:
		bonus -= FRIGHTENED_ATTACK_PENALTY
	return bonus


func damage_modifier() -> int:
	var beast := polymorph_beast()
	if beast != null:
		return beast.damage_bonus
	var modifier := ability_modifier_for(attack_ability()) \
		+ equipment.total_bonus(&"damage", inventory, _equipment_context()) \
		+ weapon_damage_bonus()
	var main_uid := equipment.equipped_uid(ItemTypes.Slot.MAIN_HAND)
	var main_instance := inventory.find_uid(main_uid) if main_uid > 0 else null
	if main_instance != null and main_instance.condition == ItemTypes.Condition.DAMAGED:
		modifier -= 1
	return modifier


## Rolls the weapon dice. A critical doubles the dice, not the ability modifier.
func roll_damage(critical: bool = false) -> int:
	var beast := polymorph_beast()
	if beast != null:
		var parts := beast.damage_dice.split("d", false, 1)
		if parts.size() != 2:
			return maxi(1, beast.damage_bonus)
		var beast_dice := maxi(1, int(parts[0])) * (2 if critical else 1)
		var beast_faces := maxi(1, int(parts[1]))
		var beast_total := beast.damage_bonus
		for _index in beast_dice:
			beast_total += _rng.randi_range(1, beast_faces)
		return maxi(1, beast_total)
	var count := int(weapon.get("count", 1)) * (2 if critical else 1)
	var total := damage_modifier()
	for _index in count:
		total += _rng.randi_range(1, int(weapon.get("faces", 1)))
	var profile := transformation_profile()
	if profile != null:
		if not profile.damage_bonus_dice.is_empty():
			total += _roll_signed_dice(profile.damage_bonus_dice, 2 if critical else 1)
		if not is_equal_approx(profile.damage_multiplier, 1.0):
			return maxi(0, int(floor(float(total) * profile.damage_multiplier)))
	return maxi(1, total)


## Extra on-hit damage from the equipped main-hand item, e.g. Flame Tongue.
func weapon_bonus_damage(target: Creature, critical: bool = false) -> int:
	if polymorph_beast() != null:
		return 0
	var magic := _equipped_main_magic()
	if magic == null or magic.bonus_damage_dice.is_empty() or target == null:
		return 0
	if not magic.bonus_damage_vs.is_empty() \
			and target.kind_key() not in magic.bonus_damage_vs:
		return 0
	var total := 0
	for _index in (2 if critical else 1):
		total += _roll_dice_text(magic.bonus_damage_dice)
	return total


func weapon_bonus_damage_type() -> StringName:
	var beast := polymorph_beast()
	if beast != null:
		return beast.damage_type
	var magic := _equipped_main_magic()
	if magic == null:
		return &""
	if magic.bonus_damage_type != &"":
		return magic.bonus_damage_type
	return StringName(str(weapon.get("damage_type", "")))


## Server-side charged weapon properties. Called after a confirmed hit, before
## the final damage packet. Returns extra damage already reduced by the target's
## resistances and a log suffix. Damage effects are folded into the main hit;
## non-damage effects (temp HP, conditions) go through ItemEffectResolver.
func _apply_weapon_on_hit(
	target: Creature, natural_crit: bool, critical: bool, ranged: bool = false
) -> Dictionary:
	var empty := {"damage": 0, "note": ""}
	if polymorph_beast() != null or target == null or not target.is_alive:
		return empty
	var definition := equipment.equipped_def(ItemTypes.Slot.MAIN_HAND, inventory)
	if definition == null or definition.magic == null:
		return empty
	var magic := definition.magic
	if magic.on_hit_trigger == &"crit" and not natural_crit:
		return empty
	var has_payload := not magic.on_hit_effects.is_empty() \
		or not magic.on_hit_charge_dice.is_empty()
	if not has_payload:
		return empty

	var instance := equipment.equipped_instance(ItemTypes.Slot.MAIN_HAND, inventory)
	var spent := 0
	if magic.on_hit_charge_cost > 0:
		if instance == null or instance.charges < magic.on_hit_charge_cost:
			return empty
		var max_spend := magic.on_hit_max_charges
		if max_spend < magic.on_hit_charge_cost:
			max_spend = magic.on_hit_charge_cost
		spent = mini(max_spend, instance.charges)
		instance.charges = maxi(0, instance.charges - spent)
		_broadcast_inventory()

	var extra := 0
	if spent > 0 and not magic.on_hit_charge_dice.is_empty():
		var rolls := spent * (2 if critical else 1)
		var charge_damage := 0
		for _index in rolls:
			charge_damage += _roll_dice_text(magic.on_hit_charge_dice)
		var charge_type := magic.on_hit_charge_damage_type
		if charge_type == &"":
			charge_type = StringName(str(weapon.get("damage_type", "")))
		extra += target.modify_incoming_damage(charge_damage, charge_type, ranged)

	var deferred: Array[Dictionary] = []
	for raw in magic.on_hit_effects:
		if not (raw is Dictionary):
			continue
		var effect: Dictionary = raw
		var effect_type := StringName(str(effect.get("type", "")))
		if effect_type == &"damage" and str(effect.get("apply_to", "")) != "self":
			var amount := _roll_effect_damage(effect, critical)
			if amount <= 0:
				continue
			var damage_type := StringName(str(effect.get("damage_type", "")))
			if damage_type == &"":
				damage_type = StringName(str(weapon.get("damage_type", "")))
			extra += target.modify_incoming_damage(amount, damage_type, ranged)
		else:
			deferred.append(effect)

	var effect_text := ""
	if not deferred.is_empty():
		var result := ItemEffectResolver.apply_effects(
			definition.display_name, deferred, self, target, _rng
		)
		if bool(result.get("ok", false)):
			effect_text = str(result.get("text", "")).strip_edges()
			if effect_text.ends_with("."):
				effect_text = effect_text.substr(0, effect_text.length() - 1)

	var note := ""
	if extra > 0:
		note = " (свойство +%d)" % extra
	if not effect_text.is_empty():
		note += " " + effect_text
	if not note.is_empty():
		note += "."
	return {"damage": extra, "note": note}


func _roll_effect_damage(effect: Dictionary, critical: bool) -> int:
	var total := maxi(0, int(effect.get("bonus", 0)))
	var dice := str(effect.get("dice", ""))
	if not dice.is_empty():
		for _index in (2 if critical else 1):
			total += _roll_dice_text(dice)
	return total


func _equipped_main_magic() -> MagicProfile:
	var definition := equipment.equipped_def(ItemTypes.Slot.MAIN_HAND, inventory)
	return definition.magic if definition != null else null


func _roll_dice_text(dice: String) -> int:
	var parts := dice.split("d", false, 1)
	if parts.size() != 2:
		return 0
	var count := maxi(0, int(parts[0]))
	var faces := maxi(1, int(parts[1]))
	var total := 0
	for _index in count:
		total += _rng.randi_range(1, faces)
	return total


## Rolls "1d4" or "-1d4"; `rolls` doubles all dice on a critical hit.
func _roll_signed_dice(dice: String, rolls: int = 1) -> int:
	var text := dice.strip_edges()
	var negative := text.begins_with("-")
	if negative:
		text = text.substr(1)
	var total := 0
	for _index in maxi(0, rolls):
		total += _roll_dice_text(text)
	return -total if negative else total


## Character-sheet API for scripts/tests; only this peer may change its HP.
func set_hp(value: int) -> void:
	if not _is_authority():
		return
	set_hp_local(value)


func set_hp_local(value: int) -> void:
	super.set_hp_local(value)
	if current_hp > 0 and (dying or stable):
		_revive_from_dying(current_hp)


## Players enter the dying state instead of dying at 0 HP. Damage taken while
## dying adds a death save failure; the server broadcasts every change.
func _handle_zero_hp() -> void:
	if not _is_server_context():
		return
	if stable:
		_enter_dying()
		death_save_failures = 1
		_broadcast_death_state()
		_notify_attacker("Удар по стабилизированному персонажу — провал спасброска.", false)
		return
	if dying:
		death_save_failures += 1
		if death_save_failures >= 3:
			_broadcast_death_state()
			_kill()
			_notify_attacker("Три провала спасбросков от смерти.", false)
			return
		_broadcast_death_state()
		death_saves_changed.emit(death_save_successes, death_save_failures)
		_update_health_label()
		_notify_attacker("Урон при смерти: провал %d/3." % death_save_failures, false)
		return
	_enter_dying()


func _enter_dying() -> void:
	dying = true
	stable = false
	death_save_successes = 0
	death_save_failures = 0
	_death_save_timer = DEATH_SAVE_INTERVAL
	_stable_timer = 0.0
	current_hp = 0
	clear_statuses()
	clear_invisibility()
	clear_flight()
	clear_poisoned()
	clear_restrained()
	clear_paralyzed()
	clear_stunned()
	clear_temp_hp()
	clear_invulnerability()
	clear_haste()
	clear_strength_override()
	clear_timed_buffs()
	clear_transformation(false)
	abilities.break_concentration()
	broadcast_status()
	_broadcast_ability_state()
	health_changed.emit(current_hp, max_hp)
	_on_vitals_changed()
	_broadcast_death_state()
	death_saves_changed.emit(0, 0)
	_update_health_label()
	_notify_attacker("Вы при смерти: 0 HP, нужны спасброски от смерти.", false)


func _revive_from_dying(hp: int) -> void:
	dying = false
	stable = false
	death_save_successes = 0
	death_save_failures = 0
	_death_save_timer = 0.0
	_stable_timer = 0.0
	current_hp = clampi(hp, 1, max_hp)
	_broadcast_death_state()
	death_saves_changed.emit(0, 0)
	health_changed.emit(current_hp, max_hp)
	_on_vitals_changed()
	_update_health_label()


## Outside combat: one save every six seconds; stable characters recover 1 HP.
func _tick_death_saves(delta: float) -> void:
	if dying and not in_combat:
		_death_save_timer -= delta
		if _death_save_timer <= 0.0:
			_death_save_timer = DEATH_SAVE_INTERVAL
			roll_death_save()
		return
	if stable and not in_combat:
		_stable_timer -= delta
		if _stable_timer <= 0.0:
			if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
				receive_heal.rpc(1)
			else:
				heal(1)


func _broadcast_death_state() -> void:
	if not _is_server_context():
		return
	if not multiplayer.has_multiplayer_peer() or multiplayer.get_peers().is_empty():
		return
	_death_state_sync.rpc(
		dying, stable, death_save_successes, death_save_failures, _stable_timer, current_hp
	)


@rpc("any_peer", "call_local", "reliable")
func _death_state_sync(
	is_dying: bool,
	is_stable: bool,
	successes: int,
	failures: int,
	stable_timer: float,
	hp: int
) -> void:
	if _is_server_context() or not _rpc_from_server():
		return
	dying = is_dying
	stable = is_stable
	death_save_successes = successes
	death_save_failures = failures
	_stable_timer = stable_timer
	current_hp = clampi(hp, 0, max_hp)
	health_changed.emit(current_hp, max_hp)
	death_saves_changed.emit(successes, failures)
	_update_health_label()


func apply_damage(amount: int) -> void:
	if amount > 0:
		set_hp(current_hp - amount)


func _on_vitals_changed() -> void:
	_update_health_label()


func _on_alive_changed(alive: bool) -> void:
	if alive:
		dying = false
		stable = false
		death_save_successes = 0
		death_save_failures = 0
		_stable_timer = 0.0
	_refresh_body_visibility()
	velocity = Vector3.ZERO
	_update_health_label()
	if not _is_authority():
		return
	if alive:
		combat_message.emit("Вы возрождены.", true)
	else:
		combat_message.emit("Вы погибли. Возрождение через %.0f с." % RESPAWN_DELAY, false)


## Called on every peer when frightened/turned/invisible timers change.
func _on_status_changed() -> void:
	_refresh_transformation_visual()
	if is_node_ready():
		if timed_ac_bonus_time <= 0.0 and _animated_shield_uid > 0:
			_restore_animated_shield()
		_recalculate_armor_class()


## Animated Shield: free the off-hand and keep the shield's AC as a timed buff.
func animate_shield(duration: float) -> Dictionary:
	if not _is_server_context() or not is_alive:
		return {"ok": false, "text": "Щит сейчас нельзя анимировать."}
	if duration <= 0.0:
		return {"ok": false, "text": "Нет длительности эффекта."}
	var off_uid := equipment.equipped_uid(ItemTypes.Slot.OFF_HAND)
	var instance := inventory.find_uid(off_uid) if off_uid > 0 else null
	if instance == null:
		return {"ok": false, "text": "Нужен надетый щит."}
	var definition := ItemDatabase.find(instance.def_id)
	if definition == null or definition.armor == null \
			or definition.armor.armor_type != &"shield":
		return {"ok": false, "text": "В левой руке нет щита."}
	var bonus := maxi(1, definition.armor.base_ac)
	_animated_shield_uid = off_uid
	equipment.unequip(ItemTypes.Slot.OFF_HAND)
	_refresh_equipment_cache()
	apply_timed_ac_bonus(bonus, duration)
	_recalculate_armor_class()
	equipment_changed.emit()
	_equipment_sync.rpc(_equipment_payload())
	return {"ok": true, "text": "Щит анимирован на %.0f с." % duration}


func _restore_animated_shield() -> void:
	if _animated_shield_uid <= 0:
		return
	var instance := inventory.find_uid(_animated_shield_uid)
	_animated_shield_uid = 0
	if instance != null:
		equipment.equip(instance, ItemTypes.Slot.OFF_HAND, inventory, _equipment_context())
	_refresh_equipment_cache()
	_recalculate_armor_class()
	equipment_changed.emit()
	_equipment_sync.rpc(_equipment_payload())


func _tick_regeneration(delta: float) -> void:
	var dice := equipment.regeneration_dice(inventory)
	if dice.is_empty():
		_regen_timer = 0.0
		return
	var interval := equipment.regeneration_interval_sec(inventory)
	if interval <= 0.0:
		return
	_regen_timer -= delta
	if _regen_timer > 0.0:
		return
	_regen_timer = interval
	if not is_alive or current_hp <= 0 or current_hp >= max_hp:
		return
	var amount := _roll_dice_text(dice)
	if amount > 0:
		receive_heal.rpc(amount)


func _refresh_body_visibility() -> void:
	var shown := is_alive and not is_invisible()
	body.visible = shown
	visor.visible = shown and not is_transformed()
	if is_instance_valid(name_label):
		name_label.visible = shown and not _is_authority()
	_refresh_health_label()


func _on_death() -> void:
	dying = false
	stable = false
	death_save_successes = 0
	death_save_failures = 0
	_stable_timer = 0.0
	_broadcast_death_state()
	death_saves_changed.emit(0, 0)
	_cancel_rest(&"dead")
	# Death ends Rage and any other timed buff.
	abilities.clear_buffs()
	_broadcast_ability_state()
	# In combat the dead skip turns and revive when the encounter ends.
	var manager = get_combat_manager()
	if manager != null and manager.active:
		if manager.current_creature() == self:
			manager.end_turn(self)
		return
	_respawn_after_delay()


func _on_revived() -> void:
	dying = false
	stable = false
	death_save_successes = 0
	death_save_failures = 0
	_stable_timer = 0.0
	_broadcast_death_state()
	death_saves_changed.emit(0, 0)
	abilities.reset_uses()
	_broadcast_ability_state()


## A downed hero keeps the line outside a fight, so allies see who needs help.
func shows_vitals() -> bool:
	return super.shows_vitals() or (is_alive and (dying or stable) and not is_invisible())


func _update_health_label() -> void:
	if not is_instance_valid(health_label):
		return
	_refresh_health_label()
	if dying:
		health_label.text = "%s · при смерти (%d/%d, провалы %d/%d)" % [
			vitals_line(), death_save_successes, 3, death_save_failures, 3,
		]
	elif stable:
		health_label.text = "%s · стабилизирован" % vitals_line()
	else:
		health_label.text = vitals_line() if is_alive else "%s · погиб" % vitals_line()


@rpc("authority", "call_local", "unreliable_ordered", 1)
func _sync_state(new_position: Vector3, yaw: float) -> void:
	if _is_authority():
		return
	var now := Time.get_ticks_msec() / 1000.0

	if _has_remote_target:
		var sample_delta := now - _last_sync_time
		# Ignore samples after long stalls (pause, lag spike): the derived
		# velocity would be meaningless and could launch the copy away.
		if sample_delta > 0.001 and sample_delta < 0.25:
			var measured := (new_position - _remote_position) / sample_delta
			measured.y = 0.0
			var max_speed := move_speed * 2.0
			if measured.length() > max_speed:
				measured = measured.limit_length(max_speed)
			_remote_velocity = _remote_velocity.lerp(measured, velocity_smoothing)

	_remote_position = new_position
	_remote_yaw = yaw
	_last_sync_time = now
	_time_since_sync = 0.0
	_has_remote_target = true


func _slot_position(slot_index: int) -> Vector3:
	var angle := float(slot_index) * TAU / float(NetworkManager.MAX_CLIENTS)
	return Vector3(cos(angle) * 4.0, 0.05, sin(angle) * 4.0)


func get_respawn_position() -> Vector3:
	return _slot_position(slot)


func _apply_body_color(alpha: float = 1.0) -> void:
	var hue := fposmod(float(get_multiplayer_authority()) * HUE_STEP, 1.0)
	var material := StandardMaterial3D.new()
	material.albedo_color = Color.from_hsv(hue, 0.62, 0.95, alpha)
	material.roughness = 0.6
	if alpha < 1.0:
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	body.material_override = material


## Applies scale and alpha only when the transformation profile changes, so the
## per-frame status tick does not allocate a material every frame.
func _refresh_transformation_visual() -> void:
	if not is_instance_valid(body):
		return
	var profile := transformation_profile()
	var beast := polymorph_beast()
	var next_id := profile.id if profile != null else &""
	var next_alpha := profile.visual_alpha if profile != null else 1.0
	var next_scale := profile.scale if profile != null else 1.0
	if beast != null:
		next_scale = _beast_visual_scale(beast.size)
	body.scale = Vector3.ONE * next_scale
	if is_instance_valid(visor):
		visor.scale = Vector3.ONE * next_scale
	if next_id != _visual_transform_id or not is_equal_approx(next_alpha, _visual_alpha):
		_visual_transform_id = next_id
		_visual_alpha = next_alpha
		_apply_body_color(next_alpha)
	_refresh_body_visibility()


func _beast_visual_scale(size: StringName) -> float:
	match size:
		&"tiny":
			return 0.5
		&"small":
			return 0.75
		&"medium":
			return 1.0
		&"large":
			return 1.3
		&"huge":
			return 1.7
		&"gargantuan":
			return 2.1
		_:
			return 1.0


# --- climbing ---------------------------------------------------------------
# Space while pushing into a tall wall grabs it. On the wall: towards the wall
# or Space climbs up, away or Shift climbs down, sideways traverses, no input
# hangs, away + Space lets go. Shift while walking over a tall edge climbs down.

## A wall must reach this high above the feet to be grabbed, so 2 m crates and
## low walls keep the ordinary jump.
const CLIMB_MIN_WALL_HEIGHT: float = 2.4
## Heights above the feet probed for the wall while climbing.
const CLIMB_PROBES: Array[float] = [0.9, 0.05, 1.6]
const CLIMB_TOE_PROBE: float = -0.2
const CLIMB_REACH: float = 1.0
const CLIMB_BODY_RADIUS: float = 0.4
## Surfaces flatter than this (normal.y) are floors, not walls.
const CLIMB_MAX_NORMAL_Y: float = 0.7
## A faster fall already deals damage and cannot be stopped by grabbing a wall.
const CLIMB_MAX_GRAB_FALL: float = 6.0
const CLIMB_STUCK_SECONDS: float = 0.5
const CLIMB_RESYNC_SECONDS: float = 2.0
## World scenery only: creatures live on other collision layers.
const CLIMB_MASK: int = 1

var _climbing: bool = false
var _climb_normal: Vector3 = Vector3.BACK
## Scripted waypoints over an edge: onto the top, or from the top to the wall.
var _climb_path: Array[Vector3] = []
var _climb_path_ends_on_top: bool = false
var _climb_stuck_time: float = 0.0
var _climb_resync_time: float = 0.0
var _climb_wall_near: bool = false


## True while the character holds on to a wall. Correct on every peer.
func is_climbing() -> bool:
	return _climbing


## HUD line for the local player; empty when there is nothing to climb.
func climb_hint() -> String:
	if _climbing:
		return "К стене / Пробел — вверх, от стены / Shift — вниз, от стены + Пробел — отпустить"
	return "Пробел — карабкаться" if _climb_wall_near else ""


## Budget spent per world unit moved on a wall.
func _climb_cost() -> float:
	return 1.0 if climb_speed_ft() > 0 else 2.0


func _set_climbing(value: bool) -> void:
	if not value:
		_climb_path.clear()
		_climb_stuck_time = 0.0
	if _climbing == value:
		return
	_climbing = value
	_send_climbing()


func _send_climbing() -> void:
	_climb_resync_time = CLIMB_RESYNC_SECONDS
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		_sync_climbing.rpc(_climbing)


@rpc("authority", "reliable")
func _sync_climbing(value: bool) -> void:
	_climbing = value


## Owner-side movement on walls. Returns true when it moved the body itself, so
## the ordinary walking code must be skipped for this frame.
func _process_climbing(can_move: bool, delta: float) -> bool:
	var input := Input.get_vector("move_left", "move_right", "move_forward", "move_back") \
		if can_move else Vector2.ZERO
	var direction := Vector3(input.x, 0.0, input.y).rotated(Vector3.UP, view_yaw)
	if is_flying() or water_volume_at(global_position) != null:
		_climb_wall_near = false
		_set_climbing(false)
		return false
	if not _climbing and not _try_start_climb(direction):
		return false

	# A late joiner missed the change event, so repeat it now and then.
	_climb_resync_time -= delta
	if _climb_resync_time <= 0.0:
		_send_climbing()

	var speed := _climb_speed_units()
	var on_path := not _climb_path.is_empty()
	if on_path:
		velocity = _climb_path_velocity(speed, delta) if can_move else Vector3.ZERO
	elif not _update_wall_velocity(direction, can_move, speed):
		_set_climbing(false)
		return false

	var facing := atan2(_climb_normal.x, _climb_normal.z)
	rotation.y = lerp_angle(rotation.y, facing, minf(1.0, turn_speed * delta))
	var before := global_position
	var wanted := velocity
	move_and_slide()
	var moved := global_position.distance_to(before)
	if in_combat:
		spend_movement(moved * _climb_cost())

	if on_path:
		_advance_climb_path(can_move, moved, delta)
	elif is_on_floor() and wanted.y <= 0.0:
		_set_climbing(false)
	return true


func _try_start_climb(direction: Vector3) -> bool:
	_climb_wall_near = false
	if direction.length_squared() < 0.01:
		return false
	var heading := direction.normalized()
	if is_on_floor() and Input.is_key_pressed(KEY_SHIFT) and _try_climb_over_edge(heading):
		return true
	if velocity.y < -CLIMB_MAX_GRAB_FALL:
		return false
	# The whole body height has to face the wall, up to CLIMB_MIN_WALL_HEIGHT.
	var hit := _climb_probe(heading, CLIMB_PROBES[0], CLIMB_BODY_RADIUS + 0.25)
	if hit.is_empty() or heading.dot(-_flat_normal(hit)) < 0.5:
		return false
	if _climb_probe(heading, CLIMB_MIN_WALL_HEIGHT, 1.6).is_empty():
		return false
	_climb_wall_near = true
	if not Input.is_action_pressed("jump"):
		return false
	_climb_normal = hit["normal"]
	velocity = Vector3.ZERO
	_set_climbing(true)
	return true


## Sets the velocity on the wall. False means the grip is gone or released.
func _update_wall_velocity(direction: Vector3, can_move: bool, speed: float) -> bool:
	var into := -_flat(_climb_normal)
	var chest_or_feet := {}
	var gap := INF
	for height in CLIMB_PROBES:
		var hit := _climb_probe(into, height, CLIMB_REACH)
		if hit.is_empty():
			continue
		if chest_or_feet.is_empty():
			chest_or_feet = hit
		gap = minf(gap, _flat_distance_to(hit["position"]) - CLIMB_BODY_RADIUS)
	var wall := chest_or_feet
	if wall.is_empty():
		wall = _climb_probe(into, CLIMB_TOE_PROBE, CLIMB_REACH)
		if wall.is_empty():
			return false
		gap = _flat_distance_to(wall["position"]) - CLIMB_BODY_RADIUS
	_climb_normal = wall["normal"]
	into = -_flat(_climb_normal)

	velocity = Vector3.ZERO
	if not can_move:
		return true
	var towards := direction.dot(into)
	if towards < -0.5 and Input.is_action_just_pressed("jump"):
		velocity = -into * 2.0
		return false
	var vertical := 0.0
	if towards > 0.5 or Input.is_action_pressed("jump"):
		vertical += 1.0
	if towards < -0.5 or Input.is_key_pressed(KEY_SHIFT):
		vertical -= 1.0
	var side := Vector3.UP.cross(_climb_normal).normalized()
	var lateral := direction.dot(side)
	if absf(lateral) < 0.5 or not _climb_wall_continues(into, side * signf(lateral)):
		lateral = 0.0
	if vertical > 0.0 and chest_or_feet.is_empty():
		# Nothing in front of the body any more: this is the top edge.
		if _plan_mantle(into):
			return true
		vertical = 0.0
	var up := (Vector3.UP - _climb_normal * _climb_normal.y).normalized()
	velocity = (up * vertical + side * lateral).limit_length(1.0) * speed
	if not velocity.is_zero_approx() and gap > 0.02:
		velocity += into * minf(gap * 10.0, 2.0)
	return true


## Stops sideways movement at the outer corner of a wall.
func _climb_wall_continues(into: Vector3, side: Vector3) -> bool:
	for height in [CLIMB_PROBES[0], CLIMB_PROBES[1], CLIMB_TOE_PROBE]:
		if not _climb_probe(into, height, CLIMB_REACH, side * 0.3).is_empty():
			return true
	return false


## Finds standing room behind the top edge and plans the way onto it.
func _plan_mantle(into: Vector3) -> bool:
	var ahead := global_position + into * (CLIMB_BODY_RADIUS + 0.4)
	var floor_hit := _climb_ray(ahead + Vector3.UP, ahead + Vector3.DOWN * 0.6)
	if floor_hit.is_empty() or (floor_hit["normal"] as Vector3).y < CLIMB_MAX_NORMAL_Y:
		return false
	var top: Vector3 = floor_hit["position"] + Vector3.UP * 0.03
	var above := Vector3(global_position.x, maxf(top.y, global_position.y), global_position.z)
	if test_move(global_transform, above - global_position) \
			or test_move(Transform3D(global_basis, above), top - above):
		return false
	_climb_path = [above, top]
	_climb_path_ends_on_top = true
	_climb_stuck_time = 0.0
	return true


## Shift while walking off a tall edge turns around and holds the wall below.
func _try_climb_over_edge(heading: Vector3) -> bool:
	var ahead := global_position + heading * 0.5
	if not _climb_ray(
		ahead + Vector3.UP * 0.3, ahead + Vector3.DOWN * CLIMB_MIN_WALL_HEIGHT
	).is_empty():
		return false
	var below := global_position + heading * 1.0 + Vector3.DOWN * 0.5
	var hit := _climb_ray(below, below - heading * 1.8)
	if not _is_climbable(hit) or heading.dot(_flat_normal(hit)) < 0.5:
		return false
	var normal := _flat_normal(hit)
	var out: Vector3 = hit["position"] + normal * (CLIMB_BODY_RADIUS + 0.03)
	out.y = global_position.y + 0.03
	if test_move(Transform3D(global_basis, global_position + Vector3.UP * 0.03),
			out - global_position - Vector3.UP * 0.03):
		return false
	_climb_normal = hit["normal"]
	_climb_path = [out, out + Vector3.DOWN * 0.5]
	_climb_path_ends_on_top = false
	velocity = Vector3.ZERO
	_set_climbing(true)
	return true


func _climb_path_velocity(speed: float, delta: float) -> Vector3:
	var offset := _climb_path[0] - global_position
	return offset.normalized() * minf(speed, offset.length() / delta)


func _advance_climb_path(can_move: bool, moved: float, delta: float) -> void:
	if global_position.distance_to(_climb_path[0]) < 0.04:
		_climb_path.pop_front()
		_climb_stuck_time = 0.0
		if _climb_path.is_empty():
			velocity = Vector3.ZERO
			if _climb_path_ends_on_top:
				_set_climbing(false)
		return
	if not can_move or moved > 0.001:
		_climb_stuck_time = 0.0
		return
	# Something blocks the way: go back to hanging on the wall.
	_climb_stuck_time += delta
	if _climb_stuck_time >= CLIMB_STUCK_SECONDS:
		_climb_stuck_time = 0.0
		_climb_path.clear()


func _climb_probe(
	into: Vector3, height: float, reach: float, offset: Vector3 = Vector3.ZERO
) -> Dictionary:
	var from := global_position + offset + Vector3.UP * height
	var hit := _climb_ray(from, from + into * reach)
	return hit if _is_climbable(hit) else {}


func _climb_ray(from: Vector3, to: Vector3) -> Dictionary:
	var query := PhysicsRayQueryParameters3D.create(from, to, CLIMB_MASK, [get_rid()])
	return get_world_3d().direct_space_state.intersect_ray(query)


func _is_climbable(hit: Dictionary) -> bool:
	return not hit.is_empty() and hit["collider"] is StaticBody3D \
		and absf((hit["normal"] as Vector3).y) < CLIMB_MAX_NORMAL_Y


func _flat_normal(hit: Dictionary) -> Vector3:
	return _flat(hit["normal"])


func _flat(vector: Vector3) -> Vector3:
	return Vector3(vector.x, 0.0, vector.z).normalized()
