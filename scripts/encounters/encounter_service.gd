class_name EncounterService
extends Node
## Server-side prepared encounters and their party-entry triggers.
##
## Encounters are data (`EncounterDefinition`); this service watches the party,
## spawns the encounter group through the world master, tracks the group's death
## and supports master start/reset. Trigger markers are only shown in master
## mode.

signal encounter_started(encounter: EncounterDefinition)
signal encounter_completed(encounter_id: StringName)

const SERVICE_GROUP: StringName = &"encounter_service"
const TRIGGER_INTERVAL: float = 0.4

var _active: Dictionary = {}      # encounter id -> Array[String] node names
var _completed: Dictionary = {}   # encounter id -> true
var _markers: Node3D = null
var _timer: float = 0.0


func _ready() -> void:
	add_to_group(SERVICE_GROUP)
	_connect_escapes.call_deferred()
	_markers = Node3D.new()
	_markers.name = "EncounterMarkers"
	add_child(_markers)
	_build_markers()


func _process(delta: float) -> void:
	if not _is_server_context():
		return
	_timer += delta
	if _timer < TRIGGER_INTERVAL:
		return
	_timer = 0.0
	refresh_triggers()


func refresh_triggers() -> void:
	for encounter in EncounterCatalog.load_all():
		if encounter.trigger != EncounterDefinition.TRIGGER_PARTY:
			continue
		if _is_blocked(encounter):
			continue
		if _party_inside(encounter):
			start_encounter(encounter.id)


func start_encounter(encounter_id: StringName) -> Dictionary:
	if not _is_server_context():
		return _fail("Энкаунтер запускает только сервер.")
	var encounter := EncounterCatalog.find(encounter_id)
	if encounter == null:
		return _fail("Энкаунтер «%s» не найден." % encounter_id)
	if _active.has(encounter_id):
		return _fail("Энкаунтер «%s» уже идёт." % encounter.display_name)
	if encounter.one_shot and _completed.has(encounter_id):
		return _fail("Энкаунтер «%s» уже завершён." % encounter.display_name)
	var world := _world_master()
	if world == null:
		return _fail("Мастер мира недоступен.")

	var names: Array[String] = []
	var first: Creature = null
	for spawn in encounter.spawns:
		if spawn == null:
			continue
		var point := encounter.position + spawn.offset
		var result: Dictionary = world.spawn_creature(spawn.monster_id, point, spawn.display_name)
		if not bool(result.get("ok", false)):
			continue
		var creature: Variant = result.get("creature")
		if not (creature is Creature):
			continue
		var node := creature as Creature
		names.append(str(node.name))
		if first == null:
			first = node
		if spawn.hp > 0 and node is MonsterCreature:
			(node as MonsterCreature).restore_hp(spawn.hp)
		if not node.died.is_connected(_on_creature_died):
			node.died.connect(_on_creature_died.bind(encounter_id))
	if names.is_empty():
		return _fail("Не удалось создать существ энкаунтера.")
	_active[encounter_id] = names
	encounter_started.emit(encounter)
	if encounter.auto_combat and first != null:
		world.start_combat(first)
	return _ok("Энкаунтер «%s» начался." % encounter.display_name, {"names": names})


## Master rollback: removes the encounter's creatures and forgets completion.
func reset_encounter(encounter_id: StringName) -> Dictionary:
	if not _is_server_context():
		return _fail("Сброс выполняет только сервер.")
	var encounter := EncounterCatalog.find(encounter_id)
	if encounter == null:
		return _fail("Энкаунтер не найден.")
	_despawn_active(encounter_id)
	_active.erase(encounter_id)
	_completed.erase(encounter_id)
	return _ok("Энкаунтер «%s» сброшен." % encounter.display_name)


func clear_active() -> void:
	for encounter_id in _active.keys():
		_despawn_active(StringName(str(encounter_id)))
	_active.clear()


func export_state() -> Dictionary:
	var completed: Array = []
	for encounter_id in _completed:
		completed.append(String(encounter_id))
	var active := {}
	for encounter_id in _active:
		active[String(encounter_id)] = _active[encounter_id].duplicate()
	return {"completed": completed, "active": active}


## `renamed` maps saved node names to the creatures rebuilt from the save.
func restore_state(data: Dictionary, renamed: Dictionary = {}) -> void:
	_active.clear()
	_completed.clear()
	var completed: Variant = data.get("completed", [])
	if completed is Array:
		for encounter_id in completed:
			_completed[StringName(str(encounter_id))] = true
	var active: Variant = data.get("active", {})
	if not (active is Dictionary):
		return
	for key in active:
		var encounter_id := StringName(str(key))
		var names: Array[String] = []
		for saved_name in active[key]:
			var creature := renamed.get(str(saved_name)) as Creature
			if creature == null:
				continue
			names.append(str(creature.name))
			creature.died.connect(_on_creature_died.bind(encounter_id))
		if names.is_empty():
			_completed[encounter_id] = true
		else:
			_active[encounter_id] = names


func set_markers_visible(visible: bool) -> void:
	if _markers != null:
		_markers.visible = visible


func is_active(encounter_id: StringName) -> bool:
	return _active.has(encounter_id)


func is_completed(encounter_id: StringName) -> bool:
	return _completed.has(encounter_id)


func active_names(encounter_id: StringName) -> Array:
	return _active.get(encounter_id, [])


# --- internals --------------------------------------------------------------

func _is_blocked(encounter: EncounterDefinition) -> bool:
	if _active.has(encounter.id):
		return true
	if encounter.one_shot and _completed.has(encounter.id):
		return true
	return false


func _party_inside(encounter: EncounterDefinition) -> bool:
	var radius := float(encounter.radius_ft) * 0.2
	for node in get_tree().get_nodes_in_group("players"):
		if not (node is PlayerCharacter):
			continue
		var player := node as PlayerCharacter
		if not player.is_alive:
			continue
		if _flat_distance(player.global_position, encounter.position) <= radius:
			return true
	return false


func _on_creature_died(_creature: Creature, encounter_id: StringName) -> void:
	call_deferred("_check_completed", encounter_id)


func _connect_escapes() -> void:
	var combat := get_tree().get_first_node_in_group("combat_manager") as CombatManager
	if combat != null and not combat.creature_escaped.is_connected(_on_creature_escaped):
		combat.creature_escaped.connect(_on_creature_escaped)


## A routed monster no longer guards anything: its encounter counts it as beaten.
func _on_creature_escaped(creature: Creature) -> void:
	for encounter_id in _active.keys():
		if _active[encounter_id].has(str(creature.name)):
			_active[encounter_id].erase(str(creature.name))
			_check_completed(encounter_id)


func _check_completed(encounter_id: StringName) -> void:
	if not _active.has(encounter_id):
		return
	for node_name in _active[encounter_id]:
		var node := get_node_or_null("/root/Game/MasterSpawns/%s" % node_name)
		if node == null:
			for candidate in get_tree().get_nodes_in_group("creatures"):
				if str(candidate.name) == str(node_name):
					node = candidate
					break
		if node is Creature and (node as Creature).is_alive:
			return
	_completed[encounter_id] = true
	_active.erase(encounter_id)
	encounter_completed.emit(encounter_id)


func _despawn_active(encounter_id: StringName) -> void:
	var world := _world_master()
	if world == null:
		return
	for node_name in _active.get(encounter_id, []):
		for candidate in get_tree().get_nodes_in_group("creatures"):
			if str(candidate.name) == str(node_name):
				world.despawn_creature(candidate)
				break


func _build_markers() -> void:
	if _markers == null:
		return
	for encounter in EncounterCatalog.load_all():
		var marker := MeshInstance3D.new()
		marker.name = "Marker_%s" % encounter.id
		var mesh := CylinderMesh.new()
		mesh.top_radius = float(encounter.radius_ft) * 0.2
		mesh.bottom_radius = mesh.top_radius
		mesh.height = 0.03
		mesh.radial_segments = 40
		marker.mesh = mesh
		var material := StandardMaterial3D.new()
		material.albedo_color = Color(0.95, 0.35, 0.25, 0.25)
		material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		marker.material_override = material
		marker.position = encounter.position + Vector3(0.0, 0.02, 0.0)
		_markers.add_child(marker)
	_markers.visible = false


func _world_master() -> Node:
	return get_tree().get_first_node_in_group("world_master")


func _flat_distance(first: Vector3, second: Vector3) -> float:
	return Vector2(first.x, first.z).distance_to(Vector2(second.x, second.z))


func _is_server_context() -> bool:
	if not multiplayer.has_multiplayer_peer():
		return true
	return multiplayer.is_server()


func _ok(text: String, data: Dictionary = {}) -> Dictionary:
	var result := {"ok": true, "text": text}
	result.merge(data, true)
	return result


func _fail(text: String) -> Dictionary:
	return {"ok": false, "text": text}
