class_name Learning
extends RefCounted
## Level-up learning rules shared by the draft, the catalogs and the HUD.
##
## Abilities and spells do not unlock automatically any more: the class grants a
## small starter kit, and every level after the first grants two picks that the
## player spends on new abilities or spells. Everything here is pure static
## arithmetic over the existing catalogs, so the server can re-run the same
## checks on a client payload.

const PICKS_PER_LEVEL: int = 2
## Levelled spells the class grants for free at character level 1.
const STARTING_LEVEL_SPELLS: int = 2


## Total picks a character may have spent at `level`, including legacy bonus.
static func pick_allowance(level: int, bonus: int = 0) -> int:
	return PICKS_PER_LEVEL * maxi(0, level - 1) + maxi(0, bonus)


## Abilities every member of the class knows from level 1.
static func starter_ability_ids(class_id: StringName) -> Array[StringName]:
	var out: Array[StringName] = []
	if class_id == &"":
		return out
	for ability in AbilityCatalog.load_all():
		if ability.class_id == class_id and ability.min_level <= 1:
			out.append(ability.id)
	return out


## All class cantrips plus the first two levelled spells, granted at level 1.
static func starter_spell_ids(class_id: StringName) -> Array[StringName]:
	var out: Array[StringName] = []
	if class_id == &"":
		return out
	var levelled := 0
	for spell in SpellCatalog.for_class(class_id, 1):
		if spell.is_cantrip():
			out.append(spell.id)
		elif levelled < STARTING_LEVEL_SPELLS:
			out.append(spell.id)
			levelled += 1
	return out


## Class abilities the character is allowed to learn at `level`.
static func ability_options(class_id: StringName, level: int) -> Array[AbilityData]:
	var out: Array[AbilityData] = []
	if class_id == &"":
		return out
	for ability in AbilityCatalog.load_all():
		if ability.class_id == class_id and ability.min_level <= level:
			out.append(ability)
	return out


## Class spells whose circle the character can already cast at `level`.
static func spell_options(class_id: StringName, level: int) -> Array[SpellDefinition]:
	if class_id == &"":
		return []
	return SpellCatalog.for_class(class_id, level)


## Starter abilities plus every valid ability pick.
static func known_ability_ids(
	class_id: StringName, level: int, picks: Array
) -> Array[StringName]:
	var out := starter_ability_ids(class_id)
	var options := ability_options(class_id, level)
	for value in picks:
		var ability_id := StringName(str(value))
		if ability_id == &"" or ability_id in out:
			continue
		for ability in options:
			if ability.id == ability_id:
				out.append(ability_id)
				break
	return out


## Starter spells plus every valid spell pick.
static func known_spell_ids(
	class_id: StringName, level: int, picks: Array
) -> Array[StringName]:
	var out := starter_spell_ids(class_id)
	var options := spell_options(class_id, level)
	for value in picks:
		var spell_id := StringName(str(value))
		if spell_id == &"" or spell_id in out:
			continue
		for spell in options:
			if spell.id == spell_id:
				out.append(spell_id)
				break
	return out


## True once a payload carries the learning fields. Legacy payloads keep the old
## "all accessible content" behaviour so old saves and raw test dictionaries
## still work.
static func has_learning(character: Dictionary) -> bool:
	return character.has("learn_abilities") or character.has("learn_spells")


static func class_id_of(character: Dictionary) -> StringName:
	var derived: Variant = character.get("derived", {})
	var derived_class := ""
	if derived is Dictionary:
		derived_class = str(derived.get("class_id", ""))
	return StringName(str(character.get("class", derived_class)))


static func level_of(character: Dictionary) -> int:
	return maxi(1, int(character.get("level", 1)))


static func known_ability_ids_from_character(character: Dictionary) -> Array[StringName]:
	return known_ability_ids(
		class_id_of(character),
		level_of(character),
		_read_ids(character.get("learn_abilities", []))
	)


static func known_spell_ids_from_character(character: Dictionary) -> Array[StringName]:
	return known_spell_ids(
		class_id_of(character),
		level_of(character),
		_read_ids(character.get("learn_spells", []))
	)


## Remaining picks for the character payload, for HUD labels.
static func picks_remaining_from_character(character: Dictionary) -> int:
	var level := level_of(character)
	var bonus := maxi(0, int(character.get("learning_bonus", 0)))
	var used := _read_ids(character.get("learn_abilities", [])).size() \
		+ _read_ids(character.get("learn_spells", [])).size()
	return maxi(0, pick_allowance(level, bonus) - used)


## Everything a legacy hero of this level already had: all available content
## minus the starter kit.
static func legacy_picks(class_id: StringName, level: int) -> Dictionary:
	var abilities: Array[StringName] = []
	var starters := starter_ability_ids(class_id)
	for ability in ability_options(class_id, level):
		if ability.id not in starters:
			abilities.append(ability.id)
	var spells: Array[StringName] = []
	var starter_spells := starter_spell_ids(class_id)
	for spell in spell_options(class_id, level):
		if spell.id not in starter_spells:
			spells.append(spell.id)
	return {"abilities": abilities, "spells": spells}


## Server-side validation for one draft's learning picks.
static func validate(
	class_id: StringName,
	level: int,
	ability_picks: Array[StringName],
	spell_picks: Array[StringName],
	bonus: int = 0
) -> PackedStringArray:
	var problems := PackedStringArray()
	if class_id == &"":
		return problems

	var starters_abilities := starter_ability_ids(class_id)
	var starters_spells := starter_spell_ids(class_id)
	var ability_ids: Array[StringName] = []
	for ability in ability_options(class_id, level):
		ability_ids.append(ability.id)
	var spell_ids: Array[StringName] = []
	for spell in spell_options(class_id, level):
		spell_ids.append(spell.id)

	var seen: Array[StringName] = []
	var used := 0
	for ability_id in ability_picks:
		if ability_id == &"":
			continue
		used += 1
		if ability_id in starters_abilities:
			problems.append("обучение: «%s» уже известна" % ability_id)
		elif ability_id not in ability_ids:
			problems.append("обучение: способность «%s» недоступна" % ability_id)
		elif ability_id in seen:
			problems.append("обучение: способность «%s» выбрана дважды" % ability_id)
		seen.append(ability_id)
	for spell_id in spell_picks:
		if spell_id == &"":
			continue
		used += 1
		if spell_id in starters_spells:
			problems.append("обучение: «%s» уже известно" % spell_id)
		elif spell_id not in spell_ids:
			problems.append("обучение: заклинание «%s» недоступно" % spell_id)
		elif spell_id in seen:
			problems.append("обучение: «%s» выбрано дважды" % spell_id)
		seen.append(spell_id)

	if bonus < 0:
		problems.append("обучение: отрицательный бонус выборов")
	var allowance := pick_allowance(level, bonus)
	if used > allowance:
		problems.append("обучение: потрачено %d выборов из %d" % [used, allowance])
	elif used < allowance and _has_unlearned_options(
		class_id, level, ability_picks, spell_picks
	):
		problems.append("обучение: осталось %d выборов" % (allowance - used))
	return problems


static func _has_unlearned_options(
	class_id: StringName,
	level: int,
	ability_picks: Array[StringName],
	spell_picks: Array[StringName]
) -> bool:
	var known_abilities := known_ability_ids(class_id, level, ability_picks)
	for ability in ability_options(class_id, level):
		if ability.id not in known_abilities:
			return true
	var known_spells := known_spell_ids(class_id, level, spell_picks)
	for spell in spell_options(class_id, level):
		if spell.id not in known_spells:
			return true
	return false


static func _read_ids(value: Variant) -> Array[StringName]:
	var out: Array[StringName] = []
	if value is Array:
		for entry in value:
			var entry_id := StringName(str(entry))
			if entry_id != &"":
				out.append(entry_id)
	return out
