extends SceneTree
## Generates res://data/spells/*.tres from the JSON sources.
##
##   godot --headless --path . --script res://tools/generate_spell_data.gd

const SOURCE_DIR := "res://data/spells/source"
const OUT_DIR := "res://data/spells"

var _errors := 0
var _seen_ids := {}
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
		var text := FileAccess.get_file_as_string(path)
		if text.is_empty():
			_error("cannot read %s" % path)
			continue
		var parsed: Variant = JSON.parse_string(text)
		if not (parsed is Array):
			_error("%s must contain a JSON array" % path)
			continue
		for entry in parsed:
			total += 1
			if not (entry is Dictionary):
				_error("non-object entry in %s" % path)
				continue
			var spell := _build(entry)
			if spell == null:
				continue
			var problems := spell.validate()
			if not problems.is_empty():
				for problem in problems:
					_error("[%s] %s" % [spell.id, problem])
				continue
			if SpellAdapter.to_ability(spell, _first_class(spell)) == null:
				_error("[%s] effect is not implemented in this slice" % spell.id)
				continue
			var out_path := "%s/%s.tres" % [OUT_DIR, spell.id]
			var error := ResourceSaver.save(spell, out_path)
			if error != OK:
				_error("failed to save %s: %s" % [out_path, error_string(error)])
				continue
			_expected[String(spell.id)] = true
			saved += 1

	_remove_stale()
	print("done: %d saved, %d source entries, %d error(s)" % [saved, total, _errors])
	quit(0 if _errors == 0 and saved == total else 1)


func _build(data: Dictionary) -> SpellDefinition:
	var spell_id := str(data.get("id", "")).strip_edges()
	if spell_id.is_empty():
		_error("spell without id")
		return null
	if _seen_ids.has(spell_id):
		_error("duplicate spell id '%s'" % spell_id)
		return null
	_seen_ids[spell_id] = true

	var out := SpellDefinition.new()
	out.id = StringName(spell_id)
	out.display_name = str(data.get("display_name", ""))
	out.display_name_en = str(data.get("display_name_en", ""))
	out.description = str(data.get("description", ""))
	out.school = StringName(str(data.get("school", "evocation")))
	out.level = clampi(int(data.get("level", 0)), 0, 9)
	out.classes = _string_names(data.get("classes", []))
	out.order = maxi(0, int(data.get("order", 10)))
	out.casting_time = _cast_time(str(data.get("casting_time", "action")))
	out.range_ft = maxi(0, int(data.get("range_ft", 30)))
	out.components = _string_names(data.get("components", []))
	out.material = str(data.get("material", ""))
	out.duration_sec = maxf(0.0, float(data.get("duration_sec", 0.0)))
	out.concentration = bool(data.get("concentration", false))
	out.ritual = bool(data.get("ritual", false))
	out.effect = _effect(str(data.get("effect", "attack")))
	out.dice_count = maxi(0, int(data.get("dice_count", 1)))
	out.dice_faces = maxi(1, int(data.get("dice_faces", 6)))
	out.flat_damage = int(data.get("flat_damage", 0))
	out.damage_type = StringName(str(data.get("damage_type", "fire")))
	out.add_spell_modifier = bool(data.get("add_spell_modifier", false))
	out.upcast_dice = maxi(0, int(data.get("upcast_dice", 0)))
	out.save_ability = StringName(str(data.get("save_ability", "")))
	out.half_on_save = bool(data.get("half_on_save", true))
	out.condition = StringName(str(data.get("condition", "")))
	out.condition_duration = maxf(0.0, float(data.get("condition_duration", 0.0)))
	out.area_shape = _area_shape(str(data.get("area_shape", "none")))
	out.area_size_ft = maxi(0, int(data.get("area_size_ft", 0)))
	out.area_width_ft = maxi(5, int(data.get("area_width_ft", 5)))
	out.attack_count = maxi(1, int(data.get("attack_count", 1)))
	out.upcast_attacks = maxi(0, int(data.get("upcast_attacks", 0)))
	out.utility_kind = StringName(str(data.get("utility_kind", "")))
	out.utility_speed_ft = maxi(0, int(data.get("utility_speed_ft", 0)))
	return out


func _cast_time(value: String) -> SpellDefinition.CastTime:
	match value.to_lower():
		"bonus":
			return SpellDefinition.CastTime.BONUS
		"reaction":
			return SpellDefinition.CastTime.REACTION
		_:
			return SpellDefinition.CastTime.ACTION


func _effect(value: String) -> SpellDefinition.Effect:
	match value.to_lower():
		"auto_damage":
			return SpellDefinition.Effect.AUTO_DAMAGE
		"save_damage":
			return SpellDefinition.Effect.SAVE_DAMAGE
		"heal":
			return SpellDefinition.Effect.HEAL
		"condition":
			return SpellDefinition.Effect.CONDITION
		"utility":
			return SpellDefinition.Effect.UTILITY
		_:
			return SpellDefinition.Effect.ATTACK


func _area_shape(value: String) -> SpellDefinition.AreaShape:
	match value.to_lower():
		"sphere":
			return SpellDefinition.AreaShape.SPHERE
		"cone":
			return SpellDefinition.AreaShape.CONE
		"line":
			return SpellDefinition.AreaShape.LINE
		"cube":
			return SpellDefinition.AreaShape.CUBE
		_:
			return SpellDefinition.AreaShape.NONE


func _first_class(spell: SpellDefinition) -> StringName:
	return spell.classes[0] if not spell.classes.is_empty() else &"wizard"


func _string_names(value: Variant) -> Array[StringName]:
	var out: Array[StringName] = []
	if value is Array:
		for entry in value:
			out.append(StringName(str(entry)))
	return out


func _remove_stale() -> void:
	var dir := DirAccess.open(OUT_DIR)
	if dir == null:
		return
	for file_name in dir.get_files():
		if not file_name.ends_with(".tres"):
			continue
		var spell_id := file_name.get_basename()
		if _expected.has(spell_id):
			continue
		var path := "%s/%s" % [OUT_DIR, file_name]
		var error := DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
		if error == OK:
			print("removed stale %s" % path)
		else:
			_error("cannot remove stale %s: %s" % [path, error_string(error)])


func _error(message: String) -> void:
	printerr(message)
	_errors += 1
