extends Node
## Headless check of prepared encounters and triggers (stage G).
##
##   godot --headless --path . res://tools/EncounterSmoke.tscn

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

	var service := game.encounter_service as EncounterService
	var master := game.world_master as WorldMasterService
	var local: PlayerCharacter = game._local_player
	if service == null or master == null or local == null:
		_fail("Game.tscn is missing the encounter service, master or player")
		return

	_expect(EncounterCatalog.load_all().size(), 3, "encounter catalog loads")
	_expect(EncounterCatalog.find(&"goblin_patrol") != null, true, "goblin patrol exists")

	# --- manual start and reset ------------------------------------------
	var started := service.start_encounter(&"skeleton_guard")
	_expect(bool(started.get("ok", false)), true, "manual encounter start")
	_expect(service.is_active(&"skeleton_guard"), true, "the encounter is active")
	var names := service.active_names(&"skeleton_guard")
	_expect(names.size(), 2, "two skeletons spawned")
	await _kill_all(names)
	_expect(service.is_completed(&"skeleton_guard"), true, "a cleared encounter is completed")

	var reset := service.reset_encounter(&"skeleton_guard")
	_expect(bool(reset.get("ok", false)), true, "encounter reset")
	_expect(service.is_completed(&"skeleton_guard"), false, "reset clears completion")

	# --- party-entry trigger ---------------------------------------------
	local.global_position = Vector3(12.0, 0.1, 12.0)
	await get_tree().physics_frame
	service.refresh_triggers()
	_expect(service.is_active(&"goblin_patrol"), true, "walking into the radius starts the patrol")
	await _kill_all(service.active_names(&"goblin_patrol"))
	_expect(service.is_completed(&"goblin_patrol"), true, "the patrol completes when cleared")

	# --- markers, panel and save state -----------------------------------
	service.set_markers_visible(true)
	service.set_markers_visible(false)
	var panel: MasterPanel = game.master_panel
	panel.open()
	_expect(panel.encounter_button_count(), 3, "the master panel lists the encounters")
	panel.close()

	var state := service.export_state()
	_expect((state.get("completed", []) as Array).has("goblin_patrol"), true, "completion is exported")
	service.restore_state({})
	_expect(service.is_completed(&"goblin_patrol"), false, "empty state clears completion")
	service.restore_state(state)
	_expect(service.is_completed(&"goblin_patrol"), true, "completion is restored")


func _kill_all(names: Array) -> void:
	for node_name in names:
		for candidate in get_tree().get_nodes_in_group("creatures"):
			if str(candidate.name) == str(node_name):
				(candidate as Creature).receive_damage(999)
	for _index in 4:
		await get_tree().process_frame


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
	printerr("Encounter smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Encounter smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
