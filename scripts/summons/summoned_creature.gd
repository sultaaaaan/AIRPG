class_name SummonedCreature
extends Creature
## A temporary ally created by an item.
##
## The server spawns it through `SummonService` and owns its lifetime: a timer,
## the owner's death and its own death all despawn it. In combat it reuses the
## skeleton's direct seek/attack steering instead of a NavigationAgent3D, which
## matches the open test arena and keeps the node cheap.
##
## Clients receive the node from the `MultiplayerSpawner` with the same stat
## payload and interpolate its position from 15 Hz snapshots.

const GRAVITY: float = 20.0
const SYNC_RATE: float = 15.0
## Altitude above the floor that flying summons keep while idle or moving.
const HOVER_HEIGHT: float = 1.6
const HOVER_RESPONSE: float = 4.0
const FLIGHT_ACCELERATION: float = 12.0

## Runtime identity, filled from the spawn payload before the node enters tree.
var owner_name: String = ""
var owner_creature: Creature = null
var summon_item_id: StringName = &""
var source_uid: int = 0
var duration_sec: float = 3600.0
var despawn_on_death: bool = true
var summon_service: Node = null

@export var move_speed: float = 2.6
@export var attack_range: float = 1.9
@export var attack_bonus: int = 4
## Dice expression such as "2d6"; the default matches a medium beast bite.
@export var damage_dice: String = "1d6"
@export var damage_bonus: int = 0
@export var damage_type: StringName = &"piercing"
@export var follow_distance: float = 2.4
@export var remote_smoothing: float = 12.0

var _rng := RandomNumberGenerator.new()
var _spawn_position: Vector3 = Vector3.ZERO
var _expires_at_ms: int = 0
var _despawning: bool = false
var _had_owner: bool = false

var _sync_timer: float = 0.0
var _vitals_timer: float = 0.0
var _remote_position: Vector3 = Vector3.ZERO
var _remote_yaw: float = 0.0
var _has_remote_target: bool = false
var _time_since_sync: float = 0.0

var _normal_material: StandardMaterial3D

@onready var body: MeshInstance3D = $Body
@onready var name_label: Label3D = $NameLabel
@onready var health_label: Label3D = $HealthLabel
@onready var state_label: Label3D = $StateLabel


## Called by the spawner on every peer, before the node is added to the tree.
func setup_from_payload(data: Dictionary) -> void:
	owner_name = str(data.get("owner", ""))
	summon_item_id = StringName(str(data.get("item_id", "")))
	source_uid = int(data.get("source_uid", 0))
	duration_sec = maxf(0.0, float(data.get("duration_sec", 3600.0)))
	despawn_on_death = bool(data.get("despawn_on_death", true))
	faction = int(data.get("faction", SummonProfile.FACTION_PLAYERS))
	_spawn_position = data.get("position", Vector3.ZERO)

	var stats: Dictionary = data.get("stats", {}) if data.get("stats") is Dictionary else {}
	display_name = str(stats.get("display_name", data.get("display_name", "Призванное существо")))
	nickname = display_name
	creature_kind = _kind_from_value(stats.get("creature_kind", Creature.Kind.BEAST))

	max_hp = maxi(1, int(stats.get("max_hp", 10)))
	armor_class = maxi(1, int(stats.get("armor_class", 10)))
	speed_ft = maxi(0, int(stats.get("speed_ft", 30)))
	innate_fly_speed_ft = maxi(0, int(stats.get("fly_speed_ft", 0)))
	level = maxi(1, int(stats.get("level", 1)))
	initiative_bonus = int(stats.get("initiative_bonus", 0))
	move_speed = maxf(0.5, float(maxi(speed_ft, innate_fly_speed_ft)) * 0.2)

	attack_bonus = int(stats.get("attack_bonus", 0))
	damage_dice = str(stats.get("damage_dice", "1d6"))
	damage_bonus = int(stats.get("damage_bonus", 0))
	damage_type = StringName(str(stats.get("damage_type", "bludgeoning")))
	var reach_ft := maxi(5, int(stats.get("reach_ft", 5)))
	attack_range = maxf(1.6, float(reach_ft) * 0.2 + 0.9)


func _ready() -> void:
	super._ready()
	add_to_group("summons")
	_rng.randomize()
	status_changed.connect(_on_status_changed)
	_normal_material = StandardMaterial3D.new()
	_normal_material.albedo_color = Color(0.34, 0.62, 0.36)
	_normal_material.roughness = 0.8
	body.material_override = _normal_material
	name_label.text = display_name
	global_position = _spawn_position
	_remote_position = global_position
	_update_labels()
	if _is_server_context():
		_expires_at_ms = Time.get_ticks_msec() + int(duration_sec * 1000.0)


# --- server lifetime --------------------------------------------------------

func _process(delta: float) -> void:
	super._process(delta)
	if _is_server_context():
		_server_tick()
		return
	_remote_tick(delta)


func _server_tick() -> void:
	if not is_alive or _despawning:
		return
	var now := Time.get_ticks_msec()
	if duration_sec > 0.0 and now >= _expires_at_ms:
		_despawn(&"duration")
		return

	var owner := get_owner_creature()
	if owner == null:
		if _had_owner:
			_despawn(&"owner")
		return
	_had_owner = true
	if not owner.is_alive:
		_despawn(&"owner")


func _despawn(reason: StringName) -> void:
	if _despawning:
		return
	_despawning = true
	if summon_service != null and is_instance_valid(summon_service) \
			and summon_service.has_method("despawn"):
		summon_service.despawn(self, reason)
	else:
		queue_free()


## Resolves the owner lazily: on a client the player node may arrive after the
## summon, and the name is the only identity that survives the spawn payload.
func get_owner_creature() -> Creature:
	if owner_creature != null and is_instance_valid(owner_creature):
		return owner_creature
	if owner_name.is_empty():
		return null
	for node in get_tree().get_nodes_in_group("creatures"):
		if node is Creature and str(node.name) == owner_name:
			owner_creature = node as Creature
			return owner_creature
	return null


# --- server AI --------------------------------------------------------------

func _physics_process(delta: float) -> void:
	if not _is_server_context() or not is_alive:
		return
	# Movement inside combat happens inside take_combat_turn().
	if in_combat:
		return
	if has_flight():
		_maintain_altitude(delta)
	else:
		_apply_gravity(delta)
	_follow_owner(delta)
	move_and_slide()
	_sync_tick(delta)


func _follow_owner(delta: float) -> void:
	var owner := get_owner_creature()
	if owner == null or not owner.is_alive:
		_stop_horizontal()
		return
	if _flat_distance(owner.global_position) <= follow_distance:
		_stop_horizontal()
		return
	var direction := owner.global_position - global_position
	direction.y = 0.0
	if direction.length_squared() < 0.0001:
		_stop_horizontal()
		return
	direction = direction.normalized()
	var speed := move_speed * 0.8
	velocity.x = direction.x * speed
	velocity.z = direction.z * speed
	_face_towards(owner.global_position, delta)


## Called by CombatManager on the summon's turn. Runs the same seek-and-attack
## loop as the skeleton, using the profile's reach and damage.
func take_combat_turn(_combat: Node) -> void:
	if not is_alive or not is_current_turn:
		return
	if is_incapacitated():
		return
	# When the summoner has got away, the summon breaks off as well.
	var owner := get_owner_creature()
	if owner != null and _combat != null and _combat.has_escaped(owner) and FleeBehavior.has_way_out(self):
		fleeing = true
		await FleeBehavior.run(self, move_speed, func(delta: float) -> void:
			if has_flight():
				_maintain_altitude(delta)
			else:
				_apply_gravity(delta))
		return
	var target := find_combat_target(INF) if _combat != null else find_nearest_hostile(INF)
	if target == null:
		await get_tree().process_frame
		return

	await _move_into_range(target)
	if not is_alive or not action_available:
		return
	if in_melee_reach(target, attack_range):
		if spend_action():
			_attack(target)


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
		if has_flight():
			_maintain_altitude(get_physics_process_delta_time())
		else:
			_apply_gravity(get_physics_process_delta_time())
		move_and_slide()
		var moved := _flat_distance(before)
		spend_movement(moved)
		_sync_tick(get_physics_process_delta_time())
		if moved < 0.001:
			break
		await get_tree().physics_frame
	_stop_horizontal()


func max_attack_range_units() -> float:
	return attack_range + 0.2


func _attack(target: Creature) -> void:
	show_action(&"attack", target.global_position)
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
		_notify_owner("%s промахнулся: %d против КД %d." % [
			display_name, total, target.armor_class,
		], false)
		target.notify_combat("%s промахнулся." % display_name, false)
		return

	var critical := natural == 20 or target.is_paralyzed()
	if critical and target.is_crit_immune():
		critical = false
	var damage := damage_bonus + _roll_damage(critical)
	damage = target.modify_incoming_damage(damage, damage_type)
	_apply_damage(target, damage, damage_type)
	var verb := "Критический удар" if critical else "Попадание"
	_notify_owner("%s по «%s»: %d урона." % [verb, target.nickname, damage], false)
	target.notify_combat("%s по «%s»: %d урона." % [display_name, target.nickname, damage], false)


func _roll_damage(critical: bool) -> int:
	var parts := damage_dice.split("d", false, 1)
	if parts.size() != 2:
		return 0
	var count := maxi(0, int(parts[0])) * (2 if critical else 1)
	var faces := maxi(1, int(parts[1]))
	var total := 0
	for _index in count:
		total += _rng.randi_range(1, faces)
	return total


func _apply_damage(target: Creature, amount: int, damage_type: StringName = &"") -> void:
	if target == null or amount <= 0:
		return
	target.note_damage_type(damage_type)
	if _has_peers(target):
		target.receive_damage.rpc(amount)
	else:
		target.receive_damage(amount)


func _notify_owner(text: String, hit: bool) -> void:
	var owner := get_owner_creature()
	if owner != null:
		owner.notify_combat(text, hit)


# --- damage, death ----------------------------------------------------------

func _on_vitals_changed() -> void:
	_update_labels()


func _on_alive_changed(alive: bool) -> void:
	body.visible = alive
	name_label.visible = alive
	health_label.visible = alive
	state_label.visible = alive
	if not alive:
		_stop_horizontal()
		velocity = Vector3.ZERO
	_update_labels()


func _on_death() -> void:
	_sync_vitals()
	if despawn_on_death:
		_despawn(&"death")


func _on_status_changed() -> void:
	if not is_instance_valid(body):
		return
	var shown := is_alive and not is_invisible()
	body.visible = shown
	name_label.visible = shown
	health_label.visible = shown
	state_label.visible = shown
	_update_labels()


# --- movement helpers -------------------------------------------------------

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


## Keeps a flying summon at HOVER_HEIGHT above the world geometry. The server
## raycasts down so crates and future raised ground work without extra data.
func _maintain_altitude(delta: float) -> void:
	var target := _ground_height() + HOVER_HEIGHT
	var desired := clampf(
		(target - global_position.y) * HOVER_RESPONSE,
		-move_speed * 0.8,
		move_speed * 0.8
	)
	velocity.y = move_toward(velocity.y, desired, FLIGHT_ACCELERATION * delta)


func _ground_height() -> float:
	var space := get_world_3d().direct_space_state
	if space == null:
		return _spawn_position.y
	var query := PhysicsRayQueryParameters3D.create(
		global_position + Vector3.UP * 0.1,
		global_position + Vector3.DOWN * 100.0
	)
	query.collision_mask = 1
	query.exclude = [get_rid()]
	var hit := space.intersect_ray(query)
	if hit.is_empty():
		return _spawn_position.y
	var point: Vector3 = hit.get("position", global_position)
	return WaterVolume.ground_or_surface(self, point.y)


func _flat_distance(point: Vector3) -> float:
	return Vector2(global_position.x, global_position.z).distance_to(Vector2(point.x, point.z))


func _has_peers(node: Node) -> bool:
	return node.multiplayer.has_multiplayer_peer() \
		and not node.multiplayer.get_peers().is_empty()


# --- multiplayer sync -------------------------------------------------------

func _sync_tick(delta: float) -> void:
	_sync_timer += delta
	_vitals_timer += delta
	if _vitals_timer >= 2.0:
		_vitals_timer = 0.0
		_sync_vitals()
	if _sync_timer < 1.0 / SYNC_RATE:
		return
	_sync_timer = 0.0
	if multiplayer.has_multiplayer_peer():
		_sync_state.rpc(global_position, rotation.y)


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
	_update_labels()


func _sync_vitals() -> void:
	if not _is_server_context():
		return
	if multiplayer.has_multiplayer_peer():
		_vitals_sync.rpc(current_hp)


func _remote_tick(delta: float) -> void:
	if not _has_remote_target:
		return
	_time_since_sync += delta
	var predicted := _remote_position
	# Ground creatures keep their local height so step interpolation never digs
	# into the floor; flyers must interpolate vertically to look airborne.
	if not has_flight():
		predicted.y = global_position.y
	var weight := minf(1.0, remote_smoothing * delta)
	global_position = global_position.lerp(predicted, weight)
	rotation.y = lerp_angle(rotation.y, _remote_yaw, weight)


# --- helpers ----------------------------------------------------------------

func _kind_from_value(value: Variant) -> int:
	if value is int or value is float:
		return int(value)
	var key := StringName(str(value))
	for kind in Creature.KIND_KEYS:
		if Creature.KIND_KEYS[kind] == key:
			return kind
	return Creature.Kind.BEAST


func _update_labels() -> void:
	if not is_instance_valid(health_label):
		return
	health_label.text = vitals_line()
	if not is_alive:
		state_label.text = "ИСЧЕЗ"
	elif is_frightened():
		state_label.text = "ИСПУГАН %.0f" % frightened_time
	else:
		state_label.text = ""
