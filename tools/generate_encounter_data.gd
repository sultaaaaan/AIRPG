extends SceneTree
## Generates res://data/encounters/*.tres from JSON sources.
##
##   godot --headless --path . --script res://tools/generate_encounter_data.gd

const SOURCE_DIR := "res://data/encounters/source"
const OUT_DIR := "res://data/encounters"

var _errors := 0
var _seen := {}
var _expected := {}


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	var dir := DirAccess.open(SOURCE_DIR)
	if dir == null:
		_error("cannot open %s" % SOURCE_DIR)
		quit(1)
		return
	var files := dir.get_files()
	files.sort()
	var saved := 0
	var total := 0
	for file_name in files:
		if not file_name.ends_with(".json"):
			continue
		var path := "%s/%s" % [SOURCE_DIR, file_name]
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
		if not (parsed is Array):
			_error("%s must be a JSON array" % path)
			continue
		for entry in parsed:
			total += 1
			if not (entry is Dictionary):
				_error("non-object entry in %s" % path)
				continue
			var encounter := _build(entry)
			if encounter == null:
				continue
			var problems := encounter.validate()
			if not problems.is_empty():
				for problem in problems:
					_error("[%s] %s" % [encounter.id, problem])
				continue
			var out_path := "%s/%s.tres" % [OUT_DIR, encounter.id]
			var error := ResourceSaver.save(encounter, out_path)
			if error != OK:
				_error("failed to save %s: %s" % [out_path, error_string(error)])
				continue
			_expected[String(encounter.id)] = true
			saved += 1
	_remove_stale()
	print("done: %d saved, %d source entries, %d error(s)" % [saved, total, _errors])
	quit(0 if _errors == 0 and saved == total else 1)


func _build(data: Dictionary) -> EncounterDefinition:
	var encounter_id := str(data.get("id", "")).strip_edges()
	if encounter_id.is_empty():
		_error("encounter without id")
		return null
	if _seen.has(encounter_id):
		_error("duplicate encounter id '%s'" % encounter_id)
		return null
	_seen[encounter_id] = true
	var out := EncounterDefinition.new()
	out.id = StringName(encounter_id)
	out.display_name = str(data.get("display_name", ""))
	out.description = str(data.get("description", ""))
	var position: Variant = data.get("position", [0, 0, 0])
	if position is Array and position.size() == 3:
		out.position = Vector3(
			float(position[0]), float(position[1]), float(position[2])
		)
	out.radius_ft = maxi(5, int(data.get("radius_ft", 30)))
	out.trigger = StringName(str(data.get("trigger", "party_entry")))
	out.one_shot = bool(data.get("one_shot", true))
	out.auto_combat = bool(data.get("auto_combat", false))
	var spawns: Variant = data.get("spawns", [])
	if spawns is Array:
		for spawn_data in spawns:
			if spawn_data is Dictionary:
				out.spawns.append(_build_spawn(spawn_data))
	return out


func _build_spawn(data: Dictionary) -> EncounterSpawn:
	var spawn := EncounterSpawn.new()
	spawn.monster_id = StringName(str(data.get("monster_id", "")))
	spawn.display_name = str(data.get("display_name", ""))
	var offset: Variant = data.get("offset", [0, 0, 0])
	if offset is Array and offset.size() == 3:
		spawn.offset = Vector3(float(offset[0]), float(offset[1]), float(offset[2]))
	spawn.hp = maxi(0, int(data.get("hp", 0)))
	return spawn


func _remove_stale() -> void:
	var dir := DirAccess.open(OUT_DIR)
	if dir == null:
		return
	for file_name in dir.get_files():
		if not file_name.ends_with(".tres"):
			continue
		var encounter_id := file_name.get_basename()
		if _expected.has(encounter_id):
			continue
		DirAccess.remove_absolute(ProjectSettings.globalize_path("%s/%s" % [OUT_DIR, file_name]))


func _error(message: String) -> void:
	printerr(message)
	_errors += 1
