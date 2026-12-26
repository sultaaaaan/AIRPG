extends Node
## Headless check of bows, crossbows and archers at real distances.
##
##   godot --headless --path . res://tools/RangedSmoke.tscn
##
## Uses only the player's path: pick the action, click the target on screen.

const HERO_POINT := Vector3(25.0, 0.05, -34.0)

var _failures := 0
var _game: Node = null
var _hero: PlayerCharacter = null
var _dummy: Creature = null
var _combat: CombatManager = null
var _messages: Array[String] = []


func _ready() -> void:
	await _run()
	_finish()


func _run() -> void:
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	var draft := _fighter_draft()
	PlayerProfile.draft = draft
	NetworkManager.players = {1: "Стрелок"}
	NetworkManager.characters = {1: draft.to_payload()}
	_game = (load("res://scenes/Game.tscn") as PackedScene).instantiate()
	add_child(_game)
	await _frames(3)
	_hero = _game._local_player
	_dummy = _game.get_node_or_null("TrainingDummy") as Creature
	_combat = _game.combat_manager
	if _hero == null or _dummy == null or _combat == null:
		_fail("Game.tscn is missing the hero, the dummy or combat")
		return
	_hero.combat_message.connect(func(text: String, _hit: bool) -> void: _messages.append(text))
	_hero.global_position = HERO_POINT
	_hero.max_hp = 500
	_hero.current_hp = 500
	# Here the dummy stands in for a real enemy.
	_dummy.practice_target = false
	_dummy.max_hp = 500
	_dummy.current_hp = 500
	_dummy.armor_class = -100
	_hero.server_remove_item(&"arrow", _hero.inventory.get_item_count(&"arrow"))

	await _check_opening_shot()
	await _check_long_range()
	await _check_refusals()
	await _check_miss()
	await _check_end_turn_waits()
	await _check_crossbow()
	await _check_archers()
	await _check_height()


# --- hero -------------------------------------------------------------------

func _check_opening_shot() -> void:
	_equip(&"shortbow", "Короткий лук")
	_hero.server_add_item(&"arrow", "Стрела", 10)
	await _place_dummy(15.0)
	_expect(_dummy.visible, true, "a bow target 75 ft away is visible")
	_hero.initiative_bonus = 100
	_lucky_rolls()
	var hp := _dummy.current_hp
	await _click_attack()
	_expect(_combat.active, true, "a shot from 75 ft opens the fight")
	_expect(_hero.inventory.get_item_count(&"arrow"), 9, "the opening shot spends an arrow")
	_expect(_dummy.current_hp, hp, "damage waits for the arrow")
	await _follow_projectile("arrow", &"arrow")
	await _frames(3)
	_expect(_dummy.current_hp < hp, true, "the arrow deals damage on arrival")
	_expect(_last_message().contains("опадание"), true, "the hit text follows the arrow")
	_expect(_combat.active, true, "the fight goes on at 75 ft")


func _check_long_range() -> void:
	await _place_dummy(40.0)
	await _hero_turn()
	_expect(_hero.attack_mode_for(_dummy), &"long", "200 ft is a shortbow's long range")
	_lucky_rolls()
	var hp := _dummy.current_hp
	await _click_attack()
	_expect(_hero.inventory.get_item_count(&"arrow"), 8, "a long shot spends an arrow")
	_expect(_hero.action_available, false, "a shot spends the action")
	await _follow_projectile("long shot", &"arrow")
	await _frames(3)
	_expect(_dummy.current_hp < hp, true, "a long shot hits at 200 ft")


func _check_refusals() -> void:
	await _place_dummy(70.0)
	await _hero_turn()
	_hero.request_combat_attack(_dummy)
	_expect(_last_message().contains("вне дистанции"), true, "out of range is explained")
	_expect(_last_message().contains("350 фт"), true, "the message names the distance")
	_expect(_hero.action_available, true, "a refused shot keeps the action")
	_expect(_hero.inventory.get_item_count(&"arrow"), 8, "a refused shot keeps the arrow")

	await _place_dummy(15.0)
	var wall := _make_wall(HERO_POINT + Vector3(0.0, 1.0, 7.0))
	await _frames(2)
	_hero.request_combat_attack(_dummy)
	_expect(_last_message().contains("за укрытием"), true, "a wall stops the shot")
	_expect(_hero.action_available, true, "a blocked shot keeps the action")
	wall.queue_free()
	await _frames(2)

	_hero.server_remove_item(&"arrow", 8)
	_hero.request_combat_attack(_dummy)
	_expect(_last_message(), "Нет боеприпасов: «Стрела».", "no ammunition is explained")
	_expect(_hero.action_available, true, "an empty quiver keeps the action")
	_combat.end_combat()
	_messages.clear()
	_hero.request_attack()
	_expect(_last_message(), "Нет боеприпасов: «Стрела».", "F explains the empty quiver")
	_expect(_combat.active, false, "an empty quiver does not open a fight")
	_hero.server_add_item(&"arrow", "Стрела", 20)
	await _place_dummy(70.0)
	_hero.request_combat_attack(_dummy)
	_expect(_combat.active, false, "a target out of range does not open a fight")


func _check_miss() -> void:
	if _combat.active:
		_combat.end_combat()
	await _place_dummy(14.0)
	_dummy.armor_class = 1000
	_lucky_rolls(19)
	var hp := _dummy.current_hp
	_hero.request_attack()
	_expect(_combat.active, true, "F opens the fight at 70 ft")
	var arrow := _projectile()
	if arrow == null:
		_fail("a miss shows an arrow")
	else:
		var beyond: float = arrow.end_point.distance_to(HERO_POINT)
		_expect(beyond > 15.0, true, "a missed arrow flies past the target")
	await _until_landed()
	_expect(_dummy.current_hp, hp, "a miss deals no damage")
	_expect(_last_message().contains("Промах"), true, "a miss is reported")
	_dummy.armor_class = -100


func _check_end_turn_waits() -> void:
	await _place_dummy(40.0)
	await _hero_turn()
	_lucky_rolls()
	var hp := _dummy.current_hp
	_hero.request_combat_attack(_dummy)
	_hero.request_end_turn()
	_expect(_combat.current_creature(), _hero, "the turn waits for the arrow")
	await _until_landed()
	await _frames(2)
	_expect(_dummy.current_hp < hp, true, "the arrow landed before the turn ended")
	_expect(_combat.current_creature() != _hero, true, "then the turn ends")

	# The timer or a master may end the turn at once: the shot must still count.
	await _hero_turn()
	_lucky_rolls()
	hp = _dummy.current_hp
	_hero.request_combat_attack(_dummy)
	_combat.end_turn()
	_expect(_dummy.current_hp < hp, true, "a forced end of turn lands the arrow")


func _check_crossbow() -> void:
	_equip(&"light_crossbow", "Лёгкий арбалет")
	_hero.server_add_item(&"crossbow_bolts", "Болты", 3)
	await _until_landed()
	await _place_dummy(15.0)
	await _hero_turn()
	_lucky_rolls()
	var bolts := _hero.inventory.get_item_count(&"crossbow_bolts")
	await _click_attack()
	_expect(_hero.inventory.get_item_count(&"crossbow_bolts"), bolts - 1, "a bolt is spent")
	await _follow_projectile("bolt", &"bolt")
	if _combat.active:
		_combat.end_combat()


# --- monsters ---------------------------------------------------------------

func _check_archers() -> void:
	_dummy.global_position = Vector3(-35.0, 0.0, -35.0)
	_hero.initiative_bonus = -100
	# A crossbow bandit, then a skeleton whose profile is melee but owns a bow;
	# both far outside their 30-60 ft aggro radius.
	for entry in [["bandit", 30.0, &"bolt"], ["skeleton", 30.0, &"arrow"]]:
		var spawned: Dictionary = _game.world_master.spawn_creature(
			str(entry[0]), HERO_POINT + Vector3(0.0, 0.0, float(entry[1]))
		)
		var archer := spawned.get("creature") as MonsterCreature
		if archer == null:
			_fail("%s spawns" % entry[0])
			continue
		if archer.has_method("max_attack_range_units"):
			_expect(
				float(archer.call("max_attack_range_units")) > 60.0, true,
				"%s knows its reach" % entry[0]
			)
		else:
			_fail("%s has no max_attack_range_units" % entry[0])
		await _frames(2)
		_messages.clear()
		_hero.armor_class = -100
		var hp := _hero.current_hp
		_combat.start_combat(archer, _hero)
		var arrow: Node3D = null
		var deadline := Time.get_ticks_msec() + 9000
		while arrow == null and Time.get_ticks_msec() < deadline:
			await get_tree().process_frame
			arrow = _projectile()
			if arrow == null and _combat.active and _combat.current_creature() == _hero:
				_combat.end_turn()
		if arrow == null:
			_fail("%s shoots from 150 ft" % entry[0])
		else:
			_expect(arrow.kind, entry[2], "%s projectile" % entry[0])
			_expect(_hero.current_hp, hp, "%s damage waits for the projectile" % entry[0])
			_expect(_messages.is_empty(), true, "%s text waits for the projectile" % entry[0])
			await _until_landed()
			await _frames(2)
			_expect(
				_hero.current_hp < hp or _last_message().contains("промахивается"), true,
				"%s shot is resolved on arrival" % entry[0]
			)
		if _combat.active:
			_combat.end_combat()
		_game.world_master.despawn_creature(archer)
		await _until_landed()
		await _frames(2)


## Height counts: a cliff protects from swords, and shots are measured in 3D.
func _check_height() -> void:
	_hero.set_physics_process(false)
	_dummy.global_position = _hero.global_position + Vector3(1.5, 0.0, 0.0)
	var ground := _hero.global_position.y
	_equip(&"longsword", "Длинный меч")
	_expect(_hero.can_reach(_dummy), true, "a sword reaches at the same height")
	_dummy.global_position.y = ground + 1.6
	_expect(_hero.can_reach(_dummy), true, "a sword reaches a hovering flyer")
	_dummy.global_position.y = ground + 12.0
	_expect(_hero.can_reach(_dummy), false, "a sword does not reach a cliff top")

	_equip(&"shortbow", "Короткий лук")
	_dummy.global_position = _hero.global_position + Vector3(0.0, 0.0, 14.0)
	_expect(_hero.attack_mode_for(_dummy), &"ranged", "70 ft on the ground is normal range")
	_dummy.global_position.y = ground + 12.0
	_expect(_hero.attack_mode_for(_dummy), &"long", "70 ft away and 60 ft up is long range")
	_dummy.global_position = Vector3(-35.0, 0.0, -35.0)

	# Real AI turns: the goblin and the legacy skeleton stand under the hero.
	_hero.initiative_bonus = 100
	var skeleton: Creature = (
		load("res://scenes/UndeadSkeleton.tscn") as PackedScene
	).instantiate()
	_game.add_child(skeleton)
	var spawned: Dictionary = _game.world_master.spawn_creature("goblin", HERO_POINT)
	var goblin := spawned.get("creature") as Creature
	for height in [12.0, 1.6]:
		_hero.global_position = HERO_POINT + Vector3.UP * height
		for attacker in [goblin, skeleton]:
			attacker.global_position = HERO_POINT + Vector3(1.2, 0.0, 0.0)
			attacker.initiative_bonus = 50
		await _frames(2)
		if not _combat.active:
			_combat.start_combat(_hero, goblin)
		for attacker in [goblin, skeleton]:
			_messages.clear()
			for _step in 6:
				if _combat.current_creature() == attacker:
					break
				_combat.end_turn()
			var until := Time.get_ticks_msec() + 4000
			while _combat.current_creature() == attacker and Time.get_ticks_msec() < until:
				await get_tree().process_frame
			_expect(
				not _messages.is_empty(), height < 5.0,
				"%s attacks a hero %.1f units above" % [attacker.get_display_name(), height]
			)
	if _combat.active:
		_combat.end_combat()
	_hero.set_physics_process(true)


# --- helpers ----------------------------------------------------------------

func _place_dummy(distance: float) -> void:
	_dummy.global_position = _hero.global_position + Vector3(0.0, 0.0, distance)
	await _frames(2)
	_game.visibility.refresh_now()


func _hero_turn() -> void:
	if not _combat.active:
		_fail("a fight is running")
		return
	if _combat.current_creature() == _hero:
		_combat.end_turn()
	for _step in 6:
		if not _combat.active or _combat.current_creature() == _hero:
			break
		_combat.end_turn()
	_expect(_combat.current_creature(), _hero, "the hero gets a turn")
	await get_tree().process_frame


## Selects «АТАКА», lets the camera settle and clicks where the target is drawn.
func _click_attack() -> void:
	_hero.select_action(&"attack")
	var until := Time.get_ticks_msec() + 1200
	while Time.get_ticks_msec() < until:
		await get_tree().process_frame
	var camera: Camera3D = _game.arena_camera
	var point := camera.unproject_position(_dummy.global_position + Vector3.UP)
	var screen := get_viewport().get_visible_rect()
	_expect(screen.has_point(point), true, "the camera shows the target (%s)" % point)
	_expect(_game._try_combat_click(point), true, "the click picks the far target")


func _projectile() -> Node3D:
	for node in get_tree().get_nodes_in_group(&"projectiles"):
		if not node.has_arrived and not node.is_queued_for_deletion():
			return node
	return null


func _follow_projectile(label: String, kind: StringName) -> void:
	var projectile := _projectile()
	if projectile == null:
		_fail("%s is visible in flight" % label)
		return
	_expect(projectile.kind, kind, "%s has the right model" % label)
	var goal := _dummy.global_position + Vector3.UP
	var previous := projectile.global_position
	var top := maxf(projectile.start_point.y, projectile.end_point.y)
	var highest := previous.y
	var worst := 1.0
	var samples := 0
	while not projectile.has_arrived:
		await get_tree().process_frame
		var moved := projectile.global_position - previous
		if moved.length() > 0.01:
			worst = minf(worst, moved.normalized().dot(-projectile.global_transform.basis.z))
			samples += 1
		highest = maxf(highest, projectile.global_position.y)
		previous = projectile.global_position
	_expect(samples > 5, true, "%s flies for several frames (%d)" % [label, samples])
	_expect(worst > 0.98, true, "%s points along its flight (%.3f)" % [label, worst])
	_expect(highest > top + 0.2, true, "%s follows an arc" % label)
	_expect(previous.distance_to(goal) < 0.6, true, "%s reaches the target" % label)


func _until_landed() -> void:
	var shots: Node = _combat.get("shots")
	while _projectile() != null or (shots != null and shots.is_busy()):
		await get_tree().process_frame


## Seeds the hero so neither die of the next attack is a 1 nor above `maximum`.
func _lucky_rolls(maximum: int = 20) -> void:
	var mirror := RandomNumberGenerator.new()
	for candidate in 1000:
		mirror.seed = candidate
		var first := mirror.randi_range(1, 20)
		var second := mirror.randi_range(1, 20)
		if mini(first, second) > 1 and maxi(first, second) <= maximum:
			_hero._rng.seed = candidate
			return


func _equip(item_id: StringName, display_name: String) -> void:
	_hero.server_add_item(item_id, display_name, 1)
	for instance in _hero.inventory.slots:
		if instance.def_id == item_id:
			_hero.request_equip_slot(instance.uid, ItemCatalog.Slot.MAIN_HAND)
			break
	_expect(_hero.weapon_id, item_id, "%s is equipped" % item_id)


func _make_wall(position: Vector3) -> StaticBody3D:
	var wall := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(6.0, 4.0, 0.4)
	shape.shape = box
	wall.add_child(shape)
	_game.add_child(wall)
	wall.global_position = position
	return wall


func _last_message() -> String:
	return "" if _messages.is_empty() else str(_messages.back())


func _frames(count: int) -> void:
	for _index in count:
		await get_tree().physics_frame


func _fighter_draft() -> CharacterDraft:
	var draft := CharacterDraft.new()
	draft.character_name = "Стрелок"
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
	printerr("Ranged smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Ranged smoke OK")
	await preload("res://tools/sounds/mixer.gd").drain(get_tree())
	get_tree().quit(0 if _failures == 0 else 1)
