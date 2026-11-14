extends SceneTree
## Validates generated monster resources and their JSON sources.
##
##   godot --headless --path . --script res://tools/validate_monster_data.gd

const SOURCE_DIR := "res://data/monsters/source"

var _errors := 0


func _initialize() -> void:
	var monsters := MonsterCatalog.load_all()
	var source_ids := _source_ids()

	var by_cr: Dictionary = {}
	for monster in monsters:
		var problems := monster.validate()
		for problem in problems:
			_error("[%s] %s" % [monster.id, problem])
		if monster.cr_value() > 5.0:
			_error("[%s] CR %s is above the v1.0 monster slice" % [monster.id, monster.cr])
		if not source_ids.has(String(monster.id)):
			_error("[%s] has no JSON source entry" % monster.id)
		var key := monster.cr
		by_cr[key] = int(by_cr.get(key, 0)) + 1

	for source_id in source_ids:
		if not MonsterCatalog.has(StringName(source_id)):
			_error("source id '%s' has no generated .tres" % source_id)

	if monsters.is_empty():
		_error("monster catalog is empty")

	var summary := PackedStringArray()
	for key in by_cr:
		summary.append("CR %s: %d" % [key, by_cr[key]])
	print("monsters: %d (%s)" % [monsters.size(), ", ".join(summary)])
	if _errors == 0:
		print("OK — monster data passed")
	quit(0 if _errors == 0 else 1)


func _source_ids() -> Dictionary:
	var out := {}
	var dir := DirAccess.open(SOURCE_DIR)
	if dir == null:
		_error("cannot open %s" % SOURCE_DIR)
		return out
	var files := dir.get_files()
	files.sort()
	for file_name in files:
		if not file_name.ends_with(".json"):
			continue
		var text := FileAccess.get_file_as_string("%s/%s" % [SOURCE_DIR, file_name])
		var parsed: Variant = JSON.parse_string(text)
		if not (parsed is Array):
			_error("%s must be a JSON array" % file_name)
			continue
		for entry in parsed:
			if entry is Dictionary:
				var id := str(entry.get("id", ""))
				if id.is_empty():
					_error("%s has an entry without id" % file_name)
				elif out.has(id):
					_error("duplicate source id '%s'" % id)
				else:
					out[id] = true
	return out


func _error(message: String) -> void:
	printerr(message)
	_errors += 1
