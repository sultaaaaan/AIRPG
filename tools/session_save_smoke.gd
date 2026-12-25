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
	local.learn_name(&"elder")
	var saved: Dictionary = game.save_session("smoke")
	_expect(bool(saved.get("ok", false)), true, "session saves: %s" % saved.get("text", ""))
	_expect(session.has_session("smoke"), true, "the save file exists")

	local._set_known_names([])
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
	_expect(local.knows_name(&"elder"), true, "the player remembers learned names")
	_expect(local.food_days, 4, "the player keeps its food days")
	_expect(
		Vector2(local.global_position.x, local.global_position.z).distance_to(Vector2(5, 5)) < 0.5,
		true,
		"the player keeps its position"
	)
	_expect(local.abilities.find(&"invisibility") != null, true, "learned spells survive the session save")
	_expect(local.abilities.find(&"thunderwave") == null, true, "an unpicked spell stays unknown")

	await _check_busy_world(game, master, local)

	# --- version guard ----------------------------------------------------
	var path := session.path_for("bad")
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file != null:
		file.store_string(JSON.stringify({"version": 999}))
		file.close()
	var bad: Dictionary = game.load_session("bad")
	_expect(bool(bad.get("ok", true)), false, "a version mismatch is rejected")
	_expect(str(bad.get("text", "")).contains("версия"), true, "the version error is explicit")


## A save made mid-encounter, loaded while a fight runs and the hero is down.
func _check_busy_world(
	game: Node, master: WorldMasterService, local: PlayerCharacter
) -> void:
	var encounters := game.encounter_service as EncounterService
	encounters.set_process(false)
	encounters.start_encounter(&"skeleton_guard")
	var names := encounters.active_names(&"skeleton_guard").duplicate()
	master.find_creature(names[0]).receive_damage(999)
	var taken := game.get_node("PickupLongbow") as ItemPickup
	var kept := game.get_node("PickupArrows") as ItemPickup
	var arrows := kept.quantity
	var bows := _count(local, &"longbow")
	local.global_position = taken.global_position
	taken.request()
	_expect(taken.taken, true, "the longbow is picked up")
	game.save_session("busy")

	local.global_position = kept.global_position
	kept.request()
	_expect(kept.taken, true, "the arrows are picked up")
	var second := master.find_creature(names[1])
	game.combat_manager.start_combat(local, second)
	_expect(game.combat_manager.active, true, "a fight is running")
	local.receive_damage(local.max_hp)
	_expect(local.is_dying(), true, "the hero is dying")

	game.load_session("busy")
	_expect(game.combat_manager.active, false, "loading ends the fight")
	_expect(local.is_dying(), false, "the loaded hero is not dying")
	_expect(taken.taken, true, "a taken item does not come back")
	_expect(_count(local, &"longbow"), bows + 1, "the picked up longbow is kept")
	_expect(kept.taken, false, "an item taken after the save is back")
	_expect(kept.quantity, arrows, "the returned stack is complete")
	_expect(encounters.is_active(&"skeleton_guard"), true, "the encounter is still running")
	var restored := encounters.active_names(&"skeleton_guard")
	_expect(restored.size(), 1, "the slain skeleton stays dead")
	await get_tree().process_frame
	await get_tree().process_frame
	if restored.size() == 1:
		master.find_creature(restored[0]).receive_damage(999)
		await get_tree().process_frame
		await get_tree().process_frame
	_expect(encounters.is_completed(&"skeleton_guard"), true, "the restored encounter can be won")

	for row in master.list_creatures():
		if str(row["name"]).begins_with("Master"):
			master.despawn_creature(master.find_creature(str(row["name"])))
	await get_tree().process_frame

	# Removing a creature mid-fight must not leave a freed one in the order.
	master.run("spawn goblin 21 0 Первый")
	master.run("spawn goblin 22 0 Второй")
	local.global_position = Vector3(20.0, 0.1, 0.0)
	game.combat_manager.start_combat(local, master.find_creature("Первый"))
	var size: int = game.combat_manager.order.size()
	master.despawn_creature(master.find_creature("Второй"))
	_expect(game.combat_manager.order.size(), size - 1, "a removed creature leaves the order")
	master.despawn_creature(master.find_creature("Первый"))
	_expect(game.combat_manager.active, false, "removing the last enemy ends the fight")
	await get_tree().process_frame


func _count(hero: PlayerCharacter, item_id: StringName) -> int:
	var total := 0
	for slot in hero.inventory.slots:
		if slot.def_id == item_id:
			total += slot.quantity
	return total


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
