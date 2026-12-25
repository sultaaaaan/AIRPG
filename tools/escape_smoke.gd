extends Node
## Headless check of leaving a turn-based fight.
##
##   godot --headless --path . res://tools/EscapeSmoke.tscn
##
## The hero runs with real input, monsters run with their own AI.

var _failures := 0
var _game: Node
var _hero: PlayerCharacter
var _combat: CombatManager
var _messages: Array[String] = []


func _ready() -> void:
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	var draft := _fighter_draft()
	PlayerProfile.draft = draft
	NetworkManager.players = {1: "Тест"}
	NetworkManager.characters = {1: draft.to_payload()}
	_game = (load("res://scenes/Game.tscn") as PackedScene).instantiate()
	add_child(_game)
	await get_tree().process_frame
	await get_tree().physics_frame
	_hero = _game._local_player
	_combat = _game.combat_manager
	_hero.combat_message.connect(func(text: String, _hit: bool) -> void: _messages.append(text))
	# Prepared encounters would add creatures of their own.
	_game.encounter_service.set_process(false)
	_hero.max_hp = 500
	_hero.set_hp_local(500)
	Engine.time_scale = 4.0
	Engine.physics_ticks_per_second = 240
	Engine.max_physics_steps_per_frame = 32

	await _hero_escapes()
	await _standing_far_is_not_escaping()
	await _wounded_goblin_runs()
	await _fearless_and_brave_stay()
	await _winning_or_cornered_fights()
	await _rejoin_rules()
	await _client_budget()
	await _bystanders_and_leavers()
	await _cliff_accidents()

	if _failures == 0:
		print("Escape smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)


func _hero_escapes() -> void:
	await _place_hero(Vector3(-20.0, 0.1, 30.0))
	var goblin := await _spawn("goblin", Vector3(-22.0, 0.05, 30.0))
	_combat.start_combat(_hero, goblin)
	_expect(_combat.active, true, "the fight starts")
	_expect(_game.ability_bar.has_action_text("РЫВОК"), true, "the action grid has Dash")

	var turns := 0
	while _combat.active and turns < 8:
		if not await _wait_hero_turn():
			break
		turns += 1
		var budget := _hero.movement_left
		_hero.request_dash()
		_expect(is_equal_approx(_hero.movement_left, budget * 2.0), true, "Dash doubles movement")
		_expect(_hero.action_available, false, "Dash spends the action")
		_hero.request_dash()
		_expect(is_equal_approx(_hero.movement_left, budget * 2.0), true, "Dash works once per action")
		await _hold(&"move_right", 6.0)
		_hero.request_end_turn()
		await get_tree().process_frame
	_expect(_combat.active, false, "the hero gets out of the fight in %d turns" % turns)
	_expect(turns > 1, true, "getting out takes more than one turn")
	_expect(_hero.in_combat, false, "the hero moves freely again")
	_expect(goblin.is_alive, true, "the goblin is still alive")
	_expect(_messages.has("Вы оторвались от врагов и вышли из боя."), true, "the hero is told")
	await _frames(120)
	_expect(_combat.active, false, "the fight does not restart by itself")
	await _clear()


func _standing_far_is_not_escaping() -> void:
	await _place_hero(Vector3(-20.0, 0.1, 30.0))
	var goblin := await _spawn("goblin", Vector3(5.0, 0.05, 30.0))
	goblin.master_controlled = true
	_combat.start_combat(_hero, goblin)
	await _force_turn(_hero)
	_combat.end_turn()
	_expect(_hero.in_combat, true, "an archer standing far away stays in the fight")
	await _force_turn(_hero)
	_hero.global_position.x -= 2.0
	_hero.attacked_this_turn = true
	_expect(_combat.can_escape(_hero), false, "shooting on the retreat is not leaving")
	_hero.attacked_this_turn = false
	_expect(_combat.can_escape(_hero), true, "a plain retreat is")
	await _clear()


func _wounded_goblin_runs() -> void:
	await _place_hero(Vector3(-20.0, 0.1, 30.0))
	var goblin := await _spawn("goblin", Vector3(-18.0, 0.05, 30.0))
	goblin.max_hp = 20
	goblin.current_hp = 2
	goblin.saves = {"wisdom": -100}
	_combat.start_combat(_hero, goblin)
	var saw_running := false
	for _turn in 12:
		if not _combat.active:
			break
		if _combat.current_creature() == _hero:
			_combat.end_turn()
		var deadline := Time.get_ticks_msec() + 5000
		while _combat.active and _combat.current_creature() != _hero \
				and Time.get_ticks_msec() < deadline:
			saw_running = saw_running or goblin.is_fleeing()
			await get_tree().physics_frame
	_expect(saw_running, true, "a badly hurt goblin runs")
	_expect(_combat.active, false, "the goblin leaves the fight")
	_expect(goblin.is_alive and not goblin.in_combat, true, "the goblin got away alive")
	_expect(_messages.any(func(text: String) -> bool: return text.contains("убегает из боя")),
		true, "the hero sees who ran")
	await _place_hero(goblin.global_position + Vector3(3.0, 0.1, 0.0))
	await _frames(60)
	_expect(_combat.active, false, "a scared goblin does not attack again at once")
	await _clear()


func _fearless_and_brave_stay() -> void:
	await _place_hero(Vector3(-20.0, 0.1, 30.0))
	var rng := RandomNumberGenerator.new()
	for id in ["skeleton", "zombie", "goblin", "wolf"]:
		var monster := await _spawn(id, Vector3(-17.0, 0.05, 30.0))
		if monster == null:
			_fail("%s is missing" % id)
			continue
		monster.master_controlled = true
		monster.max_hp = 40
		monster.saves = {"wisdom": -100}
		_combat.start_combat(_hero, monster)
		monster.current_hp = 40
		_expect(FleeBehavior.wants_to_flee(monster, _combat, 0.25, rng), false, "healthy %s fights" % id)
		monster.current_hp = 3
		var runs := false
		for _roll in 40:
			runs = runs or FleeBehavior.wants_to_flee(monster, _combat, 0.25, rng)
		_expect(runs, id in ["goblin", "wolf"], "hurt %s runs only if it knows fear" % id)
		await _clear()


func _winning_or_cornered_fights() -> void:
	await _place_hero(Vector3(-20.0, 0.1, 30.0))
	var rng := RandomNumberGenerator.new()
	var goblin := await _spawn("goblin", Vector3(-17.0, 0.05, 30.0))
	goblin.master_controlled = true
	goblin.max_hp = 40
	goblin.current_hp = 5
	goblin.saves = {"wisdom": -100}
	_combat.start_combat(_hero, goblin)
	_hero.current_hp = 2
	var runs := false
	for _roll in 40:
		runs = runs or FleeBehavior.wants_to_flee(goblin, _combat, 0.25, rng)
	_expect(runs, false, "nobody runs from an almost beaten enemy")
	_hero.current_hp = 500
	_expect(FleeBehavior.has_way_out(goblin), true, "open ground is a way out")
	goblin.global_position = Vector3(39.5, 0.1, 39.5)
	_hero.global_position = Vector3(37.0, 0.1, 37.0)
	await get_tree().physics_frame
	_expect(FleeBehavior.has_way_out(goblin), false, "a corner of the world is not a way out")
	await _clear()


func _rejoin_rules() -> void:
	await _place_hero(Vector3(-20.0, 0.1, 30.0))
	var first := await _spawn("goblin", Vector3(-17.0, 0.05, 30.0))
	var second := await _spawn("goblin", Vector3(-17.0, 0.05, 32.0))
	first.master_controlled = true
	second.master_controlled = true
	_combat.start_combat(_hero, first)
	await _force_turn(second)
	var before: Array[Creature] = _combat.order.duplicate()
	var expected := before[(before.find(second) + 1) % before.size()]
	second.global_position = Vector3(10.0, 0.1, 30.0)
	_combat.end_turn()
	_expect(_combat.active, true, "the fight goes on with the others")
	_expect(_combat.order.has(second), false, "one goblin left the queue")
	_expect(_combat.current_creature() == expected, true, "nobody loses a turn")
	first.global_position = Vector3(2.0, 0.1, 30.0)
	await _frames(300)
	_expect(second.in_combat, false, "a friend nearby does not drag a runner back")
	_hero.global_position = Vector3(6.0, 0.1, 30.0)
	await _frames(300)
	_expect(second.in_combat, true, "an enemy who catches up does")
	await _clear()


func _bystanders_and_leavers() -> void:
	await _place_hero(Vector3(-20.0, 0.1, 30.0))
	var villager: Creature = (load("res://scenes/DialogueNpc.tscn") as PackedScene).instantiate()
	_game.add_child(villager)
	villager.global_position = Vector3(-21.0, 0.05, 31.0)
	var first := await _spawn("goblin", Vector3(-17.0, 0.05, 30.0))
	var second := await _spawn("goblin", Vector3(-17.0, 0.05, 32.0))
	first.master_controlled = true
	second.master_controlled = true
	_combat.start_combat(_hero, first)
	await _frames(200)
	_expect(_combat.order.has(villager), false, "a villager does not roll initiative")
	await _force_turn(first)
	first.queue_free()
	await _frames(3)
	_expect(_combat.active, true, "the fight goes on when someone vanishes")
	_expect(_combat.order.size(), 2, "the vanished creature leaves the queue")
	_expect(_combat.current_creature() != null, true, "the turn passes on")
	villager.queue_free()
	await _clear()


func _cliff_accidents() -> void:
	await _place_hero(Vector3(-20.0, 8.0, 30.0))
	_hero.stable = true
	await _frames(600)
	_expect(_hero.global_position.y < 0.5, true, "a downed hero does not hang in the air")
	_hero.stable = false
	var peak: Vector3 = _game.get_node("Peak").global_position
	await _place_hero(peak + Vector3(0.0, 3.1, 0.0))
	await _frames(60)
	_hero.server_add_item(&"acid", "Кислота", 1)
	_hero.request_drop(_hero.inventory.slots[_hero.inventory.find_slot(&"acid")].uid, 1)
	await _frames(3)
	var highest := -INF
	for node in get_tree().get_nodes_in_group("interactables"):
		if node is ItemPickup:
			highest = maxf(highest, node.global_position.y)
	_expect(highest > 10.0, true, "an item dropped on the summit lies on the summit")


## What a remote player's machine does with the server's combat state.
func _client_budget() -> void:
	await _place_hero(Vector3(-20.0, 0.1, 30.0))
	var goblin := await _spawn("goblin", Vector3(-17.0, 0.05, 30.0))
	goblin.master_controlled = true
	_combat.start_combat(_hero, goblin)
	await _force_turn(_hero)
	var payload := _combat.state_payload()
	_combat._last_turn_serial.clear()
	_combat._apply_client_turn_flags(payload)
	_hero.spend_movement(4.0)
	payload["dash"] = 6.0
	payload["fleeing"] = [str(goblin.name)]
	_combat._apply_client_turn_flags(payload)
	_expect(is_equal_approx(_hero.movement_left, 8.0), true, "a client adds Dash to what is left")
	_combat._apply_client_turn_flags(payload)
	_expect(is_equal_approx(_hero.movement_left, 8.0), true, "a repeated state does not add it twice")
	_expect(goblin.is_fleeing(), true, "a client sees who runs")
	await _clear()


# --- harness ----------------------------------------------------------------

func _place_hero(position: Vector3) -> void:
	_hero.global_position = position
	_hero.velocity = Vector3.ZERO
	await get_tree().physics_frame


func _spawn(id: String, position: Vector3) -> MonsterCreature:
	var monster := _game.world_master.spawn_creature(id, position).get("creature") as MonsterCreature
	# The aggro check must not open the fight before the test does.
	if monster != null:
		monster._aggro_units = 0.0 if id != "goblin" else 1.0
	await get_tree().physics_frame
	return monster


func _clear() -> void:
	_combat.end_combat()
	for node in get_tree().get_nodes_in_group("monsters"):
		_game.world_master.despawn_creature(node)
	_messages.clear()
	_combat._calm_until.clear()
	_hero.current_hp = 500
	await get_tree().process_frame
	await get_tree().process_frame


func _force_turn(creature: Creature) -> void:
	for _step in 10:
		if _combat.current_creature() == creature:
			return
		_combat.end_turn()
		await get_tree().process_frame


func _wait_hero_turn() -> bool:
	var deadline := Time.get_ticks_msec() + 6000
	while Time.get_ticks_msec() < deadline:
		if not _combat.active:
			return false
		if _combat.current_creature() == _hero:
			return true
		await get_tree().physics_frame
	_fail("the hero never got a turn")
	return false


func _hold(action: StringName, seconds: float) -> void:
	Input.action_press(action)
	var left := seconds
	while left > 0.0 and _hero.movement_left > 0.001:
		await get_tree().physics_frame
		left -= get_physics_process_delta_time()
	Input.action_release(action)


func _frames(count: int) -> void:
	for _index in count:
		await get_tree().physics_frame


func _fighter_draft() -> CharacterDraft:
	var draft := CharacterDraft.new()
	draft.character_name = "Боец"
	draft.class_data = ClassRepository.find(&"fighter")
	draft.background = BackgroundRepository.find(&"soldier")
	draft.species = SpeciesRepository.find(&"human")
	draft.apply_standard_array({
		&"strength": 15, &"dexterity": 12, &"constitution": 14,
		&"intelligence": 8, &"wisdom": 10, &"charisma": 13,
	})
	return draft


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("Escape smoke FAILED: %s" % message)
	_failures += 1
