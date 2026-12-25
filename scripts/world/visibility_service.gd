class_name VisibilityService
extends Node
## Server-computed fog of war.
##
## Each player peer gets a snapshot of creature node names it can see. Clients
## hide every other creature. This is presentation-level filtering: the server
## still owns the world and all combat, and a modified client could reveal data.
## True per-peer replication is a later concern.
##
## Visibility rules: distance, line of sight (raycast against static geometry),
## invisibility, darkness, darkvision and lamps (a creature standing in the
## light of a torch or campfire is seen as by day). The master mode override
## shows all.

const REFRESH_INTERVAL: float = 0.35

@export var view_range_ft: int = 60
@export var dark_range_ft: int = 30

var _forced_visible: Dictionary = {}
var _forced_hidden: Dictionary = {}
var _last_snapshot: Dictionary = {}
var _master_override: bool = false
var _timer: float = 0.0


func _ready() -> void:
	add_to_group("visibility_service")


func _process(delta: float) -> void:
	if not _is_server_context():
		return
	_timer += delta
	if _timer < REFRESH_INTERVAL:
		return
	_timer = 0.0
	refresh_now()


func refresh_now() -> void:
	if not _is_server_context():
		return
	var game := get_parent()
	var local: PlayerCharacter = null
	if game != null and game.has_method("_find_local_player"):
		local = game._find_local_player()
	if not NetworkManager.is_online():
		if local != null:
			apply_visibility(_visible_names_for(local))
		return

	var peers: Array[int] = [1]
	for peer_id in multiplayer.get_peers():
		peers.append(int(peer_id))
	for peer_id in peers:
		var observer := _player_for_peer(peer_id)
		if observer == null:
			continue
		var names := _visible_names_for(observer)
		if peer_id == 1:
			apply_visibility(names)
		else:
			apply_visibility.rpc_id(peer_id, names)


func set_master_override(enabled: bool) -> void:
	_master_override = enabled
	if enabled:
		_show_all()
	else:
		apply_visibility(_last_snapshot.get("names", []))


func force_visible(creature: Creature, visible: bool) -> void:
	if creature == null:
		return
	var key := str(creature.name)
	if visible:
		_forced_visible[key] = true
		_forced_hidden.erase(key)
	else:
		_forced_hidden[key] = true
		_forced_visible.erase(key)
	refresh_now()


func clear_forces() -> void:
	_forced_visible.clear()
	_forced_hidden.clear()
	refresh_now()


func _visible_names_for(observer: PlayerCharacter) -> Array:
	var names: Array = [str(observer.name)]
	for node in get_tree().get_nodes_in_group("creatures"):
		if not (node is Creature):
			continue
		var creature := node as Creature
		if creature == observer or not creature.is_alive:
			continue
		if _is_visible(observer, creature):
			names.append(str(creature.name))
	return names


func _is_visible(observer: PlayerCharacter, target: Creature) -> bool:
	var key := str(target.name)
	if _forced_hidden.has(key):
		return false
	if _forced_visible.has(key):
		return true
	var distance := _flat_distance(observer.global_position, target.global_position)
	if target.is_invisible():
		var reveals := observer.has_method("reveals_invisible") \
			and bool(observer.call("reveals_invisible", distance))
		if not reveals:
			return false
	if distance > _view_range_units(observer, target) and not _sees_afar(observer, target, distance):
		return false
	# Ring of X-Ray Vision: walls stop mattering inside its 30 ft radius.
	if observer.has_method("applies_x_ray") and bool(observer.call("applies_x_ray", distance)):
		return true
	return _has_line_of_sight(observer, target)


## Server-side: may this hero see (and therefore target) the creature?
func can_see(observer: PlayerCharacter, target: Creature) -> bool:
	return _is_visible(observer, target)


## Fog must not be shorter than the bow: in daylight a hero sees as far as the
## held weapon reaches. Opponents in the same fight are seen even at night.
## Line of sight is still required afterwards.
func _sees_afar(observer: PlayerCharacter, target: Creature, distance: float) -> bool:
	if observer.in_combat and target.in_combat:
		return true
	if _is_in_darkness(target):
		return false
	return observer.has_ranged_attack() and distance <= observer._attack_reach_units()


func _view_range_units(observer: PlayerCharacter, target: Creature) -> float:
	var range_ft := view_range_ft
	if observer.has_method("vision_range_bonus_ft"):
		range_ft += int(observer.call("vision_range_bonus_ft"))
	if _is_in_darkness(target):
		var darkvision := 0
		if observer.has_method("darkvision_ft"):
			darkvision = int(observer.darkvision_ft())
		range_ft = maxi(dark_range_ft, darkvision) if darkvision > 0 else dark_range_ft
	return float(range_ft) * 0.2


## Night, and no burning torch, lantern or campfire near the creature.
func _is_in_darkness(target: Creature) -> bool:
	var cycle := get_tree().get_first_node_in_group("day_night")
	if cycle == null or not cycle.has_method("is_dark") or not bool(cycle.is_dark()):
		return false
	var point := target.sight_point()
	for node in get_tree().get_nodes_in_group("night_lights"):
		if node is NightLight and (node as NightLight).illuminates(point):
			return false
	return true


func _has_line_of_sight(observer: Creature, target: Creature) -> bool:
	var from := observer.sight_point()
	var to := target.sight_point()
	var query := PhysicsRayQueryParameters3D.create(from, to, 1)
	query.exclude = [observer.get_rid()]
	var hit := observer.get_world_3d().direct_space_state.intersect_ray(query)
	return hit.is_empty()


func _player_for_peer(peer_id: int) -> PlayerCharacter:
	var game := get_parent()
	if game == null:
		return null
	var root := game.get_node_or_null("Players")
	if root == null:
		return null
	return root.get_node_or_null(str(peer_id)) as PlayerCharacter


@rpc("authority", "call_local", "reliable")
func apply_visibility(visible_names: Array) -> void:
	var names := {}
	for node_name in visible_names:
		names[str(node_name)] = true
	_last_snapshot = {"names": visible_names}
	if _master_override:
		_show_all()
		return
	for node in get_tree().get_nodes_in_group("creatures"):
		if node is Creature:
			(node as Creature).visible = names.has(str(node.name))


func _show_all() -> void:
	for node in get_tree().get_nodes_in_group("creatures"):
		if node is Creature:
			(node as Creature).visible = true


# --- cover ------------------------------------------------------------------

## Half cover from a clipped shot: 0, +2 (half) or +5 (three-quarters). The
## centre ray must be clear for the attack to be possible at all.
static func cover_bonus(attacker_position: Vector3, target: Creature) -> int:
	if target == null or not target.is_alive:
		return 0
	var world := target.get_world_3d()
	if world == null:
		return 0
	var to := target.sight_point()
	var from := attacker_position + Vector3(0.0, 1.0, 0.0)
	var direction := to - from
	direction.y = 0.0
	if direction.length_squared() < 0.001:
		return 0
	var side := Vector3(-direction.z, 0.0, direction.x).normalized() * 0.45
	var blocked := 0
	for offset in [side, -side]:
		if _ray_blocked(world, from, to + offset):
			blocked += 1
	if blocked >= 2:
		return 5
	if blocked == 1:
		return 2
	return 0


## False when world geometry stands between the shooter and the target's chest.
static func has_clear_shot(shooter: Creature, target: Creature) -> bool:
	return not _ray_blocked(
		shooter.get_world_3d(), shooter.sight_point(), target.sight_point()
	)


## Cover measured from the attacker's eyes, so a swimmer whose feet are below
## the shore line does not give every target on land cover.
static func cover_from(attacker: Creature, target: Creature) -> int:
	return cover_bonus(attacker.sight_point() - Vector3(0.0, 1.0, 0.0), target)


static func _ray_blocked(world: World3D, from: Vector3, to: Vector3) -> bool:
	var query := PhysicsRayQueryParameters3D.create(from, to, 1)
	var hit := world.direct_space_state.intersect_ray(query)
	return not hit.is_empty()


func _flat_distance(first: Vector3, second: Vector3) -> float:
	return Vector2(first.x, first.z).distance_to(Vector2(second.x, second.z))


func _is_server_context() -> bool:
	if not multiplayer.has_multiplayer_peer():
		return true
	return multiplayer.is_server()
