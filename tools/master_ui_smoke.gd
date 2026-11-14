extends Node
## Headless check of the master-mode camera and overlay.
##
##   godot --headless --path . res://tools/MasterUiSmoke.tscn
##
## Covers host permission, camera switching, the spawn palette, spawn by id,
## selection, inspector, possession, notes, combat controls and closing the
## mode.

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

	var panel := game.get_node_or_null("MasterPanel") as MasterPanel
	var local: PlayerCharacter = game._local_player
	if panel == null or local == null:
		_fail("Game.tscn is missing the master panel or the local player")
		return

	_expect(game.is_master_mode(), false, "master mode starts disabled")
	_expect(game.set_master_mode(true), true, "the host can enter master mode")
	_expect(game.is_master_mode(), true, "master mode is on")
	_expect(panel.visible, true, "the master overlay is visible")
	_expect(game.master_camera.current, true, "the free camera becomes current")
	_expect(local.control_locked, true, "the local hero stops taking input")

	_expect(panel.monster_count() >= 51, true, "the spawn palette sees the catalog")
	_expect(panel.spawn_button_count() >= 51, true, "the palette lists every monster")

	# --- spawn and selection --------------------------------------------
	game.master_camera.global_position = Vector3(0.0, 24.0, 14.0)
	var spawn_result: Dictionary = game.master_spawn("goblin")
	_expect(bool(spawn_result.get("ok", false)), true, "spawn from the palette succeeds: %s" % spawn_result.get("text", ""))
	var goblin: Variant = spawn_result.get("creature")
	if not (goblin is MonsterCreature):
		_fail("palette spawn did not return a MonsterCreature")
		return
	_expect(panel.selected_creature(), goblin, "the spawned monster becomes selected")
	panel.refresh()
	_expect(panel.inspector_text().contains("HP"), true, "the inspector shows hit points")
	_expect(panel.inspector_text().contains("humanoid"), true, "the inspector shows the creature kind")

	# --- possession and notes -------------------------------------------
	var possessed: Dictionary = game.world_master.possess(goblin)
	_expect(bool(possessed.get("ok", false)), true, "the inspector can possess a monster")
	panel.refresh()
	_expect(panel.inspector_text().contains("под мастером"), true, "the inspector marks master control")

	var note_result: Dictionary = game.world_master.set_note(goblin, "Гоблин у моста")
	_expect(bool(note_result.get("ok", false)), true, "a master note is saved")
	panel.refresh()
	_expect(game.world_master.note_for(goblin), "Гоблин у моста", "the note round-trips")

	# --- combat controls -------------------------------------------------
	local.global_position = goblin.global_position + Vector3(0.0, 0.0, 1.0)
	await get_tree().physics_frame
	var fight: Dictionary = game.world_master.start_combat(goblin)
	_expect(bool(fight.get("ok", false)) or game.combat_manager.active, true, "combat starts from the overlay")
	panel.refresh()
	_expect(panel.queue_text().contains("Раунд"), true, "the combat panel shows the round")

	game.world_master.end_combat()
	panel.refresh()
	_expect(game.combat_manager.active, false, "combat ends from the panel")

	# --- closing ----------------------------------------------------------
	_expect(game.try_close_top_ui(), true, "Esc priority closes master mode first")
	_expect(game.is_master_mode(), false, "master mode is off")
	_expect(panel.visible, false, "the overlay is hidden")
	_expect(game.arena_camera.current, true, "the follow camera is restored")
	_expect(local.control_locked, false, "the local hero takes input again")

	game.world_master.despawn_creature(goblin)
	await get_tree().process_frame


# --- harness ----------------------------------------------------------------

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
	printerr("Master UI smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Master UI smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
