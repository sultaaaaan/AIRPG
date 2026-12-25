class_name UndeadSkeleton
extends Creature
## Server-authoritative undead enemy.
##
## The server runs a tiny state machine (idle -> chase -> attack) and syncs
## position at 15 Hz; clients interpolate. Turn Undead puts it into the TURNED
## state, where it cannot attack and flees from the cleric. Damage ends the
## turn early, matching the D&D condition.
##
## Steering is direct seek/flee rather than NavigationAgent3D: the arena is an
## open plane with a few crates, so a navmesh bake would add startup cost
## without helping much. move_and_slide() still slides around obstacles.

enum State {
	IDLE,
	CHASE,
	ATTACK,
	TURNED,
	FEARED,
	DEAD,
}

const GRAVITY: float = 20.0

## One weighted roll when the skeleton dies.
const LOOT_TABLE := [
	{"id": "potion_of_healing", "weight": 35, "min": 1, "max": 1},
	{"id": "alchemists_fire", "weight": 20, "min": 1, "max": 1},
	{"id": "arrow", "weight": 25, "min": 5, "max": 10},
	{"id": "healing_herb", "weight": 20, "min": 1, "max": 2},
]

@export var move_speed: float = 2.6
@export var aggro_range: float = 7.0
@export var attack_range: float = 1.9
@export var attack_cooldown: float = 1.2
@export var attack_bonus: int = 4
## Faces of the single damage die (1d6 + 2).
@export_range(1, 20, 1) var damage_dice: int = 6
@export var damage_bonus: int = 2
@export var sync_rate: float = 15.0
@export var remote_smoothing: float = 12.0

var _state: State = State.IDLE
var _target: Creature = null
var _attack_timer: float = 0.0
var _home_position: Vector3 = Vector3.ZERO
var _rng := RandomNumberGenerator.new()

var _sync_timer: float = 0.0
var _vitals_timer: float = 0.0
var _remote_position: Vector3 = Vector3.ZERO
var _remote_yaw: float = 0.0
var _has_remote_target: bool = false
var _time_since_sync: float = 0.0

var _normal_material: StandardMaterial3D
var _turned_material: StandardMaterial3D
var _frightened_material: StandardMaterial3D
var _charmed_material: StandardMaterial3D
var _poisoned_material: StandardMaterial3D
var _restrained_material: StandardMaterial3D
var _paralyzed_material: StandardMaterial3D
var _stunned_material: StandardMaterial3D

@onready var body: MeshInstance3D = $Body
@onready var name_label: Label3D = $NameLabel
@onready var health_label: Label3D = $HealthLabel
@onready var state_label: Label3D = $StateLabel


func _ready() -> void:
	creature_kind = Creature.Kind.UNDEAD
	faction = Creature.Faction.MONSTERS
	super._ready()
	_rng.randomize()
	_home_position = global_position
	status_changed.connect(_on_status_changed)
	_normal_material = StandardMaterial3D.new()
	_normal_material.albedo_color = Color(0.82, 0.8, 0.7)
	_normal_material.roughness = 0.9
	_turned_material = StandardMaterial3D.new()
	_turned_material.albedo_color = Color(0.55, 0.68, 0.9)
	_turned_material.emission_enabled = true
	_turned_material.emission = Color(0.25, 0.4, 0.8)
	_turned_material.emission_energy_multiplier = 0.8
	_frightened_material = StandardMaterial3D.new()
	_frightened_material.albedo_color = Color(0.62, 0.48, 0.78)
	_frightened_material.emission_enabled = true
	_frightened_material.emission = Color(0.42, 0.2, 0.7)
	_frightened_material.emission_energy_multiplier = 0.7
	_charmed_material = StandardMaterial3D.new()
	_charmed_material.albedo_color = Color(0.9, 0.76, 0.42)
	_charmed_material.emission_enabled = true
	_charmed_material.emission = Color(0.8, 0.55, 0.12)
	_charmed_material.emission_energy_multiplier = 0.7
	_poisoned_material = StandardMaterial3D.new()
	_poisoned_material.albedo_color = Color(0.52, 0.78, 0.4)
	_poisoned_material.emission_enabled = true
	_poisoned_material.emission = Color(0.18, 0.55, 0.12)
	_poisoned_material.emission_energy_multiplier = 0.6
	_restrained_material = StandardMaterial3D.new()
	_restrained_material.albedo_color = Color(0.55, 0.62, 0.7)
	_restrained_material.emission_enabled = true
	_restrained_material.emission = Color(0.2, 0.3, 0.45)
	_restrained_material.emission_energy_multiplier = 0.5
	_paralyzed_material = StandardMaterial3D.new()
	_paralyzed_material.albedo_color = Color(0.45, 0.78, 0.9)
	_paralyzed_material.emission_enabled = true
	_paralyzed_material.emission = Color(0.1, 0.5, 0.8)
	_paralyzed_material.emission_energy_multiplier = 0.8
	_stunned_material = StandardMaterial3D.new()
	_stunned_material.albedo_color = Color(0.92, 0.88, 0.4)
	_stunned_material.emission_enabled = true
	_stunned_material.emission = Color(0.8, 0.65, 0.1)
	_stunned_material.emission_energy_multiplier = 0.7
	body.material_override = _normal_material
	name_label.text = display_name
	_remote_position = global_position
	_apply_visuals()
	_update_labels()


# --- server AI --------------------------------------------------------------

func _physics_process(delta: float) -> void:
	if not _is_server_context() or not is_alive:
		return

	# Outside combat the skeleton only watches for a nearby player and starts
	# the encounter. All movement and attacks happen inside its turn.
	if in_combat:
		return

	_apply_gravity(delta)
	move_and_slide()
	_sync_tick(delta)

	var manager = get_combat_manager()
	if manager == null or manager.active or manager.is_calm(self):
		return
	var target := _find_target()
	if target != null:
		manager.start_combat(self, target)


## Called by CombatManager on the skeleton's turn. Moves up to its speed budget
## and makes one attack if the target is in reach.
func take_combat_turn(_combat: Node) -> void:
	if not is_alive or not is_current_turn:
		return
	if is_incapacitated():
		return

	if is_turned():
		_set_state(State.TURNED)
		await _move_away(turn_source)
		return
	if is_frightened():
		_set_state(State.FEARED)
		await _move_away(fright_source)
		return

	var target := find_combat_target(INF)
	if target == null:
		return
	_set_state(State.CHASE)
	await _move_into_range(target)
	if not is_alive or not action_available:
		return
	if in_melee_reach(target, attack_range):
		_set_state(State.ATTACK)
		if spend_action():
			_attack(target)


## Master-played attack: same roll as the AI turn, but triggered from the
## world-master console instead of `take_combat_turn`.
func master_attack(target: Creature) -> bool:
	if not is_alive or target == null or not target.is_alive:
		return false
	if not action_available:
		return false
	if not in_melee_reach(target, attack_range):
		return false
	if not spend_action():
		return false
	_set_state(State.ATTACK)
	_attack(target)
	return true


func master_teleport(position: Vector3) -> void:
	super.master_teleport(position)
	if multiplayer.has_multiplayer_peer() \
			and not (multiplayer.multiplayer_peer is OfflineMultiplayerPeer):
		_sync_state.rpc(global_position, rotation.y)


func _move_into_range(target: Creature) -> void:
	while movement_left > 0.05 and is_alive:
		if _flat_distance(target.global_position) <= attack_range * 0.9:
			break
		var direction := target.global_position - global_position
		direction.y = 0.0
		if direction.length_squared() < 0.001:
			break
		direction = direction.normalized()
		velocity.x = direction.x * move_speed
		velocity.z = direction.z * move_speed
		_face_towards(target.global_position, get_physics_process_delta_time())
		var before := global_position
		_apply_gravity(get_physics_process_delta_time())
		move_and_slide()
		var moved := _flat_distance(before)
		spend_movement(moved)
		_sync_tick(get_physics_process_delta_time())
		if moved < 0.001:
			break
		await get_tree().physics_frame
	_stop_horizontal()


func _move_away(source: Vector3) -> void:
	while movement_left > 0.05 and is_alive:
		var away := global_position - source
		away.y = 0.0
		if away.length_squared() < 0.01:
			away = -global_transform.basis.z
		away = away.normalized()
		velocity.x = away.x * move_speed
		velocity.z = away.z * move_speed
		_face_towards(global_position + away, get_physics_process_delta_time())
		var before := global_position
		_apply_gravity(get_physics_process_delta_time())
		move_and_slide()
		var moved := _flat_distance(before)
		spend_movement(moved)
		_sync_tick(get_physics_process_delta_time())
		if moved < 0.001:
			break
		await get_tree().physics_frame
	_stop_horizontal()


func _find_target() -> Creature:
	return find_nearest_hostile(aggro_range)


func max_attack_range_units() -> float:
	return attack_range + 0.2


func _attack(target: Creature) -> void:
	show_action(&"swing", target.global_position)
	if is_invisible() and invisible_break_on_attack:
		break_invisibility()
	var natural := _rng.randi_range(1, 20)
	var advantage := target.is_restrained()
	var disadvantage := is_poisoned() or target.has_attacker_disadvantage()
	if advantage != disadvantage:
		var second := _rng.randi_range(1, 20)
		natural = maxi(natural, second) if advantage else mini(natural, second)
	var total := natural + attack_bonus
	var hit := natural != 1 and (natural == 20 or total >= target.armor_class)
	if not hit:
		target.notify_combat("Скелет промахнулся: %d против КД %d." % [total, target.armor_class], false)
		return
	var critical := natural == 20 or target.is_paralyzed()
	if critical and target.is_crit_immune():
		critical = false
	var damage := damage_bonus
	for _index in (2 if critical else 1):
		damage += _rng.randi_range(1, damage_dice)
	damage = target.modify_incoming_damage(damage, &"slashing")
	target.note_damage_type(&"slashing")
	target.receive_damage.rpc(damage)
	if critical and target is PlayerCharacter:
		(target as PlayerCharacter).server_wear_armor(1)
	target.notify_combat("%s по «%s»: %d урона." % [
		"Критический удар скелета" if critical else "Скелет попал",
		target.nickname,
		damage,
	], false)


func _flee_from(delta: float, source: Vector3) -> void:
	var away := global_position - source
	away.y = 0.0
	if away.length_squared() < 0.01:
		away = -global_transform.basis.z
	away = away.normalized()
	velocity.x = away.x * move_speed
	velocity.z = away.z * move_speed
	_face_towards(global_position + away, delta)


func _move_toward_point(point: Vector3, delta: float, speed: float) -> void:
	var direction := point - global_position
	direction.y = 0.0
	if direction.length_squared() < 0.04:
		_stop_horizontal()
		return
	direction = direction.normalized()
	velocity.x = direction.x * speed
	velocity.z = direction.z * speed
	_face_towards(point, delta)


func _face_towards(point: Vector3, delta: float) -> void:
	var direction := point - global_position
	direction.y = 0.0
	if direction.length_squared() < 0.0001:
		return
	var target_yaw := atan2(-direction.x, -direction.z)
	rotation.y = lerp_angle(rotation.y, target_yaw, minf(1.0, 10.0 * delta))


func _stop_horizontal() -> void:
	velocity.x = 0.0
	velocity.z = 0.0


func _apply_gravity(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= GRAVITY * delta
	else:
		velocity.y = 0.0


func _flat_distance(point: Vector3) -> float:
	return Vector2(global_position.x, global_position.z).distance_to(Vector2(point.x, point.z))


func get_respawn_position() -> Vector3:
	return _home_position


func _set_state(new_state: State) -> void:
	_state = new_state


func _sync_tick(delta: float) -> void:
	_sync_timer += delta
	_vitals_timer += delta
	if _vitals_timer >= 2.0:
		# Periodically refresh HP/status so late joiners do not show stale values.
		_vitals_timer = 0.0
		_sync_vitals()
	if _sync_timer < 1.0 / sync_rate:
		return
	_sync_timer = 0.0
	if multiplayer.has_multiplayer_peer():
		_sync_state.rpc(global_position, rotation.y)


# --- damage, death, revival -------------------------------------------------

func _on_vitals_changed() -> void:
	_update_labels()


func _on_alive_changed(alive: bool) -> void:
	body.visible = alive
	name_label.visible = alive
	health_label.visible = alive
	state_label.visible = alive
	if alive:
		_state = State.IDLE
	else:
		_state = State.DEAD
		_stop_horizontal()
		velocity = Vector3.ZERO
	_apply_visuals()
	_update_labels()


func _on_death() -> void:
	# The arena has one skeleton and it does not respawn after defeat.
	_sync_vitals()
	_drop_loot()


func _drop_loot() -> void:
	var drop := LootTable.roll(LOOT_TABLE, _rng)
	if drop.is_empty():
		return
	var definition := ItemDatabase.find(StringName(str(drop.get("id", ""))))
	if definition == null:
		return
	var game := _game_node()
	if game == null or not game.has_method("spawn_dropped_item"):
		return
	var instance := ItemInstance.create(definition, int(drop.get("quantity", 1)))
	game.spawn_dropped_item(instance, global_position + Vector3(0.0, 0.1, 0.0))


func _game_node() -> Node:
	var scene := get_tree().current_scene
	if scene != null and scene.has_method("spawn_dropped_item"):
		return scene
	var current: Node = get_parent()
	while current != null:
		if current.has_method("spawn_dropped_item"):
			return current
		current = current.get_parent()
	return null


func _on_revived() -> void:
	_state = State.IDLE
	_attack_timer = 0.0
	_sync_timer = 0.0
	_sync_vitals()
	if multiplayer.has_multiplayer_peer():
		_sync_state.rpc(global_position, rotation.y)


func _on_status_applied(turned: bool) -> void:
	super._on_status_applied(turned)
	_state = State.TURNED if turned else State.FEARED


func _on_status_changed() -> void:
	if is_turned():
		_state = State.TURNED
	elif is_frightened():
		_state = State.FEARED
	elif _state == State.TURNED or _state == State.FEARED:
		_state = State.IDLE
	_apply_visuals()
	_update_labels()


# --- multiplayer sync -------------------------------------------------------

@rpc("authority", "call_local", "unreliable_ordered", 1)
func _sync_state(new_position: Vector3, yaw: float) -> void:
	if _is_server_context():
		return
	_remote_position = new_position
	_remote_yaw = yaw
	_has_remote_target = true
	_time_since_sync = 0.0


@rpc("authority", "call_local", "reliable")
func _vitals_sync(hp: int) -> void:
	if _is_server_context():
		return
	current_hp = clampi(hp, 0, max_hp)
	health_changed.emit(current_hp, max_hp)
	_on_vitals_changed()


func _sync_vitals() -> void:
	if not _is_server_context():
		return
	if multiplayer.has_multiplayer_peer():
		_vitals_sync.rpc(current_hp)


func _process(delta: float) -> void:
	super._process(delta)
	if _is_server_context():
		return

	if not _has_remote_target:
		return
	_time_since_sync += delta
	var ahead := minf(_time_since_sync, 0.25)
	var predicted := _remote_position
	predicted.y = global_position.y
	var weight := minf(1.0, remote_smoothing * delta)
	global_position = global_position.lerp(predicted, weight)
	rotation.y = lerp_angle(rotation.y, _remote_yaw, weight)


# --- visuals ----------------------------------------------------------------

func _apply_visuals() -> void:
	if not is_instance_valid(body):
		return
	var shown := is_alive and not is_invisible()
	body.visible = shown
	name_label.visible = shown
	health_label.visible = shown
	state_label.visible = shown
	if is_turned():
		body.material_override = _turned_material
	elif is_frightened():
		body.material_override = _frightened_material
	elif is_charmed():
		body.material_override = _charmed_material
	elif is_poisoned():
		body.material_override = _poisoned_material
	elif is_restrained():
		body.material_override = _restrained_material
	elif is_paralyzed():
		body.material_override = _paralyzed_material
	elif is_stunned():
		body.material_override = _stunned_material
	else:
		body.material_override = _normal_material


func _update_labels() -> void:
	if not is_instance_valid(health_label):
		return
	health_label.text = vitals_line()
	if is_turned():
		state_label.text = "ОБРАЩЁН %.0f" % turned_time
	elif is_frightened():
		state_label.text = "ИСПУГАН %.0f" % frightened_time
	else:
		state_label.text = ""
