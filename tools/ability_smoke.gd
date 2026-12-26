extends Node
## Headless end-to-end check of the ability HUD and the player wiring.
##
##   godot --headless --path . res://tools/AbilitySmoke.tscn
##
## Covers the parts the data validator cannot: Player.tscn must contain the
## AbilityComponent, _apply_character must grant class abilities, and the bar
## must build one labelled button per granted ability.

var _failures := 0


func _ready() -> void:
	PlayerProfile.persistence_enabled = false
	if InputMap.has_action("ability_1"):
		_fail("ability hotkeys 1-4 should be removed")
	if InputMap.has_action("profile"):
		_fail("the old profile hotkey should be removed")

	var fighter_payload := _fighter_payload()
	var player := _spawn_player(fighter_payload, 1)
	await get_tree().process_frame

	if player.abilities.granted().size() != 1:
		_fail("fighter should have one ability, got %d" % player.abilities.granted().size())
	elif player.abilities.granted()[0].id != &"second_wind":
		_fail("fighter ability is %s" % player.abilities.granted()[0].id)
	if player.abilities.uses_left(&"second_wind") != 2:
		_fail("fighter should start with 2 Second Wind uses")

	var bar := AbilityBar.new()
	var content := GridContainer.new()
	content.name = "Grid"
	content.columns = AbilityBar.COLUMNS
	bar.add_child(content)
	add_child(bar)
	await get_tree().process_frame
	bar.bind_player(player)
	await get_tree().process_frame

	if bar._buttons.size() != 24:
		_fail("action grid should have 24 slots, got %d" % bar._buttons.size())
	if not bar.has_action_text("Второе дыхание"):
		_fail("action grid is missing Second Wind")
	if not bar.has_action_text("АТАКА") or not bar.has_action_text("ЗАВЕРШИТЬ"):
		_fail("action grid is missing Attack or End Turn")
	if not bar.visible:
		_fail("ability bar should be visible for a fighter")

	# --- level-up learning ------------------------------------------------
	var learn_draft := CharacterDraft.new()
	learn_draft.character_name = "Ученик"
	learn_draft.class_data = ClassRepository.find(&"wizard")
	learn_draft.level = 1
	_expect(learn_draft.picks_remaining(), 0, "level 1 starts with no picks")
	_expect(learn_draft.known_spell_ids().has(&"fire_bolt"), true, "cantrips are starters")
	_expect(learn_draft.known_spell_ids().has(&"fireball"), false, "Fireball is not a starter")
	_expect(learn_draft.known_ability_ids().is_empty(), true, "a wizard has no starter class abilities")
	learn_draft.level = 2
	_expect(learn_draft.picks_remaining(), 2, "level 2 grants two picks")
	_expect(learn_draft.learn_spell(&"magic_missile"), false, "a starter spell cannot be re-bought")
	_expect(learn_draft.learn_spell(&"burning_hands"), true, "Burning Hands is a valid pick")
	_expect(learn_draft.picks_remaining(), 1, "one pick was spent")
	_expect(learn_draft.learn_spell(&"thunderwave"), true, "Thunderwave is a valid pick")
	_expect(learn_draft.picks_remaining(), 0, "both picks were spent")
	_expect(
		Learning.validate(
			&"wizard", 2, learn_draft.learned_abilities, learn_draft.learned_spells
		).is_empty(),
		true,
		"a spent budget validates"
	)
	_expect(learn_draft.learn_spell(&"scorching_ray"), false, "no picks remain")
	_expect(
		Learning.validate(&"wizard", 2, [], []).is_empty(),
		false,
		"unspent picks are rejected"
	)
	_expect(
		Learning.validate(
			&"wizard", 2, [&"burning_hands", &"thunderwave"], [&"hold_person"]
		).is_empty(),
		false,
		"an unavailable or over-budget pick is rejected"
	)

	# Legacy payloads (no learning fields) migrate to everything they had.
	var legacy_payload := fighter_payload.duplicate(true)
	legacy_payload["level"] = 3
	legacy_payload.erase("learn_abilities")
	legacy_payload.erase("learn_spells")
	legacy_payload.erase("learning_bonus")
	var migrated := CharacterDraft.from_payload(legacy_payload)
	_expect(migrated != null, true, "a legacy payload still parses")
	if migrated != null:
		_expect(
			migrated.known_ability_ids().has(&"action_surge"),
			true,
			"a legacy hero keeps the abilities of their level"
		)

	# Switching class in creation drops the old class's learning picks instead of
	# turning them into "недоступно" errors.
	var switch_draft := CharacterDraft.from_payload(legacy_payload)
	switch_draft.level = 5
	switch_draft.reset_learning(true)
	switch_draft.class_data = ClassRepository.find(&"wizard")
	switch_draft.reset_learning(true)
	switch_draft.class_data = ClassRepository.find(&"fighter")
	switch_draft.subclass = null
	switch_draft.skill_choices.clear()
	switch_draft.option_choices.clear()
	switch_draft.reset_learning(true)
	for problem in switch_draft.validate():
		_expect(problem.begins_with("обучение"), false, "class switch keeps learning valid")
	_expect(
		Learning.validate(&"wizard", 1, [&""], [&""]).is_empty(),
		true,
		"empty learning picks are ignored"
	)

	# A level-2 fighter also gets Action Surge.
	var surge_payload := fighter_payload.duplicate(true)
	surge_payload["level"] = 2
	surge_payload = _grant_all(CharacterDraft.from_payload(surge_payload)).to_payload()
	var surge_player := _spawn_player(surge_payload, 3)
	await get_tree().process_frame
	if surge_player.abilities.granted().size() != 2:
		_fail("level-2 fighter should have two abilities, got %d" % surge_player.abilities.granted().size())
	elif surge_player.abilities.granted()[1].id != &"action_surge":
		_fail("level-2 fighter second ability is %s" % surge_player.abilities.granted()[1].id)

	var surge := surge_player.abilities.try_activate(&"action_surge")
	if not bool(surge.get("ok", false)):
		_fail("action surge activation failed")
	if not surge_player.abilities.has_extra_attack():
		_fail("action surge should grant an extra attack")
	if not surge_player.abilities.consume_extra_attack():
		_fail("extra attack should be consumable")
	if surge_player.abilities.has_extra_attack():
		_fail("extra attack should be gone after use")

	bar.bind_player(surge_player)
	await get_tree().process_frame
	if not bar.has_action_text("Всплеск действий"):
		_fail("action grid is missing Action Surge")

	# A barbarian copy gets Rage instead of Second Wind.
	var barbarian_payload := fighter_payload.duplicate(true)
	barbarian_payload["class"] = "barbarian"
	var barbarian := _spawn_player(barbarian_payload, 2)
	await get_tree().process_frame
	if barbarian.abilities.granted().size() != 1:
		_fail("barbarian should have one ability, got %d" % barbarian.abilities.granted().size())
	elif barbarian.abilities.granted()[0].id != &"rage":
		_fail("barbarian ability is %s" % barbarian.abilities.granted()[0].id)

	var rage := barbarian.abilities.try_activate(&"rage")
	if not bool(rage.get("ok", false)):
		_fail("rage activation failed")
	if barbarian.abilities.damage_bonus() != 2:
		_fail("rage should add 2 damage")
	if barbarian.abilities.incoming_damage_multiplier() != 0.5:
		_fail("rage should halve incoming damage")
	if barbarian.modify_incoming_damage(9) != 5:
		_fail("modify_incoming_damage(9) should be 5, got %d" % barbarian.modify_incoming_damage(9))

	# A level-2 paladin gets Smite, backed by two level-1 spell slots.
	var paladin := _spawn_player(_paladin_payload(), 4)
	await get_tree().process_frame
	if paladin.abilities.granted().size() != 3:
		_fail("paladin should have two Channel options and Cure Wounds, got %d" % paladin.abilities.granted().size())
	elif paladin.abilities.granted()[0].id != &"paladins_smite":
		_fail("paladin first ability is %s" % paladin.abilities.granted()[0].id)
	elif paladin.abilities.granted()[1].id != &"abjure_foes":
		_fail("paladin second ability is %s" % paladin.abilities.granted()[1].id)
	elif paladin.abilities.granted()[2].id != &"cure_wounds":
		_fail("paladin third ability is %s" % paladin.abilities.granted()[2].id)
	if paladin.abilities.uses_left(&"paladins_smite") != 3:
		_fail("paladin level 3 should start with three spell slots")
	var smite := paladin.abilities.try_activate(&"paladins_smite")
	if not bool(smite.get("ok", false)):
		_fail("smite activation failed")
	if not paladin.abilities.has_smite():
		_fail("smite should charge the next hit")
	if paladin.abilities.spell_slot_count(1) != 2:
		_fail("smite should spend one level-1 slot")
	var smite_hit := paladin.abilities.consume_smite(false)
	if not bool(smite_hit.get("ok", false)):
		_fail("smite charge should be consumable")
	var smite_damage := int(smite_hit.get("damage", 0))
	if smite_damage < 2 or smite_damage > 16:
		_fail("smite damage %d outside 2d8" % smite_damage)

	# Abjure Foes: frightened players lose 2 attack, the skeleton flees.
	var before_fear := player.attack_bonus()
	player.apply_frightened(5.0, paladin.global_position)
	if player.frightened_time <= 0.0:
		_fail("player should be frightened")
	if player.attack_bonus() != before_fear - 2:
		_fail("frightened player should lose 2 attack")
	player._process(6.0)
	if player.frightened_time > 0.0:
		_fail("frightened player should recover")

	var abjure := paladin.abilities.try_activate(&"abjure_foes")
	if not bool(abjure.get("ok", false)):
		_fail("abjure foes activation failed")
	if paladin.abilities.uses_left(&"abjure_foes") != 1:
		_fail("abjure foes should spend a charge")

	bar.bind_player(paladin)
	await get_tree().process_frame
	if not bar.has_action_text("Кара паладина"):
		_fail("action grid is missing Smite for a paladin")
	if not bar.has_action_text("Отвращение врагов"):
		_fail("action grid is missing Abjure Foes for a paladin")

	# A level-2 cleric gets Divine Spark with two Channel Divinity charges.
	var cleric := _spawn_player(_cleric_payload(), 5)
	await get_tree().process_frame
	if cleric.abilities.granted().size() != 9:
		_fail("cleric should have two Channel Divinity options and seven spells, got %d" % cleric.abilities.granted().size())
	elif cleric.abilities.granted()[0].id != &"divine_spark":
		_fail("cleric first ability is %s" % cleric.abilities.granted()[0].id)
	elif cleric.abilities.granted()[1].id != &"turn_undead":
		_fail("cleric second ability is %s" % cleric.abilities.granted()[1].id)
	elif cleric.abilities.granted()[2].id != &"guiding_bolt":
		_fail("cleric third ability is %s" % cleric.abilities.granted()[2].id)
	if cleric.abilities.uses_left(&"divine_spark") != 2:
		_fail("cleric should start with two Channel Divinity charges")
	var spark_ability := cleric.abilities.granted()[0]
	if cleric.spell_save_dc_for(spark_ability) != 13:
		_fail("cleric spell DC should be 13, got %d" % cleric.spell_save_dc_for(spark_ability))

	# Move the other test players away so target selection is unambiguous.
	for node in get_children():
		if node is PlayerCharacter and node != cleric:
			node.global_position = Vector3(100.0, 0.0, 100.0)
	var spark_target := _spawn_player(fighter_payload, 6)
	await get_tree().process_frame
	spark_target.global_position = cleric.global_position + Vector3(2.0, 0.0, 0.0)
	if cleric._find_nearest_player(6.0) != spark_target:
		_fail("divine spark should find the nearby target")
	if cleric._find_nearest_player(1.5) != null:
		_fail("divine spark should respect its range")

	var spark := cleric.abilities.try_activate(&"divine_spark")
	if not bool(spark.get("ok", false)):
		_fail("divine spark activation failed")
	var spark_amount := int(spark.get("amount", 0))
	if spark_amount < 4 or spark_amount > 11:
		_fail("divine spark amount %d outside 1d8+3" % spark_amount)
	if cleric.abilities.uses_left(&"divine_spark") != 1:
		_fail("divine spark should spend a charge")
	if cleric.abilities.uses_left(&"turn_undead") != 1:
		_fail("Channel Divinity charges should be shared")

	# Turn Undead targets the AI skeleton and expires; damage ends it early.
	var skeleton_scene: PackedScene = load("res://scenes/UndeadSkeleton.tscn")
	var skeleton: UndeadSkeleton = skeleton_scene.instantiate()
	skeleton.position = cleric.global_position + Vector3(3.0, 0.0, 0.0)
	add_child(skeleton)
	await get_tree().physics_frame

	# Turn-based combat contract: nearby creatures join initiative.
	var combat := CombatManager.new()
	add_child(combat)
	await get_tree().process_frame
	if not combat.active:
		combat.start_combat(cleric, skeleton)
	if not combat.active:
		_fail("combat should start for nearby creatures")
	if not combat.active:
		_fail("combat manager should be active")
	if not combat.order.has(cleric) or not combat.order.has(skeleton):
		_fail("combat order should include the cleric and skeleton")
	if combat.queue_entries().is_empty():
		_fail("combat queue should have entries")

	# Force the cleric's turn to exercise the action economy and targeting.
	skeleton.max_hp = 100
	skeleton.current_hp = 100
	skeleton.global_position = cleric.global_position + Vector3(1.5, 0.0, 0.0)
	combat.turn_index = combat.order.find(cleric)
	cleric.begin_combat_turn()
	combat.request_attack(str(cleric.name), str(skeleton.name))
	if cleric.action_available:
		_fail("a combat attack should spend the action")

	cleric.abilities.tick_combat_round()
	cleric.begin_combat_turn()
	var spark_uses := cleric.abilities.uses_left(&"divine_spark")
	combat.request_ability(str(cleric.name), &"divine_spark", str(skeleton.name))
	if cleric.abilities.uses_left(&"divine_spark") != spark_uses - 1:
		_fail("a combat ability should spend a charge")
	if cleric.action_available:
		_fail("a combat ability should spend the action")

	# Spells are adapted at runtime and are not in AbilityCatalog; the manager
	# must resolve them through the caster's AbilityComponent or targeted
	# spells silently do nothing in combat.
	cleric.abilities.tick_combat_round()
	cleric.begin_combat_turn()
	var slots_before := cleric.abilities.spell_slots_available(1)
	combat.request_ability(str(cleric.name), &"guiding_bolt", str(skeleton.name))
	if cleric.abilities.spell_slots_available(1) != slots_before - 1:
		_fail("a combat spell should spend a spell slot")
	if cleric.action_available:
		_fail("a combat spell should spend the action")

	combat.end_combat()
	if combat.active:
		_fail("combat manager should stop after end_combat")
	combat.queue_free()
	await get_tree().process_frame

	var turn_ability := AbilityCatalog.find(&"turn_undead")
	var undead_targets := cleric._find_turn_targets(turn_ability)
	if not undead_targets.has(skeleton):
		_fail("turn undead should find the AI skeleton in range")
	skeleton.apply_turned(5.0, cleric.global_position)
	if not skeleton.is_turned():
		_fail("AI skeleton should be turned")
	skeleton._process(6.0)
	if skeleton.is_turned():
		_fail("turn duration should expire")

	# Taking damage ends Turn Undead early.
	var skeleton_hp := skeleton.current_hp
	skeleton.apply_turned(5.0, cleric.global_position)
	skeleton.receive_damage(1)
	if skeleton.is_turned():
		_fail("damage should end Turn Undead")
	if skeleton.current_hp != skeleton_hp - 1:
		_fail("skeleton damage was not applied")

	# Abjure Foes frightens undead and makes them flee; damage ends it.
	skeleton.apply_frightened(5.0, cleric.global_position)
	if not skeleton.is_frightened():
		_fail("skeleton should be frightened")
	skeleton._process(6.0)
	if skeleton.is_frightened():
		_fail("frightened skeleton should recover")
	skeleton.apply_frightened(5.0, cleric.global_position)
	skeleton.receive_damage(1)
	if skeleton.is_frightened():
		_fail("damage should end Abjure Foes")

	# Creature base contract: groups, saves, damage, death and revival.
	var base := Creature.new()
	base.max_hp = 10
	base.armor_class = 12
	base.creature_kind = Creature.Kind.UNDEAD
	base.faction = Creature.Faction.MONSTERS
	base.saves = {"wisdom": 2}
	add_child(base)
	await get_tree().process_frame
	if not base.is_in_group("creatures") or not base.is_in_group("undead"):
		_fail("Creature should register its base groups")
	if not base.is_in_group("combat_targets"):
		_fail("Creature should be a combat target by default")
	if base.get_save_bonus(&"wisdom") != 2:
		_fail("Creature save bonus was not read from saves")
	base.receive_damage(4)
	if base.current_hp != 6:
		_fail("Creature damage did not reduce HP")
	base.receive_damage(100)
	if base.is_alive:
		_fail("Creature should die at 0 HP")
	base.revive_at(Vector3.ZERO, base.max_hp)
	if not base.is_alive or base.current_hp != 10:
		_fail("Creature revival did not restore HP")

	# Faction targeting finds the skeleton; other players are party members.
	if cleric.find_nearest_hostile(10.0) != skeleton:
		_fail("find_nearest_hostile should pick the skeleton")
	if not cleric.find_undead_in_range(10.0).has(skeleton):
		_fail("find_undead_in_range should find the skeleton")

	bar.bind_player(cleric)
	await get_tree().process_frame
	if not bar.has_action_text("Божественная искра"):
		_fail("action grid is missing Divine Spark for a cleric")
	if not bar.has_action_text("Изгнание нежити"):
		_fail("action grid is missing Turn Undead for a cleric")

	# Ranged spells: at-will Fire Bolt/Eldritch Blast and slot-based Magic Missile.
	var spell_dummy := Creature.new()
	spell_dummy.name = "SpellDummy"
	spell_dummy.max_hp = 300
	spell_dummy.armor_class = -100
	spell_dummy.faction = Creature.Faction.MONSTERS
	add_child(spell_dummy)
	await get_tree().process_frame
	spell_dummy.global_position = Vector3.ZERO

	var wizard := _spawn_player(_wizard_payload(), 7)
	await get_tree().process_frame
	wizard.global_position = Vector3(0.0, 0.0, 10.0)
	var fire_bolt := wizard.abilities.find(&"fire_bolt")
	if fire_bolt == null:
		_fail("wizard is missing Fire Bolt")
	elif wizard.spell_attack_bonus(fire_bolt) \
			!= wizard.proficiency_bonus_value + wizard.ability_modifier_for(&"intelligence"):
		_fail("wizard spell attack bonus is wrong: %d" % wizard.spell_attack_bonus(fire_bolt))
	var fire_bolt_hp := spell_dummy.current_hp
	for _attempt in 20:
		wizard.combat_use_ability(&"fire_bolt", spell_dummy)
		if spell_dummy.current_hp < fire_bolt_hp:
			break
	if spell_dummy.current_hp >= fire_bolt_hp:
		_fail("fire bolt should eventually damage the target")
	if wizard.abilities.uses_left(&"fire_bolt") != 1:
		_fail("fire bolt is at will and must keep its use")

	var sorcerer := _spawn_player(_sorcerer_payload(), 8)
	await get_tree().process_frame
	sorcerer.global_position = Vector3(0.0, 0.0, -10.0)
	var missile := sorcerer.abilities.find(&"magic_missile")
	if missile == null:
		_fail("sorcerer is missing Magic Missile")
	else:
		var missile_hp := spell_dummy.current_hp
		var cast := sorcerer.combat_use_ability(&"magic_missile", spell_dummy)
		if not cast:
			_fail("magic missile activation failed")
		if spell_dummy.current_hp >= missile_hp:
			_fail("magic missile should damage the target")
		if sorcerer.abilities.spell_slot_count(1) != 1:
			_fail("magic missile should spend one level-1 slot")

	var warlock := _spawn_player(_warlock_payload(), 9)
	await get_tree().process_frame
	warlock.global_position = Vector3(10.0, 0.0, 0.0)
	var blast := warlock.abilities.find(&"eldritch_blast")
	if blast == null:
		_fail("warlock is missing Eldritch Blast")
	elif warlock.spell_attack_bonus(blast) \
			!= warlock.proficiency_bonus_value + warlock.ability_modifier_for(&"charisma"):
		_fail("warlock spell attack bonus is wrong: %d" % warlock.spell_attack_bonus(blast))


	# --- abilities for the remaining classes -----------------------------
	var monk := _spawn_player(_class_payload(&"monk"), 9)
	var rogue := _spawn_player(_class_payload(&"rogue"), 10)
	var bard := _spawn_player(_class_payload(&"bard"), 11)
	var ranger := _spawn_player(_class_payload(&"ranger"), 12)
	var druid := _spawn_player(_class_payload(&"druid"), 13)
	await get_tree().process_frame

	_expect(monk.abilities.find(&"flurry_of_blows") != null, true, "monk has Flurry of Blows")
	_expect(monk.combat_use_ability(&"flurry_of_blows"), true, "Flurry activates")
	_expect(monk.abilities.extra_attacks_left(), 2, "Flurry grants two attacks")
	_expect(monk.abilities.find(&"patient_defense") != null, true, "monk has Patient Defense")

	_expect(rogue.abilities.find(&"cunning_action") != null, true, "rogue has Cunning Action")
	_expect(rogue.combat_use_ability(&"cunning_action"), true, "Cunning Action activates")
	_expect(rogue.haste_time > 0.0, true, "Cunning Action applies haste")

	_expect(bard.abilities.find(&"bardic_inspiration") != null, true, "bard has Bardic Inspiration")
	_expect(bard.combat_use_ability(&"bardic_inspiration"), true, "Bardic Inspiration activates")
	_expect(bard.abilities.attack_bonus(), 2, "Bardic Inspiration adds +2 to attacks")

	_expect(ranger.abilities.find(&"hunters_mark") != null, true, "ranger has Hunter's Mark")
	_expect(ranger.combat_use_ability(&"hunters_mark"), true, "Hunter's Mark activates")
	_expect(ranger.abilities.damage_bonus(), 2, "Hunter's Mark adds +2 damage")

	_expect(druid.abilities.find(&"wild_shape") != null, true, "druid has Wild Shape")
	_expect(druid.combat_use_ability(&"wild_shape"), true, "Wild Shape activates")
	_expect(druid.is_transformed(), true, "Wild Shape transforms the druid")
	_expect(druid.transform_beast, &"wolf", "Wild Shape uses the wolf form")

	bar.bind_player(wizard)
	await get_tree().process_frame
	_expect(bar.has_action_text("Огненный снаряд"), true, "spells appear in the action grid")

	# Action-bar targeting outside combat: a targeted ability is selected for an
	# LMB, not cast immediately without a target.
	var fire_index := -1
	for index in wizard.abilities.granted().size():
		if wizard.abilities.granted()[index].id == &"fire_bolt":
			fire_index = index
	if fire_index < 0:
		_fail("wizard Fire Bolt is missing from the action bar")
	else:
		wizard.select_action(&"")
		var fire_button := bar._buttons[bar._slot_for_ability(fire_index)]
		fire_button.pressed.emit()
		_expect(wizard.selected_action, &"fire_bolt",
			"a targeted spell waits for a target outside combat")
		wizard.select_action(&"")

	var game_scene: Node = (load("res://scenes/Game.tscn") as PackedScene).instantiate()
	add_child(game_scene)
	await get_tree().process_frame
	if game_scene.get_node_or_null("CombatManager") == null:
		_fail("Game.tscn is missing CombatManager")
	if game_scene.get_node_or_null("HUD/CombatHUD") == null:
		_fail("Game.tscn is missing CombatHUD")
	var hud := game_scene.get_node_or_null("HUD/CombatHUD") as CombatHUD
	var game_combat := game_scene.get_node_or_null("CombatManager") as CombatManager
	if hud != null and game_combat != null:
		hud.bind_player(cleric)
		hud.bind_combat(game_combat)
		hud._refresh()
		if hud.turn_panel == null:
			_fail("CombatHUD should expose its turn panel")
	game_scene.queue_free()
	await get_tree().process_frame

	print("Ability smoke OK — fighter: %s, barbarian: %s, paladin: %s + %s, cleric: %s + %s" % [
		player.abilities.granted()[0].display_name,
		barbarian.abilities.granted()[0].display_name,
		paladin.abilities.granted()[0].display_name,
		paladin.abilities.granted()[1].display_name,
		cleric.abilities.granted()[0].display_name,
		cleric.abilities.granted()[1].display_name,
	])
	await preload("res://tools/sounds/mixer.gd").drain(get_tree())
	get_tree().quit(0 if _failures == 0 else 1)


func _spawn_player(character: Dictionary, peer_id: int) -> PlayerCharacter:
	var packed: PackedScene = load("res://scenes/Player.tscn")
	var player: PlayerCharacter = packed.instantiate()
	player.name = str(peer_id)
	player.set_multiplayer_authority(peer_id)
	player.nickname = str(character.get("name", "Тест"))
	player.character = character
	add_child(player)
	return player


func _class_payload(class_id: StringName) -> Dictionary:
	var draft := CharacterDraft.new()
	draft.character_name = String(class_id).capitalize()
	draft.class_data = ClassRepository.find(class_id)
	draft.background = BackgroundRepository.find(&"soldier")
	draft.species = SpeciesRepository.find(&"human")
	draft.apply_standard_array({
		&"strength": 14, &"dexterity": 14, &"constitution": 13,
		&"intelligence": 10, &"wisdom": 12, &"charisma": 10,
	})
	draft.background_targets = [&"strength", &"dexterity", &"constitution"]
	draft.skill_choices = [&"athletics", &"perception"]
	return _grant_all(draft).to_payload()


func _fighter_payload() -> Dictionary:
	var draft := CharacterDraft.new()
	draft.character_name = "Тест"
	draft.class_data = ClassRepository.find(&"fighter")
	draft.background = BackgroundRepository.find(&"soldier")
	draft.species = SpeciesRepository.find(&"dwarf")
	draft.apply_standard_array({
		&"strength": 15, &"dexterity": 12, &"constitution": 14,
		&"intelligence": 8, &"wisdom": 10, &"charisma": 13,
	})
	draft.background_targets = [&"strength", &"dexterity", &"constitution"]
	draft.skill_choices = [&"athletics", &"perception"]
	draft.select_option(&"fighting_style", &"dueling")
	return _grant_all(draft).to_payload()


func _paladin_payload() -> Dictionary:
	var draft := CharacterDraft.new()
	draft.character_name = "Паладин"
	draft.level = 3
	draft.class_data = ClassRepository.find(&"paladin")
	draft.subclass = SubclassRepository.find(&"devotion")
	draft.background = BackgroundRepository.find(&"noble")
	draft.species = SpeciesRepository.find(&"orc")
	draft.apply_standard_array({
		&"strength": 15, &"dexterity": 10, &"constitution": 14,
		&"intelligence": 8, &"wisdom": 12, &"charisma": 13,
	})
	draft.background_targets = [&"strength", &"charisma", &"intelligence"]
	draft.skill_choices = [&"athletics", &"persuasion"]
	return _grant_all(draft).to_payload()


func _wizard_payload() -> Dictionary:
	var draft := CharacterDraft.new()
	draft.character_name = "Волшебник"
	draft.class_data = ClassRepository.find(&"wizard")
	draft.background = BackgroundRepository.find(&"sage")
	draft.species = SpeciesRepository.find(&"human")
	draft.apply_standard_array({
		&"strength": 8, &"dexterity": 14, &"constitution": 13,
		&"intelligence": 15, &"wisdom": 12, &"charisma": 10,
	})
	draft.background_targets = [&"intelligence", &"constitution", &"dexterity"]
	draft.skill_choices = [&"arcana", &"investigation"]
	return _grant_all(draft).to_payload()


func _sorcerer_payload() -> Dictionary:
	var draft := CharacterDraft.new()
	draft.character_name = "Чародей"
	draft.class_data = ClassRepository.find(&"sorcerer")
	draft.background = BackgroundRepository.find(&"sage")
	draft.species = SpeciesRepository.find(&"human")
	draft.apply_standard_array({
		&"strength": 8, &"dexterity": 13, &"constitution": 14,
		&"intelligence": 10, &"wisdom": 12, &"charisma": 15,
	})
	draft.background_targets = [&"charisma", &"constitution", &"dexterity"]
	draft.skill_choices = [&"arcana", &"persuasion"]
	return _grant_all(draft).to_payload()


func _warlock_payload() -> Dictionary:
	var draft := CharacterDraft.new()
	draft.character_name = "Колдун"
	draft.class_data = ClassRepository.find(&"warlock")
	draft.background = BackgroundRepository.find(&"sage")
	draft.species = SpeciesRepository.find(&"human")
	draft.apply_standard_array({
		&"strength": 8, &"dexterity": 13, &"constitution": 14,
		&"intelligence": 10, &"wisdom": 12, &"charisma": 15,
	})
	draft.background_targets = [&"charisma", &"constitution", &"dexterity"]
	draft.skill_choices = [&"arcana", &"deception"]
	return _grant_all(draft).to_payload()


func _cleric_payload() -> Dictionary:
	var draft := CharacterDraft.new()
	draft.character_name = "Жрец"
	draft.level = 2
	draft.class_data = ClassRepository.find(&"cleric")
	draft.background = BackgroundRepository.find(&"sage")
	draft.species = SpeciesRepository.find(&"human")
	draft.apply_standard_array({
		&"strength": 10, &"dexterity": 12, &"constitution": 13,
		&"intelligence": 14, &"wisdom": 15, &"charisma": 8,
	})
	draft.background_targets = [&"wisdom", &"constitution", &"intelligence"]
	draft.skill_choices = [&"insight", &"religion"]
	draft.chosen_size = &"medium"
	draft.chosen_languages = [&"elvish"]
	draft.select_option(&"divine_order", &"protector")
	return _grant_all(draft).to_payload()


## Test helper: gives the draft everything available at its level, so the older
## ability tests keep testing effects rather than the learning budget.
func _grant_all(draft: CharacterDraft) -> CharacterDraft:
	if draft.class_data == null:
		return draft
	var legacy := Learning.legacy_picks(draft.class_data.id, draft.level)
	draft.learned_abilities.clear()
	for ability_id in legacy.get("abilities", []):
		draft.learned_abilities.append(StringName(str(ability_id)))
	draft.learned_spells.clear()
	for spell_id in legacy.get("spells", []):
		draft.learned_spells.append(StringName(str(spell_id)))
	draft.learning_bonus = maxi(
		0, draft.picks_used() - Learning.pick_allowance(draft.level)
	)
	return draft


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("Ability smoke FAILED: %s" % message)
	_failures += 1
