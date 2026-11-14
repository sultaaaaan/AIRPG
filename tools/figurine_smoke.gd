extends Node
## Headless end-to-end check of Figurine of Wondrous Power (S3b).
##
##   godot --headless --path . res://tools/FigurineSmoke.tscn
##
## Verifies that a figurine is reusable (not consumed), spends one dawn charge,
## creates exactly one ally, creates a pair for Golden Lions, enforces the
## per-item limit, and gets its charge back after a long rest.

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

	# --- Bronze Griffon: one reusable ally --------------------------------
	var griffon_id := &"figurine_of_wondrous_power_bronze_griffon"
	local.server_add_item(griffon_id, "Бронзовый грифон (фигурка)", 1)
	var griffon_uid := _uid_for(local, griffon_id)
	var griffon_instance := local.inventory.find_uid(griffon_uid)
	if griffon_instance == null:
		_fail("bronze griffon figurine was not added to the inventory")
		_finish()
		return
	_expect(griffon_instance.charges, 1, "figurine starts with one dawn charge")

	if not local.use_item(griffon_uid, null):
		_fail("using the bronze griffon figurine should create a summon")
	await get_tree().process_frame
	await get_tree().process_frame

	var griffons := _summons_for(griffon_id)
	if griffons.size() != 1:
		_fail("bronze griffon should create exactly one ally (got %d)" % griffons.size())
	elif griffons[0] == null:
		_fail("bronze griffon summon is not a SummonedCreature")
	else:
		var griffon := griffons[0]
		_expect(griffon.max_hp, 59, "bronze griffon HP")
		_expect(griffon.armor_class, 12, "bronze griffon AC")
		_expect(griffon.damage_dice, "2d6", "bronze griffon damage")
		_expect(griffon.display_name, "Бронзовый грифон", "bronze griffon name")
		_expect(griffon.duration_sec, 21600.0, "bronze griffon duration")
		_expect(griffon.faction, Creature.Faction.PLAYERS, "bronze griffon is an ally")
		_expect(griffon.get_owner_creature(), local, "bronze griffon resolves its owner")
		_expect(griffon.has_flight(), true, "bronze griffon has innate flight")
		_expect(griffon.flight_speed_ft(), 80, "bronze griffon fly speed")
		var start_y := griffon.global_position.y
		for _frame in 30:
			await get_tree().physics_frame
		_expect(
			griffon.global_position.y > start_y + 0.6,
			true,
			"bronze griffon hovers above the floor"
		)
	_expect(local.inventory.get_item_count(griffon_id), 1, "figurine is not consumed")
	_expect(griffon_instance.charges, 0, "use spends the dawn charge")

	if local.use_item(griffon_uid, null):
		_fail("the figurine should not be reusable until dawn")
	await get_tree().process_frame
	_expect(_summons_for(griffon_id).size(), 1, "blocked reuse creates no second ally")

	# --- Long rest is "next dawn": ally leaves, charge returns -----------
	await get_tree().process_frame
	local.global_position = game.CAMP_POSITION
	await get_tree().process_frame
	local.request_rest(RestController.State.LONG)
	await get_tree().process_frame
	if not local.is_resting():
		_fail("long rest should start after the griffon test")
	else:
		local.rest.ends_at_ms = 0
		await get_tree().process_frame
		await get_tree().process_frame
		_expect(_summons_for(griffon_id).size(), 0, "long rest dismisses the figurine ally")
		_expect(griffon_instance.charges, 1, "long rest restores the figurine charge")

	# --- Golden Lions: one use creates a pair ----------------------------
	var lions_id := &"figurine_of_wondrous_power_golden_lions"
	local.server_add_item(lions_id, "Золотые львы (фигурка)", 1)
	var lions_uid := _uid_for(local, lions_id)
	var lions_instance := local.inventory.find_uid(lions_uid)
	if lions_instance == null:
		_fail("golden lions figurine was not added to the inventory")
		_finish()
		return

	if not local.use_item(lions_uid, null):
		_fail("using the golden lions figurine should create a pair")
	await get_tree().process_frame
	await get_tree().process_frame

	var lions := _summons_for(lions_id)
	_expect(lions.size(), 2, "golden lions create exactly two allies")
	for lion in lions:
		if lion == null:
			_fail("golden lion summon is not a SummonedCreature")
			continue
		_expect(lion.max_hp, 26, "golden lion HP")
		_expect(lion.armor_class, 12, "golden lion AC")
		_expect(lion.damage_dice, "1d8", "golden lion damage")
		_expect(lion.display_name, "Золотой лев", "golden lion name")
		_expect(lion.has_flight(), false, "golden lion stays on the ground")
	_expect(local.inventory.get_item_count(lions_id), 1, "golden lions figurine is not consumed")
	_expect(lions_instance.charges, 0, "one charge covers the whole pair")

	# Refill the charge by hand to prove the active limit, not charges,
	# blocks a third lion.
	lions_instance.charges = 1
	if local.use_item(lions_uid, null):
		_fail("the pair limit should block another use")
	await get_tree().process_frame
	_expect(_summons_for(lions_id).size(), 2, "the pair limit keeps exactly two allies")

	# --- Fixed stat blocks are data-driven for all nine figures ----------
	var expected := {
		&"figurine_of_wondrous_power_ebony_fly": [19, 11],
		&"figurine_of_wondrous_power_ivory_goats": [39, 11],
		&"figurine_of_wondrous_power_marble_elephant": [76, 12],
		&"figurine_of_wondrous_power_obsidian_steed": [68, 13],
		&"figurine_of_wondrous_power_onyx_dog": [5, 12],
		&"figurine_of_wondrous_power_serpentine_owl": [19, 12],
		&"figurine_of_wondrous_power_silver_raven": [1, 12],
	}
	for item_id in expected:
		var definition := ItemDatabase.find(item_id)
		if definition == null or definition.summon == null:
			_fail("figurine %s is missing its summon profile" % item_id)
			continue
		_expect(
			int(definition.summon.stats.get("max_hp", 0)),
			int(expected[item_id][0]),
			"%s HP data" % item_id
		)
		_expect(
			int(definition.summon.stats.get("armor_class", 0)),
			int(expected[item_id][1]),
			"%s AC data" % item_id
		)
		_expect(definition.summon.spawn_count, 1, "%s spawns one ally" % item_id)
		_expect(definition.summon.random_table.size(), 0, "%s has a fixed statblock" % item_id)

	service.despawn_for_owner(local, &"test")
	await get_tree().process_frame
	_finish()


func _summons_for(item_id: StringName) -> Array[SummonedCreature]:
	var found: Array[SummonedCreature] = []
	for node in get_tree().get_nodes_in_group(SummonService.SUMMON_GROUP):
		var creature := node as SummonedCreature
		if creature != null and creature.summon_item_id == item_id:
			found.append(creature)
	return found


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
	printerr("Figurine smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Figurine smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
