extends SceneTree
## Generates res://data/items/*.tres from data/items/source/*.json.
##
##   godot --headless --path . --script res://tools/generate_item_data.gd
##
## The JSON files are the authoring source. The .tres files are the runtime
## resources loaded by ItemDatabase. Regenerating overwrites manual .tres edits.

const SOURCE_DIR := "res://data/items/source"
const OUT_DIR := "res://data/items"
const ICON_DIR := "res://assets/items/icons"

var _errors := 0
var _seen_ids := {}


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))

	var definitions := _read_sources()
	var saved := 0
	for definition in definitions:
		var problems := definition.validate()
		if not problems.is_empty():
			for problem in problems:
				_error("[%s] %s" % [definition.id, problem])
			continue
		var path := "%s/%s.tres" % [OUT_DIR, definition.id]
		var error := ResourceSaver.save(definition, path)
		if error != OK:
			_error("failed to save %s: %s" % [path, error_string(error)])
		else:
			saved += 1

	print("done: %d saved, %d error(s)" % [saved, _errors])
	quit(0 if _errors == 0 and saved == definitions.size() else 1)


func _read_sources() -> Array[ItemDefinition]:
	var definitions: Array[ItemDefinition] = []
	var dir := DirAccess.open(SOURCE_DIR)
	if dir == null:
		_error("cannot open %s" % SOURCE_DIR)
		return definitions

	var files := dir.get_files()
	files.sort()
	for file_name in files:
		if not file_name.ends_with(".json"):
			continue
		var path := "%s/%s" % [SOURCE_DIR, file_name]
		var text := FileAccess.get_file_as_string(path)
		if text.is_empty():
			_error("%s is empty or unreadable" % path)
			continue
		var parsed: Variant = JSON.parse_string(text)
		if parsed == null:
			_error("%s is not valid JSON" % path)
			continue
		if not (parsed is Array):
			_error("%s must contain a JSON array" % path)
			continue
		for entry in parsed:
			if not (entry is Dictionary):
				_error("%s has a non-object entry" % path)
				continue
			var item_id := str(entry.get("id", ""))
			if item_id.is_empty():
				_error("%s has an entry without id" % path)
				continue
			if _seen_ids.has(item_id):
				_error("duplicate id '%s' (second time in %s)" % [item_id, path])
				continue
			_seen_ids[item_id] = true
			var definition := _build_definition(entry)
			if definition != null:
				definitions.append(definition)
	return definitions


func _build_definition(data: Dictionary) -> ItemDefinition:
	var item_id := str(data.get("id", ""))
	var category := ItemTypes.category_from_key(StringName(str(data.get("category", ""))))
	if category < 0:
		_error("[%s] unknown category '%s'" % [item_id, data.get("category", "")])
		return null

	var definition := ItemDefinition.new()
	definition.id = StringName(item_id)
	definition.display_name = str(data.get("name", ""))
	definition.display_name_en = str(data.get("name_en", ""))
	definition.description = str(data.get("description", ""))
	definition.category = category
	definition.subcategory = StringName(str(data.get("subcategory", "")))
	definition.tags = _string_name_array(data.get("tags", []))
	definition.rarity = _rarity(data.get("rarity", "common"))
	definition.weight_lb = float(data.get("weight_lb", 0.0))
	definition.value_cp = int(data.get("value_cp", 0))
	definition.max_stack = int(data.get("max_stack", 1))
	definition.durability_max = int(data.get("durability_max", 0))
	if definition.durability_max <= 0 and category in [
		ItemTypes.Category.WEAPON, ItemTypes.Category.ARMOR,
	]:
		definition.durability_max = 100
	definition.equip_slots = _slot_array(data.get("equip_slots", []), item_id)
	definition.requirements = _requirements(data.get("requirements", {}))
	definition.icon_path = _icon_path(data, item_id)

	if data.get("weapon") is Dictionary:
		definition.weapon = _weapon(data["weapon"])
	if data.get("armor") is Dictionary:
		definition.armor = _armor(data["armor"])
	if data.get("use") is Dictionary:
		definition.use = _use(data["use"])
	if data.get("summon") is Dictionary:
		definition.summon = _summon(data["summon"], item_id)
	if data.get("random_effect") is Dictionary:
		definition.random_effect = _random_effect(data["random_effect"])
	if data.get("magic") is Dictionary:
		var magic_data: Dictionary = data["magic"]
		definition.magic = _magic(magic_data, definition.id)
		if definition.magic != null:
			definition.magic.immunities = _string_name_array(magic_data.get("immunities", []))
			definition.magic.attacker_disadvantage = bool(
				magic_data.get("attacker_disadvantage", false)
			)
			definition.magic.initiative_advantage = bool(
				magic_data.get("initiative_advantage", false)
			)
	if data.get("bonus_damage") is Dictionary and definition.magic != null:
		var bonus_damage: Dictionary = data["bonus_damage"]
		definition.magic.bonus_damage_dice = str(bonus_damage.get("dice", ""))
		definition.magic.bonus_damage_type = StringName(str(bonus_damage.get("type", "")))
		definition.magic.bonus_damage_vs = _string_name_array(bonus_damage.get("vs", []))
	if data.get("container") is Dictionary:
		definition.container = _container(data["container"])

	return definition


func _rarity(value: Variant) -> int:
	var rarity := ItemTypes.rarity_from_key(StringName(str(value)))
	return ItemTypes.Rarity.COMMON if rarity < 0 else rarity


func _slot_array(value: Variant, item_id: String) -> Array[int]:
	var out: Array[int] = []
	if not (value is Array):
		return out
	for raw in value:
		var slot := ItemTypes.slot_from_key(StringName(str(raw)))
		if slot <= ItemTypes.Slot.NONE:
			_error("[%s] unknown equip slot '%s'" % [item_id, raw])
			continue
		out.append(slot)
	return out


func _string_name_array(value: Variant) -> Array[StringName]:
	var out: Array[StringName] = []
	if not (value is Array):
		return out
	for raw in value:
		var text := str(raw)
		if not text.is_empty():
			out.append(StringName(text))
	return out


func _requirements(value: Variant) -> ItemRequirements:
	var out := ItemRequirements.new()
	if not (value is Dictionary):
		return out
	out.proficiency = _string_name_array(value.get("proficiency", []))
	out.strength = int(value.get("strength", 0))
	out.class_ids = _string_name_array(value.get("class_ids", []))
	out.species_ids = _string_name_array(value.get("species_ids", []))
	out.level = int(value.get("level", 0))
	out.alignment = StringName(str(value.get("alignment", "")))
	return out


func _weapon(value: Dictionary) -> WeaponProfile:
	var out := WeaponProfile.new()
	out.damage = str(value.get("damage", ""))
	out.damage_type = StringName(str(value.get("damage_type", "")))
	out.properties = _string_name_array(value.get("properties", []))
	out.versatile_damage = str(value.get("versatile_damage", ""))
	out.range_normal_ft = int(value.get("range_normal_ft", 0))
	out.range_long_ft = int(value.get("range_long_ft", 0))
	out.reach_ft = int(value.get("reach_ft", 0))
	out.range_units = float(value.get("range_units", -1.0))
	out.ammunition_id = StringName(str(value.get("ammunition_id", "")))
	out.mastery = StringName(str(value.get("mastery", "")))
	out.ability = StringName(str(value.get("ability", "strength")))
	out.category = StringName(str(value.get("category", "simple")))
	out.ranged = bool(value.get("ranged", false))
	return out


func _armor(value: Dictionary) -> ArmorProfile:
	var out := ArmorProfile.new()
	out.armor_type = StringName(str(value.get("armor_type", "light")))
	out.base_ac = int(value.get("base_ac", 10))
	out.dex_cap = int(value.get("dex_cap", -1))
	out.strength_req = int(value.get("strength_req", 0))
	out.stealth_disadvantage = bool(value.get("stealth_disadvantage", false))
	out.don_time = str(value.get("don_time", ""))
	out.doff_time = str(value.get("doff_time", ""))
	out.magic_bonus = int(value.get("magic_bonus", 0))
	return out


func _use(value: Dictionary) -> ItemUseProfile:
	var out := ItemUseProfile.new()
	out.action = ItemTypes.use_action_from_key(StringName(str(value.get("action", "action"))))
	out.target = ItemTypes.use_target_from_key(StringName(str(value.get("target", "none"))))
	out.effects = _dictionary_array(value.get("effects", []))
	out.consumes = bool(value.get("consumes", true))
	out.charges_cost = int(value.get("charges_cost", 0))
	out.range_ft = int(value.get("range_ft", 0))
	out.spell_level = int(value.get("spell_level", 0))
	out.save_dc = int(value.get("save_dc", 0))
	out.requires_ground = bool(value.get("requires_ground", false))
	return out


func _magic(value: Dictionary, item_id: StringName) -> MagicProfile:
	var out := MagicProfile.new()
	out.requires_attunement = bool(value.get("requires_attunement", false))
	out.attunement_by = _string_name_array(value.get("attunement_by", []))
	out.charges_max = int(value.get("charges_max", 0))
	out.recharge = ItemTypes.recharge_from_key(StringName(str(value.get("recharge", "none"))))
	out.binds_on_pickup = bool(value.get("binds_on_pickup", false))
	out.cursed = bool(value.get("cursed", false))
	out.resistances = _string_name_array(value.get("resistances", []))
	out.vulnerabilities = _string_name_array(value.get("vulnerabilities", []))
	out.crit_immunity = bool(value.get("crit_immunity", false))
	out.activated_effects = _dictionary_array(value.get("activated_effects", []))
	out.on_hit_effects = _dictionary_array(value.get("on_hit_effects", []))
	out.on_hit_trigger = StringName(str(value.get("on_hit_trigger", "hit")))
	out.on_hit_charge_cost = int(value.get("on_hit_charge_cost", 0))
	out.on_hit_max_charges = int(value.get("on_hit_max_charges", 0))
	out.on_hit_charge_dice = str(value.get("on_hit_charge_dice", ""))
	out.on_hit_charge_damage_type = StringName(
		str(value.get("on_hit_charge_damage_type", ""))
	)
	out.feather_fall = bool(value.get("feather_fall", false))
	out.climb_speed_ft = int(value.get("climb_speed_ft", 0))
	out.climb_speed_equal = bool(value.get("climb_speed_equal", false))
	out.swim_speed_ft = int(value.get("swim_speed_ft", 0))
	out.swim_speed_equal = bool(value.get("swim_speed_equal", false))
	out.water_walking = bool(value.get("water_walking", false))
	out.water_breathing = bool(value.get("water_breathing", false))
	out.darkvision_bonus_ft = int(value.get("darkvision_bonus_ft", 0))
	out.speed_floor_ft = int(value.get("speed_floor_ft", 0))
	out.unarmored_ac_base = int(value.get("unarmored_ac_base", 0))
	out.ac_vs_ranged = int(value.get("ac_vs_ranged", 0))
	out.ranged_damage_resistance = bool(value.get("ranged_damage_resistance", false))
	out.spell_save_advantage = bool(value.get("spell_save_advantage", false))
	out.spell_turning = bool(value.get("spell_turning", false))
	out.evasion = bool(value.get("evasion", false))
	out.regeneration_dice = str(value.get("regeneration_dice", ""))
	out.regeneration_interval_sec = maxf(
		0.0, float(value.get("regeneration_interval_sec", 0.0))
	)
	out.skill_bonuses = _skill_bonuses(value.get("skill_bonuses", {}))
	out.skill_advantages = _string_name_array(value.get("skill_advantages", []))
	out.death_save_floor = clampi(int(value.get("death_save_floor", 0)), 0, 20)
	out.divination_blocked = bool(value.get("divination_blocked", false))
	out.comprehend_languages = bool(value.get("comprehend_languages", false))
	out.disguise_self = bool(value.get("disguise_self", false))
	out.sphere_control_advantage = bool(value.get("sphere_control_advantage", false))
	out.absorption_capacity = maxi(0, int(value.get("absorption_capacity", 0)))
	out.slaying_dice = str(value.get("slaying_dice", ""))
	out.slaying_damage_type = StringName(str(value.get("slaying_damage_type", "")))
	out.slaying_vs = _string_name_array(value.get("slaying_vs", []))
	out.slaying_save_ability = StringName(
		str(value.get("slaying_save_ability", "constitution"))
	)
	out.slaying_save_dc = clampi(int(value.get("slaying_save_dc", 0)), 0, 30)
	var bonuses: Array[BonusEntry] = []
	for raw in value.get("bonuses", []):
		if not (raw is Dictionary):
			continue
		var bonus := BonusEntry.new()
		bonus.stat = StringName(str(raw.get("stat", "")))
		bonus.value = int(raw.get("value", 0))
		bonus.condition = StringName(str(raw.get("condition", "always")))
		var source := str(raw.get("source", ""))
		bonus.source = item_id if source.is_empty() else StringName(source)
		bonuses.append(bonus)
	out.bonuses = bonuses
	return out


## Flat skill bonuses live in a JSON object, e.g. {"sleight_of_hand": 5}.
func _skill_bonuses(value: Variant) -> Dictionary:
	var out := {}
	if not (value is Dictionary):
		return out
	for raw_key in value:
		var skill := StringName(str(raw_key))
		var amount := int(value[raw_key])
		if amount != 0:
			out[skill] = amount
	return out


func _dictionary_array(value: Variant) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	if not (value is Array):
		return out
	for raw in value:
		if raw is Dictionary:
			out.append(raw.duplicate())
	return out


func _summon(value: Dictionary, _item_id: StringName) -> SummonProfile:
	var out := SummonProfile.new()
	out.scene_path = str(value.get("scene", SummonProfile.DEFAULT_SCENE))
	out.display_name = str(value.get("display_name", "Призванное существо"))
	out.duration_sec = maxf(0.0, float(value.get("duration_sec", 3600.0)))
	out.max_active = maxi(1, int(value.get("max_active", 1)))
	out.spawn_count = maxi(1, int(value.get("spawn_count", 1)))
	out.faction = int(SummonProfile.FACTION_KEYS.get(
		StringName(str(value.get("faction", "players"))),
		SummonProfile.FACTION_PLAYERS
	))
	out.controllable = bool(value.get("controllable", false))
	out.despawn_on_death = bool(value.get("despawn_on_death", true))
	var stats: Variant = value.get("stats", {})
	out.stats = stats.duplicate(true) if stats is Dictionary else {}
	out.random_table = _dictionary_array(value.get("random_table", []))
	return out


func _random_effect(value: Dictionary) -> RandomEffectTable:
	var out := RandomEffectTable.new()
	out.dice = str(value.get("dice", "1d100"))
	out.fallback_text = str(value.get("fallback_text", "Эффект пока не механизирован."))
	var entries: Array[RandomEffectEntry] = []
	for raw in value.get("entries", []):
		if not (raw is Dictionary):
			continue
		var entry := RandomEffectEntry.new()
		entry.min_roll = int(raw.get("min", 1))
		entry.max_roll = int(raw.get("max", 1))
		entry.text = str(raw.get("text", ""))
		entry.effects = _dictionary_array(raw.get("effects", []))
		if raw.get("summon") is Dictionary:
			entry.summon = _summon(raw["summon"], &"")
		entries.append(entry)
	out.entries = entries
	return out


func _container(value: Dictionary) -> ContainerProfile:
	var out := ContainerProfile.new()
	out.slots_bonus = maxi(0, int(value.get("slots_bonus", 0)))
	out.capacity_lb = maxf(0.0, float(value.get("capacity_lb", 0.0)))
	return out


func _icon_path(data: Dictionary, item_id: String) -> String:
	var explicit := str(data.get("icon_path", ""))
	if not explicit.is_empty():
		return explicit
	var candidate := "%s/%s.png" % [ICON_DIR, item_id]
	return candidate if FileAccess.file_exists(candidate) else ""


func _error(message: String) -> void:
	printerr(message)
	_errors += 1
