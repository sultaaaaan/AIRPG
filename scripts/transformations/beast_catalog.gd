class_name BeastCatalog
extends RefCounted
## Loads every BeastProfile under res://data/beasts/.
##
## Polymorph picks one profile on the server and syncs its id. Clients resolve
## the same id to render the form and use the same attack statistics.

const BEAST_DIR := "res://data/beasts"

static var _cache: Array[BeastProfile] = []
static var _by_id: Dictionary = {}
static var _loaded: bool = false


static func load_all() -> Array[BeastProfile]:
	if _loaded:
		return _cache

	_loaded = true
	var dir := DirAccess.open(BEAST_DIR)
	if dir == null:
		push_error("BeastCatalog: cannot open %s" % BEAST_DIR)
		return _cache

	var files := dir.get_files()
	files.sort()
	for file_name in files:
		if not file_name.ends_with(".tres"):
			continue
		var path := "%s/%s" % [BEAST_DIR, file_name]
		var resource: Resource = load(path)
		if not (resource is BeastProfile):
			push_error("BeastCatalog: %s is not a BeastProfile" % path)
			continue
		var beast := resource as BeastProfile
		if beast.id == &"":
			push_error("BeastCatalog: %s has an empty id" % path)
			continue
		if _by_id.has(beast.id):
			push_error("BeastCatalog: duplicate id '%s'" % beast.id)
			continue
		_by_id[beast.id] = beast
		_cache.append(beast)
	return _cache


static func find(beast_id: StringName) -> BeastProfile:
	load_all()
	return _by_id.get(beast_id, null) as BeastProfile


static func has(beast_id: StringName) -> bool:
	load_all()
	return _by_id.has(beast_id)


static func random(rng: RandomNumberGenerator) -> BeastProfile:
	var beasts := load_all()
	if beasts.is_empty():
		return null
	var index := rng.randi_range(0, beasts.size() - 1) if rng != null else 0
	return beasts[index]


static func clear_cache() -> void:
	_cache.clear()
	_by_id.clear()
	_loaded = false
