extends SceneTree
## Validates every content resource and smoke-tests CharacterDraft.
##
##   godot --headless --path . --script res://tools/validate_data.gd
##
## Exit code 0 = everything consistent. Wire this into CI so a bad .tres or a
## regression in the rules arithmetic cannot slip into the game.

var _failures := 0


func _initialize() -> void:
	_validate_classes()
	_validate_backgrounds()
	_validate_species()
	_validate_subclasses()
	_validate_abilities()
	_validate_items()
	_validate_beasts()
	_validate_transformations()
	_validate_srd_manifest()
	_smoke_fighter()
	_smoke_subclass()
	_smoke_wizard()
	_smoke_monk()
	_smoke_paladin()
	_smoke_option_proficiencies()
	_smoke_inventory()
	_smoke_item_instances()
	_smoke_weapon_bonus_data()
	_smoke_equipment()
	_smoke_passive_item_properties()
	_smoke_damage_resistance()
	_smoke_invisibility()
	_smoke_flight()
	_smoke_spells_and_charm()
	_smoke_poisoned_and_restrained()
	_smoke_paralyzed_and_stunned()
	_smoke_temp_hp_and_buffs()
	_smoke_strength_override()
	_smoke_summons()
	_smoke_figurines()
	_smoke_random_effects()
	_smoke_data_only_item_effects()
	_smoke_temporary_item_buffs()
	_smoke_movement_items()
	_smoke_defensive_armor()
	_smoke_water_and_climb_items()
	_smoke_detection_items()
	_smoke_high_tier_items()
	_smoke_reaction_defense()
	_smoke_regeneration_and_shield()
	_smoke_skills_and_death()
	_smoke_physical_item_objects()
	_smoke_perception_items()
	_smoke_artifacts()
	_smoke_remaining_items()
	_smoke_transformations()
	_smoke_rest_controller()
	_smoke_weight_and_loot()
	_smoke_crafting()
	_smoke_merchant()
	_smoke_persistence()
	_smoke_payload()
	_smoke_abilities()

	print("-".repeat(64))
	if _failures == 0:
		print("OK — all content and draft checks passed")
	else:
		printerr("%d problem(s) found" % _failures)
	quit(0 if _failures == 0 else 1)


func _fail(message: String) -> void:
	printerr("  ! %s" % message)
	_failures += 1


# --- content resources ------------------------------------------------------

func _validate_classes() -> void:
	var classes := ClassRepository.load_all()
	print("classes: %d" % classes.size())
	if classes.size() != 12:
		_fail("expected 12 classes, found %d" % classes.size())
	for class_data in classes:
		for problem in class_data.validate():
			_fail("[%s] %s" % [class_data.id, problem])


func _validate_backgrounds() -> void:
	var backgrounds := BackgroundRepository.load_all()
	print("backgrounds: %d" % backgrounds.size())
	if backgrounds.size() != 16:
		_fail("expected 16 backgrounds, found %d" % backgrounds.size())
	for background in backgrounds:
		for problem in background.validate():
			_fail("[%s] %s" % [background.id, problem])


func _validate_species() -> void:
	var species_list := SpeciesRepository.load_all()
	print("species: %d" % species_list.size())
	if species_list.size() != 10:
		_fail("expected 10 species, found %d" % species_list.size())
	for species in species_list:
		for problem in species.validate():
			_fail("[%s] %s" % [species.id, problem])


func _validate_subclasses() -> void:
	var subclasses := SubclassRepository.load_all()
	print("subclasses: %d" % subclasses.size())
	if subclasses.size() != 48:
		_fail("expected 48 subclasses, found %d" % subclasses.size())

	var classes := ClassRepository.load_all()
	if classes.size() != 12:
		return

	var per_class := {}
	for subclass in subclasses:
		per_class[subclass.class_id] = int(per_class.get(subclass.class_id, 0)) + 1

		for problem in subclass.validate():
			_fail("[%s] %s" % [subclass.id, problem])

		var class_data := ClassRepository.find(subclass.class_id)
		if class_data == null:
			_fail("[%s] unknown class %s" % [subclass.id, subclass.class_id])
			continue
		if subclass.unlock_level != class_data.subclass_unlock_level:
			_fail("[%s] unlock level %d, class says %d" % [
				subclass.id, subclass.unlock_level, class_data.subclass_unlock_level,
			])

	for class_data in classes:
		var count := int(per_class.get(class_data.id, 0))
		if count != 4:
			_fail("[%s] expected 4 subclasses, found %d" % [class_data.id, count])

	for group in subclasses:
		for choice in group.choices:
			if choice.options.is_empty():
				_fail("[%s] choice %s has no options" % [group.id, choice.id])


func _validate_abilities() -> void:
	var abilities := AbilityCatalog.load_all()
	print("abilities: %d" % abilities.size())
	if abilities.size() < 7:
		_fail("expected at least 7 class abilities, found %d" % abilities.size())

	var seen: Array[StringName] = []
	for ability in abilities:
		for problem in ability.validate():
			_fail("[%s] %s" % [ability.id, problem])
		if ability.id in seen:
			_fail("[%s] duplicate ability id" % ability.id)
		seen.append(ability.id)
		if ClassRepository.find(ability.class_id) == null:
			_fail("[%s] unknown class %s" % [ability.id, ability.class_id])


func _validate_beasts() -> void:
	var beasts := BeastCatalog.load_all()
	print("beasts: %d" % beasts.size())
	if beasts.is_empty():
		_fail("beast catalog is empty")
		return
	var seen: Array[StringName] = []
	for beast in beasts:
		for problem in beast.validate():
			_fail("[%s] %s" % [beast.id, problem])
		if beast.id in seen:
			_fail("[%s] duplicate beast id" % beast.id)
		seen.append(beast.id)


func _validate_transformations() -> void:
	var profiles := TransformationCatalog.load_all()
	print("transformations: %d" % profiles.size())
	if profiles.is_empty():
		_fail("transformation catalog is empty")
		return
	var seen: Array[StringName] = []
	for profile in profiles:
		for problem in profile.validate():
			_fail("[%s] %s" % [profile.id, problem])
		if profile.id in seen:
			_fail("[%s] duplicate transformation id" % profile.id)
		seen.append(profile.id)


# --- items ------------------------------------------------------------------

func _validate_items() -> void:
	var items := ItemDatabase.load_all()
	print("items: %d" % items.size())
	if items.is_empty():
		_fail("item database is empty")

	for definition in items:
		for problem in definition.validate():
			_fail("[%s] %s" % [definition.id, problem])

		_expect(
			ItemCatalog.equip_slots_for(definition.id),
			definition.equip_slots,
			"item slots %s" % definition.id
		)
		_expect(
			ItemCatalog.stack_size(definition.id),
			definition.max_stack,
			"item stack %s" % definition.id
		)
		_expect(
			ItemCatalog.is_equipment(definition.id),
			not definition.equip_slots.is_empty(),
			"item equipment %s" % definition.id
		)
		_expect(
			ItemCatalog.is_weapon(definition.id),
			definition.weapon != null,
			"item weapon %s" % definition.id
		)

		if definition.armor != null and ItemCatalog.ARMOR_STATS.has(definition.id):
			var stats: Array = ItemCatalog.ARMOR_STATS[definition.id]
			_expect(definition.armor.base_ac, int(stats[0]), "armor base ac %s" % definition.id)
			_expect(definition.armor.dex_cap, int(stats[1]), "armor dex cap %s" % definition.id)

		if definition.weapon != null and WeaponTable.WEAPONS.has(definition.id):
			_validate_weapon_definition(definition)

	_validate_starting_item_ids()
	_validate_item_type_keys()


func _validate_srd_manifest() -> void:
	var text := FileAccess.get_file_as_string("res://data/items/srd_manifest.json")
	if text.is_empty():
		_fail("srd manifest is missing")
		return
	var parsed: Variant = JSON.parse_string(text)
	if not (parsed is Dictionary):
		_fail("srd manifest is not valid JSON")
		return
	var batches: Variant = parsed.get("batches", [])
	if not (batches is Array):
		_fail("srd manifest has no batches")
		return
	var covered := 0
	var pending := 0
	for batch in batches:
		if not (batch is Dictionary):
			continue
		if str(batch.get("status", "")) != "covered":
			pending += 1
			continue
		for item_id in batch.get("items", []):
			covered += 1
			_expect(
				ItemDatabase.has(StringName(str(item_id))),
				true,
				"srd manifest item %s" % item_id
			)
	print("srd manifest: %d covered, %d pending batch(es)" % [covered, pending])
	if covered == 0:
		_fail("srd manifest covers no items")


func _validate_weapon_definition(definition: ItemDefinition) -> void:
	var legacy: Dictionary = WeaponTable.WEAPONS[definition.id]
	var current := WeaponTable.get_weapon(definition.id)
	for key in ["count", "faces", "ability", "category", "finesse", "light", "ranged"]:
		_expect(
			current.get(key),
			legacy.get(key),
			"weapon %s %s" % [definition.id, key]
		)
	_expect(
		float(current.get("range", -1.0)),
		float(legacy.get("range", -2.0)),
		"weapon %s range" % definition.id
	)


func _validate_starting_item_ids() -> void:
	for class_data in ClassRepository.load_all():
		for entry in class_data.equipment_pack:
			_expect(
				ItemDatabase.has(entry.item_id),
				true,
				"class %s item %s" % [class_data.id, entry.item_id]
			)
	for background in BackgroundRepository.load_all():
		for entry in background.equipment_pack:
			_expect(
				ItemDatabase.has(entry.item_id),
				true,
				"background %s item %s" % [background.id, entry.item_id]
			)


func _validate_item_type_keys() -> void:
	for category in ItemTypes.CATEGORY_KEYS:
		_expect(
			ItemTypes.category_from_key(ItemTypes.category_key(category)),
			category,
			"category key round-trip %d" % category
		)
	for rarity in ItemTypes.RARITY_KEYS:
		_expect(
			ItemTypes.rarity_from_key(ItemTypes.rarity_key(rarity)),
			rarity,
			"rarity key round-trip %d" % rarity
		)
	for slot in ItemTypes.SLOT_KEYS:
		_expect(
			ItemTypes.slot_from_key(ItemTypes.slot_key(slot)),
			slot,
			"slot key round-trip %d" % slot
		)

	_expect(ItemCatalog.Slot.HEAD, ItemTypes.Slot.HEAD, "legacy slot head")
	_expect(ItemCatalog.Slot.CLOAK, ItemTypes.Slot.CLOAK, "legacy slot cloak")
	_expect(ItemCatalog.Slot.ARMOR, ItemTypes.Slot.ARMOR, "legacy slot armor")
	_expect(ItemCatalog.Slot.GLOVES, ItemTypes.Slot.GLOVES, "legacy slot gloves")
	_expect(ItemCatalog.Slot.BOOTS, ItemTypes.Slot.BOOTS, "legacy slot boots")
	_expect(ItemCatalog.Slot.NECKLACE, ItemTypes.Slot.NECKLACE, "legacy slot necklace")
	_expect(ItemCatalog.Slot.RING_1, ItemTypes.Slot.RING_1, "legacy slot ring 1")
	_expect(ItemCatalog.Slot.RING_2, ItemTypes.Slot.RING_2, "legacy slot ring 2")
	_expect(ItemCatalog.Slot.CLOTHING, ItemTypes.Slot.CLOTHING, "legacy slot clothing")
	_expect(ItemCatalog.Slot.MAIN_HAND, ItemTypes.Slot.MAIN_HAND, "legacy slot main hand")
	_expect(ItemCatalog.Slot.OFF_HAND, ItemTypes.Slot.OFF_HAND, "legacy slot off hand")
	_expect(ItemCatalog.Slot.BELT, ItemTypes.Slot.BELT, "legacy slot belt")


# --- draft smoke tests ------------------------------------------------------

func _smoke_fighter() -> void:
	var draft := _draft(&"fighter", &"soldier", &"dwarf", "Дурган Камнещит")
	if draft == null:
		return

	var scores := {
		&"strength": 15, &"dexterity": 12, &"constitution": 14,
		&"intelligence": 8, &"wisdom": 10, &"charisma": 13,
	}
	if not draft.apply_standard_array(scores).is_empty():
		_fail("fighter: standard array rejected")

	var targets: Array[StringName] = [&"strength", &"dexterity", &"constitution"]
	draft.background_targets = targets
	var skills: Array[StringName] = [&"athletics", &"perception"]
	draft.skill_choices = skills
	draft.select_option(&"fighting_style", &"dueling")

	_expect(draft.ability_score(&"strength"), 17, "fighter STR 15+2")
	_expect(draft.ability_score(&"dexterity"), 13, "fighter DEX 12+1")
	_expect(draft.max_hit_points(), 13, "fighter HP 10+2+1(dwarf)")
	_expect(draft.armor_class(), 16, "fighter AC chain mail")
	_expect(draft.proficiency_bonus(), 2, "fighter PB")
	_expect(draft.initiative(), 1, "fighter initiative")
	_expect(draft.passive_perception(), 12, "fighter passive perception 10+0+2")
	_expect(draft.spell_save_dc(), 0, "fighter has no spell DC")
	_expect(draft.skill_proficiencies().size(), 3, "fighter skill union size")
	_expect(draft.starting_gold(), 0, "fighter took the pack")

	var problems := draft.validate()
	for problem in problems:
		_fail("fighter draft: %s" % problem)

	print(draft.summary())


## Subclasses are inert at level 1 and required from the unlock level on.
func _smoke_subclass() -> void:
	var draft := _draft(&"fighter", &"soldier", &"dwarf", "Подкласс")
	if draft == null:
		return

	var scores := {
		&"strength": 15, &"dexterity": 12, &"constitution": 14,
		&"intelligence": 8, &"wisdom": 10, &"charisma": 13,
	}
	draft.apply_standard_array(scores)
	var targets: Array[StringName] = [&"strength", &"dexterity", &"constitution"]
	draft.background_targets = targets
	var skills: Array[StringName] = [&"athletics", &"perception"]
	draft.skill_choices = skills
	draft.select_option(&"fighting_style", &"dueling")

	if not draft.validate().is_empty():
		_fail("subclass: level-1 draft should be valid without a subclass")

	draft.level = 3
	if draft.validate().is_empty():
		_fail("subclass: level 3 must require a subclass")

	var champion := SubclassRepository.find(&"champion")
	if champion == null:
		_fail("subclass: champion not found")
		return
	if champion.class_id != &"fighter":
		_fail("subclass: champion belongs to %s" % champion.class_id)
	draft.subclass = champion
	# Spend the learning picks so the only open question is the subclass.
	var legacy := Learning.legacy_picks(draft.class_data.id, draft.level)
	for ability_id in legacy.get("abilities", []):
		draft.learned_abilities.append(StringName(str(ability_id)))
	for spell_id in legacy.get("spells", []):
		draft.learned_spells.append(StringName(str(spell_id)))
	draft.learning_bonus = maxi(
		0, draft.picks_used() - Learning.pick_allowance(draft.level)
	)
	for problem in draft.validate():
		_fail("subclass draft: %s" % problem)

	var wrong := SubclassRepository.for_class(&"wizard")
	if wrong.is_empty():
		_fail("subclass: wizard has no subclasses")
		return
	draft.subclass = wrong[0]
	if draft.validate().is_empty():
		_fail("subclass: a wizard subclass must be rejected for a fighter")


func _smoke_wizard() -> void:
	var draft := _draft(&"wizard", &"sage", &"human", "Мира Тихоня")
	if draft == null:
		return

	var scores := {
		&"strength": 8, &"dexterity": 14, &"constitution": 13,
		&"intelligence": 15, &"wisdom": 12, &"charisma": 10,
	}
	draft.apply_standard_array(scores)

	var targets: Array[StringName] = [&"intelligence", &"constitution", &"wisdom"]
	draft.background_targets = targets
	var skills: Array[StringName] = [&"investigation", &"arcana"]
	draft.skill_choices = skills
	draft.chosen_size = &"medium"
	var languages: Array[StringName] = [&"elvish"]
	draft.chosen_languages = languages

	_expect(draft.ability_score(&"intelligence"), 17, "wizard INT 15+2")
	_expect(draft.spell_save_dc(), 13, "wizard DC 8+2+3")
	_expect(draft.spell_attack_bonus(), 5, "wizard spell attack +5")
	_expect(draft.max_hit_points(), 8, "wizard HP 6+2")
	_expect(draft.armor_class(), 12, "wizard AC 10+2")
	_expect(draft.proficiency_bonus(), 2, "wizard PB")
	draft.equipment_mode = CharacterDraft.EquipmentMode.GOLD
	_expect(draft.starting_gold(), 105, "wizard gold 55+50")

	for problem in draft.validate():
		_fail("wizard draft: %s" % problem)


func _smoke_monk() -> void:
	var draft := _draft(&"monk", &"wayfarer", &"halfling", "Пип Удача")
	if draft == null:
		return

	var scores := {
		&"strength": 10, &"dexterity": 15, &"constitution": 13,
		&"intelligence": 8, &"wisdom": 14, &"charisma": 12,
	}
	draft.apply_standard_array(scores)

	var targets: Array[StringName] = [&"dexterity", &"wisdom", &"charisma"]
	draft.background_targets = targets
	var skills: Array[StringName] = [&"acrobatics", &"stealth"]
	draft.skill_choices = skills

	_expect(draft.ability_score(&"dexterity"), 17, "monk DEX 15+2")
	_expect(draft.ability_score(&"wisdom"), 15, "monk WIS 14+1")
	_expect(draft.armor_class(), 15, "monk AC 10+3+2")
	_expect(draft.max_hit_points(), 9, "monk HP 8+1")
	_expect(draft.resolved_size(), &"small", "monk halfling size")
	_expect(draft.has_species_trait(&"luck"), true, "monk halfling luck trait")

	for problem in draft.validate():
		_fail("monk draft: %s" % problem)


func _smoke_paladin() -> void:
	var draft := _draft(&"paladin", &"noble", &"orc", "Грак Клятва")
	if draft == null:
		return

	var scores := {
		&"strength": 15, &"dexterity": 10, &"constitution": 14,
		&"intelligence": 8, &"wisdom": 12, &"charisma": 13,
	}
	draft.apply_standard_array(scores)

	var targets: Array[StringName] = [&"strength", &"charisma", &"intelligence"]
	draft.background_targets = targets
	var skills: Array[StringName] = [&"athletics", &"persuasion"]
	draft.skill_choices = skills

	_expect(draft.spell_save_dc(), 12, "paladin spell DC 8+2+2")
	_expect(draft.spell_slots_text(), "1 ур.: 2", "paladin level-1 slots")
	_expect(draft.spell_slots(), [2], "paladin structured slots")
	_expect(draft.to_payload()["derived"]["spell_slots_by_level"], [2], "paladin payload slots")
	_expect(draft.max_hit_points(), 12, "paladin HP 10+2")

	for problem in draft.validate():
		_fail("paladin draft: %s" % problem)


## The network payload must survive a round-trip and stay valid; a tampered
## class id must not validate. `derived` numbers are recomputed, not trusted.
func _smoke_payload() -> void:
	var draft := _draft(&"fighter", &"soldier", &"dwarf", "Пейлоад")
	if draft == null:
		return

	var scores := {
		&"strength": 15, &"dexterity": 12, &"constitution": 14,
		&"intelligence": 8, &"wisdom": 10, &"charisma": 13,
	}
	draft.apply_standard_array(scores)
	var targets: Array[StringName] = [&"strength", &"dexterity", &"constitution"]
	draft.background_targets = targets
	var skills: Array[StringName] = [&"athletics", &"perception"]
	draft.skill_choices = skills
	draft.select_option(&"fighting_style", &"dueling")

	var payload := draft.to_payload()
	var rebuilt := CharacterDraft.from_payload(payload)
	if rebuilt == null:
		_fail("payload: from_payload returned null")
		return
	for problem in rebuilt.validate():
		_fail("payload round-trip: %s" % problem)
	_expect(rebuilt.max_hit_points(), draft.max_hit_points(), "payload HP")
	_expect(rebuilt.armor_class(), draft.armor_class(), "payload AC")
	_expect(rebuilt.character_name, "Пейлоад", "payload name")
	_expect(rebuilt.skill_proficiencies(), draft.skill_proficiencies(), "payload skills")

	var broken := payload.duplicate(true)
	broken["class"] = &"nonsense"
	var invalid := CharacterDraft.from_payload(broken)
	if invalid == null or invalid.validate().is_empty():
		_fail("payload: an unknown class must not validate")
	_expect("martial" in rebuilt.weapon_training(), true, "payload weapon training")
	_expect("heavy" in rebuilt.armor_training(), true, "payload armour training")


## Options such as the Cleric's Divine Order grant proficiencies that must be
## added on top of the class list.
func _smoke_option_proficiencies() -> void:
	var draft := _draft(&"cleric", &"sage", &"human", "Орден")
	if draft == null:
		return

	var scores := {
		&"strength": 10, &"dexterity": 12, &"constitution": 13,
		&"intelligence": 14, &"wisdom": 15, &"charisma": 8,
	}
	draft.apply_standard_array(scores)
	var targets: Array[StringName] = [&"wisdom", &"constitution", &"intelligence"]
	draft.background_targets = targets
	var skills: Array[StringName] = [&"insight", &"religion"]
	draft.skill_choices = skills
	draft.chosen_size = &"medium"
	var languages: Array[StringName] = [&"elvish"]
	draft.chosen_languages = languages
	draft.select_option(&"divine_order", &"protector")

	_expect("heavy" in draft.armor_training(), true, "cleric protector heavy armour")
	_expect("martial" in draft.weapon_training(), true, "cleric protector martial weapons")
	for problem in draft.validate():
		_fail("option proficiencies draft: %s" % problem)


## The starting kit must turn into a usable inventory: categories, quantities,
## stacking and the "leftover" contract of add_item.
func _smoke_inventory() -> void:
	var draft := _draft(&"fighter", &"soldier", &"dwarf", "Сумка")
	if draft == null:
		return

	var scores := {
		&"strength": 15, &"dexterity": 12, &"constitution": 14,
		&"intelligence": 8, &"wisdom": 10, &"charisma": 13,
	}
	draft.apply_standard_array(scores)
	var targets: Array[StringName] = [&"strength", &"dexterity", &"constitution"]
	draft.background_targets = targets
	var skills: Array[StringName] = [&"athletics", &"perception"]
	draft.skill_choices = skills
	draft.select_option(&"fighting_style", &"dueling")

	var derived: Dictionary = draft.to_payload()["derived"]
	var inventory := Inventory.new()
	inventory.setup(derived["equipment"], int(derived["gold"]))

	_expect(inventory.has_item(&"greatsword"), true, "inventory has greatsword")
	_expect(inventory.has_item(&"chain_mail"), true, "inventory has chain mail")
	_expect(inventory.get_item_count(&"javelin"), 8, "inventory javelin count")
	_expect(ItemCatalog.category(&"greatsword"), ItemCatalog.Category.WEAPON, "catalog weapon")
	_expect(ItemCatalog.category(&"chain_mail"), ItemCatalog.Category.ARMOR, "catalog armor")
	_expect(ItemCatalog.category(&"travelers_clothes"), ItemCatalog.Category.CLOTHING, "catalog clothing")
	_expect(ItemCatalog.category(&"arrow"), ItemCatalog.Category.AMMO, "catalog ammo")
	_expect(ItemCatalog.stack_size(&"arrow"), 999, "catalog arrow stack")
	_expect(ItemCatalog.equip_slot(&"greatsword"), ItemCatalog.Slot.MAIN_HAND, "equip weapon")
	_expect(ItemCatalog.equip_slot(&"chain_mail"), ItemCatalog.Slot.ARMOR, "equip armor")
	_expect(ItemCatalog.equip_slot(&"travelers_clothes"), ItemCatalog.Slot.CLOTHING, "equip clothing")
	_expect(ItemCatalog.equip_slot(&"shield"), ItemCatalog.Slot.OFF_HAND, "equip shield")
	_expect(ItemCatalog.equip_slots_for(&"ring"), [ItemCatalog.Slot.RING_1, ItemCatalog.Slot.RING_2], "ring slots")
	_expect(ItemCatalog.equip_slot(&"helmet"), ItemCatalog.Slot.NONE, "unknown head id")
	_expect(ItemCatalog.equip_slot(&"helm"), ItemCatalog.Slot.HEAD, "head slot")
	_expect(ItemCatalog.armor_class(2, &"chain_mail", true, 0, true), 18, "AC chain mail + shield")
	_expect(ItemCatalog.armor_class(2, &"", false, 3, true), 15, "AC unarmored defense")

	var leftover := inventory.add_item(&"arrow", "Стрела", 15)
	_expect(leftover, 0, "inventory arrow add leftover")
	_expect(inventory.get_item_count(&"arrow"), 35, "inventory arrow total")
	_expect(inventory.remove_item(&"arrow", 50), 35, "inventory arrow removed")
	_expect(inventory.has_item(&"arrow"), false, "inventory arrows fully removed")

	var restored := Inventory.new()
	restored.apply_payload(inventory.to_payload())
	_expect(restored.get_item_count(&"greatsword"), 1, "inventory payload greatsword")
	_expect(restored.get_item_count(&"chain_mail"), 1, "inventory payload chain mail")
	_expect(restored.balance_cp, inventory.balance_cp, "inventory payload balance")


## Instances carry state that stacks must not silently merge away.
func _smoke_item_instances() -> void:
	ItemInstance.reset_uid_counter()
	var first := ItemInstance.allocate_uid()
	var second := ItemInstance.allocate_uid()
	_expect(second > first, true, "uid allocation is monotonic")

	var inventory := Inventory.new()
	inventory.setup([], 0, 5_000_000)
	_expect(inventory.add_item(&"arrow", "Стрела", 5), 0, "instance add arrows")
	_expect(inventory.slots.size(), 1, "instance arrow slot")
	var arrow_uid := inventory.slots[0].uid
	_expect(arrow_uid > 0, true, "instance arrow uid")
	_expect(inventory.add_item(&"arrow", "Стрела", 3), 0, "instance merge arrows")
	_expect(inventory.slots.size(), 1, "instance merged into one slot")
	_expect(inventory.slots[0].quantity, 8, "instance merged quantity")
	_expect(inventory.slots[0].uid, arrow_uid, "instance merge keeps uid")

	var identified := ItemInstance.from_legacy(&"oil", "Масло", 2)
	var unknown := ItemInstance.from_legacy(&"oil", "Масло", 3)
	unknown.identified = false
	_expect(identified.can_stack_with(unknown), false, "instance state blocks stacking")
	_expect(
		identified.can_stack_with(identified.duplicate_with_new_uid(1)),
		true,
		"instance identical state stacks"
	)

	var oils := Inventory.new()
	oils.setup([], 0, 7_000_000)
	_expect(oils.add_instance(identified), 0, "instance add identified oil")
	_expect(oils.add_instance(unknown), 0, "instance add unknown oil")
	_expect(oils.slots.size(), 2, "instance different state keeps two slots")
	_expect(oils.get_item_count(&"oil"), 5, "instance oil total")

	var split := oils.take_uid(identified.uid, 1)
	_expect(split != null, true, "instance split returns a stack")
	_expect(split.quantity, 1, "instance split quantity")
	_expect(split.uid != identified.uid, true, "instance split gets a new uid")
	_expect(oils.find_uid(identified.uid).quantity, 1, "instance split keeps original uid")
	_expect(oils.get_item_count(&"oil"), 4, "instance split total")

	var whole := oils.take_uid(unknown.uid, 99)
	_expect(whole != null, true, "instance whole take returns a stack")
	_expect(whole.quantity, 3, "instance whole take quantity")
	_expect(whole.uid, unknown.uid, "instance whole take keeps uid")

	var restored := Inventory.new()
	restored.apply_payload(oils.to_payload())
	_expect(restored.slots.size(), oils.slots.size(), "instance payload slot count")
	for index in oils.slots.size():
		_expect(restored.slots[index].uid, oils.slots[index].uid, "instance payload uid %d" % index)
		_expect(restored.slots[index].def_id, oils.slots[index].def_id, "instance payload def %d" % index)
		_expect(restored.slots[index].quantity, oils.slots[index].quantity, "instance payload qty %d" % index)

	var stateful := ItemInstance.create(ItemDatabase.find(&"ring_of_protection"), 1)
	stateful.charges = 2
	stateful.durability = 7
	stateful.condition = ItemTypes.Condition.DAMAGED
	stateful.identified = false
	stateful.bound_to = 42
	stateful.custom_name = "Неизвестное кольцо"
	var decoded := ItemInstance.from_dict(stateful.to_dict())
	_expect(decoded.uid, stateful.uid, "instance dict uid")
	_expect(decoded.def_id, stateful.def_id, "instance dict def")
	_expect(decoded.quantity, stateful.quantity, "instance dict qty")
	_expect(decoded.charges, stateful.charges, "instance dict charges")
	_expect(decoded.durability, stateful.durability, "instance dict durability")
	_expect(decoded.condition, stateful.condition, "instance dict condition")
	_expect(decoded.identified, stateful.identified, "instance dict identified")
	_expect(decoded.bound_to, stateful.bound_to, "instance dict bound")
	_expect(decoded.custom_name, stateful.custom_name, "instance dict name")

	var durable := ItemInstance.create(ItemDatabase.find(&"longsword"), 1)
	_expect(durable.durability_max(), 100, "instance durability max")
	_expect(durable.durability, 100, "instance durability starts full")
	_expect(durable.condition, ItemTypes.Condition.NORMAL, "instance durability normal")
	durable.set_durability(50)
	_expect(durable.condition, ItemTypes.Condition.DAMAGED, "instance durability damaged")
	durable.set_durability(0)
	_expect(durable.condition, ItemTypes.Condition.BROKEN, "instance durability broken")
	durable.set_durability(100)
	_expect(durable.condition, ItemTypes.Condition.NORMAL, "instance durability repaired")

	var legacy := Inventory.new()
	legacy.apply_payload({
		"slots": [{"id": "arrow", "display_name": "Стрела", "quantity": 7}],
		"gold": 3,
	})
	_expect(legacy.get_item_count(&"arrow"), 7, "instance v1 import count")
	_expect(legacy.balance_cp, 300, "instance v1 import gold")
	_expect(legacy.slots[0].uid > 0, true, "instance v1 import allocates uid")

	var entries := [{"item_id": "arrow", "display_name": "Стрела", "quantity": 20}]
	var deterministic_a := Inventory.new()
	deterministic_a.setup(entries, 0, 5_000_000)
	var deterministic_b := Inventory.new()
	deterministic_b.setup(entries, 0, 5_000_000)
	_expect(
		deterministic_a.slots[0].uid,
		deterministic_b.slots[0].uid,
		"instance starting uid is deterministic"
	)


## Weapon bonus-damage metadata reaches ItemDefinition from JSON.
func _smoke_weapon_bonus_data() -> void:
	var flame := ItemDatabase.find(&"flame_tongue_longsword")
	if flame == null or flame.magic == null:
		_fail("flame tongue definition is missing")
		return
	_expect(flame.magic.bonus_damage_dice, "2d6", "flame tongue bonus dice")
	_expect(flame.magic.bonus_damage_type, &"fire", "flame tongue bonus type")

	var holy := ItemDatabase.find(&"holy_avenger_longsword")
	if holy == null or holy.magic == null:
		_fail("holy avenger definition is missing")
		return
	_expect(&"undead" in holy.magic.bonus_damage_vs, true, "holy avenger vs undead")
	_expect(&"fiend" in holy.magic.bonus_damage_vs, true, "holy avenger vs fiend")
	_expect(holy.magic.bonus_damage_type, &"radiant", "holy avenger damage type")

	var striking := ItemDatabase.find(&"staff_of_striking")
	if striking == null or striking.magic == null:
		_fail("staff of striking definition is missing")
	else:
		_expect(striking.magic.on_hit_trigger, &"hit", "staff of striking trigger")
		_expect(striking.magic.on_hit_charge_dice, "1d6", "staff of striking charge dice")
		_expect(striking.magic.on_hit_max_charges, 3, "staff of striking max charges")
		_expect(
			striking.magic.on_hit_charge_damage_type,
			&"force",
			"staff of striking damage type"
		)

	var withering := ItemDatabase.find(&"staff_of_withering")
	if withering == null or withering.magic == null:
		_fail("staff of withering definition is missing")
	else:
		_expect(withering.magic.on_hit_effects.size(), 1, "staff of withering has one effect")
		if withering.magic.on_hit_effects.size() == 1:
			var wither_effect := withering.magic.on_hit_effects[0]
			_expect(str(wither_effect.get("dice", "")), "2d10", "staff of withering dice")
			_expect(
				StringName(str(wither_effect.get("damage_type", ""))),
				&"necrotic",
				"staff of withering damage type"
			)

	var life_stealing := ItemDatabase.find(&"sword_of_life_stealing")
	if life_stealing == null or life_stealing.magic == null:
		_fail("sword of life stealing definition is missing")
	else:
		_expect(life_stealing.magic.on_hit_trigger, &"crit", "life stealing triggers on crit")
		_expect(life_stealing.magic.on_hit_effects.size(), 2, "life stealing has damage and temp HP")
		if life_stealing.magic.on_hit_effects.size() == 2:
			_expect(
				int(life_stealing.magic.on_hit_effects[0].get("bonus", 0)),
				15,
				"life stealing bonus damage"
			)
			_expect(
				int(life_stealing.magic.on_hit_effects[1].get("amount", 0)),
				15,
				"life stealing temp HP"
			)
			_expect(
				str(life_stealing.magic.on_hit_effects[1].get("apply_to", "")),
				"self",
				"life stealing temp HP hits the user"
			)

	var sharpness := ItemDatabase.find(&"sword_of_sharpness")
	if sharpness == null or sharpness.magic == null:
		_fail("sword of sharpness definition is missing")
	else:
		_expect(sharpness.magic.on_hit_trigger, &"crit", "sharpness triggers on crit")
		_expect(sharpness.magic.on_hit_effects.size(), 1, "sharpness has one effect")
		if sharpness.magic.on_hit_effects.size() == 1:
			_expect(
				int(sharpness.magic.on_hit_effects[0].get("bonus", 0)),
				14,
				"sharpness bonus damage"
			)


## Equipment slots store uids and enforce slot, proficiency and two-hand rules.
func _smoke_equipment() -> void:
	var inventory := Inventory.new()
	inventory.setup([], 0, 9_000_000)
	for item_id in [
		&"chain_mail", &"greatsword", &"shield", &"longsword", &"dagger",
		&"ring", &"ring_of_protection", &"cloak_of_protection",
		&"amulet_of_health", &"plate_armor", &"longsword_plus_1",
		&"leather_armor_plus_1", &"shield_plus_1",
		&"gauntlets_of_ogre_power", &"belt_of_giant_strength_hill",
	]:
		inventory.add_item(item_id, "", 1)
	inventory.add_item(&"ring_of_protection", "", 1)

	var equipment := EquipmentState.new()
	var fighter := _fighter_context()
	var chain_uid := _uid_of(inventory, &"chain_mail")
	var greatsword_uid := _uid_of(inventory, &"greatsword")
	var shield_uid := _uid_of(inventory, &"shield")
	var longsword_uid := _uid_of(inventory, &"longsword")

	var result := equipment.equip(
		inventory.find_uid(chain_uid), ItemTypes.Slot.ARMOR, inventory, fighter
	)
	_expect(bool(result["ok"]), true, "equipment armor accepted")
	_expect(
		equipment.equipped_def_id(ItemTypes.Slot.ARMOR, inventory),
		&"chain_mail",
		"equipment armor def"
	)
	_expect(
		equipment.armor_class(2, 0, true, inventory, fighter),
		16,
		"equipment heavy armor ac"
	)

	var plate := EquipmentState.new()
	var plate_uid := _uid_of(inventory, &"plate_armor")
	_expect(
		bool(plate.equip(
			inventory.find_uid(plate_uid), ItemTypes.Slot.ARMOR, inventory, fighter
		)["ok"]),
		true,
		"equipment plate accepted"
	)
	_expect(
		plate.armor_class(2, 0, true, inventory, fighter),
		18,
		"equipment plate ac"
	)

	var magic_weapon := EquipmentState.new()
	var magic_sword := inventory.find_uid(_uid_of(inventory, &"longsword_plus_1"))
	_expect(
		bool(magic_weapon.equip(
			magic_sword, ItemTypes.Slot.MAIN_HAND, inventory, fighter
		)["ok"]),
		true,
		"equipment magic weapon accepted"
	)
	_expect(
		magic_weapon.total_bonus(&"attack", inventory, fighter),
		1,
		"equipment magic attack bonus"
	)
	_expect(
		magic_weapon.total_bonus(&"damage", inventory, fighter),
		1,
		"equipment magic damage bonus"
	)

	var magic_armor := EquipmentState.new()
	magic_armor.equip(
		inventory.find_uid(_uid_of(inventory, &"leather_armor_plus_1")),
		ItemTypes.Slot.ARMOR, inventory, fighter
	)
	magic_armor.equip(
		inventory.find_uid(_uid_of(inventory, &"shield_plus_1")),
		ItemTypes.Slot.OFF_HAND, inventory, fighter
	)
	_expect(
		magic_armor.armor_class(2, 0, true, inventory, fighter),
		17,
		"equipment magic armor ac"
	)

	var gauntlets := EquipmentState.new()
	var gauntlets_uid := _uid_of(inventory, &"gauntlets_of_ogre_power")
	_expect(
		bool(gauntlets.equip(
			inventory.find_uid(gauntlets_uid), ItemTypes.Slot.GLOVES, inventory, fighter
		)["ok"]),
		true,
		"equipment gauntlets accepted"
	)
	_expect(
		gauntlets.attune(inventory.find_uid(gauntlets_uid), inventory),
		true,
		"equipment gauntlets attuned"
	)
	_expect(
		gauntlets.ability_score_override(&"strength", 8, inventory),
		19,
		"equipment gauntlets set strength"
	)

	var belt := EquipmentState.new()
	var belt_uid := _uid_of(inventory, &"belt_of_giant_strength_hill")
	_expect(
		bool(belt.equip(
			inventory.find_uid(belt_uid), ItemTypes.Slot.BELT, inventory, fighter
		)["ok"]),
		true,
		"equipment belt accepted"
	)
	_expect(
		belt.attune(inventory.find_uid(belt_uid), inventory),
		true,
		"equipment belt attuned"
	)
	_expect(
		belt.ability_score_override(&"strength", 8, inventory),
		21,
		"equipment belt set strength"
	)

	result = equipment.equip(
		inventory.find_uid(shield_uid), ItemTypes.Slot.OFF_HAND, inventory, fighter
	)
	_expect(bool(result["ok"]), true, "equipment shield accepted")
	_expect(
		equipment.armor_class(2, 0, true, inventory, fighter),
		18,
		"equipment shield ac"
	)

	var armor_instance := inventory.find_uid(chain_uid)
	armor_instance.set_durability(50)
	_expect(
		equipment.armor_class(2, 0, true, inventory, fighter),
		17,
		"equipment damaged armor ac penalty"
	)
	armor_instance.set_durability(100)
	_expect(
		equipment.armor_class(2, 0, true, inventory, fighter),
		18,
		"equipment repaired armor ac"
	)

	var longsword_instance := inventory.find_uid(longsword_uid)
	longsword_instance.set_durability(0)
	var broken := EquipmentState.new()
	_expect(
		bool(broken.can_equip(
			longsword_instance, ItemTypes.Slot.MAIN_HAND, inventory, fighter
		)["ok"]),
		false,
		"equipment broken weapon rejected"
	)
	longsword_instance.set_durability(100)

	result = equipment.equip(
		inventory.find_uid(greatsword_uid), ItemTypes.Slot.MAIN_HAND, inventory, fighter
	)
	_expect(bool(result["ok"]), false, "equipment two-handed blocked by shield")
	_expect(
		str(result["reason"]),
		"two_handed",
		"equipment two-handed reason"
	)

	equipment.unequip(ItemTypes.Slot.OFF_HAND)
	result = equipment.equip(
		inventory.find_uid(greatsword_uid), ItemTypes.Slot.MAIN_HAND, inventory, fighter
	)
	_expect(bool(result["ok"]), true, "equipment two-handed accepted")
	_expect(
		equipment.equipped_def_id(ItemTypes.Slot.MAIN_HAND, inventory),
		&"greatsword",
		"equipment two-handed def"
	)

	result = equipment.equip(
		inventory.find_uid(shield_uid), ItemTypes.Slot.OFF_HAND, inventory, fighter
	)
	_expect(bool(result["ok"]), false, "equipment shield blocked by greatsword")

	result = equipment.equip(
		inventory.find_uid(longsword_uid), ItemTypes.Slot.MAIN_HAND, inventory, fighter
	)
	_expect(bool(result["ok"]), true, "equipment one-handed replaces two-handed")
	result = equipment.equip(
		inventory.find_uid(shield_uid), ItemTypes.Slot.OFF_HAND, inventory, fighter
	)
	_expect(bool(result["ok"]), true, "equipment shield with one-handed")

	result = equipment.equip(
		inventory.find_uid(longsword_uid), ItemTypes.Slot.OFF_HAND, inventory, fighter
	)
	_expect(bool(result["ok"]), false, "equipment same instance cannot fill two slots")
	_expect(
		str(result["reason"]),
		"already_equipped",
		"equipment already equipped reason"
	)

	result = equipment.equip(
		inventory.find_uid(shield_uid), ItemTypes.Slot.MAIN_HAND, inventory, fighter
	)
	_expect(bool(result["ok"]), false, "equipment wrong slot rejected")
	_expect(str(result["reason"]), "wrong_slot", "equipment wrong slot reason")

	var wizard: Dictionary = {
		"weapon_training": [&"simple"],
		"armor_training": [],
		"strength": 10,
		"class_id": &"wizard",
		"species_id": &"elf",
		"level": 1,
		"alignment": &"",
	}
	_expect(
		bool(equipment.can_equip(
			inventory.find_uid(greatsword_uid), ItemTypes.Slot.MAIN_HAND, inventory, wizard
		)["ok"]),
		false,
		"equipment martial proficiency rejected"
	)
	_expect(
		bool(equipment.can_equip(
			inventory.find_uid(chain_uid), ItemTypes.Slot.ARMOR, inventory, wizard
		)["ok"]),
		false,
		"equipment armor proficiency rejected"
	)
	_expect(
		bool(equipment.can_equip(
			inventory.find_uid(_uid_of(inventory, &"dagger")),
			ItemTypes.Slot.MAIN_HAND, inventory, wizard
		)["ok"]),
		true,
		"equipment simple proficiency accepted"
	)

	var weak := fighter.duplicate()
	weak["strength"] = 10
	_expect(
		bool(equipment.can_equip(
			inventory.find_uid(chain_uid), ItemTypes.Slot.ARMOR, inventory, weak
		)["ok"]),
		false,
		"equipment strength requirement rejected"
	)

	# Attunement and passive bonuses.
	equipment.clear()
	var ring_uid := _uid_of(inventory, &"ring_of_protection")
	var cloak_uid := _uid_of(inventory, &"cloak_of_protection")
	var amulet_uid := _uid_of(inventory, &"amulet_of_health")
	equipment.equip(
		inventory.find_uid(ring_uid), ItemTypes.Slot.RING_2, inventory, fighter
	)
	equipment.equip(
		inventory.find_uid(cloak_uid), ItemTypes.Slot.CLOAK, inventory, fighter
	)
	equipment.equip(
		inventory.find_uid(amulet_uid), ItemTypes.Slot.NECKLACE, inventory, fighter
	)
	_expect(equipment.attune(inventory.find_uid(ring_uid), inventory), true, "equipment attune ring")
	_expect(equipment.attune(inventory.find_uid(cloak_uid), inventory), true, "equipment attune cloak")
	_expect(equipment.attune(inventory.find_uid(amulet_uid), inventory), true, "equipment attune amulet")
	_expect(equipment.attuned.size(), 3, "equipment attunement cap size")
	_expect(
		equipment.can_attune(inventory.find_uid(ring_uid), inventory),
		false,
		"equipment duplicate attunement rejected"
	)
	_expect(
		equipment.total_bonus(&"ac", inventory, fighter),
		2,
		"equipment attuned ac bonus"
	)
	_expect(
		equipment.armor_class(2, 0, true, inventory, fighter),
		14,
		"equipment unarmored ac with bonuses"
	)

	var payload := equipment.to_payload()
	var restored := EquipmentState.new()
	restored.apply_payload(payload, inventory)
	_expect(
		restored.equipped_uid(ItemTypes.Slot.RING_2),
		equipment.equipped_uid(ItemTypes.Slot.RING_2),
		"equipment payload ring uid"
	)
	_expect(restored.attuned.size(), 3, "equipment payload attuned")

	var legacy := EquipmentState.new()
	legacy.apply_payload({
		"head": "",
		"armor": "chain_mail",
		"main_hand": "longsword",
		"off_hand": "",
		"ring1": "",
	}, inventory)
	_expect(
		legacy.equipped_def_id(ItemTypes.Slot.ARMOR, inventory),
		&"chain_mail",
		"equipment v1 armor import"
	)
	_expect(
		legacy.equipped_def_id(ItemTypes.Slot.MAIN_HAND, inventory),
		&"longsword",
		"equipment v1 weapon import"
	)

	var armor_uid := legacy.equipped_uid(ItemTypes.Slot.ARMOR)
	inventory.remove_uid(armor_uid, 1)
	_expect(legacy.revalidate(inventory), true, "equipment revalidate removes lost item")
	_expect(
		legacy.equipped_uid(ItemTypes.Slot.ARMOR),
		0,
		"equipment lost armor slot cleared"
	)


## Equipped, attuned items grant typed damage resistance. This is the data path
## used by PlayerCharacter.modify_incoming_damage().
func _smoke_damage_resistance() -> void:
	var inventory := Inventory.new()
	inventory.setup([], 0, 9_000_000)
	for item_id in [
		&"boots_of_the_winterlands", &"armor_of_invulnerability",
		&"brooch_of_shielding",
	]:
		inventory.add_item(item_id, "", 1)

	var equipment := EquipmentState.new()
	var fighter := _fighter_context()
	var boots_uid := _uid_of(inventory, &"boots_of_the_winterlands")
	var armor_uid := _uid_of(inventory, &"armor_of_invulnerability")
	var brooch_uid := _uid_of(inventory, &"brooch_of_shielding")

	equipment.equip(inventory.find_uid(boots_uid), ItemTypes.Slot.BOOTS, inventory, fighter)
	_expect(equipment.has_resistance(&"cold", inventory), false, "resistance needs attunement")
	_expect(equipment.attune(inventory.find_uid(boots_uid), inventory), true, "resistance boots attuned")
	_expect(equipment.has_resistance(&"cold", inventory), true, "resistance cold")
	_expect(equipment.has_resistance(&"fire", inventory), false, "resistance wrong type")
	_expect(equipment.has_resistance(&"", inventory), false, "resistance empty type")

	equipment.equip(inventory.find_uid(armor_uid), ItemTypes.Slot.ARMOR, inventory, fighter)
	_expect(equipment.attune(inventory.find_uid(armor_uid), inventory), true, "resistance armor attuned")
	_expect(equipment.has_resistance(&"slashing", inventory), true, "resistance slashing")
	_expect(equipment.has_resistance(&"piercing", inventory), true, "resistance piercing")
	_expect(equipment.has_resistance(&"bludgeoning", inventory), true, "resistance bludgeoning")

	equipment.equip(inventory.find_uid(brooch_uid), ItemTypes.Slot.NECKLACE, inventory, fighter)
	_expect(equipment.attune(inventory.find_uid(brooch_uid), inventory), true, "resistance brooch attuned")
	_expect(equipment.has_resistance(&"force", inventory), true, "resistance force")

	var shoes := inventory.find_uid(boots_uid)
	equipment.unequip(ItemTypes.Slot.BOOTS)
	_expect(equipment.has_resistance(&"cold", inventory), false, "resistance ends when unequipped")
	_expect(shoes != null, true, "resistance boots still owned")

	var plain := EquipmentState.new()
	_expect(plain.has_resistance(&"cold", inventory), false, "no equipment means no resistance")

	inventory.add_item(&"ring_of_warmth", "", 1)
	var warmth_uid := _uid_of(inventory, &"ring_of_warmth")
	var warmth := EquipmentState.new()
	warmth.equip(inventory.find_uid(warmth_uid), ItemTypes.Slot.RING_1, inventory, fighter)
	_expect(warmth.has_resistance(&"cold", inventory), false, "ring of warmth needs attunement")
	_expect(warmth.attune(inventory.find_uid(warmth_uid), inventory), true, "ring of warmth attuned")
	_expect(warmth.has_resistance(&"cold", inventory), true, "ring of warmth resists cold")


## Timed invisibility status and the resolver path used by rings/cloaks/potions.
func _smoke_invisibility() -> void:
	var target := Creature.new()
	get_root().add_child(target)
	_expect(target.is_invisible(), false, "invisible starts false")
	target.apply_invisible(60.0, true, true)
	_expect(target.is_invisible(), true, "invisible applied")
	_expect(target.invisible_break_on_attack, true, "invisible break attack flag")
	_expect(target.invisible_break_on_damage, true, "invisible break damage flag")
	target.clear_statuses()
	_expect(target.is_invisible(), true, "clear_statuses keeps invisibility")
	target.break_invisibility()
	_expect(target.is_invisible(), false, "invisible broken")
	target.apply_invisible(60.0, false, false)
	target.clear_invisibility()
	_expect(target.is_invisible(), false, "invisible cleared")
	target.free()

	var user := Creature.new()
	var subject := Creature.new()
	get_root().add_child(user)
	get_root().add_child(subject)
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	var result := ItemEffectResolver.apply_effects(
		"Тест",
		[{
			"type": "condition",
			"condition": "invisible",
			"duration": 30.0,
			"break_on_attack": true,
			"break_on_damage": true,
		}],
		user,
		subject,
		rng
	)
	_expect(bool(result.get("ok", false)), true, "invisible effect applies")
	_expect(subject.is_invisible(), true, "invisible effect sets status")
	_expect(subject.invisible_break_on_damage, true, "invisible effect keeps flags")
	subject.free()
	user.free()


## Flight status and the resolver path used by potions/boots/wings/brooms.
func _smoke_flight() -> void:
	var flyer := Creature.new()
	flyer.speed_ft = 30
	_expect(flyer.is_flying(), false, "flight starts false")
	flyer.apply_flight(60.0, 40)
	_expect(flyer.is_flying(), true, "flight applied")
	_expect(flyer.fly_speed_ft, 40, "flight speed")
	flyer.clear_flight()
	_expect(flyer.is_flying(), false, "flight cleared")
	flyer.free()

	var user := Creature.new()
	var target := Creature.new()
	target.speed_ft = 30
	var rng := RandomNumberGenerator.new()
	rng.seed = 11
	var result := ItemEffectResolver.apply_effects(
		"Тест",
		[{ "type": "flight", "duration": 30.0, "speed_ft": 50 }],
		user,
		target,
		rng
	)
	_expect(bool(result.get("ok", false)), true, "flight effect applies")
	_expect(target.is_flying(), true, "flight effect sets status")
	_expect(target.fly_speed_ft, 50, "flight effect keeps speed")
	target.free()
	user.free()


## Named spell aliases and the charmed status.
func _smoke_spells_and_charm() -> void:
	_expect(SpellEffectCatalog.effects_for(&"fear").size(), 1, "spell fear exists")
	_expect(SpellEffectCatalog.effects_for(&"unknown").is_empty(), true, "unknown spell is empty")

	var caster := Creature.new()
	var target := Creature.new()
	target.apply_charmed(60.0, caster)
	_expect(target.is_charmed(), true, "charmed applied")
	_expect(target.is_charmed_by(caster), true, "charmed by caster")
	_expect(caster.is_charmed_by(target), false, "charm is directional")
	target.clear_statuses()
	_expect(target.is_charmed(), false, "charmed cleared")
	target.free()
	caster.free()

	var user := Creature.new()
	var subject := Creature.new()
	subject.speed_ft = 30
	var rng := RandomNumberGenerator.new()
	rng.seed = 13

	var invisibility := ItemEffectResolver.apply_effects(
		"Тест", [{ "type": "spell", "spell": "invisibility" }], user, subject, rng
	)
	_expect(bool(invisibility.get("ok", false)), true, "spell invisibility resolves")
	_expect(subject.is_invisible(), true, "spell invisibility applies")

	var charm := ItemEffectResolver.apply_effects(
		"Тест", [{ "type": "spell", "spell": "charm_person" }], user, subject, rng
	)
	_expect(bool(charm.get("ok", false)), true, "spell charm resolves")
	_expect(subject.is_charmed_by(user), true, "spell charm applies")

	subject.clear_invisibility()
	subject.clear_statuses()
	var flight := ItemEffectResolver.apply_effects(
		"Тест",
		[{ "type": "spell", "spell": "fly", "speed_ft": 60 }],
		user,
		subject,
		rng
	)
	_expect(bool(flight.get("ok", false)), true, "spell fly resolves")
	_expect(subject.is_flying(), true, "spell fly applies")
	_expect(subject.fly_speed_ft, 60, "spell fly override speed")

	subject.free()
	user.free()


## Poisoned (attack disadvantage) and restrained (no movement, attackers have
## advantage) status timers used by traps, webs and poisons.
func _smoke_poisoned_and_restrained() -> void:
	var target := Creature.new()
	target.speed_ft = 30
	target.apply_poisoned(60.0)
	_expect(target.is_poisoned(), true, "poisoned applied")
	target.clear_poisoned()
	_expect(target.is_poisoned(), false, "poisoned cleared")

	target.apply_restrained(60.0)
	_expect(target.is_restrained(), true, "restrained applied")
	target.in_combat = true
	target.is_current_turn = true
	target.movement_left = target.movement_budget_units()
	_expect(target.can_move_in_combat(), false, "restrained blocks combat movement")
	target.clear_restrained()
	_expect(target.can_move_in_combat(), true, "movement restored after restrained")
	target.in_combat = false
	target.is_current_turn = false
	target.free()

	var user := Creature.new()
	var subject := Creature.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 17
	var poisoned := ItemEffectResolver.apply_effects(
		"Тест", [{ "type": "condition", "condition": "poisoned", "duration": 60.0 }],
		user, subject, rng
	)
	_expect(bool(poisoned.get("ok", false)), true, "poisoned effect resolves")
	_expect(subject.is_poisoned(), true, "poisoned effect applies")
	subject.clear_poisoned()

	var web := ItemEffectResolver.apply_effects(
		"Тест", [{ "type": "spell", "spell": "web" }], user, subject, rng
	)
	_expect(bool(web.get("ok", false)), true, "web spell resolves")
	_expect(subject.is_restrained(), true, "web spell restrains")
	subject.clear_restrained()

	var restrained := ItemEffectResolver.apply_effects(
		"Тест", [{ "type": "condition", "condition": "restrained", "duration": 60.0 }],
		user, subject, rng
	)
	_expect(bool(restrained.get("ok", false)), true, "restrained effect resolves")
	_expect(subject.is_restrained(), true, "restrained effect applies")

	subject.free()
	user.free()


## Paralyzed and stunned deny actions and movement; paralyzed also enables
## automatic melee critical hits in attack resolution.
func _smoke_paralyzed_and_stunned() -> void:
	var target := Creature.new()
	target.speed_ft = 30
	target.apply_paralyzed(60.0)
	_expect(target.is_paralyzed(), true, "paralyzed applied")
	_expect(target.is_incapacitated(), true, "paralyzed is incapacitating")
	target.in_combat = true
	target.is_current_turn = true
	target.movement_left = target.movement_budget_units()
	_expect(target.can_move_in_combat(), false, "paralyzed blocks combat movement")
	target.clear_paralyzed()
	_expect(target.is_incapacitated(), false, "paralyzed cleared")

	target.apply_stunned(60.0)
	_expect(target.is_stunned(), true, "stunned applied")
	_expect(target.is_incapacitated(), true, "stunned is incapacitating")
	_expect(target.can_move_in_combat(), false, "stunned blocks combat movement")
	target.clear_stunned()
	_expect(target.can_move_in_combat(), true, "movement restored after stun")
	target.in_combat = false
	target.is_current_turn = false
	target.free()

	var user := Creature.new()
	var subject := Creature.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 19
	var hold := ItemEffectResolver.apply_effects(
		"Тест", [{ "type": "spell", "spell": "hold_person" }], user, subject, rng
	)
	_expect(bool(hold.get("ok", false)), true, "hold person resolves")
	_expect(subject.is_paralyzed(), true, "hold person paralyzes")
	subject.clear_paralyzed()

	var stunned := ItemEffectResolver.apply_effects(
		"Тест", [{ "type": "condition", "condition": "stunned", "duration": 60.0 }],
		user, subject, rng
	)
	_expect(bool(stunned.get("ok", false)), true, "stunned effect resolves")
	_expect(subject.is_stunned(), true, "stunned effect applies")

	subject.free()
	user.free()


## Temporary HP, all-damage invulnerability and haste timers.
func _smoke_temp_hp_and_buffs() -> void:
	var target := Creature.new()
	target.max_hp = 30
	target.current_hp = 30
	target.apply_temp_hp(10, 60.0)
	_expect(target.temp_hp, 10, "temp hp applied")
	target.receive_damage(4)
	_expect(target.temp_hp, 6, "temp hp absorbs damage")
	_expect(target.current_hp, 30, "temp hp damage does not reach HP")
	target.receive_damage(10)
	_expect(target.temp_hp, 0, "temp hp depleted")
	_expect(target.current_hp, 26, "overflow damage reaches HP")
	target.clear_temp_hp()

	target.apply_invulnerability(60.0)
	_expect(target.is_invulnerable(), true, "invulnerability applied")
	target.clear_invulnerability()
	_expect(target.is_invulnerable(), false, "invulnerability cleared")

	target.apply_haste(60.0)
	_expect(target.is_hasted(), true, "haste applied")
	target.clear_haste()
	_expect(target.is_hasted(), false, "haste cleared")
	target.free()

	var user := Creature.new()
	var subject := Creature.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 23
	var temp := ItemEffectResolver.apply_effects(
		"Тест", [{ "type": "temp_hp", "amount": 7, "duration": 60.0 }],
		user, subject, rng
	)
	_expect(bool(temp.get("ok", false)), true, "temp hp effect resolves")
	_expect(subject.temp_hp, 7, "temp hp effect applies")
	subject.clear_temp_hp()

	var invuln := ItemEffectResolver.apply_effects(
		"Тест", [{ "type": "invulnerability", "duration": 60.0 }],
		user, subject, rng
	)
	_expect(bool(invuln.get("ok", false)), true, "invulnerability effect resolves")
	_expect(subject.is_invulnerable(), true, "invulnerability effect applies")
	subject.clear_invulnerability()

	var haste := ItemEffectResolver.apply_effects(
		"Тест", [{ "type": "haste", "duration": 60.0 }],
		user, subject, rng
	)
	_expect(bool(haste.get("ok", false)), true, "haste effect resolves")
	_expect(subject.is_hasted(), true, "haste effect applies")

	subject.free()
	user.free()


## Passive equipment hooks: immunities, attacker disadvantage, initiative
## advantage and the Stone of Good Luck saving-throw bonus.
func _smoke_passive_item_properties() -> void:
	var inventory := Inventory.new()
	inventory.setup([], 0, 9_000_000)
	for item_id in [
		&"ring_of_free_action", &"cloak_of_displacement",
		&"sentinel_shield", &"stone_of_good_luck",
	]:
		inventory.add_item(item_id, "", 1)

	var equipment := EquipmentState.new()
	var fighter := _fighter_context()
	var ring_uid := _uid_of(inventory, &"ring_of_free_action")
	var cloak_uid := _uid_of(inventory, &"cloak_of_displacement")
	var shield_uid := _uid_of(inventory, &"sentinel_shield")
	var stone_uid := _uid_of(inventory, &"stone_of_good_luck")

	equipment.equip(inventory.find_uid(ring_uid), ItemTypes.Slot.RING_1, inventory, fighter)
	_expect(equipment.has_immunity(&"restrained", inventory), false, "immunity needs attunement")
	_expect(equipment.attune(inventory.find_uid(ring_uid), inventory), true, "free action attuned")
	_expect(equipment.has_immunity(&"restrained", inventory), true, "restrained immunity")
	_expect(equipment.has_immunity(&"paralyzed", inventory), true, "paralyzed immunity")
	_expect(equipment.has_immunity(&"poisoned", inventory), false, "unrelated immunity")

	equipment.equip(inventory.find_uid(cloak_uid), ItemTypes.Slot.CLOAK, inventory, fighter)
	_expect(equipment.attune(inventory.find_uid(cloak_uid), inventory), true, "displacement attuned")
	_expect(equipment.has_attacker_disadvantage(inventory), true, "displacement disadvantage")

	equipment.equip(inventory.find_uid(shield_uid), ItemTypes.Slot.OFF_HAND, inventory, fighter)
	_expect(equipment.has_initiative_advantage(inventory), true, "sentinel initiative")

	equipment.equip(inventory.find_uid(stone_uid), ItemTypes.Slot.NECKLACE, inventory, fighter)
	_expect(equipment.attune(inventory.find_uid(stone_uid), inventory), true, "luckstone attuned")
	_expect(
		equipment.total_bonus(&"saving_throws", inventory, fighter),
		1,
		"luckstone saving throws"
	)

	equipment.unequip(ItemTypes.Slot.RING_1)
	_expect(equipment.has_immunity(&"restrained", inventory), false, "immunity ends when removed")


## Summon data: the staff carries a profile and the placeholder scene applies
## its stat block correctly.
func _smoke_summons() -> void:
	var staff := ItemDatabase.find(&"staff_of_the_python")
	if staff == null:
		_fail("summon: staff_of_the_python is missing")
		return
	if staff.summon == null:
		_fail("summon: staff_of_the_python has no summon profile")
		return
	for problem in staff.summon.validate():
		_fail("staff summon: %s" % problem)

	_expect(staff.use != null, true, "summon: staff has a use profile")
	_expect(staff.summon.max_active, 1, "summon: staff max_active")
	_expect(staff.summon.duration_sec, 3600.0, "summon: staff duration")
	_expect(staff.summon.display_name, "Гигантский удав", "summon: staff display name")
	_expect(int(staff.summon.stats.get("max_hp", 0)), 60, "summon: staff HP")
	_expect(int(staff.summon.stats.get("armor_class", 0)), 12, "summon: staff AC")
	_expect(str(staff.summon.stats.get("damage_dice", "")), "2d6", "summon: staff damage")

	var packed := load(staff.summon.scene_path) as PackedScene
	_expect(packed != null, true, "summon: placeholder scene loads")
	if packed == null:
		return
	var node := packed.instantiate()
	_expect(node is SummonedCreature, true, "summon: scene uses SummonedCreature")
	if node is SummonedCreature:
		var summon := node as SummonedCreature
		summon.setup_from_payload({
			"display_name": "Тестовый удав",
			"owner": "Missing",
			"item_id": "staff_of_the_python",
			"duration_sec": 12.0,
			"faction": SummonProfile.FACTION_PLAYERS,
			"stats": {
				"max_hp": 17,
				"armor_class": 13,
				"speed_ft": 30,
				"attack_bonus": 5,
				"damage_dice": "1d8",
				"damage_bonus": 2,
				"damage_type": "piercing",
				"reach_ft": 10,
				"creature_kind": "beast",
			},
		})
		_expect(summon.display_name, "Тестовый удав", "summon: payload name")
		_expect(summon.max_hp, 17, "summon: payload HP")
		_expect(summon.armor_class, 13, "summon: payload AC")
		_expect(summon.damage_dice, "1d8", "summon: payload damage")
		_expect(summon.faction, Creature.Faction.PLAYERS, "summon: payload faction")
		_expect(summon.creature_kind, Creature.Kind.BEAST, "summon: payload kind")
		_expect(is_equal_approx(summon.attack_range, 2.9), true, "summon: reach becomes range")
	node.free()

	var bag := ItemDatabase.find(&"bag_of_tricks")
	if bag == null or bag.summon == null:
		_fail("summon: bag_of_tricks is missing a profile")
		return
	for problem in bag.summon.validate():
		_fail("bag summon: %s" % problem)
	_expect(bag.magic != null, true, "summon: bag has a magic profile")
	if bag.magic != null:
		_expect(bag.magic.charges_max, 3, "summon: bag daily charges")
	_expect(bag.use != null, true, "summon: bag has a use profile")
	if bag.use != null:
		_expect(bag.use.charges_cost, 1, "summon: bag charge cost")
	_expect(bag.summon.max_active, 3, "summon: bag active limit")
	_expect(bag.summon.random_table.size(), 8, "summon: bag has eight variants")

	var bag_rng := RandomNumberGenerator.new()
	bag_rng.seed = 424242
	var rolled_names := {}
	for _index in 240:
		var variant := bag.summon.roll_variant(bag_rng)
		rolled_names[str(variant.get("name", ""))] = true
	_expect(rolled_names.size(), 8, "summon: every bag variant can be rolled")

	var gem := ItemDatabase.find(&"elemental_gem")
	if gem == null or gem.summon == null:
		_fail("summon: elemental_gem is missing a profile")
		return
	for problem in gem.summon.validate():
		_fail("elemental gem summon: %s" % problem)
	_expect(gem.summon.random_table.size(), 4, "summon: elemental gem has four variants")
	_expect(gem.summon.max_active, 1, "summon: elemental gem active limit")
	_expect(gem.use != null and gem.use.consumes, true, "summon: elemental gem is consumed")
	var air_fly := 0
	for entry in gem.summon.random_table:
		if str(entry.get("name", "")) == "Воздушный элементаль":
			air_fly = int(entry.get("fly_speed_ft", 0))
	_expect(air_fly, 90, "summon: air elemental has a fly speed")


## Figurine of Wondrous Power: nine reusable dawn-recharge summon items.
func _smoke_figurines() -> void:
	var expected := [
		{"id": &"figurine_of_wondrous_power_bronze_griffon", "hp": 59, "ac": 12, "dice": "2d6", "duration": 21600.0, "count": 1, "fly": 80},
		{"id": &"figurine_of_wondrous_power_ebony_fly", "hp": 19, "ac": 11, "dice": "1d6", "duration": 43200.0, "count": 1, "fly": 60},
		{"id": &"figurine_of_wondrous_power_golden_lions", "hp": 26, "ac": 12, "dice": "1d8", "duration": 3600.0, "count": 2, "fly": 0},
		{"id": &"figurine_of_wondrous_power_ivory_goats", "hp": 39, "ac": 11, "dice": "1d8", "duration": 10800.0, "count": 1, "fly": 0},
		{"id": &"figurine_of_wondrous_power_marble_elephant", "hp": 76, "ac": 12, "dice": "3d8", "duration": 86400.0, "count": 1, "fly": 0},
		{"id": &"figurine_of_wondrous_power_obsidian_steed", "hp": 68, "ac": 13, "dice": "2d8", "duration": 86400.0, "count": 1, "fly": 90},
		{"id": &"figurine_of_wondrous_power_onyx_dog", "hp": 5, "ac": 12, "dice": "1d6", "duration": 21600.0, "count": 1, "fly": 0},
		{"id": &"figurine_of_wondrous_power_serpentine_owl", "hp": 19, "ac": 12, "dice": "2d6", "duration": 28800.0, "count": 1, "fly": 60},
		{"id": &"figurine_of_wondrous_power_silver_raven", "hp": 1, "ac": 12, "dice": "", "duration": 43200.0, "count": 1, "fly": 50},
	]
	for record in expected:
		var item_id: StringName = record["id"]
		var definition := ItemDatabase.find(item_id)
		if definition == null:
			_fail("figurine: %s is missing" % item_id)
			continue
		if definition.summon == null or definition.use == null or definition.magic == null:
			_fail("figurine: %s has no summon, use or magic profile" % item_id)
			continue
		for problem in definition.summon.validate():
			_fail("figurine %s: %s" % [item_id, problem])
		_expect(definition.use.consumes, false, "figurine: %s is reusable" % item_id)
		_expect(definition.use.charges_cost, 1, "figurine: %s spends one charge" % item_id)
		_expect(definition.magic.charges_max, 1, "figurine: %s has one charge" % item_id)
		_expect(
			definition.magic.recharge,
			ItemTypes.Recharge.DAWN,
			"figurine: %s recharges at dawn" % item_id
		)
		_expect(definition.summon.spawn_count, int(record["count"]), "figurine: %s spawn count" % item_id)
		_expect(definition.summon.max_active, int(record["count"]), "figurine: %s active limit" % item_id)
		_expect(
			definition.summon.duration_sec,
			float(record["duration"]),
			"figurine: %s duration" % item_id
		)
		_expect(definition.summon.random_table.size(), 0, "figurine: %s has a fixed statblock" % item_id)
		_expect(
			int(definition.summon.stats.get("max_hp", 0)),
			int(record["hp"]),
			"figurine: %s HP" % item_id
		)
		_expect(
			int(definition.summon.stats.get("armor_class", 0)),
			int(record["ac"]),
			"figurine: %s AC" % item_id
		)
		_expect(
			str(definition.summon.stats.get("damage_dice", "")),
			str(record["dice"]),
			"figurine: %s damage" % item_id
		)
		_expect(
			int(definition.summon.stats.get("fly_speed_ft", 0)),
			int(record["fly"]),
			"figurine: %s fly speed" % item_id
		)
	_expect(expected.size(), 9, "figurines: nine SRD figurines")


## Bag of Beans: the d100 table covers 1-100, spends beans permanently and
## only the treant row creates a creature.
func _smoke_random_effects() -> void:
	var bag := ItemDatabase.find(&"bag_of_beans")
	if bag == null or bag.random_effect == null or bag.use == null or bag.magic == null:
		_fail("random_effect: bag_of_beans is missing its table, use or magic profile")
		return
	for problem in bag.random_effect.validate():
		_fail("bag of beans table: %s" % problem)
	_expect(bag.magic.charges_max, 9, "bag of beans has nine charges")
	_expect(bag.magic.recharge, ItemTypes.Recharge.NONE, "bag of beans never recharges")
	_expect(bag.use.charges_cost, 1, "bag of beans spends one bean")
	_expect(bag.use.consumes, false, "bag of beans stays in the inventory")
	_expect(bag.use.requires_ground, true, "bag of beans must be planted in the ground")
	_expect(bag.random_effect.entries.size(), 12, "bag of beans has twelve SRD rows")

	for roll in range(1, 101):
		if bag.random_effect.find_entry(roll) == null:
			_fail("bag of beans table has no row for roll %d" % roll)
			break
	var toadstools := bag.random_effect.find_entry(1)
	_expect(toadstools != null and toadstools.text.contains("тоадстул"), true, "roll 01 grows toadstools")
	var treant := bag.random_effect.find_entry(15)
	_expect(treant != null and treant.summon != null, true, "roll 11-20 summons a treant")
	if treant != null and treant.summon != null:
		_expect(int(treant.summon.stats.get("max_hp", 0)), 138, "treant HP")
		_expect(int(treant.summon.stats.get("armor_class", 0)), 16, "treant AC")
		_expect(treant.summon.duration_sec, 0.0, "treant stays until removed")
		_expect(treant.summon.max_active, 1, "one treant at a time")
	var campfire := bag.random_effect.find_entry(35)
	_expect(campfire != null and campfire.text.contains("костёр"), true, "roll 31-40 lights a campfire")
	var beanstalk := bag.random_effect.find_entry(100)
	_expect(beanstalk != null and beanstalk.text.contains("стебель"), true, "roll 100 grows a beanstalk")


## Data-only items converted to the existing status/effect primitives:
## Boots of Speed/Levitation, Ring of Warmth and Wand of Wonder.
func _smoke_data_only_item_effects() -> void:
	var speed := ItemDatabase.find(&"boots_of_speed")
	if speed == null or speed.use == null or speed.magic == null:
		_fail("data-only: boots_of_speed is missing use or magic")
	else:
		_expect(speed.magic.charges_max, 1, "boots of speed has one charge")
		_expect(speed.magic.recharge, ItemTypes.Recharge.DAWN, "boots of speed recharges at dawn")
		_expect(speed.use.charges_cost, 1, "boots of speed spends one charge")
		_expect(speed.use.target, ItemTypes.UseTarget.SELF, "boots of speed targets self")
		_expect(speed.use.effects.size(), 1, "boots of speed has one effect")
		if speed.use.effects.size() == 1:
			_expect(
				StringName(str(speed.use.effects[0].get("type", ""))),
				&"haste",
				"boots of speed applies haste"
			)

	var levitation := ItemDatabase.find(&"boots_of_levitation")
	if levitation == null or levitation.use == null:
		_fail("data-only: boots_of_levitation is missing use")
	else:
		_expect(levitation.use.target, ItemTypes.UseTarget.SELF, "boots of levitation targets self")
		_expect(levitation.use.effects.size(), 1, "boots of levitation has one effect")
		if levitation.use.effects.size() == 1:
			_expect(
				StringName(str(levitation.use.effects[0].get("type", ""))),
				&"flight",
				"boots of levitation applies flight"
			)
			_expect(
				float(levitation.use.effects[0].get("duration", 0.0)),
				600.0,
				"boots of levitation lasts ten minutes"
			)

	var warmth := ItemDatabase.find(&"ring_of_warmth")
	if warmth == null or warmth.magic == null:
		_fail("data-only: ring_of_warmth is missing magic")
	else:
		_expect(&"cold" in warmth.magic.resistances, true, "ring of warmth resists cold")
		_expect(
			warmth.description.contains("Механика пока не реализована"),
			false,
			"ring of warmth no longer claims to lack mechanics"
		)

	# `apply_to: self` is what random tables use for "you are stunned".
	var user := Creature.new()
	var subject := Creature.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 31
	var self_effect := ItemEffectResolver.apply_effects(
		"Тест",
		[{
			"type": "condition",
			"condition": "stunned",
			"duration": 6.0,
			"apply_to": "self",
		}],
		user,
		subject,
		rng
	)
	_expect(bool(self_effect.get("ok", false)), true, "apply_to self resolves")
	_expect(user.is_stunned(), true, "apply_to self hits the user")
	_expect(subject.is_stunned(), false, "apply_to self spares the target")
	user.clear_stunned()

	var target_effect := ItemEffectResolver.apply_effects(
		"Тест",
		[{ "type": "condition", "condition": "stunned", "duration": 6.0 }],
		user,
		subject,
		rng
	)
	_expect(bool(target_effect.get("ok", false)), true, "default target effect resolves")
	_expect(subject.is_stunned(), true, "default target effect hits the target")
	_expect(user.is_stunned(), false, "default target effect spares the user")
	subject.clear_stunned()
	user.free()
	subject.free()

	var wand := ItemDatabase.find(&"wand_of_wonder")
	if wand == null or wand.random_effect == null or wand.use == null or wand.magic == null:
		_fail("data-only: wand_of_wonder is missing its table, use or magic profile")
		return
	for problem in wand.random_effect.validate():
		_fail("wand of wonder table: %s" % problem)
	_expect(wand.magic.charges_max, 7, "wand of wonder has seven charges")
	_expect(wand.magic.recharge, ItemTypes.Recharge.DAWN, "wand of wonder recharges at dawn")
	_expect(wand.use.charges_cost, 1, "wand of wonder spends one charge")
	_expect(wand.use.target, ItemTypes.UseTarget.CREATURE, "wand of wonder targets a creature")
	_expect(wand.use.range_ft, 120, "wand of wonder range")
	for roll in range(1, 101):
		if wand.random_effect.find_entry(roll) == null:
			_fail("wand of wonder table has no row for roll %d" % roll)
			break

	var fireball := wand.random_effect.find_entry(10)
	_expect(
		fireball != null and _effect_type(fireball.effects, 0) == &"damage",
		true,
		"wand row 09-12 deals damage"
	)
	if fireball != null and fireball.effects.size() == 1:
		_expect(str(fireball.effects[0].get("dice", "")), "8d6", "wand fireball dice")
		_expect(
			StringName(str(fireball.effects[0].get("damage_type", ""))),
			&"fire",
			"wand fireball damage type"
		)
	var stun := wand.random_effect.find_entry(23)
	_expect(
		stun != null and _effect_type(stun.effects, 0) == &"condition",
		true,
		"wand row 21-25 applies a condition"
	)
	if stun != null and stun.effects.size() == 1:
		_expect(str(stun.effects[0].get("apply_to", "")), "self", "wand stun hits the user")
		_expect(
			StringName(str(stun.effects[0].get("condition", ""))),
			&"stunned",
			"wand stun condition"
		)
	var enlarge := wand.random_effect.find_entry(53)
	_expect(_effect_type(enlarge.effects, 0) if enlarge else &"", &"transform", "wand enlarge row")
	var shrink := wand.random_effect.find_entry(70)
	if shrink != null and shrink.effects.size() == 1:
		_expect(str(shrink.effects[0].get("apply_to", "")), "self", "wand shrink hits the user")
	var invisibility := wand.random_effect.find_entry(85)
	if invisibility != null and invisibility.effects.size() == 1:
		_expect(
			StringName(str(invisibility.effects[0].get("condition", ""))),
			&"invisible",
			"wand invisibility condition"
		)
		_expect(str(invisibility.effects[0].get("apply_to", "")), "self", "wand invisibility hits the user")
	var gems := wand.random_effect.find_entry(90)
	if gems != null and gems.effects.size() == 1:
		_expect(str(gems.effects[0].get("dice", "")), "10d4", "wand gem damage dice")
	var stone := wand.random_effect.find_entry(99)
	if stone != null and stone.effects.size() == 1:
		_expect(
			StringName(str(stone.effects[0].get("condition", ""))),
			&"restrained",
			"wand row 98-100 restrains"
		)


func _effect_type(effects: Array[Dictionary], index: int) -> StringName:
	if index < 0 or index >= effects.size():
		return &""
	return StringName(str(effects[index].get("type", "")))


## D3: timed resistance, status immunity, weapon bonus, charm source and
## condition cleansing from potions and oils.
func _smoke_temporary_item_buffs() -> void:
	var resistance := ItemDatabase.find(&"potion_of_resistance")
	if resistance == null or resistance.use == null:
		_fail("D3: potion_of_resistance is missing use")
	else:
		_expect(resistance.use.effects.size(), 1, "potion of resistance has one effect")
		if resistance.use.effects.size() == 1:
			var effect := resistance.use.effects[0]
			_expect(
				StringName(str(effect.get("type", ""))),
				&"resistance",
				"potion of resistance effect type"
			)
			_expect(
				StringName(str(effect.get("damage_type", ""))),
				&"fire",
				"potion of resistance damage type"
			)

	var sharpness := ItemDatabase.find(&"oil_of_sharpness")
	if sharpness == null or sharpness.use == null:
		_fail("D3: oil_of_sharpness is missing use")
	else:
		_expect(sharpness.use.effects.size(), 1, "oil of sharpness has one effect")
		if sharpness.use.effects.size() == 1:
			var effect := sharpness.use.effects[0]
			_expect(
				StringName(str(effect.get("type", ""))),
				&"weapon_bonus",
				"oil of sharpness effect type"
			)
			_expect(int(effect.get("attack", 0)), 3, "oil of sharpness attack bonus")
			_expect(int(effect.get("damage", 0)), 3, "oil of sharpness damage bonus")

	var slipperiness := ItemDatabase.find(&"oil_of_slipperiness")
	if slipperiness == null or slipperiness.use == null:
		_fail("D3: oil_of_slipperiness is missing use")
	else:
		_expect(slipperiness.use.effects.size(), 1, "oil of slipperiness has one effect")
		if slipperiness.use.effects.size() == 1:
			_expect(
				StringName(str(slipperiness.use.effects[0].get("condition", ""))),
				&"restrained",
				"oil of slipperiness blocks restrained"
			)

	var love := ItemDatabase.find(&"philter_of_love")
	if love == null or love.use == null:
		_fail("D3: philter_of_love is missing use")
	else:
		_expect(love.use.target, ItemTypes.UseTarget.CREATURE, "philter targets a creature")
		_expect(love.use.effects.size(), 1, "philter has one effect")
		if love.use.effects.size() == 1:
			_expect(str(love.use.effects[0].get("source", "")), "target", "philter charm source")
			_expect(str(love.use.effects[0].get("apply_to", "")), "self", "philter charms the drinker")

	var vitality := ItemDatabase.find(&"potion_of_vitality")
	if vitality == null or vitality.use == null:
		_fail("D3: potion_of_vitality is missing use")
	else:
		_expect(vitality.use.effects.size(), 1, "potion of vitality has one effect")
		if vitality.use.effects.size() == 1:
			_expect(
				StringName(str(vitality.use.effects[0].get("type", ""))),
				&"clear_condition",
				"potion of vitality clears a condition"
			)

	var subject := Creature.new()
	subject.apply_resistance(&"fire", 60.0)
	_expect(subject.has_timed_resistance(&"fire"), true, "timed resistance applied")
	_expect(subject.has_timed_resistance(&"cold"), false, "timed resistance is typed")
	subject.apply_status_immunity(&"restrained", 60.0)
	subject.apply_restrained(60.0)
	_expect(subject.is_restrained(), false, "timed immunity blocks restrained")
	subject.clear_timed_immunities()
	subject.apply_restrained(60.0)
	_expect(subject.is_restrained(), true, "restrained works after immunity ends")
	subject.clear_restrained()
	subject.apply_weapon_bonus(3, 3, 60.0)
	_expect(subject.weapon_attack_bonus(), 3, "timed weapon attack bonus")
	_expect(subject.weapon_damage_bonus(), 3, "timed weapon damage bonus")
	subject._tick_statuses(61.0)
	_expect(subject.has_timed_resistance(&"fire"), false, "timed resistance expires")
	_expect(subject.weapon_attack_bonus(), 0, "timed weapon bonus expires")
	subject.free()

	var user := Creature.new()
	var target := Creature.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 41
	var charm := ItemEffectResolver.apply_effects(
		"Приворотное зелье",
		[{
			"type": "condition",
			"condition": "charmed",
			"duration": 60.0,
			"source": "target",
			"apply_to": "self",
		}],
		user,
		target,
		rng
	)
	_expect(bool(charm.get("ok", false)), true, "philter charm resolves")
	_expect(user.is_charmed_by(target), true, "philter charms the drinker by the target")
	_expect(target.is_charmed(), false, "philter does not charm the target")
	user.clear_statuses()

	user.apply_poisoned(60.0)
	_expect(user.is_poisoned(), true, "poison applied before cleansing")
	var cleanse := ItemEffectResolver.apply_effects(
		"Зелье жизненной силы",
		[{ "type": "clear_condition", "condition": "poisoned", "apply_to": "self" }],
		user,
		user,
		rng
	)
	_expect(bool(cleanse.get("ok", false)), true, "potion of vitality resolves")
	_expect(user.is_poisoned(), false, "potion of vitality removes poison")

	var resisted := ItemEffectResolver.apply_effects(
		"Зелье сопротивления",
		[{ "type": "resistance", "damage_type": "fire", "duration": 60.0 }],
		user,
		user,
		rng
	)
	_expect(bool(resisted.get("ok", false)), true, "potion of resistance resolves")
	_expect(user.has_timed_resistance(&"fire"), true, "potion of resistance applies")
	user.free()
	target.free()


## D4: jump multiplier, feather fall and passive perception from equipment.
func _smoke_movement_items() -> void:
	var jumping := ItemDatabase.find(&"ring_of_jumping")
	if jumping == null or jumping.use == null:
		_fail("D4: ring_of_jumping is missing use")
	else:
		_expect(jumping.use.effects.size(), 1, "ring of jumping has one effect")
		if jumping.use.effects.size() == 1:
			var effect := jumping.use.effects[0]
			_expect(StringName(str(effect.get("type", ""))), &"jump", "ring of jumping effect type")
			_expect(is_equal_approx(float(effect.get("multiplier", 0.0)), 3.0), true, "ring jump multiplier")

	var feather := ItemDatabase.find(&"ring_of_feather_falling")
	if feather == null or feather.magic == null:
		_fail("D4: ring_of_feather_falling is missing magic")
	else:
		_expect(feather.magic.feather_fall, true, "ring of feather falling is passive")

	var eagle := ItemDatabase.find(&"eyes_of_the_eagle")
	if eagle == null or eagle.magic == null:
		_fail("D4: eyes_of_the_eagle is missing magic")
	else:
		var found := false
		for bonus in eagle.magic.bonuses:
			if bonus != null and bonus.stat == &"passive_perception":
				found = bonus.value == 5
		_expect(found, true, "eyes of the eagle add five passive perception")

	var creature := Creature.new()
	creature.apply_jump_boost(3.0, 60.0)
	_expect(is_equal_approx(creature.jump_multiplier(), 3.0), true, "jump boost applied")
	creature._tick_statuses(61.0)
	_expect(is_equal_approx(creature.jump_multiplier(), 1.0), true, "jump boost expires")
	creature.free()

	var inventory := Inventory.new()
	inventory.setup([], 0, 9_000_000)
	inventory.add_item(&"ring_of_feather_falling", "", 1)
	inventory.add_item(&"eyes_of_the_eagle", "", 1)
	var equipment := EquipmentState.new()
	var fighter := _fighter_context()
	var feather_uid := _uid_of(inventory, &"ring_of_feather_falling")
	equipment.equip(inventory.find_uid(feather_uid), ItemTypes.Slot.RING_1, inventory, fighter)
	_expect(equipment.has_feather_fall(inventory), false, "feather fall needs attunement")
	_expect(equipment.attune(inventory.find_uid(feather_uid), inventory), true, "feather ring attuned")
	_expect(equipment.has_feather_fall(inventory), true, "attuned ring prevents fall damage")

	var eagle_uid := _uid_of(inventory, &"eyes_of_the_eagle")
	equipment.equip(inventory.find_uid(eagle_uid), ItemTypes.Slot.HEAD, inventory, fighter)
	_expect(
		equipment.total_bonus(&"passive_perception", inventory, fighter),
		5,
		"eyes of the eagle passive perception bonus"
	)


## D6: adamantine critical immunity, mithral profile, resistance/vulnerability.
func _smoke_defensive_armor() -> void:
	var adamantine := ItemDatabase.find(&"adamantine_chain_mail")
	if adamantine == null or adamantine.magic == null:
		_fail("D6: adamantine chain mail is missing magic")
	else:
		_expect(adamantine.magic.crit_immunity, true, "adamantine stops critical hits")

	var mithral := ItemDatabase.find(&"mithral_chain_mail")
	if mithral == null or mithral.armor == null:
		_fail("D6: mithral chain mail is missing armor")
	else:
		_expect(mithral.armor.strength_req, 0, "mithral has no strength requirement")
		_expect(mithral.armor.stealth_disadvantage, false, "mithral has no stealth penalty")

	var resistance := ItemDatabase.find(&"armor_of_resistance")
	if resistance == null or resistance.magic == null:
		_fail("D6: armor of resistance is missing magic")
	else:
		_expect(&"fire" in resistance.magic.resistances, true, "armor of resistance resists fire")

	var vulnerability := ItemDatabase.find(&"armor_of_vulnerability")
	if vulnerability == null or vulnerability.magic == null:
		_fail("D6: armor of vulnerability is missing magic")
	else:
		_expect(&"slashing" in vulnerability.magic.resistances, true, "armor resists slashing")
		_expect(&"piercing" in vulnerability.magic.vulnerabilities, true, "armor vulnerable to piercing")
		_expect(&"bludgeoning" in vulnerability.magic.vulnerabilities, true, "armor vulnerable to bludgeoning")

	var inventory := Inventory.new()
	inventory.setup([], 0, 9_000_000)
	for item_id in [
		&"adamantine_chain_mail", &"armor_of_resistance", &"armor_of_vulnerability",
	]:
		inventory.add_item(item_id, "", 1)
	var equipment := EquipmentState.new()
	var fighter := _fighter_context()
	var adamantine_uid := _uid_of(inventory, &"adamantine_chain_mail")
	equipment.equip(
		inventory.find_uid(adamantine_uid), ItemTypes.Slot.ARMOR, inventory, fighter
	)
	_expect(equipment.has_crit_immunity(inventory), true, "adamantine crit immunity applies")

	equipment.clear()
	var resistance_uid := _uid_of(inventory, &"armor_of_resistance")
	equipment.equip(
		inventory.find_uid(resistance_uid), ItemTypes.Slot.ARMOR, inventory, fighter
	)
	_expect(equipment.has_resistance(&"fire", inventory), false, "resistance armor needs attunement")
	_expect(equipment.attune(inventory.find_uid(resistance_uid), inventory), true, "resistance armor attuned")
	_expect(equipment.has_resistance(&"fire", inventory), true, "resistance armor works")

	equipment.clear()
	var vulnerability_uid := _uid_of(inventory, &"armor_of_vulnerability")
	equipment.equip(
		inventory.find_uid(vulnerability_uid), ItemTypes.Slot.ARMOR, inventory, fighter
	)
	_expect(equipment.attune(inventory.find_uid(vulnerability_uid), inventory), true, "vulnerability armor attuned")
	_expect(equipment.has_resistance(&"slashing", inventory), true, "vulnerability armor resists slashing")
	_expect(equipment.has_vulnerability(&"piercing", inventory), true, "vulnerability armor is pierced")
	_expect(equipment.has_vulnerability(&"bludgeoning", inventory), true, "vulnerability armor is crushed")
	_expect(equipment.has_vulnerability(&"fire", inventory), false, "vulnerability armor ignores fire")


## D4b: water, climbing, darkvision and breathing data.
func _smoke_water_and_climb_items() -> void:
	var slippers := ItemDatabase.find(&"slippers_of_spider_climbing")
	if slippers == null or slippers.magic == null:
		_fail("D4b: slippers_of_spider_climbing is missing magic")
	else:
		_expect(slippers.magic.climb_speed_equal, true, "slippers grant climb speed")

	var gloves := ItemDatabase.find(&"gloves_of_swimming_and_climbing")
	if gloves == null or gloves.magic == null:
		_fail("D4b: gloves_of_swimming_and_climbing is missing magic")
	else:
		_expect(gloves.magic.climb_speed_equal, true, "gloves grant climb speed")
		_expect(gloves.magic.swim_speed_equal, true, "gloves grant swim speed")

	var swimming := ItemDatabase.find(&"ring_of_swimming")
	if swimming == null or swimming.magic == null:
		_fail("D4b: ring_of_swimming is missing magic")
	else:
		_expect(swimming.magic.swim_speed_ft, 40, "ring of swimming speed")

	var walking := ItemDatabase.find(&"ring_of_water_walking")
	if walking == null or walking.magic == null:
		_fail("D4b: ring_of_water_walking is missing magic")
	else:
		_expect(walking.magic.water_walking, true, "ring of water walking is passive")

	var goggles := ItemDatabase.find(&"goggles_of_night")
	if goggles == null or goggles.magic == null:
		_fail("D4b: goggles_of_night is missing magic")
	else:
		_expect(goggles.magic.darkvision_bonus_ft, 60, "goggles darkvision bonus")

	var striding := ItemDatabase.find(&"boots_of_striding_and_springing")
	if striding == null or striding.magic == null:
		_fail("D4b: boots_of_striding_and_springing is missing magic")
	else:
		_expect(striding.magic.speed_floor_ft, 30, "striding boots speed floor")

	var climbing_potion := ItemDatabase.find(&"potion_of_climbing")
	if climbing_potion == null or climbing_potion.use == null:
		_fail("D4b: potion_of_climbing is missing use")
	else:
		_expect(climbing_potion.use.effects.size(), 1, "climbing potion has one effect")
		if climbing_potion.use.effects.size() == 1:
			_expect(
				StringName(str(climbing_potion.use.effects[0].get("type", ""))),
				&"climb",
				"climbing potion effect type"
			)

	var breathing_potion := ItemDatabase.find(&"potion_of_water_breathing")
	if breathing_potion == null or breathing_potion.use == null:
		_fail("D4b: potion_of_water_breathing is missing use")
	else:
		_expect(breathing_potion.use.effects.size(), 1, "water breathing potion has one effect")
		if breathing_potion.use.effects.size() == 1:
			_expect(
				StringName(str(breathing_potion.use.effects[0].get("type", ""))),
				&"water_breathing",
				"water breathing potion effect type"
			)

	var creature := Creature.new()
	creature.apply_climb_speed(30, 60.0)
	_expect(creature.climb_speed_boost(), 30, "timed climb speed applied")
	creature.apply_water_breathing(60.0)
	_expect(creature.has_timed_water_breathing(), true, "timed water breathing applied")
	creature._tick_statuses(61.0)
	_expect(creature.climb_speed_boost(), 0, "timed climb speed expires")
	_expect(creature.has_timed_water_breathing(), false, "timed water breathing expires")
	creature.free()

	var inventory := Inventory.new()
	inventory.setup([], 0, 9_000_000)
	for item_id in [
		&"slippers_of_spider_climbing", &"gloves_of_swimming_and_climbing",
		&"ring_of_swimming", &"ring_of_water_walking",
		&"goggles_of_night", &"boots_of_striding_and_springing",
	]:
		inventory.add_item(item_id, "", 1)
	var fighter := _fighter_context()

	var slippers_equipment := EquipmentState.new()
	var slippers_uid := _uid_of(inventory, &"slippers_of_spider_climbing")
	slippers_equipment.equip(
		inventory.find_uid(slippers_uid), ItemTypes.Slot.BOOTS, inventory, fighter
	)
	_expect(
		slippers_equipment.climb_speed_ft(30, inventory),
		0,
		"slippers need attunement"
	)
	_expect(
		slippers_equipment.attune(inventory.find_uid(slippers_uid), inventory),
		true,
		"slippers attuned"
	)
	_expect(
		slippers_equipment.climb_speed_ft(30, inventory),
		30,
		"slippers climb at normal speed"
	)

	var ring_equipment := EquipmentState.new()
	ring_equipment.equip(
		inventory.find_uid(_uid_of(inventory, &"ring_of_swimming")),
		ItemTypes.Slot.RING_1,
		inventory,
		fighter
	)
	_expect(ring_equipment.swim_speed_ft(30, inventory), 40, "ring swim speed")
	ring_equipment.equip(
		inventory.find_uid(_uid_of(inventory, &"ring_of_water_walking")),
		ItemTypes.Slot.RING_2,
		inventory,
		fighter
	)
	_expect(ring_equipment.has_water_walking(inventory), true, "water walking ring")

	var head_equipment := EquipmentState.new()
	head_equipment.equip(
		inventory.find_uid(_uid_of(inventory, &"goggles_of_night")),
		ItemTypes.Slot.HEAD,
		inventory,
		fighter
	)
	_expect(head_equipment.darkvision_bonus_ft(inventory), 60, "goggles darkvision")

	var boots_equipment := EquipmentState.new()
	var striding_uid := _uid_of(inventory, &"boots_of_striding_and_springing")
	boots_equipment.equip(
		inventory.find_uid(striding_uid), ItemTypes.Slot.BOOTS, inventory, fighter
	)
	_expect(
		boots_equipment.speed_floor_ft(inventory),
		0,
		"striding boots need attunement"
	)
	_expect(
		boots_equipment.attune(inventory.find_uid(striding_uid), inventory),
		true,
		"striding boots attuned"
	)
	_expect(boots_equipment.speed_floor_ft(inventory), 30, "striding boots speed floor")


## D5: detection wands, adaptation, alertness and the fish-command trident.
func _smoke_detection_items() -> void:
	var necklace := ItemDatabase.find(&"necklace_of_adaptation")
	if necklace == null or necklace.magic == null:
		_fail("D5: necklace_of_adaptation is missing magic")
	else:
		_expect(necklace.magic.water_breathing, true, "necklace grants water breathing")

	var enemy_wand := ItemDatabase.find(&"wand_of_enemy_detection")
	if enemy_wand == null or enemy_wand.use == null or enemy_wand.magic == null:
		_fail("D5: wand_of_enemy_detection is missing use or magic")
	else:
		_expect(enemy_wand.magic.charges_max, 7, "enemy wand charges")
		_expect(enemy_wand.use.charges_cost, 1, "enemy wand cost")
		_expect(enemy_wand.use.effects.size(), 1, "enemy wand has one effect")
		if enemy_wand.use.effects.size() == 1:
			_expect(
				StringName(str(enemy_wand.use.effects[0].get("type", ""))),
				&"detect_enemy",
				"enemy wand effect type"
			)

	var magic_wand := ItemDatabase.find(&"wand_of_magic_detection")
	if magic_wand == null or magic_wand.use == null or magic_wand.magic == null:
		_fail("D5: wand_of_magic_detection is missing use or magic")
	else:
		_expect(magic_wand.magic.charges_max, 3, "magic wand charges")
		_expect(magic_wand.use.charges_cost, 1, "magic wand cost")
		if magic_wand.use.effects.size() == 1:
			_expect(
				StringName(str(magic_wand.use.effects[0].get("type", ""))),
				&"detect_magic",
				"magic wand effect type"
			)

	var alertness := ItemDatabase.find(&"rod_of_alertness")
	if alertness == null or alertness.magic == null:
		_fail("D5: rod_of_alertness is missing magic")
	else:
		_expect(alertness.magic.initiative_advantage, true, "rod alertness initiative")
		var perception_found := false
		for bonus in alertness.magic.bonuses:
			if bonus != null and bonus.stat == &"passive_perception":
				perception_found = bonus.value == 5
		_expect(perception_found, true, "rod alertness passive perception")

	var trident := ItemDatabase.find(&"trident_of_fish_command")
	if trident == null or trident.use == null or trident.magic == null:
		_fail("D5: trident_of_fish_command is missing use or magic")
	else:
		_expect(trident.magic.charges_max, 3, "trident charges")
		_expect(trident.use.charges_cost, 1, "trident cost")
		_expect(trident.use.effects.size(), 1, "trident has one effect")
		if trident.use.effects.size() == 1:
			_expect(
				StringName(str(trident.use.effects[0].get("requires_kind", ""))),
				&"beast",
				"trident only targets beasts"
			)
			_expect(int(trident.use.effects[0].get("save_dc", 0)), 15, "trident save DC")

	var rng := RandomNumberGenerator.new()
	rng.seed = 53
	var caster := Creature.new()
	var beast := Creature.new()
	beast.creature_kind = Creature.Kind.BEAST
	beast.nickname = "Волк"
	var charm := ItemEffectResolver.apply_effects(
		"Трезубец повелевания рыбами",
		[{
			"type": "spell",
			"spell": "animal_friendship",
			"requires_kind": "beast",
		}],
		caster,
		beast,
		rng
	)
	_expect(bool(charm.get("ok", false)), true, "trident charm resolves on a beast")
	_expect(beast.is_charmed(), true, "trident charms a beast")

	var humanoid := Creature.new()
	humanoid.creature_kind = Creature.Kind.HUMANOID
	var rejected := ItemEffectResolver.apply_effects(
		"Трезубец повелевания рыбами",
		[{
			"type": "spell",
			"spell": "animal_friendship",
			"requires_kind": "beast",
		}],
		caster,
		humanoid,
		rng
	)
	_expect(bool(rejected.get("ok", false)), false, "trident rejects non-beasts")
	caster.free()
	beast.free()
	humanoid.free()


## D7: high-tier items that reuse resistance, healing, summon and AC/DC data.
func _smoke_high_tier_items() -> void:
	var resistance := ItemDatabase.find(&"ring_of_resistance")
	if resistance == null or resistance.magic == null:
		_fail("D7: ring_of_resistance is missing magic")
	else:
		_expect(&"fire" in resistance.magic.resistances, true, "ring of resistance resists fire")

	var resurrection := ItemDatabase.find(&"rod_of_resurrection")
	if resurrection == null or resurrection.use == null or resurrection.magic == null:
		_fail("D7: rod_of_resurrection is missing use or magic")
	else:
		_expect(resurrection.magic.charges_max, 5, "rod of resurrection charges")
		_expect(resurrection.use.charges_cost, 1, "rod heal cost")
		_expect(resurrection.use.effects.size(), 1, "rod has one effect")
		if resurrection.use.effects.size() == 1:
			_expect(
				StringName(str(resurrection.use.effects[0].get("spell", ""))),
				&"heal",
				"rod casts heal"
			)

	var animals := ItemDatabase.find(&"ring_of_animal_influence")
	if animals == null or animals.use == null or animals.magic == null:
		_fail("D7: ring_of_animal_influence is missing use or magic")
	else:
		_expect(animals.magic.charges_max, 3, "animal ring charges")
		_expect(animals.use.charges_cost, 1, "animal ring cost")
		if animals.use.effects.size() == 1:
			var effect := animals.use.effects[0]
			_expect(StringName(str(effect.get("spell", ""))), &"animal_friendship", "animal ring spell")
			_expect(StringName(str(effect.get("requires_kind", ""))), &"beast", "animal ring targets beasts")
			_expect(int(effect.get("save_dc", 0)), 13, "animal ring save DC")

	var robe := ItemDatabase.find(&"robe_of_the_archmagi")
	if robe == null or robe.magic == null:
		_fail("D7: robe_of_the_archmagi is missing magic")
	else:
		_expect(robe.magic.unarmored_ac_base, 15, "robe base AC")
		var dc_bonus := 0
		for bonus in robe.magic.bonuses:
			if bonus != null and bonus.stat == &"spell_save_dc":
				dc_bonus = bonus.value
		_expect(dc_bonus, 2, "robe spell save DC bonus")

	var djinni := ItemDatabase.find(&"ring_of_djinni_summoning")
	if djinni == null or djinni.summon == null or djinni.use == null:
		_fail("D7: ring_of_djinni_summoning is missing summon or use")
	else:
		_expect(djinni.use.charges_cost, 1, "djinni ring cost")
		_expect(djinni.summon.max_active, 1, "one djinni at a time")
		_expect(djinni.summon.stat_int(&"max_hp", 0), 161, "djinni HP")
		_expect(djinni.summon.stat_int(&"armor_class", 0), 17, "djinni AC")
		_expect(djinni.summon.stat_int(&"fly_speed_ft", 0), 90, "djinni fly speed")

	var inventory := Inventory.new()
	inventory.setup([], 0, 9_000_000)
	inventory.add_item(&"robe_of_the_archmagi", "", 1)
	inventory.add_item(&"ring_of_resistance", "", 1)
	var equipment := EquipmentState.new()
	var fighter := _fighter_context()
	var robe_uid := _uid_of(inventory, &"robe_of_the_archmagi")
	equipment.equip(
		inventory.find_uid(robe_uid), ItemTypes.Slot.CLOTHING, inventory, fighter
	)
	_expect(equipment.attune(inventory.find_uid(robe_uid), inventory), true, "robe attuned")
	_expect(
		equipment.armor_class(2, 0, true, inventory, fighter),
		17,
		"robe gives 15 + Dex AC"
	)
	_expect(
		equipment.total_bonus(&"spell_save_dc", inventory, fighter),
		2,
		"robe spell save DC bonus applies"
	)

	var ring_equipment := EquipmentState.new()
	ring_equipment.equip(
		inventory.find_uid(_uid_of(inventory, &"ring_of_resistance")),
		ItemTypes.Slot.RING_1,
		inventory,
		fighter
	)
	_expect(ring_equipment.has_resistance(&"fire", inventory), true, "ring resistance applies")


## Reactions, ranged defense and spell-save advantage data.
func _smoke_reaction_defense() -> void:
	var arrow := ItemDatabase.find(&"arrow_catching_shield")
	if arrow == null or arrow.magic == null:
		_fail("D6b: arrow_catching_shield is missing magic")
	else:
		_expect(arrow.magic.ac_vs_ranged, 2, "arrow shield ranged AC")

	var missile := ItemDatabase.find(&"shield_of_missile_attraction")
	if missile == null or missile.magic == null:
		_fail("D6b: shield_of_missile_attraction is missing magic")
	else:
		_expect(missile.magic.ranged_damage_resistance, true, "missile shield ranged resistance")

	var spellguard := ItemDatabase.find(&"spellguard_shield")
	if spellguard == null or spellguard.magic == null:
		_fail("D6b: spellguard_shield is missing magic")
	else:
		_expect(spellguard.magic.spell_save_advantage, true, "spellguard save advantage")

	var evasion := ItemDatabase.find(&"ring_of_evasion")
	if evasion == null or evasion.magic == null:
		_fail("D6b: ring_of_evasion is missing magic")
	else:
		_expect(evasion.magic.evasion, true, "ring of evasion effect")

	var turning := ItemDatabase.find(&"ring_of_spell_turning")
	if turning == null or turning.magic == null:
		_fail("D6b: ring_of_spell_turning is missing magic")
	else:
		_expect(turning.magic.spell_save_advantage, true, "spell turning save advantage")
		_expect(turning.magic.spell_turning, true, "spell turning reflection flag")

	var inventory := Inventory.new()
	inventory.setup([], 0, 9_000_000)
	for item_id in [
		&"arrow_catching_shield", &"shield_of_missile_attraction",
		&"spellguard_shield", &"ring_of_evasion", &"ring_of_spell_turning",
	]:
		inventory.add_item(item_id, "", 1)
	var fighter := _fighter_context()

	var arrow_equipment := EquipmentState.new()
	var arrow_uid := _uid_of(inventory, &"arrow_catching_shield")
	arrow_equipment.equip(
		inventory.find_uid(arrow_uid), ItemTypes.Slot.OFF_HAND, inventory, fighter
	)
	_expect(
		arrow_equipment.attune(inventory.find_uid(arrow_uid), inventory),
		true,
		"arrow shield attuned"
	)
	_expect(arrow_equipment.ranged_ac_bonus(inventory), 2, "ranged AC bonus applies")

	var missile_equipment := EquipmentState.new()
	var missile_uid := _uid_of(inventory, &"shield_of_missile_attraction")
	missile_equipment.equip(
		inventory.find_uid(missile_uid), ItemTypes.Slot.OFF_HAND, inventory, fighter
	)
	_expect(
		missile_equipment.attune(inventory.find_uid(missile_uid), inventory),
		true,
		"missile shield attuned"
	)
	_expect(
		missile_equipment.has_ranged_damage_resistance(inventory),
		true,
		"ranged damage resistance applies"
	)

	var spellguard_equipment := EquipmentState.new()
	var spellguard_uid := _uid_of(inventory, &"spellguard_shield")
	spellguard_equipment.equip(
		inventory.find_uid(spellguard_uid), ItemTypes.Slot.OFF_HAND, inventory, fighter
	)
	_expect(
		spellguard_equipment.attune(inventory.find_uid(spellguard_uid), inventory),
		true,
		"spellguard shield attuned"
	)
	_expect(
		spellguard_equipment.has_spell_save_advantage(inventory),
		true,
		"spell save advantage applies"
	)

	var evasion_equipment := EquipmentState.new()
	var evasion_uid := _uid_of(inventory, &"ring_of_evasion")
	evasion_equipment.equip(
		inventory.find_uid(evasion_uid), ItemTypes.Slot.RING_1, inventory, fighter
	)
	_expect(
		evasion_equipment.attune(inventory.find_uid(evasion_uid), inventory),
		true,
		"ring of evasion attuned"
	)
	_expect(evasion_equipment.has_evasion(inventory), true, "evasion applies")

	var turning_equipment := EquipmentState.new()
	var turning_uid := _uid_of(inventory, &"ring_of_spell_turning")
	turning_equipment.equip(
		inventory.find_uid(turning_uid), ItemTypes.Slot.RING_1, inventory, fighter
	)
	_expect(
		turning_equipment.attune(inventory.find_uid(turning_uid), inventory),
		true,
		"ring of spell turning attuned"
	)
	_expect(turning_equipment.has_spell_turning(inventory), true, "spell turning applies")


## D8: regeneration data and the animated shield action.
func _smoke_regeneration_and_shield() -> void:
	var regen := ItemDatabase.find(&"ring_of_regeneration")
	if regen == null or regen.magic == null:
		_fail("D8: ring_of_regeneration is missing magic")
	else:
		_expect(regen.magic.regeneration_dice, "1d6", "ring regeneration dice")
		_expect(regen.magic.regeneration_interval_sec, 60.0, "ring regeneration interval")

	var animated := ItemDatabase.find(&"animated_shield")
	if animated == null or animated.use == null:
		_fail("D8: animated_shield is missing use")
	else:
		_expect(animated.use.effects.size(), 1, "animated shield has one effect")
		if animated.use.effects.size() == 1:
			_expect(
				StringName(str(animated.use.effects[0].get("type", ""))),
				&"animated_shield",
				"animated shield effect type"
			)

	var dancing := ItemDatabase.find(&"dancing_sword")
	if dancing == null or dancing.summon == null or dancing.use == null:
		_fail("D8: dancing_sword is missing summon or use")
	else:
		_expect(dancing.use.charges_cost, 1, "dancing sword cost")
		_expect(dancing.summon.stat_int(&"max_hp", 0), 17, "dancing sword HP")
		_expect(dancing.summon.stat_int(&"armor_class", 0), 17, "dancing sword AC")
		_expect(dancing.summon.stat_int(&"fly_speed_ft", 0), 30, "dancing sword fly speed")

	var inventory := Inventory.new()
	inventory.setup([], 0, 9_000_000)
	inventory.add_item(&"ring_of_regeneration", "", 1)
	var equipment := EquipmentState.new()
	var fighter := _fighter_context()
	var regen_uid := _uid_of(inventory, &"ring_of_regeneration")
	equipment.equip(
		inventory.find_uid(regen_uid), ItemTypes.Slot.RING_1, inventory, fighter
	)
	_expect(equipment.attune(inventory.find_uid(regen_uid), inventory), true, "regen ring attuned")
	_expect(equipment.regeneration_dice(inventory), "1d6", "regen dice applies")
	_expect(equipment.regeneration_interval_sec(inventory), 60.0, "regen interval applies")


## D9a: active skill bonuses, advantage and the death-saving-throw floor.
func _smoke_skills_and_death() -> void:
	var boots := ItemDatabase.find(&"boots_of_elvenkind")
	if boots == null or boots.magic == null:
		_fail("D9a: boots_of_elvenkind is missing magic")
	else:
		_expect(
			&"stealth" in boots.magic.skill_advantages,
			true,
			"boots of elvenkind grant stealth advantage"
		)
		_expect(boots.magic.requires_attunement, false, "boots of elvenkind need no attunement")
		_expect(
			boots.description.contains("Механика пока не реализована"),
			false,
			"boots of elvenkind no longer claim to lack mechanics"
		)

	var gloves := ItemDatabase.find(&"gloves_of_thievery")
	if gloves == null or gloves.magic == null:
		_fail("D9a: gloves_of_thievery is missing magic")
	else:
		_expect(
			int(gloves.magic.skill_bonuses.get(&"sleight_of_hand", 0)),
			5,
			"gloves of thievery add +5 to sleight of hand"
		)

	var periapt := ItemDatabase.find(&"periapt_of_wound_closure")
	if periapt == null or periapt.magic == null:
		_fail("D9a: periapt_of_wound_closure is missing magic")
	else:
		_expect(periapt.magic.death_save_floor, 10, "periapt death save floor")
		_expect(periapt.magic.requires_attunement, true, "periapt requires attunement")

	var inventory := Inventory.new()
	inventory.setup([], 0, 9_000_000)
	inventory.add_item(&"boots_of_elvenkind", "", 1)
	inventory.add_item(&"gloves_of_thievery", "", 1)
	inventory.add_item(&"periapt_of_wound_closure", "", 1)
	var equipment := EquipmentState.new()
	var fighter := _fighter_context()
	var boots_uid := _uid_of(inventory, &"boots_of_elvenkind")
	var gloves_uid := _uid_of(inventory, &"gloves_of_thievery")
	var periapt_uid := _uid_of(inventory, &"periapt_of_wound_closure")
	equipment.equip(inventory.find_uid(boots_uid), ItemTypes.Slot.BOOTS, inventory, fighter)
	equipment.equip(inventory.find_uid(gloves_uid), ItemTypes.Slot.GLOVES, inventory, fighter)
	equipment.equip(
		inventory.find_uid(periapt_uid), ItemTypes.Slot.NECKLACE, inventory, fighter
	)
	_expect(
		equipment.attune(inventory.find_uid(periapt_uid), inventory),
		true,
		"periapt attuned"
	)
	_expect(equipment.skill_bonus(&"sleight_of_hand", inventory), 5, "equipment skill bonus")
	_expect(
		equipment.has_skill_advantage(&"stealth", inventory),
		true,
		"equipment stealth advantage"
	)
	_expect(equipment.death_save_floor(inventory), 10, "equipment death save floor")


## D9b: rope, decanter, immovable rod and wand of secrets data.
func _smoke_physical_item_objects() -> void:
	var rope := ItemDatabase.find(&"rope_of_climbing")
	if rope == null or rope.use == null or rope.use.effects.is_empty():
		_fail("D9b: rope_of_climbing is missing use")
	else:
		var rope_effect := rope.use.effects[0]
		_expect(
			StringName(str(rope_effect.get("type", ""))),
			&"climb",
			"rope of climbing effect type"
		)
		_expect(bool(rope_effect.get("equal_speed", false)), true, "rope climb equals speed")
		_expect(rope.use.consumes, false, "rope is not consumed")
		_expect(
			rope.description.contains("Механика пока не реализована"),
			false,
			"rope of climbing no longer claims to lack mechanics"
		)

	var decanter := ItemDatabase.find(&"decanter_of_endless_water")
	if decanter == null or decanter.use == null or decanter.use.effects.is_empty():
		_fail("D9b: decanter_of_endless_water is missing use")
	else:
		_expect(
			StringName(str(decanter.use.effects[0].get("type", ""))),
			&"create_water",
			"decanter effect type"
		)
		_expect(decanter.use.consumes, false, "decanter is not consumed")

	var rod := ItemDatabase.find(&"immovable_rod")
	if rod == null or rod.use == null or rod.use.effects.is_empty():
		_fail("D9b: immovable_rod is missing use")
	else:
		_expect(
			StringName(str(rod.use.effects[0].get("type", ""))),
			&"immovable_rod",
			"immovable rod effect type"
		)
		_expect(rod.use.consumes, false, "immovable rod is not consumed")

	var wand := ItemDatabase.find(&"wand_of_secrets")
	if wand == null or wand.use == null or wand.use.effects.is_empty():
		_fail("D9b: wand_of_secrets is missing use")
	else:
		_expect(
			StringName(str(wand.use.effects[0].get("type", ""))),
			&"detect_secret",
			"wand of secrets effect type"
		)
		_expect(wand.use.charges_cost, 1, "wand of secrets spends a charge")
		_expect(
			wand.magic.charges_max if wand.magic != null else 0,
			3,
			"wand of secrets charges"
		)

	# D9b2: food and messages are now modelled.
	var bead := ItemDatabase.find(&"bead_of_nourishment")
	if bead == null or bead.use == null or bead.use.effects.is_empty():
		_fail("D9b2: bead_of_nourishment is missing use")
	else:
		_expect(
			StringName(str(bead.use.effects[0].get("type", ""))),
			&"nourish",
			"bead of nourishment effect type"
		)
		_expect(bead.use.consumes, true, "bead of nourishment is consumed")
	var stones := ItemDatabase.find(&"sending_stones")
	if stones == null or stones.use == null:
		_fail("D9b2: sending_stones is missing use")
	else:
		_expect(stones.use.consumes, false, "sending stones are not consumed")
		_expect(
			stones.magic.charges_max if stones.magic != null else 0,
			1,
			"sending stones have a daily charge"
		)
	var rations := ItemDatabase.find(&"rations")
	if rations == null or rations.use == null or rations.use.effects.is_empty():
		_fail("D9b2: rations are missing use")
	else:
		_expect(
			StringName(str(rations.use.effects[0].get("type", ""))),
			&"nourish",
			"rations effect type"
		)


## D9c: perception and divination data.
func _smoke_perception_items() -> void:
	var lantern := ItemDatabase.find(&"lantern_of_revealing")
	if lantern == null or lantern.use == null or lantern.use.effects.is_empty():
		_fail("D9c: lantern_of_revealing is missing use")
	else:
		_expect(
			StringName(str(lantern.use.effects[0].get("type", ""))),
			&"reveal_invisible",
			"lantern effect type"
		)
		_expect(int(lantern.use.effects[0].get("range_ft", 0)), 30, "lantern range")

	var xray := ItemDatabase.find(&"ring_of_x_ray_vision")
	if xray == null or xray.use == null or xray.use.effects.is_empty():
		_fail("D9c: ring_of_x_ray_vision is missing use")
	else:
		_expect(
			StringName(str(xray.use.effects[0].get("type", ""))),
			&"x_ray_vision",
			"x-ray ring effect type"
		)
		_expect(bool(xray.magic.requires_attunement), true, "x-ray ring needs attunement")

	var clairvoyance := ItemDatabase.find(&"potion_of_clairvoyance")
	if clairvoyance == null or clairvoyance.use == null or clairvoyance.use.effects.is_empty():
		_fail("D9c: potion_of_clairvoyance is missing use")
	else:
		_expect(
			StringName(str(clairvoyance.use.effects[0].get("type", ""))),
			&"clairvoyance",
			"clairvoyance potion effect type"
		)
		_expect(clairvoyance.use.consumes, true, "clairvoyance potion is consumed")

	for blocked_id in [
		&"ring_of_mind_shielding",
		&"amulet_of_proof_against_detection_and_location",
	]:
		var blocked := ItemDatabase.find(StringName(str(blocked_id)))
		if blocked == null or blocked.magic == null:
			_fail("D9c: %s is missing magic" % blocked_id)
			continue
		_expect(blocked.magic.divination_blocked, true, "%s blocks divination" % blocked_id)
		_expect(
			blocked.description.contains("Механика пока не реализована"),
			false,
			"%s no longer claims to lack mechanics" % blocked_id
		)

	# D9c2: languages and disguise.
	var helm := ItemDatabase.find(&"helm_of_comprehending_languages")
	if helm == null or helm.magic == null:
		_fail("D9c2: helm_of_comprehending_languages is missing magic")
	else:
		_expect(helm.magic.comprehend_languages, true, "helm understands languages")
		_expect(
			helm.description.contains("Механика пока не реализована"),
			false,
			"helm no longer claims to lack mechanics"
		)
	var hat := ItemDatabase.find(&"hat_of_disguise")
	if hat == null or hat.magic == null:
		_fail("D9c2: hat_of_disguise is missing magic")
	else:
		_expect(hat.magic.disguise_self, true, "hat hides the wearer's name")
		_expect(hat.magic.requires_attunement, true, "hat needs attunement")

	var language_dialogue := DialogueCatalog.find(&"elven_wanderer")
	_expect(language_dialogue != null, true, "D9c2: elven wanderer dialogue exists")
	if language_dialogue != null:
		_expect(language_dialogue.language, &"elvish", "elven wanderer speaks elvish")
	var elder_dialogue := DialogueCatalog.find(&"elder")
	if elder_dialogue != null:
		_expect(elder_dialogue.language, &"", "the elder speaks common")


## D10a: spell-attack wands and data-powered artifacts.
func _smoke_artifacts() -> void:
	for tier in [1, 2, 3]:
		var wand := ItemDatabase.find(StringName("wand_of_the_war_mage_plus_%d" % tier))
		if wand == null or wand.magic == null:
			_fail("D10a: wand +%d is missing magic" % tier)
			continue
		var bonus := 0
		for entry in wand.magic.bonuses:
			if entry != null and entry.stat == &"spell_attack":
				bonus = entry.value
		_expect(bonus, tier, "wand +%d spell attack bonus" % tier)

	var stars := ItemDatabase.find(&"ring_of_shooting_stars")
	if stars == null or stars.use == null or stars.use.effects.is_empty():
		_fail("D10a: ring_of_shooting_stars is missing use")
	else:
		_expect(int(stars.use.charges_cost), 2, "shooting stars costs two charges")
		_expect(
			StringName(str(stars.use.effects[0].get("type", ""))),
			&"damage",
			"shooting stars effect type"
		)

	var elemental := ItemDatabase.find(&"ring_of_elemental_command")
	if elemental == null or elemental.magic == null:
		_fail("D10a: ring_of_elemental_command is missing magic")
	else:
		_expect(&"fire" in elemental.magic.resistances, true, "elemental ring resists fire")

	var wishes := ItemDatabase.find(&"ring_of_three_wishes")
	if wishes == null or wishes.random_effect == null or wishes.magic == null:
		_fail("D10a: ring_of_three_wishes is missing a random table")
	else:
		_expect(wishes.magic.charges_max, 3, "three wishes have three charges")
		_expect(wishes.random_effect.entries.size(), 4, "three wishes have four outcomes")

	var staff := ItemDatabase.find(&"staff_of_swarming_insects")
	if staff == null or staff.summon == null:
		_fail("D10a: staff_of_swarming_insects is missing summon")
	else:
		_expect(staff.summon.spawn_count, 2, "staff summons two insects")
		_expect(staff.use.charges_cost if staff.use != null else 0, 4, "staff costs four charges")

	var orb := ItemDatabase.find(&"dragon_orb")
	if orb == null or orb.summon == null:
		_fail("D10a: dragon_orb is missing summon")
	else:
		_expect(orb.summon.max_active, 1, "dragon orb keeps one dragon")

	var deck := ItemDatabase.find(&"mysterious_deck")
	if deck == null or deck.random_effect == null:
		_fail("D10a: mysterious_deck is missing a random table")
	else:
		_expect(deck.random_effect.entries.size(), 20, "deck has twenty cards")

	# D10b: remaining artifacts now have executable mechanics.
	var storing := ItemDatabase.find(&"ring_of_spell_storing")
	if storing == null or storing.use == null or storing.magic == null:
		_fail("D10b: ring_of_spell_storing is missing use or magic")
	else:
		_expect(storing.magic.charges_max, 5, "spell storing ring holds five levels")
		_expect(
			StringName(str(storing.use.effects[0].get("type", ""))),
			&"spell_storing",
			"spell storing ring effect type"
		)

	var telekinesis := ItemDatabase.find(&"ring_of_telekinesis")
	if telekinesis == null or telekinesis.use == null:
		_fail("D10b: ring_of_telekinesis is missing use")
	else:
		_expect(telekinesis.use.target, ItemTypes.UseTarget.CREATURE, "telekinesis targets a creature")
		_expect(
			StringName(str(telekinesis.use.effects[0].get("type", ""))),
			&"telekinesis",
			"telekinesis effect type"
		)

	var security := ItemDatabase.find(&"rod_of_security")
	if security == null or security.use == null or security.magic == null:
		_fail("D10b: rod_of_security is missing use or magic")
	else:
		_expect(
			StringName(str(security.use.effects[0].get("type", ""))),
			&"shelter",
			"rod of security effect type"
		)
		_expect(security.magic.charges_max, 1, "rod of security has one charge")

	for talisman_id in [&"talisman_of_pure_good", &"talisman_of_ultimate_evil"]:
		var talisman := ItemDatabase.find(talisman_id)
		if talisman == null or talisman.use == null or talisman.magic == null:
			_fail("D10b: %s is missing use or magic" % talisman_id)
			continue
		_expect(
			StringName(str(talisman.use.effects[0].get("type", ""))),
			&"destroy",
			"%s destroy effect type" % talisman_id
		)
		var spell_bonus := 0
		for entry in talisman.magic.bonuses:
			if entry != null and entry.stat == &"spell_attack":
				spell_bonus = entry.value
		_expect(spell_bonus, 2, "%s spell attack bonus" % talisman_id)

	var sphere := ItemDatabase.find(&"sphere_of_annihilation")
	if sphere == null or sphere.use == null:
		_fail("D10b: sphere_of_annihilation is missing use")
	else:
		_expect(
			StringName(str(sphere.use.effects[0].get("type", ""))),
			&"annihilation_sphere",
			"sphere effect type"
		)

	var sphere_talisman := ItemDatabase.find(&"talisman_of_the_sphere")
	if sphere_talisman == null or sphere_talisman.magic == null:
		_fail("D10b: talisman_of_the_sphere is missing magic")
	else:
		_expect(
			sphere_talisman.magic.sphere_control_advantage,
			true,
			"talisman of the sphere grants control advantage"
		)


## The four data-only items left after the artifact batches.
func _smoke_remaining_items() -> void:
	var rod := ItemDatabase.find(&"rod_of_absorption")
	if rod == null or rod.magic == null or rod.use == null:
		_fail("remaining: rod_of_absorption is missing magic or use")
	else:
		_expect(rod.magic.absorption_capacity, 50, "absorption rod holds fifty levels")
		_expect(
			StringName(str(rod.use.effects[0].get("type", ""))),
			&"absorb_to_slot",
			"absorption rod conversion effect"
		)

	var oathbow := ItemDatabase.find(&"oathbow")
	if oathbow == null or oathbow.magic == null or oathbow.weapon == null:
		_fail("remaining: oathbow is missing magic or weapon")
	else:
		_expect(oathbow.magic.requires_attunement, true, "oathbow requires attunement")
		_expect(oathbow.weapon.ranged, true, "oathbow is ranged")

	var slaying := ItemDatabase.find(&"ammunition_of_slaying")
	if slaying == null or slaying.magic == null:
		_fail("remaining: ammunition_of_slaying is missing magic")
	else:
		_expect(slaying.magic.slaying_dice, "6d10", "slaying ammunition dice")
		_expect(&"dragon" in slaying.magic.slaying_vs, true, "slaying ammunition targets dragons")
		_expect(slaying.magic.slaying_save_dc, 17, "slaying ammunition save DC")

	var ethereal := ItemDatabase.find(&"plate_armor_of_etherealness")
	if ethereal == null or ethereal.magic == null or ethereal.use == null:
		_fail("remaining: plate_armor_of_etherealness is missing magic or use")
	else:
		_expect(
			StringName(str(ethereal.use.effects[0].get("type", ""))),
			&"etherealness",
			"ethereal plate effect type"
		)
		_expect(ethereal.magic.charges_max, 1, "ethereal plate has one charge")
		_expect(
			ethereal.magic.recharge,
			ItemTypes.Recharge.DAWN,
			"ethereal plate recharges at dawn"
		)


## Timed transformation data and the item-effect path used by potions.
func _smoke_transformations() -> void:
	var profile := TransformationCatalog.find(&"gaseous_form")
	if profile == null:
		_fail("transformation: gaseous_form is missing")
		return
	_expect(profile.can_attack, false, "transformation: gaseous cannot attack")
	_expect(profile.can_use_abilities, false, "transformation: gaseous cannot use abilities")
	_expect(profile.speed_ft, 10, "transformation: gaseous speed")
	_expect(profile.fly_speed_ft, 10, "transformation: gaseous flight")
	_expect(is_equal_approx(profile.visual_alpha, 0.35), true, "transformation: gaseous alpha")

	var enlarge := TransformationCatalog.find(&"enlarge")
	if enlarge == null:
		_fail("transformation: enlarge is missing")
	else:
		_expect(enlarge.size, &"large", "transformation: enlarge size")
		_expect(is_equal_approx(enlarge.scale, 1.25), true, "transformation: enlarge scale")
		_expect(enlarge.damage_bonus_dice, "1d4", "transformation: enlarge damage dice")
		_expect(enlarge.duration_sec, 600.0, "transformation: enlarge duration")
		_expect(enlarge.can_attack, true, "transformation: enlarge keeps attacks")

	var reduce := TransformationCatalog.find(&"reduce")
	if reduce == null:
		_fail("transformation: reduce is missing")
	else:
		_expect(reduce.size, &"small", "transformation: reduce size")
		_expect(is_equal_approx(reduce.scale, 0.75), true, "transformation: reduce scale")
		_expect(reduce.damage_bonus_dice, "-1d4", "transformation: reduce damage dice")
		_expect(reduce.duration_sec, 3600.0, "transformation: reduce duration")

	var growth := ItemDatabase.find(&"potion_of_growth")
	_expect(growth != null and growth.use != null, true, "transformation: growth potion is usable")
	var diminution := ItemDatabase.find(&"potion_of_diminution")
	_expect(
		diminution != null and diminution.use != null,
		true,
		"transformation: diminution potion exists and is usable"
	)

	var polymorph := TransformationCatalog.find(&"polymorph")
	if polymorph == null:
		_fail("transformation: polymorph is missing")
	else:
		_expect(polymorph.polymorph, true, "transformation: polymorph is a statblock replacement")
		_expect(polymorph.can_use_abilities, false, "transformation: polymorph blocks abilities")
		_expect(polymorph.can_attack, true, "transformation: polymorph keeps attacks")

	var beasts := BeastCatalog.load_all()
	_expect(beasts.size(), 4, "transformation: beast catalog size")
	var wolf := BeastCatalog.find(&"wolf")
	if wolf == null:
		_fail("transformation: wolf is missing")
	else:
		_expect(wolf.max_hp, 11, "transformation: wolf HP")
		_expect(wolf.armor_class, 12, "transformation: wolf AC")
		_expect(wolf.damage_dice, "1d6", "transformation: wolf damage dice")

	var wand := ItemDatabase.find(&"wand_of_polymorph")
	_expect(wand != null and wand.use != null, true, "transformation: wand of polymorph is usable")
	if wand != null and wand.magic != null:
		_expect(wand.magic.charges_max, 7, "transformation: wand charges")
	var scroll := ItemDatabase.find(&"spell_scroll_polymorph")
	_expect(scroll != null and scroll.use != null, true, "transformation: polymorph scroll exists")

	var polymorphed := Creature.new()
	polymorphed.max_hp = 20
	polymorphed.armor_class = 15
	polymorphed.speed_ft = 30
	get_root().add_child(polymorphed)
	polymorphed.current_hp = 20
	if polymorph != null:
		var applied_poly := TransformationService.apply(polymorphed, polymorph, 60.0, &"wolf")
		_expect(bool(applied_poly.get("ok", false)), true, "transformation: polymorph applies")
		_expect(polymorphed.transform_beast, &"wolf", "transformation: beast id stored")
		_expect(polymorphed.max_hp, 11, "transformation: polymorph replaces HP")
		_expect(polymorphed.armor_class, 12, "transformation: polymorph replaces AC")
		_expect(polymorphed.speed_ft, 40, "transformation: polymorph replaces speed")
		TransformationService.remove(polymorphed)
		_expect(polymorphed.max_hp, 20, "transformation: polymorph restores HP")
		_expect(polymorphed.armor_class, 15, "transformation: polymorph restores AC")
		_expect(polymorphed.speed_ft, 30, "transformation: polymorph restores speed")
		_expect(polymorphed.transform_beast, &"", "transformation: polymorph clears beast id")
	polymorphed.free()

	var target := Creature.new()
	get_root().add_child(target)
	var result := TransformationService.apply(target, profile)
	_expect(bool(result.get("ok", false)), true, "transformation: apply resolves")
	_expect(target.transform_id, &"gaseous_form", "transformation: id applied")
	_expect(target.is_transformed(), true, "transformation: active")
	_expect(target.transform_time, 3600.0, "transformation: duration applied")
	TransformationService.remove(target)
	_expect(target.is_transformed(), false, "transformation: removed")
	target.free()

	var fragile := Creature.new()
	fragile.max_hp = 10
	get_root().add_child(fragile)
	fragile.current_hp = 10
	var original_end_on_damage := profile.end_on_damage
	profile.end_on_damage = true
	TransformationService.apply(fragile, profile)
	fragile.receive_damage(1)
	_expect(fragile.is_transformed(), false, "transformation: damage ends the form")
	_expect(fragile.is_alive, true, "transformation: damage does not kill the test subject")
	profile.end_on_damage = original_end_on_damage
	fragile.free()

	var user := Creature.new()
	var subject := Creature.new()
	get_root().add_child(user)
	get_root().add_child(subject)
	var rng := RandomNumberGenerator.new()
	rng.seed = 31
	var effect_result := ItemEffectResolver.apply_effects(
		"Зелье",
		[{ "type": "transform", "transform": "gaseous_form", "duration": 30.0 }],
		user,
		subject,
		rng
	)
	_expect(bool(effect_result.get("ok", false)), true, "transformation: item effect resolves")
	_expect(subject.is_transformed(), true, "transformation: item effect applies")
	_expect(subject.transform_time, 30.0, "transformation: item duration override")
	subject.free()
	user.free()


## Timed Strength override used by Potions of Giant Strength.
func _smoke_strength_override() -> void:
	var target := Creature.new()
	target.apply_strength_override(21, 60.0)
	_expect(target.strength_override(), 21, "strength override applied")
	target.clear_strength_override()
	_expect(target.strength_override(), 0, "strength override cleared")
	target.free()

	var user := Creature.new()
	var subject := Creature.new()
	var rng := RandomNumberGenerator.new()
	rng.seed = 29
	var result := ItemEffectResolver.apply_effects(
		"Тест",
		[{ "type": "strength_override", "value": 25, "duration": 60.0 }],
		user,
		subject,
		rng
	)
	_expect(bool(result.get("ok", false)), true, "strength override effect resolves")
	_expect(subject.strength_override(), 25, "strength override effect applies")

	subject.free()
	user.free()


## Rest timer and attunement queue without a full scene.
func _smoke_rest_controller() -> void:
	var rest := RestController.new()
	var now := 1000
	_expect(rest.start(RestController.State.SHORT, now), true, "rest short starts")
	_expect(rest.is_resting(), true, "rest is running")
	_expect(rest.remaining_ms(now + 1000), 59000, "rest remaining ms")
	_expect(
		rest.tick(now + 59000),
		RestController.State.NONE,
		"rest still running"
	)
	_expect(
		rest.tick(now + 60000),
		RestController.State.SHORT,
		"rest short completes"
	)
	_expect(rest.is_resting(), false, "rest cleared after completion")

	_expect(rest.start(RestController.State.LONG, now), true, "rest long starts")
	rest.ends_at_ms = now
	_expect(
		rest.tick(now),
		RestController.State.LONG,
		"rest long completes"
	)
	_expect(rest.long_rest_used, true, "rest long marks used")
	_expect(
		rest.start(RestController.State.LONG, now),
		false,
		"rest long cannot repeat"
	)

	var queued := RestController.new()
	queued.start(RestController.State.SHORT, now)
	queued.queue_attunement(7)
	var payload := queued.to_payload(now)
	_expect(payload["state"], RestController.State.SHORT, "rest payload state")
	var mirror := RestController.new()
	mirror.apply_payload(payload, now)
	_expect(mirror.state, RestController.State.SHORT, "rest payload apply state")
	_expect(mirror.pending_attunements, [7], "rest payload pending attunement")
	_expect(
		mirror.remaining_ms(now + 1000),
		59000,
		"rest payload remaining"
	)

	queued.cancel()
	_expect(queued.is_resting(), false, "rest cancel clears state")
	_expect(queued.pending_attunements.is_empty(), true, "rest cancel clears pending")


## Weight, value formatting and loot rolls.
func _smoke_weight_and_loot() -> void:
	var inventory := Inventory.new()
	inventory.setup([], 0)
	inventory.add_item(&"chain_mail", "", 1)
	inventory.add_item(&"potion_of_healing", "", 2)
	_expect(inventory.total_weight(), 56.0, "inventory total weight")
	_expect(inventory.total_value_cp(), 17500, "inventory total value")
	_expect(ItemFormat.money(17500), "17 500 динаров", "format thousands")
	_expect(ItemFormat.money(1234), "1 234 динара", "format plural few")
	_expect(ItemFormat.money(0), "0 динаров", "format zero")
	_expect(ItemFormat.money(21), "21 динар", "format singular")
	_expect(ItemFormat.money(1000011), "1 000 011 динаров", "format teens")
	_expect(ItemFormat.weight(56.0), "56.0 lb", "format weight")
	_expect(ItemFormat.weight(0.0), "—", "format zero weight")

	var containers := Inventory.new()
	containers.setup([], 0)
	containers.add_item(&"backpack", "", 1)
	_expect(containers.container_bonus(), 10, "container slot bonus")
	containers.set_capacity(Inventory.MAX_SLOTS + containers.container_bonus())
	_expect(containers.capacity, 50, "container capacity")

	var rng := RandomNumberGenerator.new()
	rng.seed = 1
	var drop := LootTable.roll([
		{"id": "potion_of_healing", "weight": 1, "min": 2, "max": 2},
	], rng)
	_expect(drop.get("id"), &"potion_of_healing", "loot table id")
	_expect(drop.get("quantity"), 2, "loot table quantity")
	_expect(
		LootTable.roll([], rng).is_empty(),
		true,
		"loot table empty entries"
	)


## Crafting recipes reference real items and tools.
func _smoke_crafting() -> void:
	var recipes := CraftingCatalog.load_all()
	print("recipes: %d" % recipes.size())
	if recipes.is_empty():
		_fail("crafting catalog is empty")
	for recipe in recipes:
		var output := StringName(str(recipe.get("output", "")))
		_expect(ItemDatabase.has(output), true, "recipe output %s" % output)
		var tool := StringName(str(recipe.get("tool", "")))
		if tool != &"":
			_expect(ItemDatabase.has(tool), true, "recipe tool %s" % tool)
		for raw in recipe.get("inputs", []):
			if raw is Dictionary:
				var input_id := StringName(str(raw.get("id", "")))
				_expect(ItemDatabase.has(input_id), true, "recipe input %s" % input_id)
	_expect(
		Inventory.new().can_add_item(&"arrow", 1),
		true,
		"inventory can_add empty"
	)


## Merchant price rules.
func _smoke_merchant() -> void:
	var potion := ItemDatabase.find(&"potion_of_healing")
	_expect(ItemFormat.buy_price(potion), 5000, "merchant buy price")
	_expect(ItemFormat.sell_price(potion), 2500, "merchant sell price")
	_expect(ItemFormat.sell_price(ItemDatabase.find(&"torch")), 1, "cheap items sell for a dinar")
	# The wallet label listens to `changed`; a solo host gets no inventory RPC.
	var wallet := Inventory.new()
	var shown: Array[int] = []
	wallet.changed.connect(func() -> void: shown.append(wallet.balance_cp))
	wallet.balance_cp += 2500
	wallet.balance_cp -= 1000
	_expect(shown, [2500, 1500] as Array[int], "wallet change notifies the UI")


## Inventory + equipment snapshot round-trip.
func _smoke_persistence() -> void:
	var inventory := Inventory.new()
	inventory.setup([], 0, 5_000_000)
	inventory.balance_cp = 1234
	inventory.add_item(&"longsword", "", 1)
	var equipment := EquipmentState.new()
	var sword_uid := _uid_of(inventory, &"longsword")
	_expect(
		bool(equipment.equip(
			inventory.find_uid(sword_uid), ItemTypes.Slot.MAIN_HAND,
			inventory, _fighter_context()
		)["ok"]),
		true,
		"persistence equip"
	)
	var path := "user://test_inventory_%d.json" % Time.get_ticks_msec()
	_expect(
		InventoryPersistence.save(path, "test", inventory, equipment),
		true,
		"persistence save"
	)
	var restored := Inventory.new()
	var restored_equipment := EquipmentState.new()
	_expect(
		InventoryPersistence.load(path, restored, restored_equipment),
		true,
		"persistence load"
	)
	_expect(restored.balance_cp, 1234, "persistence balance")
	_expect(restored.get_item_count(&"longsword"), 1, "persistence item")
	_expect(
		restored_equipment.equipped_def_id(ItemTypes.Slot.MAIN_HAND, restored),
		&"longsword",
		"persistence equipment"
	)
	InventoryPersistence.clear(path)


## Ability resources, the runtime component and the character -> ability filter.
func _smoke_abilities() -> void:
	var fighter_abilities := AbilityCatalog.for_character({"class": "fighter", "level": 1})
	_expect(fighter_abilities.size(), 1, "fighter level 1 ability count")
	if not fighter_abilities.is_empty():
		_expect(fighter_abilities[0].id, &"second_wind", "fighter gets Second Wind")

	var fighter_level_2 := AbilityCatalog.for_character({"class": "fighter", "level": 2})
	_expect(fighter_level_2.size(), 2, "fighter level 2 ability count")
	if fighter_level_2.size() == 2:
		_expect(fighter_level_2[0].id, &"second_wind", "fighter level 2 first ability")
		_expect(fighter_level_2[1].id, &"action_surge", "fighter level 2 second ability")

	var barbarian_abilities := AbilityCatalog.for_character({"class": "barbarian", "level": 1})
	_expect(barbarian_abilities.size(), 1, "barbarian level 1 ability count")
	if not barbarian_abilities.is_empty():
		_expect(barbarian_abilities[0].id, &"rage", "barbarian gets Rage")

	var wizard_abilities := AbilityCatalog.for_character({"class": "wizard", "level": 1})
	_expect(wizard_abilities.size(), 9, "wizard gets nine spells at level 1")
	if not wizard_abilities.is_empty():
		_expect(wizard_abilities[0].id, &"fire_bolt", "wizard ability is Fire Bolt")
		_expect(wizard_abilities[0].at_will, true, "fire bolt is at will")
	var warlock_abilities := AbilityCatalog.for_character({"class": "warlock", "level": 1})
	_expect(warlock_abilities.size(), 4, "warlock gets four cantrips")
	if not warlock_abilities.is_empty():
		_expect(warlock_abilities[0].id, &"eldritch_blast", "warlock ability is Eldritch Blast")
	var sorcerer_abilities := AbilityCatalog.for_character({"class": "sorcerer", "level": 1})
	_expect(sorcerer_abilities.size(), 7, "sorcerer gets seven spells at level 1")
	if not sorcerer_abilities.is_empty():
		_expect(sorcerer_abilities[0].id, &"magic_missile", "sorcerer ability is Magic Missile")
		_expect(sorcerer_abilities[0].spell_slot_level, 1, "magic missile spends a slot")

	# At-will spells never decrement their charge; slot spells consume a slot.
	var wizard_component := AbilityComponent.new()
	wizard_component.setup(wizard_abilities, 1, [], {"intelligence": 3})
	var fire_bolt_cast := wizard_component.try_activate(&"fire_bolt")
	_expect(fire_bolt_cast.get("ok", false), true, "fire bolt activates")
	_expect(wizard_component.uses_left(&"fire_bolt"), 1, "at-will spell keeps its use")
	var sorcerer_component := AbilityComponent.new()
	sorcerer_component.setup(sorcerer_abilities, 1, [2], {"charisma": 3})
	var missile_cast := sorcerer_component.try_activate(&"magic_missile")
	_expect(missile_cast.get("ok", false), true, "magic missile activates")
	_expect(missile_cast.get("slot_level", 0), 1, "magic missile spends level 1")
	_expect(sorcerer_component.spell_slot_count(1), 1, "magic missile consumes one slot")
	wizard_component.free()
	sorcerer_component.free()

	var paladin_level_1 := AbilityCatalog.for_character({"class": "paladin", "level": 1})
	_expect(paladin_level_1.size(), 1, "paladin gets Cure Wounds at level 1")
	if not paladin_level_1.is_empty():
		_expect(paladin_level_1[0].id, &"cure_wounds", "paladin level 1 spell is Cure Wounds")
	var paladin_abilities := AbilityCatalog.for_character({"class": "paladin", "level": 2})
	_expect(paladin_abilities.size(), 2, "paladin level 2 ability count")
	if paladin_abilities.size() == 2:
		_expect(paladin_abilities[0].id, &"paladins_smite", "paladin gets Smite")
		_expect(paladin_abilities[1].id, &"cure_wounds", "paladin keeps Cure Wounds")
	var paladin_level_3 := AbilityCatalog.for_character({"class": "paladin", "level": 3})
	_expect(paladin_level_3.size(), 3, "paladin level 3 ability count")
	if paladin_level_3.size() == 3:
		_expect(paladin_level_3[0].id, &"paladins_smite", "paladin level 3 keeps Smite")
		_expect(paladin_level_3[1].id, &"abjure_foes", "paladin gets Abjure Foes")
		_expect(paladin_level_3[2].id, &"cure_wounds", "paladin level 3 keeps Cure Wounds")

	var cleric_level_1 := AbilityCatalog.for_character({"class": "cleric", "level": 1})
	_expect(cleric_level_1.size(), 7, "cleric gets seven spells at level 1")
	if not cleric_level_1.is_empty():
		_expect(cleric_level_1[0].id, &"guiding_bolt", "cleric level 1 first spell is Guiding Bolt")
	var cleric_abilities := AbilityCatalog.for_character({"class": "cleric", "level": 2})
	_expect(cleric_abilities.size(), 9, "cleric level 2 ability count")
	if cleric_abilities.size() == 9:
		_expect(cleric_abilities[0].id, &"divine_spark", "cleric first Channel Divinity option")
		_expect(cleric_abilities[1].id, &"turn_undead", "cleric second Channel Divinity option")
		_expect(cleric_abilities[2].id, &"guiding_bolt", "cleric keeps Guiding Bolt")

	var second_wind := AbilityCatalog.find(&"second_wind")
	var rage := AbilityCatalog.find(&"rage")
	var action_surge := AbilityCatalog.find(&"action_surge")
	var smite := AbilityCatalog.find(&"paladins_smite")
	var spark := AbilityCatalog.find(&"divine_spark")
	var turn_undead := AbilityCatalog.find(&"turn_undead")
	var abjure := AbilityCatalog.find(&"abjure_foes")
	if second_wind == null or rage == null or action_surge == null or smite == null \
			or spark == null or turn_undead == null or abjure == null:
		_fail("ability smoke: core abilities not found")
		return

	var component := AbilityComponent.new()
	component.setup(fighter_abilities, 5)
	_expect(component.uses_left(&"second_wind"), 2, "second wind starts with 2 uses")

	var first := component.try_activate(&"second_wind")
	_expect(first.get("ok", false), true, "second wind activates")
	var heal := int(first.get("heal", 0))
	if heal < 6 or heal > 15:
		_fail("second wind heal %d outside 1d10+5 (6..15)" % heal)
	_expect(component.uses_left(&"second_wind"), 1, "second wind uses one charge")
	_expect(component.cooldown_left(&"second_wind") > 0.0, true, "second wind starts cooldown")

	var blocked := component.try_activate(&"second_wind")
	_expect(blocked.get("ok", true), false, "second wind blocked by cooldown")
	_expect(blocked.get("reason", ""), AbilityComponent.REASON_COOLDOWN, "second wind cooldown reason")

	component._process(second_wind.cooldown + 0.1)
	var second := component.try_activate(&"second_wind")
	_expect(second.get("ok", false), true, "second wind activates after cooldown")
	_expect(component.uses_left(&"second_wind"), 0, "second wind is out of uses")
	component._process(second_wind.cooldown + 0.1)
	var empty := component.try_activate(&"second_wind")
	_expect(empty.get("reason", ""), AbilityComponent.REASON_NO_USES, "second wind no uses reason")

	# The client mirror must restore the same authoritative state.
	var state := component.state_payload()
	var mirror := AbilityComponent.new()
	mirror.setup(fighter_abilities, 5)
	mirror.apply_state(state)
	_expect(mirror.uses_left(&"second_wind"), 0, "ability state round-trip uses")

	var rage_component := AbilityComponent.new()
	rage_component.setup(barbarian_abilities, 1)
	var rage_result := rage_component.try_activate(&"rage")
	_expect(rage_result.get("ok", false), true, "rage activates")
	_expect(rage_component.is_buff_active(&"rage"), true, "rage buff active")
	_expect(rage_component.damage_bonus(), 2, "rage damage bonus")
	_expect(rage_component.incoming_damage_multiplier(), 0.5, "rage damage resistance")
	var already := rage_component.try_activate(&"rage")
	_expect(already.get("reason", ""), AbilityComponent.REASON_ALREADY_ACTIVE, "rage already active reason")
	rage_component._process(rage.duration + 0.1)
	_expect(rage_component.is_buff_active(&"rage"), false, "rage buff expires")
	_expect(rage_component.damage_bonus(), 0, "rage bonus removed after expiry")

	rage_component.reset_uses()
	_expect(rage_component.uses_left(&"rage"), 2, "respawn restores rage uses")

	var surge_component := AbilityComponent.new()
	surge_component.setup(fighter_level_2, 2)
	var surge := surge_component.try_activate(&"action_surge")
	_expect(surge.get("ok", false), true, "action surge activates")
	_expect(surge_component.uses_left(&"action_surge"), 0, "action surge uses its only charge")
	_expect(surge_component.has_extra_attack(), true, "action surge grants an extra attack")

	var surge_state := surge_component.state_payload()
	var surge_mirror := AbilityComponent.new()
	surge_mirror.setup(fighter_level_2, 2)
	surge_mirror.apply_state(surge_state)
	_expect(surge_mirror.extra_attacks_left(), 1, "extra attack state round-trip")

	_expect(surge_component.consume_extra_attack(), true, "extra attack is consumed once")
	_expect(surge_component.consume_extra_attack(), false, "extra attack cannot be consumed twice")
	var surge_again := surge_component.try_activate(&"action_surge")
	_expect(surge_again.get("reason", ""), AbilityComponent.REASON_NO_USES, "action surge is once per rest")

	var expiring := AbilityComponent.new()
	expiring.setup(fighter_level_2, 2)
	expiring.try_activate(&"action_surge")
	expiring._process(action_surge.charge_duration + 0.1)
	_expect(expiring.has_extra_attack(), false, "extra attack expires if unused")

	# Smite spends real spell slots and charges the next melee hit.
	var slots: Array[int] = [2]
	var smite_component := AbilityComponent.new()
	smite_component.setup(paladin_abilities, 2, slots)
	_expect(smite_component.uses_left(&"paladins_smite"), 2, "smite starts with two slots")
	_expect(smite_component.uses_capacity(&"paladins_smite"), 2, "smite capacity is two slots")

	var smite_result := smite_component.try_activate(&"paladins_smite")
	_expect(smite_result.get("ok", false), true, "smite activates")
	_expect(smite_component.spell_slot_count(1), 1, "smite spends one level-1 slot")
	_expect(smite_component.has_smite(), true, "smite charge is ready")
	_expect(smite_component.uses_left(&"paladins_smite"), 1, "smite draws uses from slots")

	var smite_state := smite_component.state_payload()
	var smite_mirror := AbilityComponent.new()
	smite_mirror.setup(paladin_abilities, 2, slots)
	smite_mirror.apply_state(smite_state)
	_expect(smite_mirror.spell_slot_count(1), 1, "spell slot state round-trip")
	_expect(smite_mirror.has_smite(), true, "smite charge state round-trip")

	var smite_hit := smite_component.consume_smite(false)
	_expect(smite_hit.get("ok", false), true, "smite charge is consumed")
	var smite_damage := int(smite_hit.get("damage", 0))
	if smite_damage < 2 or smite_damage > 16:
		_fail("smite damage %d outside 2d8 (2..16)" % smite_damage)
	_expect(smite_component.has_smite(), false, "smite charge is gone after the hit")

	smite_component._process(smite.cooldown + 0.1)
	var smite_second := smite_component.try_activate(&"paladins_smite")
	_expect(smite_second.get("ok", false), true, "smite activates with the second slot")
	smite_component.consume_smite(false)
	smite_component._process(smite.cooldown + 0.1)
	var smite_empty := smite_component.try_activate(&"paladins_smite")
	_expect(smite_empty.get("reason", ""), AbilityComponent.REASON_NO_USES, "smite needs a spell slot")
	smite_component.reset_uses()
	_expect(smite_component.spell_slot_count(1), 2, "respawn restores spell slots")

	# Upcasting: a level-2 slot adds one more damage die.
	var upcast_slots: Array[int] = [0, 1]
	var upcast := AbilityComponent.new()
	upcast.setup(paladin_abilities, 5, upcast_slots)
	upcast.try_activate(&"paladins_smite")
	_expect(upcast.spell_slot_count(2), 0, "upcast spends the level-2 slot")
	var upcast_hit := upcast.consume_smite(false)
	var upcast_damage := int(upcast_hit.get("damage", 0))
	if upcast_damage < 3 or upcast_damage > 24:
		_fail("upcast smite damage %d outside 3d8 (3..24)" % upcast_damage)

	component.free()
	mirror.free()
	rage_component.free()
	surge_component.free()
	expiring.free()
	surge_mirror.free()
	# Channel Divinity: Divine Spark rolls 1d8 + WIS and spends a charge.
	var spark_modifiers := {"wisdom": 3}
	var spark_component := AbilityComponent.new()
	spark_component.setup(cleric_abilities, 2, [], spark_modifiers)
	_expect(spark_component.uses_left(&"divine_spark"), 2, "cleric starts with two Channel Divinity uses")
	var spark_result := spark_component.try_activate(&"divine_spark")
	_expect(spark_result.get("ok", false), true, "divine spark activates")
	var spark_amount := int(spark_result.get("amount", 0))
	if spark_amount < 4 or spark_amount > 11:
		_fail("divine spark amount %d outside 1d8+3 (4..11)" % spark_amount)
	_expect(spark_component.uses_left(&"divine_spark"), 1, "divine spark spends a charge")
	_expect(spark_component.uses_left(&"turn_undead"), 1, "Channel Divinity charges are shared")
	_expect(spark_component.cooldown_left(&"divine_spark") > 0.0, true, "divine spark starts cooldown")
	var spark_blocked := spark_component.try_activate(&"divine_spark")
	_expect(spark_blocked.get("reason", ""), AbilityComponent.REASON_COOLDOWN, "divine spark cooldown reason")
	spark_component._process(spark.cooldown + 0.1)
	spark_component.try_activate(&"divine_spark")
	_expect(spark_component.uses_left(&"divine_spark"), 0, "divine spark uses both charges")
	spark_component._process(spark.cooldown + 0.1)
	var spark_empty := spark_component.try_activate(&"divine_spark")
	_expect(spark_empty.get("reason", ""), AbilityComponent.REASON_NO_USES, "divine spark needs a charge")
	spark_component.reset_uses()
	_expect(spark_component.uses_left(&"divine_spark"), 2, "respawn restores Channel Divinity")
	_expect(spark_component.uses_left(&"turn_undead"), 2, "respawn restores shared Channel Divinity")

	# Turn Undead shares the pool and reports its duration.
	var turn_component := AbilityComponent.new()
	turn_component.setup(cleric_abilities, 2, [], spark_modifiers)
	var turn_result := turn_component.try_activate(&"turn_undead")
	_expect(turn_result.get("ok", false), true, "turn undead activates")
	_expect(turn_result.get("duration", 0.0), turn_undead.turn_duration, "turn undead duration")
	_expect(turn_component.uses_left(&"divine_spark"), 1, "turn undead shares the pool")
	turn_component.free()

	var abjure_component := AbilityComponent.new()
	abjure_component.setup(paladin_level_3, 3, [3], {"charisma": 1})
	_expect(abjure_component.uses_left(&"abjure_foes"), 2, "abjure starts with two charges")
	var abjure_result := abjure_component.try_activate(&"abjure_foes")
	_expect(abjure_result.get("ok", false), true, "abjure foes activates")
	_expect(abjure_result.get("duration", 0.0), abjure.fear_duration, "abjure duration")
	_expect(abjure_component.uses_left(&"abjure_foes"), 1, "abjure spends a charge")
	abjure_component.free()

	smite_component.free()
	smite_mirror.free()
	upcast.free()
	spark_component.free()


# --- helpers ----------------------------------------------------------------

func _draft(class_id: StringName, background_id: StringName, species_id: StringName, named: String) -> CharacterDraft:
	var class_data := ClassRepository.find(class_id)
	var background := BackgroundRepository.find(background_id)
	var species := SpeciesRepository.find(species_id)
	if class_data == null or background == null or species == null:
		_fail("draft setup: missing %s / %s / %s" % [class_id, background_id, species_id])
		return null

	var draft := CharacterDraft.new()
	draft.character_name = named
	draft.class_data = class_data
	draft.background = background
	draft.species = species
	return draft


func _fighter_context() -> Dictionary:
	return {
		"weapon_training": [&"simple", &"martial"],
		"armor_training": [&"light", &"medium", &"heavy", &"shields"],
		"strength": 16,
		"class_id": &"fighter",
		"species_id": &"dwarf",
		"level": 5,
		"alignment": &"",
	}


func _uid_of(inventory: Inventory, item_id: StringName) -> int:
	var index := inventory.find_slot(item_id)
	return inventory.slots[index].uid if index >= 0 else 0


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s: expected %s, got %s" % [label, expected, actual])
