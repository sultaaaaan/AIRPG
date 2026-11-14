extends Node
## Headless end-to-end check of summons (S1).
##
##   godot --headless --path . res://tools/SummonSmoke.tscn
##
## Spawns Game.tscn, uses a Staff of the Python, and verifies the ally limit,
## AI attack, combat membership, timer despawn, death despawn and owner loss.

var _failures := 0


func _ready() -> void:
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

	var local: PlayerCharacter = game._local_player
	if local == null:
		_fail("Game did not spawn the local player")
		_finish()
		return
	var service: SummonService = game.summon_service
	if service == null:
		_fail("Game has no SummonService")
		_finish()
		return

	var staff := ItemDatabase.find(&"staff_of_the_python")
	if staff == null or staff.summon == null or staff.use == null:
		_fail("staff_of_the_python has no summon profile")
		_finish()
		return

	local.server_add_item(&"staff_of_the_python", "Посох питона", 1)
	var staff_uid := _uid_for(local, &"staff_of_the_python")
	var staff_instance := local.inventory.find_uid(staff_uid)
	if staff_instance == null:
		_fail("staff was not added to the inventory")
		_finish()
		return
	if not local.equipment.attune(staff_instance, local.inventory):
		_fail("staff should attune")
		_finish()
		return

	# --- use creates exactly one ally -------------------------------------
	if not local.use_item(staff_uid, null):
		_fail("using the staff should create a summon")
	await get_tree().process_frame
	await get_tree().process_frame

	var summon := _first_summon()
	if summon == null:
		_fail("no SummonedCreature appeared")
		_finish()
		return
	_expect(service.total_active(), 1, "exactly one active summon")
	_expect(service.has_active_summon(local, &"staff_of_the_python"), true, "service tracks the summon")
	_expect(summon.max_hp, 60, "summon uses profile HP")
	_expect(summon.armor_class, 12, "summon uses profile AC")
	_expect(summon.damage_dice, "2d6", "summon uses profile damage")
	_expect(summon.faction, Creature.Faction.PLAYERS, "summon is an ally")
	_expect(summon.get_owner_creature(), local, "summon resolves its owner")
	_expect(summon.name.begins_with("Summon"), true, "summon gets a stable spawn name")

	# --- reuse is blocked while alive -------------------------------------
	if local.use_item(staff_uid, null):
		_fail("the staff should not be reusable while its summon lives")
	await get_tree().process_frame
	_expect(service.total_active(), 1, "blocked reuse does not create a second summon")
	_expect(_count_summons(), 1, "only one summon node exists")

	# --- AI turn: approach and attack a hostile ---------------------------
	var attack_dummy := _spawn_dummy(game, summon.global_position + Vector3(1.0, 0.0, 0.0), 100)
	await get_tree().physics_frame
	if attack_dummy == null:
		_fail("could not spawn the attack target")
	else:
		for _round in 3:
			summon.end_combat_turn()
			summon.begin_combat_turn()
			await summon.take_combat_turn(null)
		if attack_dummy.current_hp >= attack_dummy.max_hp:
			_fail("summon should damage a hostile in its turn")
		if not summon.is_alive:
			_fail("summon should survive its own test turn")

	# --- the summon joins CombatManager.order -----------------------------
	var combat: CombatManager = game.combat_manager
	var combat_dummy := _spawn_dummy(game, local.global_position + Vector3(2.5, 0.0, 0.0), 40)
	await get_tree().physics_frame
	if combat_dummy != null:
		var started := combat.start_combat(local, combat_dummy)
		await get_tree().process_frame
		if not started:
			_fail("combat should start with the summon nearby")
		elif summon not in combat.order:
			_fail("summon should be present in combat.order")
		else:
			_expect(combat.current_creature() != null, true, "combat has a current creature")
		combat.end_combat()
		combat_dummy.queue_free()
	if attack_dummy != null:
		attack_dummy.queue_free()
	await get_tree().process_frame

	# --- timer despawn ----------------------------------------------------
	summon.duration_sec = 60.0
	summon._expires_at_ms = Time.get_ticks_msec() - 1
	await get_tree().process_frame
	await get_tree().process_frame
	if is_instance_valid(summon):
		_fail("summon should despawn when its timer expires")
	_expect(service.total_active(), 0, "expired summon leaves no active record")
	_expect(_count_summons(), 0, "expired summon leaves no node")

	# --- death despawn, no loot ------------------------------------------
	var loot_before: int = game.dropped_items.get_child_count()
	if not local.use_item(staff_uid, null):
		_fail("the staff should be usable again after the summon expired")
	await get_tree().process_frame
	await get_tree().process_frame
	var doomed := _first_summon()
	if doomed == null:
		_fail("second summon did not appear")
	else:
		doomed.receive_damage(doomed.max_hp + 10)
		await get_tree().process_frame
		await get_tree().process_frame
		if is_instance_valid(doomed):
			_fail("a dead summon should despawn")
		_expect(service.total_active(), 0, "dead summon leaves no active record")
		_expect(game.dropped_items.get_child_count(), loot_before, "summons drop no loot")

	# --- owner death despawns the ally -----------------------------------
	var owner_dummy := Creature.new()
	owner_dummy.name = "OwnerDummy"
	owner_dummy.display_name = "Тестовый владелец"
	owner_dummy.nickname = "Тестовый владелец"
	owner_dummy.faction = Creature.Faction.PLAYERS
	owner_dummy.max_hp = 10
	game.add_child(owner_dummy)
	await get_tree().physics_frame

	var owned: SummonedCreature = null
	var request := service.request_summon(staff.summon, owner_dummy, &"staff_of_the_python", 0)
	if bool(request.get("ok", false)):
		owned = request.get("summon") as SummonedCreature
	await get_tree().process_frame
	if owned == null:
		_fail("service should summon for a second owner")
	else:
		_expect(service.total_active(), 1, "second owner has one summon")
		owner_dummy.set_hp_local(0)
		await get_tree().process_frame
		await get_tree().process_frame
		if is_instance_valid(owned):
			_fail("an owner's death should despawn the summon")
		_expect(service.total_active(), 0, "owner death clears the active record")
	owner_dummy.queue_free()
	await get_tree().process_frame

	# --- Bag of Tricks: eight variants, three charges, three allies -------
	local.server_add_item(&"bag_of_tricks", "Сумка фокусов", 1)
	var bag_uid := _uid_for(local, &"bag_of_tricks")
	var bag_instance := local.inventory.find_uid(bag_uid)
	var bag_definition := ItemDatabase.find(&"bag_of_tricks")
	if bag_instance == null or bag_definition == null or bag_definition.summon == null:
		_fail("bag_of_tricks is missing from the inventory or definitions")
		_finish()
		return

	var bag_variants := {}
	for entry in bag_definition.summon.random_table:
		bag_variants[str(entry.get("name", ""))] = int(entry.get("max_hp", 0))
	_expect(bag_variants.size(), 8, "bag has eight variants")
	_expect(bag_instance.charges, 3, "bag starts with three charges")

	for index in 3:
		if not local.use_item(bag_uid, null):
			_fail("bag use %d should succeed" % (index + 1))
		await get_tree().process_frame
		await get_tree().process_frame
	_expect(bag_instance.charges, 0, "bag spends one charge per use")
	_expect(service.active_count(local, &"bag_of_tricks"), 3, "bag keeps three allies alive")

	if local.use_item(bag_uid, null):
		_fail("an empty bag should not summon a fourth creature")
	await get_tree().process_frame
	_expect(service.active_count(local, &"bag_of_tricks"), 3, "a failed bag use adds nothing")

	var rolled_names := {}
	for node in get_tree().get_nodes_in_group(SummonService.SUMMON_GROUP):
		var creature := node as SummonedCreature
		if creature == null or creature.summon_item_id != &"bag_of_tricks":
			continue
		rolled_names[creature.display_name] = true
		if not bag_variants.has(creature.display_name):
			_fail("bag summoned unknown variant '%s'" % creature.display_name)
		else:
			_expect(
				creature.max_hp,
				bag_variants[creature.display_name],
				"bag variant HP for %s" % creature.display_name
			)
	_expect(rolled_names.size() > 0, true, "bag allies carry a variant name")

	# Long rest is the prototype's "next dawn": allies vanish, charges return.
	await get_tree().process_frame
	local.global_position = game.CAMP_POSITION
	await get_tree().process_frame
	local.request_rest(RestController.State.LONG)
	await get_tree().process_frame
	if not local.is_resting():
		_fail("long rest should start after the bag test")
	else:
		local.rest.ends_at_ms = 0
		await get_tree().process_frame
		await get_tree().process_frame
		_expect(service.active_count(local, &"bag_of_tricks"), 0, "long rest dismisses summons")
		_expect(bag_instance.charges, 3, "long rest restores bag charges")

	# --- Elemental Gem: one of four elemental stat blocks -----------------
	local.server_add_item(&"elemental_gem", "Самоцвет элементаля", 1)
	var gem_uid := _uid_for(local, &"elemental_gem")
	var gem_definition := ItemDatabase.find(&"elemental_gem")
	if gem_uid <= 0 or gem_definition == null or gem_definition.summon == null:
		_fail("elemental_gem is missing from the inventory or definitions")
		_finish()
		return
	var gem_variants := {}
	for entry in gem_definition.summon.random_table:
		gem_variants[str(entry.get("name", ""))] = int(entry.get("max_hp", 0))
	_expect(gem_variants.size(), 4, "elemental gem has four variants")

	if not local.use_item(gem_uid, null):
		_fail("elemental gem should summon an elemental")
	await get_tree().process_frame
	await get_tree().process_frame
	var elemental := _first_summon()
	if elemental == null:
		_fail("elemental gem did not create a summon")
	else:
		if not gem_variants.has(elemental.display_name):
			_fail("elemental gem summoned unknown variant '%s'" % elemental.display_name)
		else:
			_expect(
				elemental.max_hp,
				gem_variants[elemental.display_name],
				"elemental gem variant HP"
			)
		_expect(
			local.inventory.get_item_count(&"elemental_gem"),
			0,
			"elemental gem is consumed"
		)
		service.despawn_for_owner(local, &"test")
		await get_tree().process_frame
		_expect(service.total_active(), 0, "elemental gem summon is cleaned up")

	# --- Ring of Djinni Summoning: one legendary ally --------------------
	local.server_add_item(&"ring_of_djinni_summoning", "Кольцо вызова джинна", 1)
	var djinni_uid := _uid_for(local, &"ring_of_djinni_summoning")
	var djinni_instance := local.inventory.find_uid(djinni_uid)
	if djinni_instance == null:
		_fail("ring of djinni summoning was not added")
	else:
		if not local.equipment.attune(djinni_instance, local.inventory):
			_fail("ring of djinni summoning should attune")
		if not local.use_item(djinni_uid, null):
			_fail("ring of djinni summoning should summon")
		await get_tree().process_frame
		await get_tree().process_frame
		var djinni := _first_summon()
		if djinni == null:
			_fail("ring of djinni summoning created no ally")
		else:
			_expect(djinni.display_name, "Джинн", "djinni name")
			_expect(djinni.max_hp, 161, "djinni HP")
			_expect(djinni.armor_class, 17, "djinni AC")
			_expect(djinni.innate_fly_speed_ft, 90, "djinni fly speed")
			_expect(djinni_instance.charges, 0, "djinni ring spends its charge")
			service.despawn_for_owner(local, &"test")
			await get_tree().process_frame
			_expect(service.total_active(), 0, "djinni is cleaned up")

	# --- Dancing Sword: a temporary flying ally ---------------------------
	local.server_add_item(&"dancing_sword", "Танцующий меч", 1)
	var dancing_uid := _uid_for(local, &"dancing_sword")
	var dancing_instance := local.inventory.find_uid(dancing_uid)
	if dancing_instance == null:
		_fail("dancing sword was not added")
	else:
		if not local.equipment.attune(dancing_instance, local.inventory):
			_fail("dancing sword should attune")
		if not local.use_item(dancing_uid, null):
			_fail("dancing sword should summon")
		await get_tree().process_frame
		await get_tree().process_frame
		var dancing := _first_summon()
		if dancing == null:
			_fail("dancing sword created no ally")
		else:
			_expect(dancing.display_name, "Танцующий меч", "dancing sword name")
			_expect(dancing.max_hp, 17, "dancing sword HP")
			_expect(dancing.armor_class, 17, "dancing sword AC")
			_expect(dancing.innate_fly_speed_ft, 30, "dancing sword fly speed")
			_expect(dancing_instance.charges, 0, "dancing sword spends its charge")
			service.despawn_for_owner(local, &"test")
			await get_tree().process_frame
			_expect(service.total_active(), 0, "dancing sword is cleaned up")

	_finish()


func _first_summon() -> SummonedCreature:
	for node in get_tree().get_nodes_in_group(SummonService.SUMMON_GROUP):
		if node is SummonedCreature:
			return node as SummonedCreature
	return null


func _count_summons() -> int:
	var count := 0
	for node in get_tree().get_nodes_in_group(SummonService.SUMMON_GROUP):
		if node is SummonedCreature:
			count += 1
	return count


func _spawn_dummy(game: Node, position: Vector3, hp: int) -> Creature:
	var dummy := Creature.new()
	dummy.name = "Dummy%d" % Time.get_ticks_usec()
	dummy.display_name = "Манекен"
	dummy.nickname = "Манекен"
	dummy.faction = Creature.Faction.MONSTERS
	dummy.creature_kind = Creature.Kind.BEAST
	dummy.max_hp = hp
	dummy.armor_class = 10
	dummy.speed_ft = 30
	game.add_child(dummy)
	dummy.global_position = position
	dummy.current_hp = hp
	return dummy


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


func _uid_for(player: PlayerCharacter, item_id: StringName) -> int:
	var index := player.inventory.find_slot(item_id)
	return player.inventory.slots[index].uid if index >= 0 else 0


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("Summon smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Summon smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
