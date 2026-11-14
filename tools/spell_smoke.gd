extends Node
## Headless check of the spell data layer (D1 + D2).
##
##   godot --headless --path . res://tools/SpellSmoke.tscn

var _failures := 0


func _ready() -> void:
	await _run()
	_finish()


func _run() -> void:
	_expect(SpellCatalog.load_all().size(), 23, "spell catalog loads the D1-D4 batch")
	_expect(SpellCatalog.find(&"fire_bolt") != null, true, "Fire Bolt is a spell")
	_expect(AbilityCatalog.find(&"fire_bolt") == null, true, "Fire Bolt no longer lives in data/abilities")

	var wizard_abilities := AbilityCatalog.for_character({"class": "wizard", "level": 1})
	_expect(wizard_abilities.size(), 9, "wizard gets nine spells at level 1")
	if not wizard_abilities.is_empty():
		_expect(wizard_abilities[0].id, &"fire_bolt", "Fire Bolt is the wizard's first spell")
		_expect(wizard_abilities[0].at_will, true, "Fire Bolt is a cantrip")
		_expect(wizard_abilities[0].spell_ability, &"intelligence", "wizard casts with Intelligence")

	var sorcerer_abilities := AbilityCatalog.for_character({"class": "sorcerer", "level": 1})
	_expect(sorcerer_abilities.size(), 7, "sorcerer gets seven spells at level 1")
	if not sorcerer_abilities.is_empty():
		_expect(sorcerer_abilities[0].id, &"magic_missile", "Magic Missile is the sorcerer's first spell")
		_expect(sorcerer_abilities[0].spell_slot_level, 1, "Magic Missile spends a level-1 slot")
		_expect(sorcerer_abilities[0].spell_upcast_dice, 1, "Magic Missile upcasts with one die")

	var cleric_abilities := AbilityCatalog.for_character({"class": "cleric", "level": 1})
	_expect(cleric_abilities.size(), 7, "cleric gets seven spells at level 1")
	var sacred_spell := SpellCatalog.find(&"sacred_flame")
	var cure_spell := SpellCatalog.find(&"cure_wounds")
	var hold_spell := SpellCatalog.find(&"hold_person")
	_expect(sacred_spell != null and sacred_spell.effect == SpellDefinition.Effect.SAVE_DAMAGE, true, "Sacred Flame is a save spell")
	_expect(cure_spell != null and cure_spell.effect == SpellDefinition.Effect.HEAL, true, "Cure Wounds is a heal spell")
	_expect(hold_spell != null and hold_spell.condition == &"paralyzed", true, "Hold Person applies paralyzed")
	_expect(hold_spell != null and hold_spell.concentration, true, "Hold Person needs concentration")
	var burning_spell := SpellCatalog.find(&"burning_hands")
	_expect(burning_spell != null and burning_spell.area_shape == SpellDefinition.AreaShape.CONE, true, "Burning Hands is a cone")
	var fireball_spell := SpellCatalog.find(&"fireball")
	_expect(fireball_spell != null and fireball_spell.area_shape == SpellDefinition.AreaShape.SPHERE, true, "Fireball is a sphere")
	_expect(fireball_spell.area_size_ft, 20, "Fireball radius is 20 feet")

	var sacred_ability := SpellAdapter.to_ability(sacred_spell, &"cleric")
	var cure_ability := SpellAdapter.to_ability(cure_spell, &"cleric")
	var hold_ability := SpellAdapter.to_ability(hold_spell, &"wizard")
	_expect(sacred_ability.effect_kind, AbilityData.EffectKind.SPELL_SAVE_DAMAGE, "Sacred Flame maps to a save effect")
	_expect(cure_ability.effect_kind, AbilityData.EffectKind.SPELL_HEAL, "Cure Wounds maps to a heal effect")
	_expect(hold_ability.spell_concentration, true, "Hold Person carries concentration")

	# --- server cast, saves, conditions, healing, concentration ----------
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	var draft := _wizard_draft()
	PlayerProfile.draft = draft
	NetworkManager.players = {1: "Тест"}
	NetworkManager.characters = {1: draft.to_payload()}

	var game: Node = (load("res://scenes/Game.tscn") as PackedScene).instantiate()
	add_child(game)
	await get_tree().process_frame
	await get_tree().physics_frame
	await get_tree().physics_frame

	var local: PlayerCharacter = game._local_player
	var dummy := game.get_node_or_null("TrainingDummy") as Creature
	if local == null or dummy == null:
		_fail("Game.tscn is missing the local player or the dummy")
		return

	local.global_position = dummy.global_position + Vector3(0.0, 0.0, 2.0)
	await get_tree().physics_frame

	# Upcast math: Magic Missile with a level-2 slot is 4d4+3.
	var missile := local.abilities.find(&"magic_missile")
	_expect(missile != null, true, "the wizard knows Magic Missile")
	if missile != null:
		local._rng.seed = 2024
		var mirror := RandomNumberGenerator.new()
		mirror.seed = 2024
		var expected := 3
		for _index in 4:
			expected += mirror.randi_range(1, 4)
		_expect(local._roll_spell_damage(missile, false, 2), expected, "level-2 slot adds one d4 to Magic Missile")

	# Sacred Flame: a failed Dexterity save takes full radiant damage.
	var sacred_hp := dummy.current_hp
	dummy.saves = {"dexterity": -100}
	local._resolve_spell_save(sacred_ability, dummy)
	_expect(dummy.current_hp < sacred_hp, true, "Sacred Flame damages a target that fails its save")

	# Cure Wounds: healing respects the missing HP and the spell modifier.
	local.set_hp_local(5)
	var before_heal := local.current_hp
	local._resolve_spell_heal(cure_ability, local)
	_expect(local.current_hp > before_heal, true, "Cure Wounds restores hit points")

	# Hold Person: level-2 slot, failed Wisdom save, paralyzed + concentration.
	dummy.saves = {"wisdom": -100}
	var level_2_before := local.abilities.spell_slot_count(2)
	var held := local.combat_use_ability(&"hold_person", dummy, 2)
	_expect(held, true, "Hold Person casts with an explicit level-2 slot")
	_expect(local.abilities.spell_slot_count(2), level_2_before - 1, "the explicit slot was spent")
	_expect(dummy.is_paralyzed(), true, "a failed save paralyzes the target")
	_expect(local.abilities.is_concentrating(), true, "Hold Person starts concentration")

	# Damage breaks concentration when the Constitution save fails.
	local.saves = {"constitution": -100}
	local._on_damaged(20)
	_expect(local.abilities.is_concentrating(), false, "failed concentration save ends the spell")

	# Guidance adds 1d4 to one skill check and is then consumed.
	local.abilities.begin_concentration(&"guidance", 60.0)
	var check_rng := RandomNumberGenerator.new()
	check_rng.seed = 7
	var check := local.roll_skill_check(&"arcana", 0, check_rng)
	_expect(int(check.get("guidance", 0)) > 0, true, "Guidance adds a d4 to the skill check")
	_expect(local.abilities.is_concentrating(), false, "Guidance is consumed by the check")

	# --- spell panel ------------------------------------------------------
	var panel := game.get_node_or_null("SpellPanel") as SpellPanel
	_expect(panel != null, true, "Game.tscn has a spell panel")
	if panel != null:
		panel.open()
		_expect(panel.spell_button_count(), 13, "the wizard sees thirteen class spells at level 3")
		_expect(panel.status_text().contains("Ячейки"), true, "the panel shows the slot strip")
		panel.select_slot(1)
		_expect(panel.selected_slot_level(), 1, "the upcast selector keeps the chosen slot")
		var level_1_before := local.abilities.spell_slot_count(1)
		var hp_before_cast := dummy.current_hp
		_expect(panel.press_spell(&"magic_missile"), true, "the panel starts Magic Missile targeting")
		_expect(local.selected_spell_id, &"magic_missile", "targeting stores the spell id")
		local.cast_selected_spell(dummy)
		_expect(dummy.current_hp < hp_before_cast, true, "the panel-chosen spell damages the target")
		_expect(local.abilities.spell_slot_count(1), level_1_before - 1, "the panel cast spends a slot")

	# --- area spells (D3) -------------------------------------------------
	var burning_ability := local.abilities.find(&"burning_hands")
	_expect(burning_ability != null, true, "the wizard knows Burning Hands")
	_expect(burning_ability.spell_area_shape, SpellDefinition.AreaShape.CONE, "Burning Hands carries its cone")
	if burning_ability != null:
		var targets := SpellArea.creatures_in_area(
			get_tree(), local.global_position, dummy.global_position,
			burning_ability.spell_area_shape, burning_ability.spell_area_size_ft,
			burning_ability.spell_area_width_ft, local, true
		)
		_expect(targets.has(dummy), true, "the cone contains the dummy")

		var area_hp := dummy.current_hp
		dummy.saves = {"dexterity": -100}
		var area_before := local.abilities.spell_slot_count(1)
		_expect(local.combat_cast_area_spell(&"burning_hands", dummy.global_position, 1), true, "Burning Hands casts as an area")
		_expect(dummy.current_hp < area_hp, true, "Burning Hands damages every target in the cone")
		_expect(local.abilities.spell_slot_count(1), area_before - 1, "an area cast spends one slot")

		var sphere_targets := SpellArea.creatures_in_area(
			get_tree(), local.global_position, dummy.global_position,
			SpellDefinition.AreaShape.SPHERE, 20, 5, local, false
		)
		_expect(sphere_targets.has(dummy), true, "the sphere test includes the dummy")
		var cube_targets := SpellArea.creatures_in_area(
			get_tree(), local.global_position, local.global_position,
			SpellDefinition.AreaShape.CUBE, 15, 5, local, true
		)
		_expect(cube_targets.has(dummy), true, "the self-cube test includes a nearby target")

	var template: SpellTemplate = game.spell_template
	_expect(template != null, true, "Game creates the area template")
	if template != null and burning_ability != null:
		template.show_for(burning_ability, local.global_position, dummy.global_position)
		_expect(template.active, true, "the cone template becomes active")
		template.clear()
		_expect(template.active, false, "the template clears after casting")

	# --- prepared list and attack-count spells (D4) ----------------------
	_expect(local.is_spell_prepared(&"magic_missile"), true, "Magic Missile is prepared by default")
	_expect(local.is_spell_prepared(&"invisibility"), false, "Invisibility exceeds the default prepared list")
	local.request_prepare_spell(&"thunderwave", false)
	local.request_prepare_spell(&"invisibility", true)
	_expect(local.is_spell_prepared(&"invisibility"), true, "an emptied slot lets Invisibility be prepared")

	var scorching := local.abilities.find(&"scorching_ray")
	_expect(scorching != null, true, "the wizard knows Scorching Ray")
	if scorching != null:
		local.request_prepare_spell(&"chromatic_orb", false)
		local.request_prepare_spell(&"scorching_ray", true)
		_expect(local.is_spell_prepared(&"scorching_ray"), true, "Scorching Ray can be prepared")
		_expect(scorching.spell_attack_count, 3, "Scorching Ray makes three attacks")
		var old_ac := dummy.armor_class
		dummy.armor_class = -100
		var ray_hp := dummy.current_hp
		local.combat_use_ability(&"scorching_ray", dummy, 2)
		_expect(dummy.current_hp < ray_hp, true, "Scorching Ray damages the target")
		dummy.armor_class = old_ac

	var invisibility := SpellAdapter.to_ability(SpellCatalog.find(&"invisibility"), &"wizard")
	local._resolve_spell_utility(invisibility)
	_expect(local.is_invisible(), true, "Invisibility applies the invisible state")
	var fly := SpellAdapter.to_ability(SpellCatalog.find(&"fly"), &"wizard")
	local._resolve_spell_utility(fly)
	_expect(local.has_flight(), true, "Fly grants a fly speed")

	var line_targets := SpellArea.creatures_in_area(
		get_tree(), local.global_position, dummy.global_position,
		SpellDefinition.AreaShape.LINE, 100, 5, local, true
	)
	_expect(line_targets.has(dummy), true, "the line test includes the dummy")


func _wizard_draft() -> CharacterDraft:
	var draft := CharacterDraft.new()
	draft.character_name = "Волшебник"
	draft.level = 3
	draft.class_data = ClassRepository.find(&"wizard")
	draft.subclass = SubclassRepository.find(&"evocation")
	draft.background = BackgroundRepository.find(&"sage")
	draft.species = SpeciesRepository.find(&"human")
	draft.chosen_size = &"medium"
	draft.chosen_languages = [&"common"]
	draft.apply_standard_array({
		&"strength": 8, &"dexterity": 14, &"constitution": 13,
		&"intelligence": 15, &"wisdom": 12, &"charisma": 10,
	})
	draft.background_targets = [&"intelligence", &"constitution", &"wisdom"]
	draft.skill_choices = [&"arcana", &"investigation"]
	return draft


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("Spell smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Spell smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
