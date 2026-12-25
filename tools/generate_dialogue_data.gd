extends SceneTree
## Generates res://data/dialogues/*.tres from JSON sources.
##
##   godot --headless --path . --script res://tools/generate_dialogue_data.gd

const SOURCE_DIR := "res://data/dialogues/source"
const OUT_DIR := "res://data/dialogues"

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
			var dialogue := _build(entry)
			if dialogue == null:
				continue
			var problems := dialogue.validate()
			if not problems.is_empty():
				for problem in problems:
					_error("[%s] %s" % [dialogue.id, problem])
				continue
			var out_path := "%s/%s.tres" % [OUT_DIR, dialogue.id]
			var error := ResourceSaver.save(dialogue, out_path)
			if error != OK:
				_error("failed to save %s: %s" % [out_path, error_string(error)])
				continue
			_expected[String(dialogue.id)] = true
			saved += 1
	_remove_stale()
	print("done: %d saved, %d source entries, %d error(s)" % [saved, total, _errors])
	quit(0 if _errors == 0 and saved == total else 1)


func _build(data: Dictionary) -> DialogueDefinition:
	var dialogue_id := str(data.get("id", "")).strip_edges()
	if dialogue_id.is_empty():
		_error("dialogue without id")
		return null
	if _seen.has(dialogue_id):
		_error("duplicate dialogue id '%s'" % dialogue_id)
		return null
	_seen[dialogue_id] = true
	var out := DialogueDefinition.new()
	out.id = StringName(dialogue_id)
	out.display_name = str(data.get("display_name", ""))
	out.personal_name = str(data.get("personal_name", "")).strip_edges()
	out.language = StringName(str(data.get("language", "")))
	out.start_node = StringName(str(data.get("start_node", "start")))
	var nodes: Variant = data.get("nodes", [])
	if nodes is Array:
		for node_data in nodes:
			if node_data is Dictionary:
				out.nodes.append(_build_node(node_data))
	return out


func _build_node(data: Dictionary) -> DialogueNode:
	var node := DialogueNode.new()
	node.id = StringName(str(data.get("id", "")))
	node.text = str(data.get("text", ""))
	node.reveals_name = bool(data.get("reveals_name", false))
	var options: Variant = data.get("options", [])
	if options is Array:
		for option_data in options:
			if option_data is Dictionary:
				node.options.append(_build_option(option_data))
	return node


func _build_option(data: Dictionary) -> DialogueOption:
	var option := DialogueOption.new()
	option.text = str(data.get("text", ""))
	option.next_node = StringName(str(data.get("next_node", "")))
	option.check_skill = StringName(str(data.get("check_skill", "")))
	option.check_dc = maxi(0, int(data.get("check_dc", 0)))
	option.success_node = StringName(str(data.get("success_node", "")))
	option.failure_node = StringName(str(data.get("failure_node", "")))
	option.effect = StringName(str(data.get("effect", "")))
	option.effect_value = str(data.get("effect_value", ""))
	option.effect_quantity = maxi(1, int(data.get("effect_quantity", 1)))
	return option


func _remove_stale() -> void:
	var dir := DirAccess.open(OUT_DIR)
	if dir == null:
		return
	for file_name in dir.get_files():
		if not file_name.ends_with(".tres"):
			continue
		var dialogue_id := file_name.get_basename()
		if _expected.has(dialogue_id):
			continue
		DirAccess.remove_absolute(ProjectSettings.globalize_path("%s/%s" % [OUT_DIR, file_name]))


func _error(message: String) -> void:
	printerr(message)
	_errors += 1
