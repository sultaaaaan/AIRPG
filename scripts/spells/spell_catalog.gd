class_name SpellCatalog
extends RefCounted
## Loads every SpellDefinition under res://data/spells/.
##
## Character spell lists are class lists filtered by the highest slot level the
## class can cast at the character's level. Known/prepared lists are not
## modelled yet: a caster sees every spell of accessible levels from their
## class list.

const SPELL_DIR := "res://data/spells"

static var _cache: Array[SpellDefinition] = []
static var _by_id: Dictionary = {}
static var _loaded: bool = false


static func load_all() -> Array[SpellDefinition]:
	if _loaded:
		return _cache

	_loaded = true
	var dir := DirAccess.open(SPELL_DIR)
	if dir == null:
		push_error("SpellCatalog: cannot open %s" % SPELL_DIR)
		return _cache

	var files := dir.get_files()
	files.sort()
	for file_name in files:
		if not file_name.ends_with(".tres"):
			continue
		var path := "%s/%s" % [SPELL_DIR, file_name]
		var resource: Resource = load(path)
		if not (resource is SpellDefinition):
			push_error("SpellCatalog: %s is not a SpellDefinition" % path)
			continue
		var spell := resource as SpellDefinition
		if spell.id == &"":
			push_error("SpellCatalog: %s has an empty id" % path)
			continue
		if _by_id.has(spell.id):
			push_error("SpellCatalog: duplicate id '%s'" % spell.id)
			continue
		_by_id[spell.id] = spell
		_cache.append(spell)
	_cache.sort_custom(_sort_before)
	return _cache


static func find(spell_id: StringName) -> SpellDefinition:
	load_all()
	return _by_id.get(spell_id, null) as SpellDefinition


static func has(spell_id: StringName) -> bool:
	load_all()
	return _by_id.has(spell_id)


## Highest spell level a class can cast at `character_level`.
static func max_spell_level(class_id: StringName, character_level: int) -> int:
	var class_data := ClassRepository.find(class_id)
	if class_data == null or class_data.spellcasting == null:
		return 0
	var level := maxi(1, character_level)
	if class_id == &"warlock":
		var pact := Progression.pact_slots(level)
		return int(pact[1]) if pact.size() > 1 else 0
	if class_id == &"paladin" or class_id == &"ranger":
		return Progression.half_slots(level).size()
	return Progression.full_slots(level).size()


static func for_class(class_id: StringName, character_level: int) -> Array[SpellDefinition]:
	var out: Array[SpellDefinition] = []
	var max_level := max_spell_level(class_id, character_level)
	if max_level <= 0:
		return out
	for spell in load_all():
		if spell.classes.has(class_id) and spell.level <= max_level:
			out.append(spell)
	return out


static func for_character(character: Dictionary) -> Array[SpellDefinition]:
	if character.is_empty():
		return []
	var derived: Variant = character.get("derived", {})
	var derived_class := ""
	if derived is Dictionary:
		derived_class = str(derived.get("class_id", ""))
	var class_id := StringName(str(character.get("class", derived_class)))
	var level := maxi(1, int(character.get("level", 1)))
	return for_class(class_id, level)


static func _sort_before(first: SpellDefinition, second: SpellDefinition) -> bool:
	if first.level != second.level:
		return first.level < second.level
	if first.order != second.order:
		return first.order < second.order
	return String(first.id) < String(second.id)


static func _class_data(character: Dictionary) -> ClassData:
	var derived: Variant = character.get("derived", {})
	var derived_class := ""
	if derived is Dictionary:
		derived_class = str(derived.get("class_id", ""))
	return ClassRepository.find(StringName(str(character.get("class", derived_class))))


## Cantrips a character may know. Approximated from the level-1 class table
## plus one extra cantrip at level 4, the 2024 cantrip step.
static func cantrip_limit(character: Dictionary) -> int:
	var class_data := _class_data(character)
	if class_data == null or class_data.spellcasting == null:
		return 0
	var level := maxi(1, int(character.get("level", 1)))
	return maxi(0, class_data.spellcasting.cantrips_known + (1 if level >= 4 else 0))


## Levelled spells a character may prepare/known. Approximated as the level-1
## prepared count plus one per level after the first.
static func spell_limit(character: Dictionary) -> int:
	var class_data := _class_data(character)
	if class_data == null or class_data.spellcasting == null:
		return 0
	var level := maxi(1, int(character.get("level", 1)))
	return maxi(1, class_data.spellcasting.spells_prepared + (level - 1))


static func clear_cache() -> void:
	_cache.clear()
	_by_id.clear()
	_loaded = false
