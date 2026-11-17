extends Node
## Headless check of D10a: spell-attack wands and the data-powered artifacts.
##
##   godot --headless --path . res://tools/D10aSmoke.tscn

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
	var dummy := game.get_node_or_null("TrainingDummy") as Creature
	if local == null or dummy == null:
		_fail("Game did not spawn the player or the dummy")
		_finish()
		return

	await _check_wands(local)
	await _check_shooting_stars(local, dummy)
	await _check_elemental_ring(local)
	await _check_wishes(local)
	await _check_summons(local, game)

	_finish()


# --- wands ------------------------------------------------------------------

func _check_wands(local: PlayerCharacter) -> void:
	local.server_add_item(&"wand_of_the_war_mage_plus_2", "Жезл боевого мага +2", 1)
	var wand_uid := _uid_for(local, &"wand_of_the_war_mage_plus_2")
	local.request_equip_slot(wand_uid, ItemCatalog.Slot.MAIN_HAND)
	var wand := local.inventory.find_uid(wand_uid)
	_expect(local.equipment.attune(wand, local.inventory), true, "war mage wand is attuned")
	await get_tree().process_frame
	_expect(
		local.equipment.total_bonus(&"spell_attack", local.inventory, {}),
		2,
		"attuned +2 wand adds two to spell attacks"
	)
	local.equipment.unequip(ItemCatalog.Slot.MAIN_HAND)
	_expect(
		local.equipment.total_bonus(&"spell_attack", local.inventory, {}),
		0,
		"unequipped wand stops adding to spell attacks"
	)
	local.equipment.unattune(wand_uid)
	local.server_remove_item(&"wand_of_the_war_mage_plus_2", 1)
	await get_tree().process_frame


# --- shooting stars ---------------------------------------------------------

func _check_shooting_stars(local: PlayerCharacter, dummy: Creature) -> void:
	local.global_position = Vector3(0.0, 1.0, 0.0)
	dummy.global_position = Vector3(0.0, 1.0, 3.0)
	dummy.current_hp = dummy.max_hp
	await get_tree().physics_frame

	local.server_add_item(&"ring_of_shooting_stars", "Кольцо падающих звёзд", 1)
	var ring_uid := _uid_for(local, &"ring_of_shooting_stars")
	local.request_equip_slot(ring_uid, ItemCatalog.Slot.RING_1)
	var ring := local.inventory.find_uid(ring_uid)
	_expect(local.equipment.attune(ring, local.inventory), true, "shooting stars is attuned")
	await get_tree().process_frame
	var before_hp := dummy.current_hp
	_expect(local.use_item(ring_uid, dummy), true, "shooting stars is usable")
	await get_tree().process_frame
	_expect(dummy.current_hp < before_hp, true, "shooting stars damages the target")
	_expect(local.inventory.find_uid(ring_uid).charges, 4, "shooting stars spends two charges")
	local.equipment.unequip(ItemCatalog.Slot.RING_1)
	local.equipment.unattune(ring_uid)
	local.server_remove_item(&"ring_of_shooting_stars", 1)


# --- elemental command ------------------------------------------------------

func _check_elemental_ring(local: PlayerCharacter) -> void:
	local.server_add_item(&"ring_of_elemental_command", "Кольцо стихий", 1)
	var ring_uid := _uid_for(local, &"ring_of_elemental_command")
	local.request_equip_slot(ring_uid, ItemCatalog.Slot.RING_1)
	var ring := local.inventory.find_uid(ring_uid)
	_expect(local.equipment.attune(ring, local.inventory), true, "elemental ring is attuned")
	await get_tree().process_frame
	_expect(
		local.equipment.has_resistance(&"fire", local.inventory),
		true,
		"elemental ring grants fire resistance"
	)
	_expect(local.modify_incoming_damage(10, &"fire"), 5, "fire damage is halved")
	local.equipment.unequip(ItemCatalog.Slot.RING_1)
	local.equipment.unattune(ring_uid)
	local.server_remove_item(&"ring_of_elemental_command", 1)
	await get_tree().process_frame


# --- three wishes -----------------------------------------------------------

func _check_wishes(local: PlayerCharacter) -> void:
	local.server_add_item(&"ring_of_three_wishes", "Кольцо трёх желаний", 1)
	var ring_uid := _uid_for(local, &"ring_of_three_wishes")
	local._rng.seed = 3
	_expect(local.use_item(ring_uid, null), true, "a wish is usable without attunement")
	await get_tree().process_frame
	_expect(local.inventory.find_uid(ring_uid).charges, 2, "a wish spends one charge")
	_expect(local.x_ray_time >= 0.0, true, "the wish resolves without errors")
	local.server_remove_item(&"ring_of_three_wishes", 1)
	await get_tree().process_frame


# --- summons ----------------------------------------------------------------

func _check_summons(local: PlayerCharacter, game: Node) -> void:
	var service := game.get_node_or_null("SummonService") as SummonService
	if service == null:
		_fail("the arena has no SummonService")
		return

	local.server_add_item(&"staff_of_swarming_insects", "Посох роя насекомых", 1)
	var staff_uid := _uid_for(local, &"staff_of_swarming_insects")
	var staff := local.inventory.find_uid(staff_uid)
	_expect(local.equipment.attune(staff, local.inventory), true, "insect staff is attuned")
	await get_tree().process_frame
	_expect(local.use_item(staff_uid, null), true, "insect staff is usable")
	await get_tree().process_frame
	_expect(
		service.active_count(local, &"staff_of_swarming_insects"),
		2,
		"the staff summons a pair of insects"
	)
	_expect(
		local.inventory.find_uid(staff_uid).charges,
		6,
		"the staff spends four charges"
	)
	service.despawn_for_owner(local, &"staff_of_swarming_insects")
	local.equipment.unattune(staff_uid)
	local.server_remove_item(&"staff_of_swarming_insects", 1)
	await get_tree().process_frame

	local.server_add_item(&"dragon_orb", "Драконий шар", 1)
	var orb_uid := _uid_for(local, &"dragon_orb")
	var orb := local.inventory.find_uid(orb_uid)
	_expect(local.equipment.attune(orb, local.inventory), true, "dragon orb is attuned")
	await get_tree().process_frame
	_expect(local.use_item(orb_uid, null), true, "dragon orb is usable")
	await get_tree().process_frame
	_expect(service.active_count(local, &"dragon_orb"), 1, "the orb summons one dragon")
	_expect(local.inventory.find_uid(orb_uid).charges, 6, "the orb spends one charge")
	service.despawn_for_owner(local, &"dragon_orb")
	local.equipment.unattune(orb_uid)
	local.server_remove_item(&"dragon_orb", 1)
	await get_tree().process_frame


# --- helpers ----------------------------------------------------------------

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
	for instance in player.inventory.slots:
		if instance.def_id == item_id:
			return instance.uid
	return 0


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("D10a smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("D10a smoke OK — war mage wands and data-powered artifacts")
	get_tree().quit(0 if _failures == 0 else 1)
