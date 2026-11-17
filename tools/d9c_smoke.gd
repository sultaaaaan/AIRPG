extends Node
## Headless check of D9c: X-ray vision, Lantern of Revealing, Potion of
## Clairvoyance and divination-blocking rings/amulet.
##
##   godot --headless --path . res://tools/D9cSmoke.tscn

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
	var visibility := game.visibility as VisibilityService

	await _check_x_ray(local, dummy, visibility)
	await _check_lantern(local, dummy, visibility)
	await _check_clairvoyance(local, dummy, visibility)
	await _check_divination_block(local, game)

	_finish()


# --- x-ray ------------------------------------------------------------------

func _check_x_ray(
	local: PlayerCharacter, dummy: Creature, visibility: VisibilityService
) -> void:
	local.server_add_item(&"ring_of_x_ray_vision", "Кольцо рентгеновского зрения", 1)
	var ring_uid := _uid_for(local, &"ring_of_x_ray_vision")
	local.request_equip_slot(ring_uid, ItemCatalog.Slot.RING_1)
	var ring := local.inventory.find_uid(ring_uid)
	_expect(local.equipment.attune(ring, local.inventory), true, "x-ray ring is attuned")
	await get_tree().process_frame

	# Crate1 at (5, 1, -4) sits between the two creatures.
	local.global_position = Vector3(5.0, 1.0, -2.0)
	dummy.global_position = Vector3(5.0, 1.0, -6.0)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_expect(visibility._is_visible(local, dummy), false, "the crate blocks sight")
	_expect(local.use_item(ring_uid, null), true, "x-ray ring is usable")
	_expect(local.x_ray_active(), true, "x-ray vision is active")
	_expect(visibility._is_visible(local, dummy), true, "x-ray sees through the crate")

	local.x_ray_time = 0.0
	await get_tree().physics_frame
	_expect(visibility._is_visible(local, dummy), false, "expired x-ray stops seeing through walls")
	local.equipment.unequip(ItemCatalog.Slot.RING_1)
	local.equipment.unattune(ring_uid)
	local.server_remove_item(&"ring_of_x_ray_vision", 1)


# --- lantern ----------------------------------------------------------------

func _check_lantern(
	local: PlayerCharacter, dummy: Creature, visibility: VisibilityService
) -> void:
	local.global_position = Vector3(0.0, 1.0, 0.0)
	dummy.global_position = Vector3(0.0, 1.0, 3.0)
	dummy.apply_invisible(60.0)
	await get_tree().physics_frame
	_expect(dummy.is_invisible(), true, "the dummy is invisible")
	_expect(visibility._is_visible(local, dummy), false, "invisible creatures are hidden")

	local.server_add_item(&"lantern_of_revealing", "Фонарь проявления", 1)
	var lantern_uid := _uid_for(local, &"lantern_of_revealing")
	_expect(local.use_item(lantern_uid, null), true, "lantern of revealing is usable")
	_expect(local.reveals_invisible(2.0), true, "lantern reveals invisible creatures in range")
	_expect(visibility._is_visible(local, dummy), true, "the invisible dummy is revealed")

	dummy.global_position = Vector3(0.0, 1.0, 8.0)
	await get_tree().physics_frame
	_expect(
		local.reveals_invisible(8.0),
		false,
		"lantern aura does not reach beyond 30 ft"
	)
	_expect(visibility._is_visible(local, dummy), false, "far invisible creatures stay hidden")

	local.reveal_invisible_time = 0.0
	dummy.clear_invisibility()
	dummy.global_position = dummy.global_position
	local.server_remove_item(&"lantern_of_revealing", 1)
	await get_tree().process_frame


# --- clairvoyance -----------------------------------------------------------

func _check_clairvoyance(
	local: PlayerCharacter, dummy: Creature, visibility: VisibilityService
) -> void:
	local.global_position = Vector3(0.0, 1.0, 0.0)
	dummy.global_position = Vector3(0.0, 1.0, 14.0)
	await get_tree().physics_frame
	await get_tree().physics_frame
	_expect(dummy.is_invisible(), false, "the dummy is visible again")
	_expect(visibility._is_visible(local, dummy), false, "70 ft is outside normal sight")

	local.server_add_item(&"potion_of_clairvoyance", "Зелье ясновидения", 1)
	var potion_uid := _uid_for(local, &"potion_of_clairvoyance")
	_expect(local.use_item(potion_uid, null), true, "clairvoyance potion is usable")
	_expect(local.vision_range_bonus_ft(), 60, "clairvoyance widens the sight radius")
	_expect(visibility._is_visible(local, dummy), true, "clairvoyance sees the far dummy")
	_expect(_uid_for(local, &"potion_of_clairvoyance"), 0, "clairvoyance potion is consumed")

	local.far_sight_time = 0.0
	local.far_sight_bonus_ft = 0
	await get_tree().process_frame


# --- divination block -------------------------------------------------------

func _check_divination_block(local: PlayerCharacter, game: Node) -> void:
	local.server_add_item(&"ring_of_mind_shielding", "Кольцо защиты разума", 1)
	var ring_uid := _uid_for(local, &"ring_of_mind_shielding")
	local.request_equip_slot(ring_uid, ItemCatalog.Slot.RING_1)
	var ring := local.inventory.find_uid(ring_uid)
	_expect(local.equipment.attune(ring, local.inventory), true, "mind shielding is attuned")
	await get_tree().process_frame
	_expect(local.is_divination_blocked(), true, "the ring blocks divination")
	_expect(
		local.equipment.divination_blocked(local.inventory),
		true,
		"equipment reports the divination block"
	)
	local.equipment.unequip(ItemCatalog.Slot.RING_1)
	_expect(local.is_divination_blocked(), false, "unequipped ring stops blocking")
	local.equipment.unattune(ring_uid)
	local.server_remove_item(&"ring_of_mind_shielding", 1)

	local.server_add_item(
		&"amulet_of_proof_against_detection_and_location", "Амулет защиты", 1
	)
	var amulet_uid := _uid_for(local, &"amulet_of_proof_against_detection_and_location")
	local.request_equip_slot(amulet_uid, ItemCatalog.Slot.NECKLACE)
	var amulet := local.inventory.find_uid(amulet_uid)
	local.equipment.attune(amulet, local.inventory)
	await get_tree().process_frame
	_expect(local.is_divination_blocked(), true, "the amulet blocks divination")
	local.equipment.unequip(ItemCatalog.Slot.NECKLACE)
	local.equipment.unattune(amulet_uid)
	local.server_remove_item(&"amulet_of_proof_against_detection_and_location", 1)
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
	printerr("D9c smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("D9c smoke OK — x-ray, lantern, clairvoyance and divination block")
	get_tree().quit(0 if _failures == 0 else 1)
