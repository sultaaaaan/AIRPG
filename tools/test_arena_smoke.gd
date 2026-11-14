extends Node
## Headless check of the test-arena helpers: the training dummy and the HUD
## level-up shortcut.
##
##   godot --headless --path . res://tools/TestArenaSmoke.tscn

const DUMMY_RESPAWN_WAIT: float = 3.6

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
	var dummy := game.get_node_or_null("TrainingDummy") as Creature
	if dummy == null:
		_fail("Game.tscn has no TrainingDummy")
		_finish()
		return

	# --- The dummy is a passive monster target ---------------------------
	_expect(dummy.is_alive, true, "dummy starts alive")
	_expect(dummy.max_hp, 60, "dummy HP")
	_expect(dummy.armor_class, 13, "dummy AC")
	_expect(dummy.faction, Creature.Faction.MONSTERS, "dummy is a monster faction")
	_expect(dummy.combat_target, true, "dummy is targetable")
	_expect(dummy.is_in_group("monsters"), true, "dummy joins the monsters group")

	local.global_position = dummy.global_position + Vector3(-1.5, 0.0, 0.0)
	await get_tree().physics_frame
	_expect(local._find_target(), dummy, "dummy is a valid melee target")

	var combat: CombatManager = game.combat_manager
	if not combat.start_combat(local, dummy):
		_fail("combat with the dummy should start")
	else:
		await get_tree().process_frame
		_expect(combat.active, true, "combat is active")
		_expect(dummy in combat.order, true, "dummy is in the combat order")
		combat.end_combat()
		await get_tree().process_frame
		_expect(combat.active, false, "combat ends cleanly")

	# --- The HUD level-up shortcut opens the existing editor -------------
	if game.get_node_or_null("HUD/TopRightMenu/LevelUpButton") == null:
		_fail("HUD has no level-up shortcut")
	else:
		_expect(game.level_up_button.disabled, false, "level-up is enabled out of combat")
		game.level_up_button.pressed.emit()
		await get_tree().process_frame
		_expect(game.level_up_panel.visible, true, "level-up shortcut opens the editor")
		game.level_up_panel.close()
		await get_tree().process_frame

	# --- The dummy respawns after death ----------------------------------
	dummy.receive_damage(dummy.max_hp + 10)
	await get_tree().process_frame
	await get_tree().process_frame
	_expect(dummy.is_alive, false, "dummy can be defeated")
	await get_tree().create_timer(DUMMY_RESPAWN_WAIT).timeout
	_expect(dummy.is_alive, true, "dummy respawns")
	_expect(dummy.current_hp, dummy.max_hp, "dummy respawns at full HP")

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


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("Test arena smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Test arena smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
