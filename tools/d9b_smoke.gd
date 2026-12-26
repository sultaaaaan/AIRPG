extends Node
## Headless check of the physical item batch (D9b): Rope of Climbing,
## Decanter of Endless Water, Immovable Rod and Wand of Secrets.
##
##   godot --headless --path . res://tools/D9bSmoke.tscn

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

	await _check_rope(local)
	await _check_decanter(local, game)
	await _check_rod(local, game)
	await _check_wand(local, game)

	_finish()


# --- rope -------------------------------------------------------------------

func _check_rope(local: PlayerCharacter) -> void:
	local.server_add_item(&"rope_of_climbing", "Верёвка лазания", 1)
	var rope_uid := _uid_for(local, &"rope_of_climbing")
	_expect(rope_uid > 0, true, "rope is in the inventory")
	_expect(local.climb_speed_ft(), 0, "climb speed starts at zero")
	_expect(local.use_item(rope_uid, null), true, "rope of climbing is usable")
	_expect(local.climb_speed_boost(), local.speed_ft, "rope grants walking-speed climbing")
	_expect(local.climb_speed_ft(), local.speed_ft, "climb speed follows the rope")
	_expect(
		local.inventory.find_uid(rope_uid) != null,
		true,
		"rope of climbing is not consumed"
	)
	local.clear_climb_speed()
	await get_tree().process_frame


# --- decanter ---------------------------------------------------------------

func _check_decanter(local: PlayerCharacter, game: Node) -> void:
	var before := get_tree().get_nodes_in_group("water").size()
	local.server_add_item(&"decanter_of_endless_water", "Графин бесконечной воды", 1)
	var decanter_uid := _uid_for(local, &"decanter_of_endless_water")
	_expect(local.use_item(decanter_uid, null), true, "decanter is usable")
	await get_tree().process_frame
	var water_nodes := get_tree().get_nodes_in_group("water")
	_expect(water_nodes.size(), before + 1, "decanter pours one water body")
	var poured: WaterVolume = null
	for node in water_nodes:
		var water := node as WaterVolume
		if water != null and water.get_parent() != null \
				and water.get_parent().name == "WaterBodies":
			poured = water
	if poured == null:
		_fail("decanter water body is missing")
	else:
		_expect(poured.contains_point(poured.global_position), true, "poured water has volume")
		_expect(poured.size.y > 0.0, true, "poured water has depth")
	_expect(
		game.get_node_or_null("WaterBodies") != null,
		true,
		"water bodies live under the arena root"
	)
	local.server_remove_item(&"decanter_of_endless_water", 1)
	await get_tree().process_frame


# --- immovable rod ----------------------------------------------------------

func _check_rod(local: PlayerCharacter, game: Node) -> void:
	local.server_add_item(&"immovable_rod", "Неподвижный стержень", 1)
	var rod_uid := _uid_for(local, &"immovable_rod")
	_expect(local.use_item(rod_uid, null), true, "immovable rod is usable")
	await get_tree().process_frame
	var rods := game.get_node_or_null("Rods")
	_expect(rods != null, true, "rod root exists")
	_expect(rods.get_child_count() if rods != null else 0, 1, "one rod is fixed in the air")
	var placed: Node3D = null
	if rods != null and rods.get_child_count() > 0:
		placed = rods.get_child(0) as Node3D
	if placed != null:
		_expect(
			placed.global_position.distance_to(local.global_position) < 3.0,
			true,
			"rod is fixed next to the user"
		)
		_expect(placed is StaticBody3D, true, "rod is a solid body")
	await get_tree().process_frame

	_expect(local.use_item(rod_uid, null), true, "rod can be released")
	await get_tree().process_frame
	_expect(
		rods.get_child_count() if rods != null else 0,
		0,
		"releasing removes the fixed rod"
	)
	_expect(
		local.inventory.find_uid(rod_uid) != null,
		true,
		"immovable rod is not consumed"
	)
	local.server_remove_item(&"immovable_rod", 1)
	await get_tree().process_frame


# --- wand of secrets --------------------------------------------------------

func _check_wand(local: PlayerCharacter, game: Node) -> void:
	var cache := game.get_node_or_null("SecretCache") as LootChest
	if cache == null:
		_fail("Game.tscn has no SecretCache")
		return
	_expect(cache.hidden, true, "secret cache is marked hidden")
	_expect(cache.revealed, false, "secret cache starts hidden")
	_expect(cache.visible, false, "secret cache starts invisible")
	_expect(cache.is_in_group("interactables"), false, "hidden cache is not interactable")
	_expect(cache.is_in_group("secret_objects"), true, "hidden cache is a secret object")

	local.server_add_item(&"wand_of_secrets", "Жезл секретов", 1)
	var wand_uid := _uid_for(local, &"wand_of_secrets")
	var wand := local.inventory.find_uid(wand_uid)
	var charges := wand.charges if wand != null else -1
	_expect(charges, 3, "wand of secrets starts with three charges")

	# Far away: the wand spends a charge but reveals nothing.
	local.global_position = Vector3(0.0, 1.0, 0.0)
	await get_tree().physics_frame
	_expect(local.use_item(wand_uid, null), true, "wand of secrets is usable far away")
	await get_tree().process_frame
	_expect(cache.revealed, false, "wand does not reach a far cache")
	var far_wand := local.inventory.find_uid(wand_uid)
	_expect(
		far_wand.charges if far_wand != null else -1,
		charges - 1,
		"wand spends a charge when nothing is found"
	)

	# In range: the cache appears and becomes interactable.
	local.global_position = cache.global_position + Vector3(-2.0, 1.0, 0.0)
	await get_tree().physics_frame
	_expect(local.use_item(wand_uid, null), true, "wand of secrets is usable in range")
	await get_tree().process_frame
	_expect(cache.revealed, true, "wand reveals the secret cache")
	_expect(cache.visible, true, "revealed cache becomes visible")
	_expect(cache.is_in_group("interactables"), true, "revealed cache is interactable")
	_expect(cache.is_available(), true, "revealed cache can be opened")
	_expect(cache.inventory.slots.size() > 0, true, "secret cache has loot")
	var near_wand := local.inventory.find_uid(wand_uid)
	_expect(
		near_wand.charges if near_wand != null else -1,
		charges - 2,
		"wand spends a charge on reveal"
	)
	local.server_remove_item(&"wand_of_secrets", 1)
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
	printerr("D9b smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("D9b smoke OK — rope, decanter, immovable rod and wand of secrets")
	await preload("res://tools/sounds/mixer.gd").drain(get_tree())
	get_tree().quit(0 if _failures == 0 else 1)
