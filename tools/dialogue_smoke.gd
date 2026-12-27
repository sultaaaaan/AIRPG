extends Node
## Headless check of the dialogue runtime and a skill-check option (stage G).
##
##   godot --headless --path . res://tools/DialogueSmoke.tscn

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

	var service := game.dialogue_service as DialogueService
	var panel := game.dialogue_panel as DialoguePanel
	var encounters := game.encounter_service as EncounterService
	var local: PlayerCharacter = game._local_player
	var elder := game.get_node_or_null("Elder") as DialogueNpc
	if service == null or panel == null or encounters == null or local == null or elder == null:
		_fail("Game.tscn is missing dialogue/encounter nodes or the player")
		return
	_expect(elder.prompt_text().contains("поговорить"), true, "the NPC has a talk prompt")

	local.global_position = elder.global_position + Vector3(2.0, 0.0, 0.0)
	await get_tree().physics_frame
	game._update_interaction_prompt()
	_expect(game.interact_hint.text, elder.prompt_text(), "standing next to the NPC offers to talk")
	var height: float = game.arena_camera.global_position.y
	_wheel(game, MOUSE_BUTTON_WHEEL_DOWN, 30)
	_expect(is_equal_approx(game._camera_zoom, 2.0), true, "the wheel zooms out to the limit")
	await get_tree().create_timer(0.3).timeout
	_expect(game.arena_camera.global_position.y > height + 3.0, true, "zooming out raises the camera")
	_wheel(game, MOUSE_BUTTON_WHEEL_UP, 30)
	_expect(is_equal_approx(game._camera_zoom, 0.6), true, "the wheel zooms in to the limit")

	await _check_camera_look(game, local)
	await _check_camera_turn(game, local)

	var press := InputEventAction.new()
	press.action = &"interact"
	press.pressed = true
	game._unhandled_input(press)
	_expect(panel.visible, true, "the dialogue panel is visible")
	_expect(panel.current_text().contains("Гоблины"), true, "the first node is shown")
	_expect(panel.option_count(), 4, "the first node has four options")

	_expect(elder.name_label.text, "Староста", "a stranger shows only his role")
	service.request_choice("Elder", &"start", 0)
	_expect(elder.name_label.text, "Староста Борен", "the NPC introduces himself")
	_expect(panel._title.text, "Староста Борен", "the panel uses the learned name")
	_expect(elder.prompt_text().contains("Борен"), true, "the prompt uses the learned name")
	var wanderer: DialogueNpc = null
	for npc in get_tree().get_nodes_in_group("dialogue_npcs"):
		if npc.dialogue_id == &"elven_wanderer":
			wanderer = npc
	_expect(local.understands_language(&"elvish"), false, "the test hero has no Elvish")
	service.start_dialogue(local, wanderer)
	local.global_position = wanderer.global_position + Vector3(1.5, 0.0, 0.0)
	service.request_choice(str(wanderer.name), &"start", 0)
	_expect(wanderer.name_label.text, "Странник", "an unknown language hides the name")
	local.global_position = elder.global_position + Vector3(2.0, 0.0, 0.0)
	service.start_dialogue(local, elder)

	service.request_choice("Elder", &"start", 1)
	_expect(panel.current_text().contains("Патруль"), true, "the second node is shown")

	service.request_choice("Elder", &"problem", 0)
	_expect(encounters.is_active(&"goblin_patrol"), true, "a dialogue effect starts the encounter")

	# Skill-check option: either branch is a valid server resolution.
	service.start_dialogue(local, elder)
	local._rng.seed = 11
	service.request_choice("Elder", &"start", 2)
	var check_text := panel.current_text()
	_expect(check_text.contains("склянку") or check_text.contains("Нет, у нас"), true,
		"the check resolves into one of its result nodes")

	_expect(game.try_close_top_ui(), true, "Esc closes the dialogue panel")
	_expect(panel.visible, false, "the dialogue panel is hidden")
	encounters.reset_encounter(&"goblin_patrol")


## The camera is locked to the hero without lag; the held middle
## button moves the view and its release brings the camera back to the hero.
func _check_camera_look(game: Node, hero: PlayerCharacter) -> void:
	var focus: CameraFocus = game._camera_focus
	var start := Vector3(hero.global_position.x, 0.0, hero.global_position.z)
	var step := start + Vector3(1.0, 0.0, 0.0)
	_expect(focus.update(step, 0.01).is_equal_approx(step), true, "the camera follows without lag")
	focus.update(start, 0.01)
	_mouse_button(MOUSE_BUTTON_MIDDLE, true)
	await get_tree().process_frame
	_expect(focus.looking, true, "holding the middle button frees the camera")
	var motion := InputEventMouseMotion.new()
	motion.relative = Vector2(500.0, 0.0)
	Input.parse_input_event(motion)
	await get_tree().create_timer(0.3).timeout
	_expect(focus.position.x > start.x + 2.0, true, "the view moves with the mouse and stays (%s)" % (focus.position - start))
	_mouse_button(MOUSE_BUTTON_MIDDLE, false)
	await get_tree().create_timer(1.5).timeout
	_expect(focus.looking, false, "releasing the button ends looking around")
	_expect(focus.position.distance_to(start) < 0.1, true, "the camera returns to the hero")


## The held right button turns the camera, a short right click still cancels.
func _check_camera_turn(game: Node, hero: PlayerCharacter) -> void:
	var focus: CameraFocus = game._camera_focus
	var pitch := focus.pitch
	hero.select_action(&"attack")
	_mouse_button(MOUSE_BUTTON_RIGHT, true)
	await get_tree().process_frame
	var motion := InputEventMouseMotion.new()
	motion.relative = Vector2(-300.0, -50.0)
	game._input(motion)
	await get_tree().process_frame
	_mouse_button(MOUSE_BUTTON_RIGHT, false)
	await get_tree().process_frame
	_expect(is_equal_approx(focus.yaw, PI * 0.5), true, "dragging turns the camera (%s)" % focus.yaw)
	_expect(focus.pitch > pitch, true, "dragging up tilts the camera")
	_expect(hero.selected_action, &"attack", "a turn keeps the selected action")
	game._input(motion)
	await get_tree().process_frame
	_expect(is_equal_approx(focus.yaw, PI * 0.5), true, "a released button does not turn")
	_mouse_button(MOUSE_BUTTON_RIGHT, true)
	await get_tree().process_frame
	_mouse_button(MOUSE_BUTTON_RIGHT, false)
	await get_tree().process_frame
	_expect(hero.selected_action, &"", "a short right click cancels the action")

	await get_tree().create_timer(1.5).timeout
	var camera: Camera3D = game.arena_camera
	var middle := get_viewport().get_visible_rect().size * 0.5
	var before := camera.unproject_position(hero.global_position)
	_expect(before.distance_to(middle) < 120.0, true, "the hero stays in the middle (%s)" % before)
	var place := hero.global_position
	Input.action_press(&"move_forward")
	await get_tree().create_timer(0.3).timeout
	Input.action_release(&"move_forward")
	var step := hero.global_position - place
	_expect(step.x < -0.3 and absf(step.z) < 0.1, true, "W walks up the turned screen (%s)" % step)
	hero.global_position = place
	hero.velocity = Vector3.ZERO
	focus.yaw = 0.0
	focus.pitch = pitch
	await get_tree().process_frame


func _mouse_button(button: MouseButton, pressed: bool) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = button
	event.pressed = pressed
	event.position = get_viewport().get_visible_rect().size * 0.5
	Input.parse_input_event(event)


func _wheel(game: Node, button: MouseButton, notches: int) -> void:
	var event := InputEventMouseButton.new()
	event.button_index = button
	event.pressed = true
	for _index in notches:
		game._unhandled_input(event)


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
	printerr("Dialogue smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Dialogue smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
