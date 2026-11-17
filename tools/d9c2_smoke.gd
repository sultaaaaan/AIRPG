extends Node
## Headless check of D9c2: the Helm of Comprehending Languages unlocks a
## foreign-language dialogue, and the Hat of Disguise hides the wearer's name.
##
##   godot --headless --path . res://tools/D9c2Smoke.tscn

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
	var wanderer := game.get_node_or_null("ElvenWanderer") as DialogueNpc
	var service := game.dialogue_service as DialogueService
	var panel := game.dialogue_panel as DialoguePanel
	if local == null or wanderer == null or service == null or panel == null:
		_fail("Game is missing the player, the wanderer or the dialogue service")
		_finish()
		return

	await _check_languages(local, wanderer, service, panel, game)
	await _check_disguise(local, game)

	_finish()


# --- languages --------------------------------------------------------------

func _check_languages(
	local: PlayerCharacter, wanderer: DialogueNpc, service: DialogueService,
	panel: DialoguePanel, game: Node
) -> void:
	_expect(local.understands_language(&"common"), true, "everyone speaks common")
	_expect(local.understands_language(&"dwarvish"), true, "dwarf knows dwarvish")
	_expect(local.understands_language(&"elvish"), false, "dwarf does not know elvish")
	var languages := local.known_languages()
	_expect(&"common" in languages, true, "known languages include common")
	_expect(&"elvish" in languages, false, "known languages exclude elvish")

	# Without the helm the NPC speech is replaced by a language notice.
	local.global_position = wanderer.global_position + Vector3(1.0, 0.0, 0.0)
	await get_tree().physics_frame
	_expect(service.start_dialogue(local, wanderer), true, "the elven dialogue starts")
	_expect(
		panel.current_text().contains("Незнакомая речь"),
		true,
		"unknown language hides the NPC text"
	)
	_expect(
		panel.current_text().contains("Эльфийский"),
		true,
		"the notice names the language"
	)
	game.try_close_top_ui()
	await get_tree().process_frame

	# Helm of Comprehending Languages unlocks the text.
	local.server_add_item(&"helm_of_comprehending_languages", "Шлем понимания языков", 1)
	var helm_uid := _uid_for(local, &"helm_of_comprehending_languages")
	local.request_equip_slot(helm_uid, ItemCatalog.Slot.HEAD)
	await get_tree().process_frame
	_expect(local.understands_language(&"elvish"), true, "helm unlocks elvish")
	_expect(service.start_dialogue(local, wanderer), true, "dialogue restarts with the helm")
	_expect(
		panel.current_text().contains("Звёзды"),
		true,
		"the elven text is readable with the helm"
	)
	game.try_close_top_ui()
	local.server_remove_item(&"helm_of_comprehending_languages", 1)
	await get_tree().process_frame


# --- disguise ---------------------------------------------------------------

func _check_disguise(local: PlayerCharacter, game: Node) -> void:
	var real_name := local.get_display_name()
	_expect(real_name, "Боец", "the character starts under its own name")

	local.server_add_item(&"hat_of_disguise", "Шляпа маскировки", 1)
	var hat_uid := _uid_for(local, &"hat_of_disguise")
	local.request_equip_slot(hat_uid, ItemCatalog.Slot.HEAD)
	var hat := local.inventory.find_uid(hat_uid)
	_expect(local.equipment.attune(hat, local.inventory), true, "hat of disguise is attuned")
	await get_tree().process_frame
	_expect(local.get_display_name(), "Неизвестный", "the hat hides the name")
	_expect(local.name_label.text, "Неизвестный", "the 3D name label is hidden")
	_expect(local.understands_language(&"elvish"), false, "the hat does not translate")

	local.equipment.unequip(ItemCatalog.Slot.HEAD)
	await get_tree().process_frame
	_expect(local.get_display_name(), "Боец", "removing the hat restores the name")
	local.equipment.unattune(hat_uid)
	local.server_remove_item(&"hat_of_disguise", 1)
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
	printerr("D9c2 smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("D9c2 smoke OK — language helm and disguise hat")
	get_tree().quit(0 if _failures == 0 else 1)
