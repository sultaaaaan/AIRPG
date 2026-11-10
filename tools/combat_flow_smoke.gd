extends Node
## Headless end-to-end check of the arena's turn-based combat wiring.
##
##   godot --headless --path . res://tools/CombatFlowSmoke.tscn
##
## Spawns one player into Game.tscn, lets the skeleton start the encounter,
## checks the queue/HUD and ends combat.

var _failures := 0


func _ready() -> void:
	PlayerProfile.persistence_enabled = false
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
	var combat: CombatManager = game.combat_manager
	if combat == null:
		_fail("Game has no CombatManager")
		_finish()
		return

	for _index in 180:
		await get_tree().physics_frame
		if combat.active:
			break
	if not combat.active:
		_fail("skeleton should start combat near the player")
		_finish()
		return
	if combat.queue_entries().is_empty():
		_fail("combat queue is empty")
	if combat.current_creature() == null:
		_fail("combat has no current creature")

	await get_tree().process_frame
	if not game.combat_hud.turn_panel.visible:
		_fail("CombatHUD should show the turn panel during combat")
	if game.ability_bar._buttons.size() != 16:
		_fail("Action grid should have 16 slots, got %d" % game.ability_bar._buttons.size())
	if not game.ability_bar.has_action_text("АТАКА"):
		_fail("Action grid is missing Attack")
	if not game.ability_bar.has_action_text("ЗАВЕРШИТЬ"):
		_fail("Action grid is missing End Turn")
	if game.get_node_or_null("HUD/CombatLogPanel") == null:
		_fail("HUD is missing CombatLogPanel")
	if game.get_node_or_null("HUD/HintPlate") == null:
		_fail("HUD is missing the transient hint plate")

	game.inventory_panel.open_nearby()
	if not game.inventory_panel.visible:
		_fail("Inventory should open")
	if game.inventory_panel._equipment_grid.get_child_count() != 11:
		_fail("Inventory should show 11 equipment slots")
	if game.inventory_panel._level_button == null:
		_fail("Inventory should expose the level-up button")
	if not game.inventory_panel._level_button.disabled:
		_fail("Level-up should be disabled during combat")

	# New equipment slots accept items and recalculate AC.
	local.request_equip_slot(_uid_for(local, &"chain_mail"), ItemCatalog.Slot.ARMOR)
	local.request_equip_slot(_uid_for(local, &"greatsword"), ItemCatalog.Slot.MAIN_HAND)
	if local.armor_id != &"chain_mail":
		_fail("Armor slot did not accept chain mail")
	if local.weapon_id != &"greatsword":
		_fail("Main-hand slot did not accept the greatsword")
	local.request_unequip(ItemCatalog.Slot.ARMOR)
	if local.armor_id != &"":
		_fail("Armor slot did not unequip")

	if not game.try_close_top_ui() or game.inventory_panel.visible:
		_fail("Esc priority should close the inventory first")

	# Killing the last enemy must close combat without pressing End Turn.
	var skeleton: UndeadSkeleton = game.get_node_or_null("UndeadSkeleton")
	if skeleton == null:
		_fail("Game has no UndeadSkeleton")
	else:
		skeleton.receive_damage(skeleton.max_hp + 100)
		await get_tree().process_frame
		await get_tree().process_frame
		if combat.active:
			_fail("combat should end immediately after the last enemy dies")

	# After combat, the level-up button becomes usable and opens the editor.
	game.inventory_panel.open_nearby()
	await get_tree().process_frame
	if game.inventory_panel._level_button.disabled:
		_fail("Level-up should be available after combat")
	game.inventory_panel._on_level_up_pressed()
	await get_tree().process_frame
	if not game.level_up_panel.visible:
		_fail("Level-up should open the in-game character editor")
	# Esc closes the editor first, leaving the inventory open.
	if not game.try_close_top_ui() or game.level_up_panel.visible:
		_fail("Esc should close the level-up editor first")
	game.inventory_panel._on_level_up_pressed()
	await get_tree().process_frame
	game.level_up_panel._on_confirm_pressed()
	await get_tree().process_frame
	await get_tree().process_frame
	if PlayerProfile.draft.level != 2 or local.level != 2:
		_fail("Level-up should raise the hero to level 2")
	game.inventory_panel.close()

	combat.end_combat()
	if combat.active:
		_fail("combat should end")
	_finish()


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


func _fail(message: String) -> void:
	printerr("Combat flow smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Combat flow smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
