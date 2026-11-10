class_name TransformationCatalog
extends RefCounted
## Loads every TransformationProfile under res://data/transformations/.
##
## The server applies the profile and syncs its id; clients use the same catalog
## to render the effect. Keep the catalog data-only: no scene-tree access.

const TRANSFORMATION_DIR := "res://data/transformations"

static var _cache: Array[TransformationProfile] = []
static var _by_id: Dictionary = {}
static var _loaded: bool = false


static func load_all() -> Array[TransformationProfile]:
	if _loaded:
		return _cache

	_loaded = true
	var dir := DirAccess.open(TRANSFORMATION_DIR)
	if dir == null:
		push_error("TransformationCatalog: cannot open %s" % TRANSFORMATION_DIR)
		return _cache

	var files := dir.get_files()
	files.sort()
	for file_name in files:
		if not file_name.ends_with(".tres"):
			continue
		var path := "%s/%s" % [TRANSFORMATION_DIR, file_name]
		var resource: Resource = load(path)
		if not (resource is TransformationProfile):
			push_error("TransformationCatalog: %s is not a TransformationProfile" % path)
			continue
		var profile := resource as TransformationProfile
		if profile.id == &"":
			push_error("TransformationCatalog: %s has an empty id" % path)
			continue
		if _by_id.has(profile.id):
			push_error("TransformationCatalog: duplicate id '%s'" % profile.id)
			continue
		_by_id[profile.id] = profile
		_cache.append(profile)
	return _cache


static func find(profile_id: StringName) -> TransformationProfile:
	load_all()
	return _by_id.get(profile_id, null) as TransformationProfile


static func clear_cache() -> void:
	_cache.clear()
	_by_id.clear()
	_loaded = false
