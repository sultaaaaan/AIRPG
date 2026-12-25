extends Node
## Headless check of fog of war, line of sight, invisibility, cover and master
## overrides (stage F).
##
##   godot --headless --path . res://tools/VisibilitySmoke.tscn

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

	var visibility := game.visibility as VisibilityService
	var local: PlayerCharacter = game._local_player
	var dummy := game.get_node_or_null("TrainingDummy") as Creature
	if visibility == null or local == null or dummy == null:
		_fail("Game.tscn is missing visibility, the player or the dummy")
		return

	# --- distance ---------------------------------------------------------
	dummy.global_position = local.global_position + Vector3(30.0, 0.0, 0.0)
	await get_tree().physics_frame
	visibility.refresh_now()
	_expect(dummy.visible, false, "a distant creature is hidden")

	dummy.global_position = local.global_position + Vector3(4.0, 0.0, 0.0)
	await get_tree().physics_frame
	visibility.refresh_now()
	_expect(dummy.visible, true, "a nearby creature is visible")

	# --- invisibility -----------------------------------------------------
	dummy.apply_invisible(30.0)
	visibility.refresh_now()
	_expect(dummy.visible, false, "invisibility hides the creature")
	dummy.clear_invisibility()
	visibility.refresh_now()
	_expect(dummy.visible, true, "ending invisibility reveals it again")

	# --- line of sight ----------------------------------------------------
	var wall := _make_wall(game, local.global_position + Vector3(2.0, 1.0, 0.0), Vector3(0.2, 3.0, 3.0))
	await get_tree().physics_frame
	visibility.refresh_now()
	_expect(dummy.visible, false, "a wall blocks line of sight")

	# --- cover ------------------------------------------------------------
	var old_z := wall.global_position.z
	wall.global_position = local.global_position + Vector3(2.0, 1.0, 0.45)
	await get_tree().physics_frame
	var cover := VisibilityService.cover_bonus(local.global_position, dummy)
	_expect(cover > 0, true, "a clipped shot counts as cover (got %d)" % cover)
	wall.global_position.z = old_z
	wall.queue_free()
	await get_tree().process_frame
	visibility.refresh_now()
	_expect(dummy.visible, true, "removing the wall restores visibility")

	# --- night and lamps --------------------------------------------------
	var cycle := game.get_node("DayNight") as DayNightCycle
	cycle.cycle_seconds = 0.0
	cycle.set_hour(0.0)
	local.base_darkvision_ft = 0
	local.global_position = Vector3(0.0, 0.0, 30.0)
	dummy.global_position = Vector3(9.0, 0.0, 30.0)
	await get_tree().process_frame
	await get_tree().physics_frame
	_expect(local.darkvision_ft(), 0, "the hero has no darkvision")
	visibility.refresh_now()
	_expect(dummy.visible, false, "at night an unlit creature 9 m away is hidden")
	var torch := (load("res://scenes/Torch.tscn") as PackedScene).instantiate() as NightLight
	torch.position = dummy.global_position + Vector3(1.5, 0.0, 0.0)
	game.add_child(torch)
	visibility.refresh_now()
	_expect(dummy.visible, true, "a torch shows the creature from afar")
	dummy.global_position.x = 13.0
	await get_tree().physics_frame
	visibility.refresh_now()
	_expect(dummy.visible, false, "torch light does not reach past the day range")
	torch.free()
	cycle.set_hour(12.0)

	# --- master overrides -------------------------------------------------
	dummy.global_position = local.global_position + Vector3(30.0, 0.0, 0.0)
	visibility.refresh_now()
	_expect(dummy.visible, false, "the dummy is hidden again")
	visibility.set_master_override(true)
	_expect(dummy.visible, true, "master mode reveals everything")
	visibility.set_master_override(false)
	visibility.refresh_now()
	_expect(dummy.visible, false, "leaving master mode restores fog")

	visibility.force_visible(dummy, true)
	_expect(dummy.visible, true, "the master can force a creature visible")
	visibility.force_visible(dummy, false)
	_expect(dummy.visible, false, "the master can force a creature hidden")
	visibility.clear_forces()


func _make_wall(parent: Node, position: Vector3, size: Vector3) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = "VisibilityWall"
	body.collision_layer = 1
	body.collision_mask = 0
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = size
	shape.shape = box
	body.add_child(shape)
	parent.add_child(body)
	body.global_position = position
	return body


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
	printerr("Visibility smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Visibility smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
