extends Node
## Headless check of the M1 world-master foundation.
##
##   godot --headless --path . res://tools/WorldMasterSmoke.tscn
##
## Covers the command parser, permissions, spawn/despawn, possession (AI does
## not take the master's turn), manual attacks, teleport, item grants, combat
## start/end, master notes and the creature list.

var _failures := 0


func _ready() -> void:
	_test_parser()
	await _test_service()
	_finish()


# --- parser -----------------------------------------------------------------

func _test_parser() -> void:
	var spawn := MasterCommand.parse("spawn skeleton 1.5 -2 Тёмный страж")
	_expect(bool(spawn.get("ok", false)), true, "parser accepts spawn")
	_expect(spawn.get("type"), "skeleton", "parser reads the spawn type")
	_expect(spawn.get("display_name"), "Тёмный страж", "parser keeps spaces in the display name")
	var point: Vector3 = spawn.get("position", Vector3.ZERO)
	_expect(is_equal_approx(point.x, 1.5) and is_equal_approx(point.z, -2.0), true, "parser reads coordinates")

	_expect(bool(MasterCommand.parse("spawn skeleton abc 2").get("ok", true)), false, "bad coordinates are rejected")
	_expect(bool(MasterCommand.parse("nope").get("ok", true)), false, "unknown commands are rejected")
	_expect(bool(MasterCommand.parse("give Тест potion 0").get("ok", true)), false, "zero quantity is rejected")
	_expect(bool(MasterCommand.parse("teleport Master1 1").get("ok", true)), false, "teleport needs both coordinates")
	_expect(bool(MasterCommand.parse("").get("ok", true)), false, "empty input is rejected")

	var note := MasterCommand.parse("note Master1 страж у моста")
	_expect(note.get("text"), "страж у моста", "note text keeps its spaces")
	_expect(bool(MasterCommand.parse("attack Master1").get("ok", true)), false, "attack needs a target")
	_expect(str(MasterCommand.help_text()).contains("possess"), true, "help lists possess")


# --- service ----------------------------------------------------------------

func _test_service() -> void:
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

	var master := game.get_node_or_null("WorldMasterService") as WorldMasterService
	var combat: CombatManager = game.combat_manager
	var local: PlayerCharacter = game._local_player
	if master == null or combat == null or local == null:
		_fail("Game.tscn is missing the master service, combat manager or local player")
		return

	_expect(master.is_master_peer(1), true, "peer 1 is the master")
	_expect(master.is_master_peer(0), true, "local calls count as master calls")
	_expect(master.is_master_peer(2), false, "clients are rejected")

	# --- spawn -----------------------------------------------------------
	var spawn_result := master.run("spawn skeleton 20 0 Тёмный страж")
	_expect(bool(spawn_result.get("ok", false)), true, "spawn command succeeds: %s" % spawn_result.get("text", ""))
	var skeleton := master.find_creature("Master1") as Creature
	if skeleton == null:
		_fail("spawned skeleton is missing")
		return
	_expect(master.find_creature("Тёмный страж"), skeleton, "creatures are found by display name")
	_expect(skeleton.get_display_name(), "Тёмный страж", "spawn applies the display name")
	_expect(skeleton.faction, Creature.Faction.MONSTERS, "spawned skeleton is a monster")
	_expect(
		Vector2(skeleton.global_position.x, skeleton.global_position.z).distance_to(Vector2(20, 0)) < 0.5,
		true,
		"spawn uses the requested position"
	)

	_expect(bool(master.run("spawn dragon 0 0").get("ok", true)), false, "unknown spawn type is rejected")
	_expect(bool(master.run("despawn Боец").get("ok", true)), false, "players cannot be despawned")
	_expect(bool(master.run("attack Master1 Боец").get("ok", true)), false, "attack requires possession")

	# --- possession ------------------------------------------------------
	var possess := master.run("possess Master1")
	_expect(bool(possess.get("ok", false)), true, "possess succeeds: %s" % possess.get("text", ""))
	_expect(skeleton.master_controlled, true, "possessed flag is set")
	_expect(bool(master.run("possess Master1").get("ok", true)), false, "double possession is rejected")

	var note := master.run("note Master1 Тёмный страж у моста")
	_expect(bool(note.get("ok", false)), true, "note is accepted")
	_expect(master.note_for(skeleton), "Тёмный страж у моста", "note round-trips")

	# --- teleport --------------------------------------------------------
	master.run("teleport Master1 1 0")
	master.run("teleport Боец 0 0")
	_expect(
		Vector2(skeleton.global_position.x, skeleton.global_position.z).distance_to(Vector2(1, 0)) < 0.5,
		true,
		"creature teleport moves the skeleton"
	)
	_expect(
		Vector2(local.global_position.x, local.global_position.z).distance_to(Vector2(0, 0)) < 0.5,
		true,
		"player teleport moves the character"
	)

	# --- combat with a possessed creature --------------------------------
	# Start combat in the same frame: the skeleton would aggro on its own on the
	# next physics tick, and the command must be the one that starts the fight.
	var fight := master.run("fight Master1 Боец")
	_expect(bool(fight.get("ok", false)), true, "fight starts: %s" % fight.get("text", ""))
	_expect(combat.active, true, "combat is active")

	for _step in 4:
		if not combat.active or combat.current_creature() == skeleton:
			break
		combat.end_turn()
		await get_tree().process_frame
	_expect(combat.current_creature(), skeleton, "the skeleton's turn is current")

	# AI waits 0.7 s before acting; a possessed creature must keep the turn.
	await get_tree().create_timer(0.9).timeout
	_expect(combat.current_creature(), skeleton, "AI does not take the master's turn")
	_expect(skeleton.action_available, true, "possessed creature keeps its action")

	var attack := master.run("attack Master1 Боец")
	_expect(bool(attack.get("ok", false)), true, "master attack resolves: %s" % attack.get("text", ""))
	_expect(skeleton.action_available, false, "master attack spends the action")

	# Move the skeleton out of aggro before ending combat, otherwise it starts
	# the fight again on the next physics tick.
	master.run("teleport Master1 20 0")
	_expect(bool(master.run("endfight").get("ok", false)), true, "endfight succeeds")
	await get_tree().process_frame
	_expect(combat.active, false, "combat is finished")

	var release := master.run("release Master1")
	_expect(bool(release.get("ok", false)), true, "release succeeds")
	_expect(skeleton.master_controlled, false, "release clears the possessed flag")

	# --- items, list, despawn -------------------------------------------
	var potions_before := local.inventory.get_item_count(&"potion_of_healing")
	var give := master.run("give Боец potion_of_healing 2")
	_expect(bool(give.get("ok", false)), true, "give succeeds: %s" % give.get("text", ""))
	_expect(local.inventory.get_item_count(&"potion_of_healing"), potions_before + 2, "give adds items")
	_expect(bool(master.run("give Боец no_such_item 1").get("ok", true)), false, "unknown items are rejected")

	var list_result := master.run("list")
	_expect(bool(list_result.get("ok", false)), true, "list succeeds")
	_expect(str(list_result.get("text", "")).contains("Master1"), true, "list includes the skeleton")

	_expect(bool(master.run("despawn Master1").get("ok", false)), true, "despawn succeeds")
	await get_tree().process_frame
	_expect(is_instance_valid(skeleton), false, "despawned creature is freed")

	_expect(str(master.run("help").get("text", "")).contains("teleport"), true, "help lists commands")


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
	printerr("World master smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("World master smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
