extends Node
## Headless end-to-end check of Bag of Beans (S3c).
##
##   godot --headless --path . res://tools/BagOfBeansSmoke.tscn
##
## Verifies the d100 range data, bean spending, the treant summon row, a
## data-only row, the planting-on-the-ground rule and that beans never recharge.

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

	var bag_id := &"bag_of_beans"
	local.server_add_item(bag_id, "Сумка бобов", 1)
	var bag_uid := _uid_for(local, bag_id)
	var bag_instance := local.inventory.find_uid(bag_uid)
	var bag_definition := ItemDatabase.find(bag_id)
	if bag_instance == null or bag_definition == null or bag_definition.random_effect == null:
		_fail("bag_of_beans is missing from the inventory or definitions")
		_finish()
		return
	_expect(bag_instance.charges, 9, "bag starts with nine beans")

	# --- Treant row: 11-20 creates one plant ally -------------------------
	if not _seed_for_range(local, 11, 20):
		_fail("could not find an RNG seed for the treant row")
		_finish()
		return
	if not local.use_item(bag_uid, null):
		_fail("planting a bean should produce an effect")
	await get_tree().process_frame
	await get_tree().process_frame
	_expect(bag_instance.charges, 8, "planting spends one bean")
	_expect(local.inventory.get_item_count(bag_id), 1, "the bag is not consumed")
	_expect(service.active_count(local, bag_id), 1, "the treant row creates one ally")

	var treant: SummonedCreature = null
	for node in get_tree().get_nodes_in_group(SummonService.SUMMON_GROUP):
		var creature := node as SummonedCreature
		if creature != null and creature.summon_item_id == bag_id:
			treant = creature
			break
	if treant == null:
		_fail("the treant was not created")
	else:
		_expect(treant.display_name, "Триент", "treant name")
		_expect(treant.max_hp, 138, "treant HP")
		_expect(treant.armor_class, 16, "treant AC")
		_expect(treant.damage_dice, "3d6", "treant damage")
		_expect(treant.faction, Creature.Faction.PLAYERS, "treant is an ally")
		_expect(treant.has_flight(), false, "treant stays on the ground")

	# A second treant row is still a real outcome: the bean is spent even
	# though max_active keeps the existing treant.
	_expect(_seed_for_range(local, 11, 20), true, "found a second treant seed")
	if not local.use_item(bag_uid, null):
		_fail("a duplicate treant row should still resolve")
	await get_tree().process_frame
	_expect(bag_instance.charges, 7, "duplicate treant row spends a bean")
	_expect(service.active_count(local, bag_id), 1, "max_active keeps one treant")

	# --- Data-only row still reports the rolled outcome -------------------
	_expect(_seed_for_range(local, 31, 40), true, "found a seed for the campfire row")
	var campfire := local._use_random_effect_item(bag_definition, bag_instance, local)
	_expect(bool(campfire.get("ok", false)), true, "campfire row resolves")
	_expect(str(campfire.get("text", "")).contains("костёр"), true, "campfire row reports a campfire")

	# A real use spends a bean and does not add another creature.
	_expect(_seed_for_range(local, 31, 40), true, "found a second campfire seed")
	if not local.use_item(bag_uid, null):
		_fail("a data-only bean should still be usable")
	await get_tree().process_frame
	_expect(bag_instance.charges, 6, "the campfire bean is spent")
	_expect(service.active_count(local, bag_id), 1, "data-only rows add no ally")

	# --- Planting requires the ground -------------------------------------
	local.apply_flight(5.0, 30)
	await get_tree().physics_frame
	if local.use_item(bag_uid, null):
		_fail("a bean should not be plantable in mid-air")
	_expect(bag_instance.charges, 6, "a blocked plant spends no bean")
	local.clear_flight()
	await get_tree().physics_frame

	# --- Beans are a finite resource: a long rest does not refill them ----
	local.global_position = game.CAMP_POSITION
	await get_tree().process_frame
	local.request_rest(RestController.State.LONG)
	await get_tree().process_frame
	if not local.is_resting():
		_fail("long rest should start after the bean test")
	else:
		local.rest.ends_at_ms = 0
		await get_tree().process_frame
		await get_tree().process_frame
		_expect(service.active_count(local, bag_id), 0, "long rest dismisses the treant")
		_expect(bag_instance.charges, 6, "long rest does not refill beans")

	_finish()


## Seeds the player RNG so the next d100 roll lands in [minimum, maximum].
func _seed_for_range(player: PlayerCharacter, minimum: int, maximum: int) -> bool:
	var probe := RandomNumberGenerator.new()
	for candidate in 5000:
		probe.seed = candidate
		var roll := probe.randi_range(1, 100)
		if roll >= minimum and roll <= maximum:
			player._rng.seed = candidate
			return true
	return false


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
	printerr("Bag of Beans smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Bag of Beans smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
