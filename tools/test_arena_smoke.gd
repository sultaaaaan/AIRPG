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

	var previous_msaa := get_viewport().msaa_3d
	var previous_taa := get_viewport().use_taa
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

	var detect_rng := RandomNumberGenerator.new()
	detect_rng.seed = 59
	var detected := ItemEffectResolver.apply_effects(
		"Жезл обнаружения врагов",
		[{ "type": "detect_enemy", "range_ft": 60, "apply_to": "self" }],
		local,
		local,
		detect_rng
	)
	_expect(bool(detected.get("ok", false)), true, "enemy detection resolves")
	_expect(
		str(detected.get("text", "")).contains(dummy.get_display_name()),
		true,
		"enemy detection finds the dummy"
	)

	var combat: CombatManager = game.combat_manager
	await _check_practice(local, dummy, combat)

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

	# --- D4b environment: day/night, water, mountain ---------------------
	var arena_environment: Environment = game.get_node("WorldEnvironment").environment
	var arena_sun: DirectionalLight3D = game.get_node("Sun")
	_expect(arena_environment.ssao_enabled, true, "arena SSAO is enabled")
	_expect(is_equal_approx(arena_environment.ssao_radius, 1.35), true, "arena contact AO radius")
	_expect(arena_sun.shadow_enabled, true, "arena directional shadows are enabled")
	_expect(arena_sun.light_angular_distance > 0.0, true, "arena PCSS is enabled")
	_expect(get_viewport().msaa_3d, Viewport.MSAA_4X, "arena starts with 4x MSAA")
	_expect(get_viewport().use_taa, true, "arena starts with temporal AA")
	game.arena_taa_enabled = false
	game._apply_arena_graphics()
	_expect(get_viewport().use_taa, false, "arena temporal AA can be disabled")
	game.arena_taa_enabled = true
	game._apply_arena_graphics()
	_expect(get_viewport().use_taa, true, "arena temporal AA can be re-enabled")
	for msaa: int in [Viewport.MSAA_2X, Viewport.MSAA_DISABLED, Viewport.MSAA_4X]:
		game.arena_msaa = msaa
		game._apply_arena_graphics()
		_expect(get_viewport().msaa_3d, msaa, "arena MSAA mode %s" % msaa)
	_check_occluder_shadows(game)
	game.arena_ssao_enabled = false
	game.arena_soft_shadows_enabled = false
	game._apply_arena_graphics()
	_expect(game.get_node("WorldEnvironment").environment.ssao_enabled, false, "arena AO can be disabled")
	_expect(arena_sun.light_angular_distance, 0.0, "arena PCSS can be disabled")
	_expect(arena_sun.shadow_enabled, true, "disabling PCSS keeps ordinary shadows")
	game.arena_ssao_enabled = true
	game.arena_soft_shadows_enabled = true
	game._apply_arena_graphics()

	var day_night := game.get_node_or_null("DayNight")
	if day_night == null:
		_fail("Game.tscn has no DayNight cycle")
	else:
		day_night.call("set_hour", 0.0)
		_expect(day_night.call("is_dark"), true, "midnight is dark")
		var environment: Environment = game.get_node("WorldEnvironment").environment
		_expect(environment.ssao_enabled, true, "SSAO remains enabled at night")
		_expect(arena_sun.light_angular_distance > 0.0, true, "PCSS remains enabled at night")
		_expect(environment.ambient_light_energy > 0.4, true, "midnight is readable")
		_expect(game.get_node("Sun").light_energy > 0.2, true, "the moon shines")
		var lights := get_tree().get_nodes_in_group("night_lights")
		_expect(lights.size() >= 10, true, "the map has lamps")
		await get_tree().process_frame
		await get_tree().process_frame
		for light: NightLight in lights:
			_expect(light.is_lit(), true, "%s burns at night" % light.name)
		day_night.call("set_hour", 12.0)
		_expect(day_night.call("is_dark"), false, "noon is bright")
		await get_tree().process_frame
		await get_tree().process_frame
		for light: NightLight in lights:
			_expect(light.is_lit(), false, "%s is out by day" % light.name)
		var sun := game.get_node("Sun") as DirectionalLight3D
		day_night.call("set_hour", 0.0)
		var last_ray := -sun.global_basis.z
		var steepest_jump := 0.0
		var lowest_ray := -1.0
		for step in range(1, 97):
			day_night.call("set_hour", step * 0.25)
			var ray := -sun.global_basis.z
			steepest_jump = maxf(steepest_jump, ray.angle_to(last_ray))
			lowest_ray = maxf(lowest_ray, ray.y)
			last_ray = ray
		_expect(steepest_jump < deg_to_rad(5.0), true, "shadows never jump at dusk or dawn")
		_expect(lowest_ray < -0.7, true, "shadows stay no longer than their casters")
		day_night.call("set_hour", 9.0)

	var water := game.get_node_or_null("WaterVolume")
	if water == null:
		_fail("Game.tscn has no WaterVolume")
	else:
		_expect(
			water.call("contains_point", water.global_position),
			true,
			"water contains its centre"
		)
		_expect(
			water.call("contains_point", water.global_position + Vector3(8.0, 0.0, 0.0)),
			false,
			"water has a finite size"
		)
		_expect(
			is_equal_approx(float(water.call("surface_y")), -0.15),
			true,
			"water surface lies just below the shore"
		)
		_expect(local.water_volume_at(water.global_position), water, "player finds water")

	if game.get_node_or_null("Mountain") == null or game.get_node_or_null("Peak") == null:
		_fail("Game.tscn has no climbable mountain")

	# --- D4b items on the live player ------------------------------------
	_expect(local.darkvision_ft(), 120, "dwarf base darkvision")
	_expect(local.climb_speed_ft(), 0, "climb speed starts at zero")
	_expect(local.swim_speed_ft(), 15, "swimming without a swim speed is half speed")

	local.server_add_item(&"goggles_of_night", "Очки ночного зрения", 1)
	local.request_equip_slot(_uid_for(local, &"goggles_of_night"), ItemCatalog.Slot.HEAD)
	await get_tree().process_frame
	_expect(local.darkvision_ft(), 180, "goggles extend existing darkvision")
	local.equipment.unequip(ItemCatalog.Slot.HEAD)
	local.server_remove_item(&"goggles_of_night", 1)

	local.server_add_item(&"slippers_of_spider_climbing", "Туфли паучьего лазания", 1)
	var slippers_uid := _uid_for(local, &"slippers_of_spider_climbing")
	local.request_equip_slot(slippers_uid, ItemCatalog.Slot.BOOTS)
	await get_tree().process_frame
	_expect(local.climb_speed_ft(), 0, "slippers need attunement")
	local.equipment.attune(local.inventory.find_uid(slippers_uid), local.inventory)
	_expect(local.climb_speed_ft(), 30, "slippers grant normal climb speed")
	local.equipment.unequip(ItemCatalog.Slot.BOOTS)
	local.equipment.unattune(slippers_uid)
	local.server_remove_item(&"slippers_of_spider_climbing", 1)

	local.server_add_item(&"ring_of_swimming", "Кольцо плавания", 1)
	local.request_equip_slot(_uid_for(local, &"ring_of_swimming"), ItemCatalog.Slot.RING_1)
	await get_tree().process_frame
	_expect(local.swim_speed_ft(), 40, "ring of swimming sets swim speed")
	local.equipment.unequip(ItemCatalog.Slot.RING_1)
	local.server_remove_item(&"ring_of_swimming", 1)

	local.server_add_item(&"ring_of_water_walking", "Кольцо хождения по воде", 1)
	local.request_equip_slot(
		_uid_for(local, &"ring_of_water_walking"), ItemCatalog.Slot.RING_1
	)
	await get_tree().process_frame
	_expect(local.has_water_walking(), true, "ring of water walking is active")
	local.equipment.unequip(ItemCatalog.Slot.RING_1)
	local.server_remove_item(&"ring_of_water_walking", 1)

	# --- D9a: active skill checks, item bonuses and death saves ----------
	var challenges := get_tree().get_nodes_in_group("interactables").filter(
		func(node: Node) -> bool: return node is SkillChallenge
	)
	_expect(challenges.size(), 4, "Game.tscn has four skill challenges")
	var perception_challenge: SkillChallenge = null
	for node in challenges:
		var challenge := node as SkillChallenge
		if challenge.skill == &"perception":
			perception_challenge = challenge
	if perception_challenge == null:
		_fail("perception challenge is missing")
	else:
		_expect(perception_challenge.dc, 12, "perception challenge DC")
		_expect(
			perception_challenge.prompt_text().contains("Восприятие"),
			true,
			"challenge prompt names the skill"
		)
		var challenge_ray := PhysicsRayQueryParameters3D.create(
			perception_challenge.global_position + Vector3(0.0, 0.6, 2.0),
			perception_challenge.global_position + Vector3(0.0, 0.6, -2.0)
		)
		var challenge_space := perception_challenge.get_world_3d().direct_space_state
		await get_tree().physics_frame
		_expect(
			challenge_space.intersect_ray(challenge_ray).get("collider") == perception_challenge,
			true,
			"unsolved challenge blocks the way"
		)
		perception_challenge.dc = 1
		var challenge_result := {}
		for seed_value in range(1, 31):
			var challenge_rng := RandomNumberGenerator.new()
			challenge_rng.seed = seed_value
			challenge_result = perception_challenge.attempt(local, challenge_rng)
			if bool(challenge_result.get("success", false)):
				break
		_expect(bool(challenge_result.get("success", false)), true, "challenge can succeed")
		_expect(perception_challenge.completed, true, "success completes the challenge")
		_expect(perception_challenge.is_available(), false, "completed challenge is hidden")
		await get_tree().physics_frame
		await get_tree().physics_frame
		_expect(
			challenge_space.intersect_ray(challenge_ray).get("collider") == perception_challenge,
			false,
			"completed challenge no longer blocks the way"
		)

	var base_sleight := local.skill_bonus(&"sleight_of_hand")
	var base_stealth_advantage := local.skill_check_advantage(&"stealth")
	local.server_add_item(&"gloves_of_thievery", "Перчатки воровства", 1)
	local.request_equip_slot(_uid_for(local, &"gloves_of_thievery"), ItemCatalog.Slot.GLOVES)
	local.server_add_item(&"boots_of_elvenkind", "Эльфийские сапоги", 1)
	local.request_equip_slot(_uid_for(local, &"boots_of_elvenkind"), ItemCatalog.Slot.BOOTS)
	await get_tree().process_frame
	_expect(
		local.skill_bonus(&"sleight_of_hand"),
		base_sleight + 5,
		"gloves add +5 to sleight of hand"
	)
	_expect(
		local.skill_check_advantage(&"stealth"),
		not base_stealth_advantage,
		"boots toggle stealth advantage"
	)
	var skill_rng := RandomNumberGenerator.new()
	skill_rng.seed = 17
	var stealth_check := local.roll_skill_check(&"stealth", 0, skill_rng)
	_expect(bool(stealth_check.get("advantage", false)), true, "stealth check has advantage")
	var mirror_rng := RandomNumberGenerator.new()
	mirror_rng.seed = 17
	var first_roll := mirror_rng.randi_range(1, 20)
	var second_roll := mirror_rng.randi_range(1, 20)
	_expect(
		int(stealth_check.get("natural", 0)),
		maxi(first_roll, second_roll),
		"advantage keeps the higher d20"
	)
	local.server_add_item(&"periapt_of_wound_closure", "Подвеска заживления ран", 1)
	var periapt_uid := _uid_for(local, &"periapt_of_wound_closure")
	local.request_equip_slot(periapt_uid, ItemCatalog.Slot.NECKLACE)
	local.equipment.attune(local.inventory.find_uid(periapt_uid), local.inventory)
	await get_tree().process_frame
	_expect(local.death_save_value(7), 10, "periapt treats 9 or lower as 10")
	local.equipment.unequip(ItemCatalog.Slot.NECKLACE)
	local.equipment.unattune(periapt_uid)
	local.server_remove_item(&"periapt_of_wound_closure", 1)
	local.equipment.unequip(ItemCatalog.Slot.GLOVES)
	local.equipment.unequip(ItemCatalog.Slot.BOOTS)
	local.server_remove_item(&"gloves_of_thievery", 1)
	local.server_remove_item(&"boots_of_elvenkind", 1)
	await get_tree().process_frame

	local.set_hp_local(0)
	_expect(local.is_dying(), true, "0 HP puts the player into dying")
	_expect(local.is_alive, true, "a dying player is still alive")
	var fail_result := local.apply_death_save(5)
	_expect(int(fail_result.get("value", 0)), 5, "low death save stays low without a periapt")
	_expect(local.death_save_failures, 1, "failed death save is counted")
	var revive_result := local.apply_death_save(20)
	_expect(bool(revive_result.get("revived", false)), true, "natural 20 revives the dying player")
	_expect(local.current_hp, 1, "natural 20 restores one HP")
	_expect(local.is_dying(), false, "revived player is not dying")
	local.set_hp_local(local.max_hp)

	# --- D9a-ranged: bows, long range, ammunition and thrown weapons ------
	local.server_add_item(&"longbow", "Длинный лук", 1)
	local.server_add_item(&"arrow", "Стрела", 5)
	local.request_equip_slot(_uid_for(local, &"longbow"), ItemCatalog.Slot.MAIN_HAND)
	await get_tree().process_frame
	var old_dummy_position := dummy.global_position
	var old_dummy_ac := dummy.armor_class
	dummy.armor_class = -100
	dummy.global_position = local.global_position + Vector3(10.0, 0.0, 0.0)
	await get_tree().physics_frame
	_expect(local.attack_mode_for(dummy), &"ranged", "longbow uses the ranged band")
	_expect(local.can_reach(dummy), true, "longbow reaches its normal range")
	var arrows_before := local.inventory.get_item_count(&"arrow")
	local.perform_attack(dummy)
	_expect(
		local.inventory.get_item_count(&"arrow"),
		arrows_before - 1,
		"a ranged attack consumes one arrow"
	)
	var ranged_hp := dummy.current_hp
	for _attempt in 10:
		local.perform_attack(dummy)
		if dummy.current_hp < ranged_hp:
			break
	_expect(dummy.current_hp < ranged_hp, true, "ranged attacks deal damage")

	dummy.global_position = local.global_position + Vector3(50.0, 0.0, 0.0)
	await get_tree().physics_frame
	_expect(local.attack_mode_for(dummy), &"long", "beyond normal range is long range")
	_expect(local.can_reach(dummy), true, "longbow reaches its long range")
	local._rng.seed = 17
	var long_roll := local._roll_attack_d20(dummy, true)
	var range_mirror := RandomNumberGenerator.new()
	range_mirror.seed = 17
	var roll_a := range_mirror.randi_range(1, 20)
	var roll_b := range_mirror.randi_range(1, 20)
	_expect(long_roll, mini(roll_a, roll_b), "long range imposes disadvantage")
	dummy.global_position = local.global_position + Vector3(130.0, 0.0, 0.0)
	await get_tree().physics_frame
	_expect(local.can_reach(dummy), false, "beyond long range cannot be attacked")

	local.server_remove_item(&"arrow", local.inventory.get_item_count(&"arrow"))
	dummy.global_position = local.global_position + Vector3(10.0, 0.0, 0.0)
	var hp_before_empty := dummy.current_hp
	local.perform_attack(dummy)
	_expect(dummy.current_hp, hp_before_empty, "no ammunition means no attack")

	local.server_add_item(&"javelin", "Метательное копьё", 2)
	local.request_equip_slot(_uid_for(local, &"javelin"), ItemCatalog.Slot.MAIN_HAND)
	await get_tree().process_frame
	dummy.global_position = local.global_position + Vector3(5.0, 0.0, 0.0)
	await get_tree().physics_frame
	_expect(local.attack_mode_for(dummy), &"thrown", "javelin uses the thrown band")
	var javelins_before := local.inventory.get_item_count(&"javelin")
	local.perform_attack(dummy)
	_expect(
		local.inventory.get_item_count(&"javelin"),
		javelins_before - 1,
		"a thrown attack consumes one javelin"
	)
	local.server_remove_item(&"javelin", local.inventory.get_item_count(&"javelin"))
	local.server_remove_item(&"longbow", 1)
	dummy.global_position = old_dummy_position
	dummy.armor_class = old_dummy_ac
	await get_tree().physics_frame

	# --- The dummy respawns after death ----------------------------------
	dummy.receive_damage(dummy.max_hp + 10)
	await get_tree().process_frame
	await get_tree().process_frame
	_expect(dummy.is_alive, false, "dummy can be defeated")
	await get_tree().create_timer(DUMMY_RESPAWN_WAIT).timeout
	_expect(dummy.is_alive, true, "dummy respawns")
	_expect(dummy.current_hp, dummy.max_hp, "dummy respawns at full HP")

	remove_child(game)
	_expect(get_viewport().msaa_3d, previous_msaa, "leaving arena restores viewport MSAA")
	_expect(get_viewport().use_taa, previous_taa, "leaving arena restores viewport TAA")
	game.queue_free()
	_finish()


## Hitting the dummy never starts a fight, and a fight nearby leaves it out.
func _check_practice(
	local: PlayerCharacter, dummy: Creature, combat: CombatManager
) -> void:
	_expect(combat.start_combat(local, dummy), false, "the dummy cannot be fought")
	_expect(combat.start_combat(local), false, "the dummy alone is no enemy")
	var real_ac := dummy.armor_class
	dummy.armor_class = -100
	for by_click: bool in [false, true]:
		var before := dummy.current_hp
		for _attempt in 5:
			local._last_attack_ms = -PlayerCharacter.ATTACK_COOLDOWN_MS
			if by_click:
				local.request_combat_attack(dummy)
			else:
				local.request_attack()
			if dummy.current_hp < before:
				break
		_expect(dummy.current_hp < before, true, "a practice hit lands (click %s)" % by_click)
		_expect(combat.active, false, "a practice hit starts no fight (click %s)" % by_click)
	var after_hit := dummy.current_hp
	local.request_attack()
	_expect(dummy.current_hp, after_hit, "practice attacks have a cooldown")

	# A bow shot lands when the arrow arrives, still without a fight.
	local.server_add_item(&"longbow", "Длинный лук", 1)
	local.server_add_item(&"arrow", "Стрела", 5)
	var old_weapon := local.equipment.equipped_uid(ItemCatalog.Slot.MAIN_HAND)
	local.request_equip_slot(_uid_for(local, &"longbow"), ItemCatalog.Slot.MAIN_HAND)
	var home := local.global_position
	local.global_position = dummy.global_position + Vector3(0.0, 0.0, 8.0)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var before_shot := dummy.current_hp
	for _attempt in 5:
		local._last_attack_ms = -PlayerCharacter.ATTACK_COOLDOWN_MS
		local.request_attack()
		await combat.shots.wait_until_settled()
		if dummy.current_hp < before_shot:
			break
	_expect(dummy.current_hp < before_shot, true, "an arrow hits the dummy")
	_expect(combat.active, false, "an arrow starts no fight")
	local.global_position = home

	# A real enemy fights the hero right next to the dummy.
	var enemy := Creature.new()
	enemy.name = "PracticeEnemy"
	enemy.faction = Creature.Faction.MONSTERS
	enemy.max_hp = 50
	add_child(enemy)
	enemy.global_position = local.global_position + Vector3(-1.5, 0.0, 0.0)
	_expect(combat.start_combat(local, enemy), true, "a real fight starts")
	await get_tree().create_timer(CombatManager.JOIN_SCAN_INTERVAL * 2.0 + 0.1).timeout
	_expect(combat.active, true, "the real fight goes on")
	_expect(dummy in combat.order or dummy.in_combat, false, "the dummy stays out of it")
	enemy.receive_damage(500)
	await get_tree().process_frame
	await get_tree().process_frame
	_expect(combat.active, false, "the fight ends although the dummy stands")
	enemy.queue_free()

	local.equipment.unequip(ItemCatalog.Slot.MAIN_HAND)
	local.server_remove_item(&"longbow", 1)
	local.server_remove_item(&"arrow", local.inventory.get_item_count(&"arrow"))
	if old_weapon != 0:
		local.request_equip_slot(old_weapon, ItemCatalog.Slot.MAIN_HAND)
	dummy.armor_class = real_ac
	dummy.current_hp = dummy.max_hp
	await get_tree().process_frame


func _check_occluder_shadows(game: Node) -> void:
	var scenery: ArenaScenery = game.get_node("Scenery")
	_expect(scenery._materials.size() > 0, true, "arena has scenery materials")
	for material: ShaderMaterial in scenery._materials:
		_expect(material.get_shader_parameter(&"preserve_window_shadows"), true,
			"arena wall cutouts are camera-only")
		_expect(is_equal_approx(float(material.get_shader_parameter(&"window_near")), 0.15), true,
			"close arena occluders reveal the hero")
	var fade := OccluderFade.new()
	fade.preserve_shadows = true
	var mesh := MeshInstance3D.new()
	mesh.mesh = BoxMesh.new()
	var original := CastleAtlas.material()
	original.set_shader_parameter(&"window_size", 0.0)
	mesh.material_override = original
	add_child(mesh)
	var hero := Vector3(1.0, 2.0, 3.0)
	fade._fade(mesh)
	fade._follow(mesh, hero)
	var cut := mesh.material_override as ShaderMaterial
	_expect(cut.get_shader_parameter(&"preserve_window_shadows"), true, "faded props preserve shadow pass")
	_expect(cut.get_shader_parameter(&"hero"), hero, "material override follows the hero")
	_expect(mesh.cast_shadow, GeometryInstance3D.SHADOW_CASTING_SETTING_ON, "fading keeps shadow casting")
	fade._restore(mesh)
	_expect(mesh.material_override, original, "fading restores original shader")
	_expect(original.get_shader_parameter(&"window_size"), 0.0, "original shader is not modified")
	if RenderingServer.get_current_rendering_method() == "forward_plus":
		var standard := StandardMaterial3D.new()
		mesh.material_override = standard
		fade._fade(mesh)
		_expect(mesh.material_override, standard, "standard material remains opaque for shadows")
		_expect(is_equal_approx(mesh.transparency, 0.65), true, "standard mesh uses instance fade")
		fade._restore(mesh)
		_expect(mesh.transparency, 0.0, "instance fade restores opacity")
	mesh.queue_free()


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


func _uid_for(player: PlayerCharacter, item_id: StringName) -> int:
	for instance in player.inventory.slots:
		if instance.def_id == item_id:
			return instance.uid
	return 0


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
