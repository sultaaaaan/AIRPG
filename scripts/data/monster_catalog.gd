class_name MonsterCatalog
extends RefCounted
## Loads every MonsterDefinition under res://data/monsters/.
##
## The world master and the console resolve spawn ids through this catalog, so a
## client that only knows the id can build the same creature.

const MONSTER_DIR := "res://data/monsters"

static var _cache: Array[MonsterDefinition] = []
static var _by_id: Dictionary = {}
static var _loaded: bool = false


static func load_all() -> Array[MonsterDefinition]:
	if _loaded:
		return _cache

	_loaded = true
	var dir := DirAccess.open(MONSTER_DIR)
	if dir == null:
		push_error("MonsterCatalog: cannot open %s" % MONSTER_DIR)
		return _cache

	var files := dir.get_files()
	files.sort()
	for file_name in files:
		if not file_name.ends_with(".tres"):
			continue
		var path := "%s/%s" % [MONSTER_DIR, file_name]
		var resource: Resource = load(path)
		if not (resource is MonsterDefinition):
			push_error("MonsterCatalog: %s is not a MonsterDefinition" % path)
			continue
		var monster := resource as MonsterDefinition
		if monster.id == &"":
			push_error("MonsterCatalog: %s has an empty id" % path)
			continue
		if _by_id.has(monster.id):
			push_error("MonsterCatalog: duplicate id '%s'" % monster.id)
			continue
		_by_id[monster.id] = monster
		_cache.append(monster)
	return _cache


static func find(monster_id: StringName) -> MonsterDefinition:
	load_all()
	return _by_id.get(monster_id, null) as MonsterDefinition


static func has(monster_id: StringName) -> bool:
	load_all()
	return _by_id.has(monster_id)


## Ids whose challenge rating is at most `max_cr`, sorted by CR then name.
static func up_to_cr(max_cr: float) -> Array[MonsterDefinition]:
	var rows: Array[MonsterDefinition] = []
	for monster in load_all():
		if monster.cr_value() <= max_cr + 0.0001:
			rows.append(monster)
	rows.sort_custom(func(first: MonsterDefinition, second: MonsterDefinition) -> bool:
		if not is_equal_approx(first.cr_value(), second.cr_value()):
			return first.cr_value() < second.cr_value()
		return str(first.display_name) < str(second.display_name)
	)
	return rows


static func ids() -> PackedStringArray:
	var out := PackedStringArray()
	for monster in load_all():
		out.append(String(monster.id))
	out.sort()
	return out


static func clear_cache() -> void:
	_cache.clear()
	_by_id.clear()
	_loaded = false
