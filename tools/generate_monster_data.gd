extends SceneTree
## Generates res://data/monsters/*.tres from every JSON source file.
##
##   godot --headless --path . --script res://tools/generate_monster_data.gd
##
## Sources live in res://data/monsters/source/*.json and each file is a JSON
## array of stat blocks. Output is deterministic: rerunning with unchanged
## sources produces byte-identical `.tres` files.

const SOURCE_DIR := "res://data/monsters/source"
const OUT_DIR := "res://data/monsters"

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
			var monster := _build(entry)
			if monster == null:
				continue
			var problems := monster.validate()
			if not problems.is_empty():
				for problem in problems:
					_error("[%s] %s" % [monster.id, problem])
				continue
			var out_path := "%s/%s.tres" % [OUT_DIR, monster.id]
			var error := ResourceSaver.save(monster, out_path)
			if error != OK:
				_error("failed to save %s: %s" % [out_path, error_string(error)])
				continue
			_expected[String(monster.id)] = true
			saved += 1

	_remove_stale()
	print("done: %d saved, %d source entries, %d error(s)" % [saved, total, _errors])
	quit(0 if _errors == 0 and saved == total else 1)


func _build(data: Dictionary) -> MonsterDefinition:
	var monster_id := str(data.get("id", "")).strip_edges()
	if monster_id.is_empty():
		_error("monster without id")
		return null
	if _seen_ids.has(monster_id):
		_error("duplicate monster id '%s'" % monster_id)
		return null
	_seen_ids[monster_id] = true

	var out := MonsterDefinition.new()
	out.id = StringName(monster_id)
	out.display_name = str(data.get("display_name", ""))
	out.display_name_en = str(data.get("display_name_en", ""))
	out.size = StringName(str(data.get("size", "medium")))
	out.creature_kind = StringName(str(data.get("creature_kind", "humanoid")))
	out.cr = str(data.get("cr", "0"))
	out.xp = maxi(0, int(data.get("xp", 0)))
	out.level = maxi(1, int(data.get("level", 1)))
	out.max_hp = maxi(1, int(data.get("max_hp", 1)))
	out.armor_class = maxi(1, int(data.get("armor_class", 10)))
	out.speed_ft = maxi(0, int(data.get("speed_ft", 30)))
	out.fly_speed_ft = maxi(0, int(data.get("fly_speed_ft", 0)))
	out.swim_speed_ft = maxi(0, int(data.get("swim_speed_ft", 0)))
	out.climb_speed_ft = maxi(0, int(data.get("climb_speed_ft", 0)))
	out.abilities = _dictionary(data.get("abilities", {}))
	out.saves = _dictionary(data.get("saves", {}))
	out.skills = _dictionary(data.get("skills", {}))
	out.senses = _dictionary(data.get("senses", {}))
	out.languages = _string_names(data.get("languages", []))
	out.resistances = _string_names(data.get("resistances", []))
	out.immunities = _string_names(data.get("immunities", []))
	out.vulnerabilities = _string_names(data.get("vulnerabilities", []))
	out.condition_immunities = _string_names(data.get("condition_immunities", []))
	out.ai_profile = StringName(str(data.get("ai_profile", "melee")))
	out.aggro_range_ft = maxi(0, int(data.get("aggro_range_ft", 0)))
	out.leash_range_ft = maxi(1, int(data.get("leash_range_ft", 120)))
	out.regeneration_hp = maxi(0, int(data.get("regeneration_hp", 0)))
	out.regeneration_blockers = _string_names(data.get("regeneration_blockers", []))
	out.spells = _string_names(data.get("spells", []))
	out.spell_save_dc = int(data.get("spell_save_dc", 0))
	out.spell_attack_bonus = int(data.get("spell_attack_bonus", 0))
	out.scene_path = str(data.get("scene_path", MonsterDefinition.DEFAULT_SCENE))

	for trait_data in _array(data.get("traits", [])):
		if trait_data is Dictionary:
			out.traits.append(_build_trait(trait_data))
	for action_data in _array(data.get("actions", [])):
		if action_data is Dictionary:
			out.actions.append(_build_action(action_data))
	return out


func _build_trait(data: Dictionary) -> MonsterTrait:
	var entry := MonsterTrait.new()
	entry.id = StringName(str(data.get("id", "")))
	entry.name = str(data.get("name", ""))
	entry.description = str(data.get("description", ""))
	entry.mechanical = bool(data.get("mechanical", false))
	return entry


func _build_action(data: Dictionary) -> MonsterAction:
	var action := MonsterAction.new()
	action.id = StringName(str(data.get("id", "")))
	action.name = str(data.get("name", ""))
	action.kind = _kind(str(data.get("kind", "melee")))
	action.attack_bonus = int(data.get("attack_bonus", 0))
	action.reach_ft = maxi(5, int(data.get("reach_ft", 5)))
	action.range_normal_ft = maxi(0, int(data.get("range_normal_ft", 0)))
	action.range_long_ft = maxi(0, int(data.get("range_long_ft", 0)))
	action.damage_dice = str(data.get("damage_dice", "1d6"))
	action.damage_bonus = int(data.get("damage_bonus", 0))
	action.damage_type = StringName(str(data.get("damage_type", "bludgeoning")))
	action.multiattack = _string_names(data.get("multiattack", []))
	action.save_ability = StringName(str(data.get("save_ability", "")))
	action.save_dc = maxi(0, int(data.get("save_dc", 0)))
	action.condition = StringName(str(data.get("condition", "")))
	action.condition_duration = maxf(0.0, float(data.get("condition_duration", 0.0)))
	action.ammunition_id = StringName(str(data.get("ammunition_id", "")))
	action.ammunition_count = maxi(1, int(data.get("ammunition_count", 20)))
	action.description = str(data.get("description", ""))
	return action


func _kind(value: String) -> MonsterAction.Kind:
	match value.to_lower():
		"ranged":
			return MonsterAction.Kind.RANGED
		"multiattack":
			return MonsterAction.Kind.MULTIATTACK
		_:
			return MonsterAction.Kind.MELEE


func _remove_stale() -> void:
	var dir := DirAccess.open(OUT_DIR)
	if dir == null:
		return
	for file_name in dir.get_files():
		if not file_name.ends_with(".tres"):
			continue
		var monster_id := file_name.get_basename()
		if _expected.has(monster_id):
			continue
		var path := "%s/%s" % [OUT_DIR, file_name]
		var error := DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
		if error == OK:
			print("removed stale %s" % path)
		else:
			_error("cannot remove stale %s: %s" % [path, error_string(error)])


func _dictionary(value: Variant) -> Dictionary:
	return value.duplicate(true) if value is Dictionary else {}


func _array(value: Variant) -> Array:
	return value if value is Array else []


func _string_names(value: Variant) -> Array[StringName]:
	var out: Array[StringName] = []
	if value is Array:
		for entry in value:
			out.append(StringName(str(entry)))
	return out


func _error(message: String) -> void:
	printerr(message)
	_errors += 1
