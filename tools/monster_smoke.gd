extends Node
## Headless check of the data-driven monster layer.
##
##   godot --headless --path . res://tools/MonsterSmoke.tscn
##
## Covers the catalog, world-master spawn by id, stat application, permanent
## resistances, melee AI and ranged AI.

var _failures := 0


func _ready() -> void:
	await _run()
	_finish()


func _run() -> void:
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	var draft := _fighter_draft()
	PlayerProfile.draft = draft
	NetworkManager.players = {1: "Тест"}
	NetworkManager.characters = {1: draft.to_payload()}

	var game: Node = (load("res://scenes/Game.tscn") as PackedScene).instantiate()
	add_child(game)
	await get_tree().process_frame
	await get_tree().physics_frame
	await get_tree().physics_frame

	var master := game.get_node_or_null("WorldMasterService") as WorldMasterService
	var combat: CombatManager = game.combat_manager
	var local: PlayerCharacter = game._local_player
	if master == null or combat == null or local == null:
		_fail("Game.tscn is missing the master service, combat manager or local player")
		return

	var goblin_def := MonsterCatalog.find(&"goblin")
	var skeleton_def := MonsterCatalog.find(&"skeleton")
	var bandit_def := MonsterCatalog.find(&"bandit")
	if goblin_def == null or skeleton_def == null or bandit_def == null:
		_fail("CR 0-1 catalog is missing goblin, skeleton or bandit")
		return
	_expect(MonsterCatalog.load_all().size() >= 51, true, "catalog loads all three monster batches")
	_expect(MonsterCatalog.find(&"ogre") != null, true, "CR 2 monsters are present")
	_expect(MonsterCatalog.find(&"owlbear") != null, true, "CR 3 monsters are present")
	_expect(MonsterCatalog.find(&"troll") != null, true, "CR 5 monsters are present")
	_expect(goblin_def.has_trait(&"nimble_escape"), false, "non-mechanical traits stay description only")
	_expect(MonsterCatalog.find(&"wolf").has_trait(&"pack_tactics"), true, "pack tactics is marked mechanical")

	# --- spawn applies the stat block -----------------------------------
	var spawned := master.run("spawn goblin 20 0")
	_expect(bool(spawned.get("ok", false)), true, "goblin spawns: %s" % spawned.get("text", ""))
	var goblin := master.find_creature("Master1") as MonsterCreature
	if goblin == null:
		_fail("spawned goblin is missing")
		return
	_expect(goblin.definition, goblin_def, "goblin resolves its definition")
	_expect(goblin.max_hp, goblin_def.max_hp, "goblin HP comes from data")
	_expect(goblin.armor_class, goblin_def.armor_class, "goblin AC comes from data")
	_expect(goblin.creature_kind, Creature.Kind.HUMANOID, "goblin kind comes from data")
	_expect(goblin.faction, Creature.Faction.MONSTERS, "spawned monsters are hostile")
	_expect(is_equal_approx(goblin.scale.x, goblin_def.size_scale()), true, "size scaling is applied")

	# --- permanent damage traits ----------------------------------------
	var skeleton_spawn := master.run("spawn skeleton 60 0")
	_expect(bool(skeleton_spawn.get("ok", false)), true, "skeleton spawns through the catalog")
	var skeleton := master.find_creature("Master2") as MonsterCreature
	if skeleton == null:
		_fail("spawned skeleton is missing")
		return
	_expect(skeleton.modify_incoming_damage(10, &"bludgeoning"), 20, "skeleton is vulnerable to bludgeoning")
	_expect(skeleton.modify_incoming_damage(10, &"poison"), 0, "skeleton is immune to poison")
	_expect(skeleton.has_status_immunity(&"poisoned"), true, "skeleton is immune to the poisoned condition")

	# --- melee AI --------------------------------------------------------
	master.run("teleport Боец 19 0")
	var ended: Array = []
	combat.turn_ended.connect(func(creature: Creature) -> void: ended.append(creature))
	var fight := master.run("fight Master1 Боец")
	_expect(bool(fight.get("ok", false)), true, "melee fight starts: %s" % fight.get("text", ""))
	await _force_monster_turn(combat, goblin)
	var goblin_acted := await _wait_for(ended, goblin, 3.0)
	_expect(goblin_acted, true, "goblin AI finishes its turn")
	master.run("teleport Master1 40 0")
	master.run("endfight")
	await get_tree().process_frame
	_expect(combat.active, false, "melee fight ends before the ranged test")

	# --- ranged AI -------------------------------------------------------
	master.run("despawn Master1")
	await get_tree().process_frame
	master.run("teleport Боец 22 0")
	var bandit_spawn := master.run("spawn bandit 30 0")
	_expect(bool(bandit_spawn.get("ok", false)), true, "bandit spawns: %s" % bandit_spawn.get("text", ""))
	var bandit := master.find_creature("Master3")
	var bandit_creature := bandit as MonsterCreature
	if bandit_creature == null:
		_fail("spawned bandit is missing")
		return
	_expect(bandit_creature.definition.primary_ranged() != null, true, "bandit has a ranged attack")

	ended.clear()
	var ranged_fight := master.run("fight %s Боец" % bandit_creature.name)
	_expect(bool(ranged_fight.get("ok", false)), true, "ranged fight starts: %s" % ranged_fight.get("text", ""))
	await _force_monster_turn(combat, bandit_creature)
	var bandit_acted := await _wait_for(ended, bandit_creature, 3.0)
	_expect(bandit_acted, true, "bandit AI finishes its turn at range")
	_expect(bandit_creature.ammo_left(&"crossbow") < 20, true, "a ranged attack spends one bolt")
	master.run("teleport Master3 50 0")
	master.run("endfight")
	await get_tree().process_frame

	# --- consecutive AI turns -------------------------------------------
	# Two enemies acting back to back: the AI task of the turn that just ended
	# must not block the next enemy's turn.
	master.run("teleport Боец 0 0")
	var duel_a := game.world_master.spawn_creature(
		"goblin", Vector3(30.0, 0.05, 0.0)
	).get("creature") as MonsterCreature
	var duel_b := game.world_master.spawn_creature(
		"goblin", Vector3(34.0, 0.05, 0.0)
	).get("creature") as MonsterCreature
	if duel_a == null or duel_b == null:
		_fail("two goblins should spawn for the consecutive-turn test")
	else:
		# Monsters are allies by faction; make this pair fight each other and
		# keep the player out of the order so the two AI turns are adjacent.
		# High HP keeps either goblin from ending the duel in one hit.
		duel_a.max_hp = 100
		duel_a.current_hp = 100
		duel_b.max_hp = 100
		duel_b.current_hp = 100
		duel_a.add_combat_enemy(duel_b)
		duel_a.initiative_bonus = 50
		duel_b.initiative_bonus = 40
		var started: Array = []
		var finished: Array = []
		var on_start := func(creature: Creature) -> void: started.append(creature)
		var on_finish := func(creature: Creature) -> void: finished.append(creature)
		combat.turn_started.connect(on_start)
		combat.turn_ended.connect(on_finish)
		combat.start_combat(duel_a, duel_b)
		var deadline := Time.get_ticks_msec() + 8000
		while Time.get_ticks_msec() < deadline:
			if finished.has(duel_a) and finished.has(duel_b):
				break
			await get_tree().process_frame
		combat.turn_started.disconnect(on_start)
		combat.turn_ended.disconnect(on_finish)
		_expect(started.has(duel_a) and started.has(duel_b), true,
			"both adjacent enemies get a turn")
		_expect(finished.has(duel_a) and finished.has(duel_b), true,
			"both adjacent enemies finish their AI turn")
		if combat.active:
			combat.end_combat()
		game.world_master.despawn_creature(duel_a)
		game.world_master.despawn_creature(duel_b)
		await get_tree().process_frame

	# --- regeneration and flight (B4) -----------------------------------
	var troll_result: Dictionary = game.world_master.spawn_creature("troll", Vector3(70.0, 0.05, 0.0))
	var troll := troll_result.get("creature") as MonsterCreature
	_expect(troll != null, true, "troll spawns for the regeneration test")
	if troll != null:
		troll.note_damage_type(&"slashing")
		troll.receive_damage(20)
		var hurt := troll.current_hp
		troll.begin_combat_turn()
		_expect(troll.current_hp, hurt + 10, "troll regenerates 10 HP")
		troll.note_damage_type(&"fire")
		troll.receive_damage(10)
		var burned := troll.current_hp
		troll.begin_combat_turn()
		_expect(troll.current_hp, burned, "fire blocks troll regeneration")
		game.world_master.despawn_creature(troll)

	var griffon_result: Dictionary = game.world_master.spawn_creature("griffon", Vector3(80.0, 0.05, 0.0))
	var griffon := griffon_result.get("creature") as MonsterCreature
	_expect(griffon != null, true, "griffon spawns for the flight test")
	if griffon != null:
		_expect(griffon.has_flight(), true, "griffon has an innate fly speed")
		for _frame in 45:
			await get_tree().physics_frame
		_expect(griffon.global_position.y > 0.6, true, "flying monsters hover above the ground")
		game.world_master.despawn_creature(griffon)

	# --- caster monsters (D4) -------------------------------------------
	var priest_def := MonsterCatalog.find(&"priest")
	_expect(priest_def != null, true, "the catalog has a caster monster")
	if priest_def != null:
		_expect(priest_def.spells.has(&"guiding_bolt"), true, "the priest knows Guiding Bolt")
		_expect(priest_def.spell_save_dc, 13, "the priest has a spell save DC")
		var priest_result: Dictionary = game.world_master.spawn_creature("priest", Vector3(85.0, 0.05, 0.0))
		var priest := priest_result.get("creature") as MonsterCreature
		if priest != null:
			local.saves = {"wisdom": -100}
			var priest_hp := local.current_hp
			var spell_landed := false
			for _attempt in 5:
				priest.cast_spell_on(&"sacred_flame", local)
				if local.current_hp < priest_hp:
					spell_landed = true
					break
			_expect(spell_landed, true, "a monster spell damages the target")
			game.world_master.despawn_creature(priest)

	master.run("despawn Master2")
	master.run("despawn Master3")


# --- harness ----------------------------------------------------------------

func _force_monster_turn(combat: CombatManager, monster: Creature) -> void:
	for _step in 8:
		if not combat.active or combat.current_creature() == monster:
			return
		combat.end_turn()
		await get_tree().process_frame


func _wait_for(items: Array, value: Variant, timeout: float) -> bool:
	var deadline := Time.get_ticks_msec() + int(timeout * 1000.0)
	while Time.get_ticks_msec() < deadline:
		if items.has(value):
			return true
		await get_tree().create_timer(0.05).timeout
	return items.has(value)


func _fighter_draft() -> CharacterDraft:
	var draft := CharacterDraft.new()
	draft.character_name = "Боец"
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
	return draft


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("Monster smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Monster smoke OK")
	await preload("res://tools/sounds/mixer.gd").drain(get_tree())
	get_tree().quit(0 if _failures == 0 else 1)
