class_name FleeBehavior
extends RefCounted
## Server-side morale and running away, shared by monsters and summons.
##
## `wants_to_flee` answers "should this creature give up now?", `run` spends the
## turn on getting away. Leaving the fight itself is decided by CombatManager
## once the runner is far enough from every enemy.

## Kinds that have no fear or no mind to feel it with.
const FEARLESS_KINDS: Array[int] = [
	Creature.Kind.UNDEAD,
	Creature.Kind.CONSTRUCT,
	Creature.Kind.OOZE,
	Creature.Kind.PLANT,
]
const MORALE_DC: int = 10
## The last one standing loses heart earlier.
const ALONE_HP_RATIO: float = 0.5
## A healed runner turns back once it is this far above its threshold.
const RECOVER_MARGIN: float = 0.25
const DIRECTIONS: int = 16
const PROBE_DISTANCE: float = 3.0
const MAX_DROP: float = 4.0
const STEER_FRAMES: int = 6
const DASH_SPEED_FACTOR: float = 1.6


static func is_fearless(creature: Creature) -> bool:
	return creature.creature_kind in FEARLESS_KINDS \
		or creature.has_status_immunity(&"frightened")


static func threats_to(creature: Creature) -> Array[Creature]:
	var out: Array[Creature] = []
	for node in creature.get_tree().get_nodes_in_group("creatures"):
		var other := node as Creature
		if other == null or not other.is_alive or not other.in_combat:
			continue
		if creature.is_hostile_to(other):
			out.append(other)
	return out


## Badly hurt, not winning, not fearless, and failed a Wisdom save.
static func wants_to_flee(
	creature: Creature, combat: Node, hp_ratio: float, rng: RandomNumberGenerator
) -> bool:
	if is_fearless(creature):
		return false
	var threats := threats_to(creature)
	if threats.is_empty():
		return false

	var threshold := hp_ratio
	if combat != null and combat.has_method("is_last_of_side") \
			and bool(combat.call("is_last_of_side", creature)):
		threshold = maxf(threshold, ALONE_HP_RATIO)
	var health := float(creature.current_hp) / float(maxi(1, creature.max_hp))
	if creature.fleeing:
		return health <= threshold + RECOVER_MARGIN
	if health > threshold:
		return false

	# Almost won: the enemies together have less health than this creature.
	var enemy_hp := 0
	for threat in threats:
		enemy_hp += maxi(0, threat.current_hp)
	if enemy_hp < creature.current_hp:
		return false
	return not bool(creature.roll_saving_throw(&"wisdom", MORALE_DC, rng).get("success", false))


## False when cornered: no direction leads farther from the enemies.
static func has_way_out(creature: Creature) -> bool:
	return best_direction(creature, threats_to(creature)) != Vector3.ZERO


## Direction that ends up farthest from the nearest enemy without running into
## a wall or off the edge of the world. ZERO when there is none.
static func best_direction(
	creature: Creature, threats: Array[Creature], current: Vector3 = Vector3.ZERO
) -> Vector3:
	if threats.is_empty():
		return Vector3.ZERO
	var position := creature.global_position
	var best := Vector3.ZERO
	var best_score := _nearest_distance(position, threats) + 0.3
	for index in DIRECTIONS:
		var direction := Vector3.FORWARD.rotated(Vector3.UP, TAU * float(index) / DIRECTIONS)
		var point := position + direction * PROBE_DISTANCE
		var score := _nearest_distance(point, threats)
		# Keeps the runner from jittering between two equal directions.
		if current != Vector3.ZERO:
			score += maxf(0.0, direction.dot(current)) * 0.2
		if score <= best_score or not _is_passable(creature, direction, point):
			continue
		best = direction
		best_score = score
	return best


## Runs until the movement budget is spent. Dashes with the action if it is
## still available. `vertical` applies gravity or hovering for one frame.
static func run(creature: Creature, speed: float, vertical: Callable) -> void:
	var pace := speed
	if creature.movement_left > 0.0 and creature.action_available and creature.spend_action():
		creature.grant_dash()
		pace *= DASH_SPEED_FACTOR
	var direction := Vector3.ZERO
	var frame := 0
	while creature.movement_left > 0.05 and creature.is_alive and creature.is_current_turn:
		if frame % STEER_FRAMES == 0:
			direction = best_direction(creature, threats_to(creature), direction)
		frame += 1
		if direction == Vector3.ZERO:
			break
		var delta := creature.get_physics_process_delta_time()
		creature.velocity.x = direction.x * pace
		creature.velocity.z = direction.z * pace
		creature.call("_face_towards", creature.global_position + direction, delta)
		vertical.call(delta)
		var before := creature.global_position
		creature.move_and_slide()
		var moved := creature._flat_distance_to(before)
		creature.spend_movement(moved)
		creature.call("_sync_tick", delta)
		if moved < 0.001:
			break
		await creature.get_tree().physics_frame
		if not is_instance_valid(creature):
			return
	creature.velocity.x = 0.0
	creature.velocity.z = 0.0


static func _nearest_distance(point: Vector3, threats: Array[Creature]) -> float:
	var nearest := INF
	for threat in threats:
		nearest = minf(nearest, threat._flat_distance_to(point))
	return nearest


static func _is_passable(creature: Creature, direction: Vector3, point: Vector3) -> bool:
	# Lifted a little so the floor itself does not count as an obstacle.
	var from := creature.global_transform.translated(Vector3.UP * 0.15)
	if creature.test_move(from, direction * PROBE_DISTANCE * 0.5):
		return false
	if creature.has_flight():
		return true
	var space := creature.get_world_3d().direct_space_state
	var query := PhysicsRayQueryParameters3D.create(
		point + Vector3.UP * 1.0, point + Vector3.DOWN * MAX_DROP, 1
	)
	query.exclude = [creature.get_rid()]
	return not space.intersect_ray(query).is_empty()
