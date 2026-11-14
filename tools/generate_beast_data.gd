extends SceneTree
## Generates res://data/beasts/*.tres from the JSON source.
##
##   godot --headless --path . --script res://tools/generate_beast_data.gd
##
## The .tres files are loaded by BeastCatalog for Polymorph.

const SOURCE := "res://data/beasts/source/beasts.json"
const OUT_DIR := "res://data/beasts"

var _errors := 0
var _seen_ids := {}


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))

	var text := FileAccess.get_file_as_string(SOURCE)
	if text.is_empty():
		_error("cannot read %s" % SOURCE)
		quit(1)
		return
	var parsed: Variant = JSON.parse_string(text)
	if not (parsed is Array):
		_error("%s must contain a JSON array" % SOURCE)
		quit(1)
		return

	var saved := 0
	for entry in parsed:
		if not (entry is Dictionary):
			_error("non-object entry in %s" % SOURCE)
			continue
		var beast := _build(entry)
		if beast == null:
			continue
		var problems := beast.validate()
		if not problems.is_empty():
			for problem in problems:
				_error("[%s] %s" % [beast.id, problem])
			continue
		var path := "%s/%s.tres" % [OUT_DIR, beast.id]
		var error := ResourceSaver.save(beast, path)
		if error != OK:
			_error("failed to save %s: %s" % [path, error_string(error)])
		else:
			saved += 1

	print("done: %d saved, %d error(s)" % [saved, _errors])
	quit(0 if _errors == 0 and saved == parsed.size() else 1)


func _build(data: Dictionary) -> BeastProfile:
	var beast_id := str(data.get("id", ""))
	if beast_id.is_empty():
		_error("beast without id")
		return null
	if _seen_ids.has(beast_id):
		_error("duplicate beast id '%s'" % beast_id)
		return null
	_seen_ids[beast_id] = true

	var out := BeastProfile.new()
	out.id = StringName(beast_id)
	out.display_name = str(data.get("display_name", ""))
	out.size = StringName(str(data.get("size", "medium")))
	out.max_hp = maxi(1, int(data.get("max_hp", 1)))
	out.armor_class = maxi(1, int(data.get("armor_class", 10)))
	out.speed_ft = maxi(0, int(data.get("speed_ft", 30)))
	out.attack_bonus = int(data.get("attack_bonus", 0))
	out.damage_dice = str(data.get("damage_dice", "1d6"))
	out.damage_bonus = int(data.get("damage_bonus", 0))
	out.damage_type = StringName(str(data.get("damage_type", "piercing")))
	out.reach_ft = maxi(5, int(data.get("reach_ft", 5)))
	out.initiative_bonus = int(data.get("initiative_bonus", 0))
	out.creature_kind = _kind(StringName(str(data.get("creature_kind", "beast"))))
	out.level = maxi(1, int(data.get("level", 1)))
	return out


func _kind(key: StringName) -> int:
	for kind in Creature.KIND_KEYS:
		if Creature.KIND_KEYS[kind] == key:
			return kind
	return Creature.Kind.BEAST


func _error(message: String) -> void:
	printerr(message)
	_errors += 1
