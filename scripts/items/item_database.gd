class_name ItemDatabase
extends RefCounted
## Loads every ItemDefinition under res://data/items/.
##
## The .tres files are generated from data/items/source/*.json by
## tools/generate_item_data.gd. Definitions are read-only and shared; call
## `load_all()` once per session, or `clear_cache()` after regenerating.

const ITEM_DIR := "res://data/items"

static var _cache: Array[ItemDefinition] = []
static var _by_id: Dictionary = {}
static var _loaded: bool = false


static func load_all() -> Array[ItemDefinition]:
	if _loaded:
		return _cache

	_loaded = true
	var dir := DirAccess.open(ITEM_DIR)
	if dir == null:
		push_error("ItemDatabase: cannot open %s" % ITEM_DIR)
		return _cache

	var files := dir.get_files()
	files.sort()
	for file_name in files:
		if not file_name.ends_with(".tres"):
			continue
		var path := "%s/%s" % [ITEM_DIR, file_name]
		var resource: Resource = load(path)
		if not (resource is ItemDefinition):
			push_error("ItemDatabase: %s is not an ItemDefinition" % path)
			continue
		var definition := resource as ItemDefinition
		if definition.id == &"":
			push_error("ItemDatabase: %s has an empty id" % path)
			continue
		if _by_id.has(definition.id):
			push_error("ItemDatabase: duplicate id '%s' in %s" % [definition.id, path])
			continue
		_by_id[definition.id] = definition
		_cache.append(definition)
	return _cache


static func find(item_id: StringName) -> ItemDefinition:
	load_all()
	return _by_id.get(item_id, null) as ItemDefinition


static func has(item_id: StringName) -> bool:
	load_all()
	return _by_id.has(item_id)


static func clear_cache() -> void:
	_cache.clear()
	_by_id.clear()
	_loaded = false
