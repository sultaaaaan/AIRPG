class_name EncounterCatalog
extends RefCounted
## Loads every EncounterDefinition under res://data/encounters/.

const ENCOUNTER_DIR := "res://data/encounters"

static var _cache: Array[EncounterDefinition] = []
static var _by_id: Dictionary = {}
static var _loaded: bool = false


static func load_all() -> Array[EncounterDefinition]:
	if _loaded:
		return _cache
	_loaded = true
	var dir := DirAccess.open(ENCOUNTER_DIR)
	if dir == null:
		push_error("EncounterCatalog: cannot open %s" % ENCOUNTER_DIR)
		return _cache
	var files := dir.get_files()
	files.sort()
	for file_name in files:
		if not file_name.ends_with(".tres"):
			continue
		var path := "%s/%s" % [ENCOUNTER_DIR, file_name]
		var resource: Resource = load(path)
		if not (resource is EncounterDefinition):
			push_error("EncounterCatalog: %s is not an EncounterDefinition" % path)
			continue
		var encounter := resource as EncounterDefinition
		if encounter.id == &"" or _by_id.has(encounter.id):
			push_error("EncounterCatalog: bad or duplicate id in %s" % path)
			continue
		_by_id[encounter.id] = encounter
		_cache.append(encounter)
	return _cache


static func find(encounter_id: StringName) -> EncounterDefinition:
	load_all()
	return _by_id.get(encounter_id, null) as EncounterDefinition


static func ids() -> PackedStringArray:
	var out := PackedStringArray()
	for encounter in load_all():
		out.append(String(encounter.id))
	out.sort()
	return out


static func clear_cache() -> void:
	_cache.clear()
	_by_id.clear()
	_loaded = false
