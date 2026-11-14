extends SceneTree
## Validates encounter and dialogue resources and their JSON sources.
##
##   godot --headless --path . --script res://tools/validate_story_data.gd

const ENCOUNTER_SOURCE := "res://data/encounters/source"
const DIALOGUE_SOURCE := "res://data/dialogues/source"

var _errors := 0


func _initialize() -> void:
	var encounters := EncounterCatalog.load_all()
	for encounter in encounters:
		for problem in encounter.validate():
			_error("[encounter %s] %s" % [encounter.id, problem])
	if encounters.is_empty():
		_error("encounter catalog is empty")

	var dialogues := DialogueCatalog.load_all()
	for dialogue in dialogues:
		for problem in dialogue.validate():
			_error("[dialogue %s] %s" % [dialogue.id, problem])
	if dialogues.is_empty():
		_error("dialogue catalog is empty")

	_check_sources(ENCOUNTER_SOURCE, encounters.size(), "encounter")
	_check_sources(DIALOGUE_SOURCE, dialogues.size(), "dialogue")
	print("encounters: %d, dialogues: %d" % [encounters.size(), dialogues.size()])
	if _errors == 0:
		print("OK — story data passed")
	quit(0 if _errors == 0 else 1)


func _check_sources(dir_path: String, count: int, label: String) -> void:
	var dir := DirAccess.open(dir_path)
	if dir == null:
		_error("cannot open %s" % dir_path)
		return
	var source_count := 0
	for file_name in dir.get_files():
		if not file_name.ends_with(".json"):
			continue
		var parsed: Variant = JSON.parse_string(
			FileAccess.get_file_as_string("%s/%s" % [dir_path, file_name])
		)
		if parsed is Array:
			source_count += parsed.size()
	if source_count != count:
		_error("%s source count %d != generated %d" % [label, source_count, count])


func _error(message: String) -> void:
	printerr(message)
	_errors += 1
