extends SceneTree
## Validates generated spell resources and their JSON sources.
##
##   godot --headless --path . --script res://tools/validate_spell_data.gd

const SOURCE_DIR := "res://data/spells/source"

var _errors := 0


func _initialize() -> void:
	var spells := SpellCatalog.load_all()
	var source_ids := _source_ids()

	var by_level: Dictionary = {}
	for spell in spells:
		for problem in spell.validate():
			_error("[%s] %s" % [spell.id, problem])
		if SpellAdapter.to_ability(spell, _first_class(spell)) == null:
			_error("[%s] effect is not implemented in this slice" % spell.id)
		if not source_ids.has(String(spell.id)):
			_error("[%s] has no JSON source entry" % spell.id)
		by_level[spell.level] = int(by_level.get(spell.level, 0)) + 1

	for source_id in source_ids:
		if not SpellCatalog.has(StringName(source_id)):
			_error("source id '%s' has no generated .tres" % source_id)

	if spells.is_empty():
		_error("spell catalog is empty")

	var summary := PackedStringArray()
	for level in by_level:
		summary.append("%d круг: %d" % [level, by_level[level]])
	print("spells: %d (%s)" % [spells.size(), ", ".join(summary)])
	if _errors == 0:
		print("OK — spell data passed")
	quit(0 if _errors == 0 else 1)


func _first_class(spell: SpellDefinition) -> StringName:
	return spell.classes[0] if not spell.classes.is_empty() else &"wizard"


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
