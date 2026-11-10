class_name SummonService
extends Node
## Server-authoritative lifecycle for summoned creatures.
##
## Items do not instantiate summons themselves: they ask this service, which
## enforces the per-owner limit, creates the node through a dedicated
## `MultiplayerSpawner`, and tears it down on timer, death or owner loss.
##
## The service is deliberately a node in the arena instead of an autoload, so a
## later world master can own one instance per scene. Look it up with
## `get_tree().get_first_node_in_group("summon_service")`.

signal summon_spawned(summon: SummonedCreature)
signal summon_removed(summon: SummonedCreature)

const SERVICE_GROUP: StringName = &"summon_service"
const SUMMON_GROUP: StringName = &"summons"

@export var spawner_path: NodePath = ^"../SummonSpawner"
@export var summons_path: NodePath = ^"../Summons"

var _spawner: MultiplayerSpawner = null
var _summons_root: Node3D = null
var _active: Dictionary = {}
## Owner instance id -> true. Keeps the died/tree_exiting connections unique.
var _owner_watch: Dictionary = {}
var _next_summon_id: int = 1
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	add_to_group(SERVICE_GROUP)
	_rng.randomize()
	_spawner = get_node_or_null(spawner_path) as MultiplayerSpawner
	_summons_root = get_node_or_null(summons_path) as Node3D
	if _spawner == null or _summons_root == null:
		push_error("SummonService: SummonSpawner or Summons container is missing")
		return
	_spawner.spawn_path = _summons_root.get_path()
	# The spawn function runs on every peer, so clients build identical nodes.
	_spawner.spawn_function = _spawn_summon_node


func _exit_tree() -> void:
	for record in _active.values():
		var summon: Variant = record.get("summon")
		if summon is Node and is_instance_valid(summon):
			(summon as Node).queue_free()
	_active.clear()
	_owner_watch.clear()


# --- public API -------------------------------------------------------------

## Server-only. Creates one summon for `owner` and returns a result dictionary
## shaped like other item results: {"ok": bool, "text": String, "summon": ...}.
func request_summon(
	profile: SummonProfile,
	owner: Creature,
	item_id: StringName,
	source_uid: int = 0
) -> Dictionary:
	if not _is_server_context():
		return _failure("Призыв создаётся только на сервере.")
	if profile == null or owner == null or not owner.is_alive:
		return _failure("Нельзя призвать существо.")
	if _spawner == null or _summons_root == null:
		return _failure("Призыв недоступен в этой сцене.")

	_prune()
	if _count_for(owner, item_id) >= profile.max_active:
		return _failure("Этот призыв уже действует.")

	var stats := _merged_stats(profile)
	var spawn_position := _spawn_position_for(owner, _count_for(owner, &""))
	var summon_id := _next_summon_id
	_next_summon_id += 1
	var payload := {
		"id": summon_id,
		"name": "Summon%d" % summon_id,
		"scene": profile.scene_path,
		"display_name": profile.display_name,
		"owner": str(owner.name),
		"item_id": String(item_id),
		"source_uid": source_uid,
		"duration_sec": profile.duration_sec,
		"faction": profile.faction,
		"despawn_on_death": profile.despawn_on_death,
		"stats": stats,
		"position": spawn_position,
	}

	var summon: SummonedCreature = null
	# OfflineMultiplayerPeer counts as a peer but cannot replicate; in that case
	# (headless tests, single-player) instantiate directly into the container.
	if multiplayer.has_multiplayer_peer() \
			and not (multiplayer.multiplayer_peer is OfflineMultiplayerPeer):
		summon = _spawner.spawn(payload) as SummonedCreature
	if summon == null:
		summon = _spawn_summon_node(payload) as SummonedCreature
		if summon != null:
			_summons_root.add_child(summon)
	if summon == null:
		return _failure("Не удалось создать призыв.")

	summon.global_position = spawn_position
	summon.summon_service = self
	summon.owner_creature = owner
	_active[summon.get_instance_id()] = {
		"summon": summon,
		"owner": owner,
		"owner_id": owner.get_instance_id(),
		"item_id": item_id,
		"source_uid": source_uid,
	}
	if not summon.tree_exiting.is_connected(_on_summon_exiting):
		summon.tree_exiting.connect(_on_summon_exiting.bind(summon))
	_watch_owner(owner)

	var text := "«%s» появляется рядом с вами." % summon.get_display_name()
	summon_spawned.emit(summon)
	return {"ok": true, "text": text, "summon": summon}


## True while the owner still has a live summon from this item.
func has_active_summon(owner: Creature, item_id: StringName = &"") -> bool:
	_prune()
	return _count_for(owner, item_id) > 0


func active_count(owner: Creature, item_id: StringName = &"") -> int:
	_prune()
	return _count_for(owner, item_id)


func total_active() -> int:
	_prune()
	return _active.size()


## Removes a summon immediately. Clients mirror the removal through the
## MultiplayerSpawner; only the record is server-local.
func despawn(summon: Node, _reason: StringName = &"") -> void:
	if summon == null or not is_instance_valid(summon):
		return
	var summon_id := summon.get_instance_id()
	if _active.erase(summon_id):
		summon_removed.emit(summon as SummonedCreature)
	if not summon.is_queued_for_deletion():
		summon.queue_free()


## Removes every summon of one owner. Used by long rest, which is the
## prototype's "next dawn".
func despawn_for_owner(owner: Creature, reason: StringName = &"owner") -> void:
	if owner == null:
		return
	var owner_id := owner.get_instance_id()
	for summon_id in _active.keys():
		var record: Dictionary = _active[summon_id]
		if int(record.get("owner_id", -1)) != owner_id:
			continue
		var summon: Variant = record.get("summon")
		if summon is Node and is_instance_valid(summon):
			despawn(summon, reason)


# --- spawner ----------------------------------------------------------------

## Runs on every peer. The Spawner sends `data` in the custom spawn payload, so
## clients get the same name, stats and position as the server.
func _spawn_summon_node(data: Dictionary) -> Node:
	var scene_path := str(data.get("scene", SummonProfile.DEFAULT_SCENE))
	var packed := load(scene_path) as PackedScene
	if packed == null:
		push_error("SummonService: cannot load summon scene '%s'" % scene_path)
		return null
	var node := packed.instantiate()
	var summon := node as SummonedCreature
	if summon == null:
		push_error("SummonService: '%s' is not a SummonedCreature" % scene_path)
		node.queue_free()
		return null
	node.name = str(data.get("name", "Summon"))
	summon.setup_from_payload(data)
	return node


# --- lifetime helpers -------------------------------------------------------

func _merged_stats(profile: SummonProfile) -> Dictionary:
	var stats := profile.stats.duplicate(true)
	var variant := profile.roll_variant(_rng)
	for key in variant:
		stats[key] = variant[key]
	if variant.has("name") and not variant.has("display_name"):
		stats["display_name"] = str(variant["name"])
	return stats


func _spawn_position_for(owner: Creature, slot: int) -> Vector3:
	# Spread multiple allies around the owner instead of stacking them.
	var angle := TAU * float(slot % 6) / 6.0
	var offset := Vector3(cos(angle), 0.0, sin(angle)) * 1.6
	var position := owner.global_position + offset
	position.y = owner.global_position.y + 0.05
	return position


func _watch_owner(owner: Creature) -> void:
	var owner_id := owner.get_instance_id()
	if _owner_watch.has(owner_id):
		return
	_owner_watch[owner_id] = true
	owner.died.connect(_on_owner_died.bind(owner))
	owner.tree_exiting.connect(_on_owner_exiting.bind(owner))


func _on_owner_died(_creature: Creature, owner: Creature) -> void:
	_despawn_owner(owner, &"owner_died")


func _on_owner_exiting(owner: Creature) -> void:
	_despawn_owner(owner, &"owner_left")


func _despawn_owner(owner: Creature, reason: StringName) -> void:
	if owner == null:
		return
	despawn_for_owner(owner, reason)
	_owner_watch.erase(owner.get_instance_id())


func _on_summon_exiting(summon: SummonedCreature) -> void:
	if _active.erase(summon.get_instance_id()):
		summon_removed.emit(summon)


func _count_for(owner: Creature, item_id: StringName) -> int:
	if owner == null:
		return 0
	var owner_id := owner.get_instance_id()
	var count := 0
	for record in _active.values():
		if int(record.get("owner_id", -1)) != owner_id:
			continue
		if item_id != &"" and StringName(record.get("item_id", &"")) != item_id:
			continue
		count += 1
	return count


## Drops records whose node or owner is already gone.
func _prune() -> void:
	for summon_id in _active.keys():
		var record: Dictionary = _active[summon_id]
		var summon: Variant = record.get("summon")
		var owner: Variant = record.get("owner")
		if summon == null or not is_instance_valid(summon) or summon.is_queued_for_deletion():
			_active.erase(summon_id)
			continue
		if owner == null or not is_instance_valid(owner):
			_active.erase(summon_id)


func _failure(text: String) -> Dictionary:
	return {"ok": false, "text": text}


func _is_server_context() -> bool:
	if not multiplayer.has_multiplayer_peer():
		return true
	return multiplayer.is_server()
