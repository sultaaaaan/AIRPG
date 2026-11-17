extends Node
## Headless check of the session snapshot (stage E).
##
##   godot --headless --path . res://tools/SessionSaveSmoke.tscn

const TEST_DIR := "user://sessions_test"

var _failures := 0


func _ready() -> void:
	await _run()
	_cleanup()
	_finish()


func _run() -> void:
	SessionSaveService.save_dir = TEST_DIR
	_cleanup()

	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	var draft := _wizard_draft()
	PlayerProfile.draft = draft
	NetworkManager.players = {1: "Тест"}
	NetworkManager.characters = {1: draft.to_payload()}

	var game: Node = (load("res://scenes/Game.tscn") as PackedScene).instantiate()
	add_child(game)
	await get_tree().process_frame
	await get_tree().physics_frame
	await get_tree().physics_frame

	var master := game.world_master as WorldMasterService
	var session := game.session_save as SessionSaveService
	var local: PlayerCharacter = game._local_player
	var dropped: Node3D = game.get_node("DroppedItems")
	if master == null or session == null or local == null:
		_fail("Game.tscn is missing the master, session service or player")
		return

	# --- build a world worth saving --------------------------------------
	var spawn := master.run("spawn goblin 20 0 Тёмный страж")
	_expect(bool(spawn.get("ok", false)), true, "goblin spawns")
	var goblin := master.find_creature("Master1") as MonsterCreature
	if goblin == null:
		_fail("spawned goblin is missing")
		return
	master.run("possess Master1")
	master.run("note Master1 Гоблин у моста")
	goblin.restore_hp(4)

	var potion := ItemInstance.create(ItemDatabase.find(&"potion_of_healing"), 2)
	game.spawn_dropped_item(potion, Vector3(3.0, 0.1, 3.0))
	await get_tree().process_frame
	_expect(dropped.get_child_count() > 0, true, "a dropped item exists before saving")

	local.set_hp_local(7)
	local.food_days = 4
	local.global_position = Vector3(5.0, 0.1, 5.0)
	_expect(local.abilities.find(&"invisibility") != null, true, "a learned spell is known before saving")

	# --- save, mutate, load ----------------------------------------------
	var saved: Dictionary = game.save_session("smoke")
	_expect(bool(saved.get("ok", false)), true, "session saves: %s" % saved.get("text", ""))
	_expect(session.has_session("smoke"), true, "the save file exists")

	master.run("despawn Master1")
	game.clear_dropped_items()
	local.global_position = Vector3.ZERO
	local.set_hp_local(local.max_hp)
	local.food_days = 0
	var forget: Array = local.character.get("learn_spells", [])
	forget.erase("invisibility")
	local.character["learn_spells"] = forget
	local._apply_character_stats()
	await get_tree().process_frame
	_expect(local.abilities.find(&"invisibility") == null, true, "the spell is forgotten before loading")
	_expect(master.find_creature("Master1") == null, true, "the world is cleared before loading")

	var loaded: Dictionary = game.load_session("smoke")
	_expect(bool(loaded.get("ok", false)), true, "session loads: %s" % loaded.get("text", ""))
	var restored := master.find_creature("Master1") as MonsterCreature
	_expect(restored != null, true, "the spawned monster is restored")
	if restored != null:
		_expect(restored.get_display_name(), "Тёмный страж", "the monster keeps its name")
		_expect(restored.current_hp, 4, "the monster keeps its hit points")
		_expect(restored.master_controlled, true, "the monster keeps master control")
		_expect(master.note_for(restored), "Гоблин у моста", "the master note survives")
	_expect(dropped.get_child_count(), 1, "the dropped item is restored")
	_expect(local.current_hp, 7, "the player keeps its hit points")
	_expect(local.food_days, 4, "the player keeps its food days")
	_expect(
		Vector2(local.global_position.x, local.global_position.z).distance_to(Vector2(5, 5)) < 0.5,
		true,
		"the player keeps its position"
	)
	_expect(local.abilities.find(&"invisibility") != null, true, "learned spells survive the session save")
	_expect(local.abilities.find(&"thunderwave") == null, true, "an unpicked spell stays unknown")

	# --- version guard ----------------------------------------------------
	var path := session.path_for("bad")
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file != null:
		file.store_string(JSON.stringify({"version": 999}))
		file.close()
	var bad: Dictionary = game.load_session("bad")
	_expect(bool(bad.get("ok", true)), false, "a version mismatch is rejected")
	_expect(str(bad.get("text", "")).contains("версия"), true, "the version error is explicit")


func _wizard_draft() -> CharacterDraft:
	var draft := CharacterDraft.new()
	draft.character_name = "Волшебник"
	draft.level = 3
	draft.class_data = ClassRepository.find(&"wizard")
	draft.subclass = SubclassRepository.find(&"evocation")
	draft.background = BackgroundRepository.find(&"sage")
	draft.species = SpeciesRepository.find(&"human")
	draft.chosen_size = &"medium"
	draft.chosen_languages = [&"common"]
	draft.apply_standard_array({
		&"strength": 8, &"dexterity": 14, &"constitution": 13,
		&"intelligence": 15, &"wisdom": 12, &"charisma": 10,
	})
	draft.background_targets = [&"intelligence", &"constitution", &"wisdom"]
	draft.skill_choices = [&"arcana", &"investigation"]
	for spell_id in [&"invisibility", &"hold_person", &"scorching_ray", &"shatter"]:
		draft.learn_spell(spell_id)
	return draft


func _cleanup() -> void:
	var dir := DirAccess.open(TEST_DIR)
	if dir == null:
		return
	for file_name in dir.get_files():
		DirAccess.remove_absolute(ProjectSettings.globalize_path("%s/%s" % [TEST_DIR, file_name]))


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("Session save smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Session save smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
