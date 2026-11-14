extends Node
## Headless end-to-end check of the Gaseous Form transformation (T1).
##
##   godot --headless --path . res://tools/TransformationSmoke.tscn
##
## Verifies the potion path, attack/ability locks, flight, visual state,
## expiry, long rest and death cleanup.

var _failures := 0


func _ready() -> void:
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

	var local: PlayerCharacter = game._local_player
	if local == null:
		_fail("Game did not spawn the local player")
		_finish()
		return

	var potion := ItemDatabase.find(&"potion_of_gaseous_form")
	if potion == null or potion.use == null:
		_fail("potion_of_gaseous_form has no use profile")
		_finish()
		return
	var profile := TransformationCatalog.find(&"gaseous_form")
	if profile == null:
		_fail("gaseous_form profile is missing")
		_finish()
		return

	local.server_add_item(&"potion_of_gaseous_form", "Зелье газообразной формы", 3)
	var potion_uid := _uid_for(local, &"potion_of_gaseous_form")
	if potion_uid <= 0:
		_fail("potion was not added to the inventory")
		_finish()
		return

	var base_ac := local.armor_class
	if not local.use_item(potion_uid, null):
		_fail("drinking the potion should apply the transformation")
	await get_tree().process_frame
	await get_tree().process_frame

	# --- applied state ----------------------------------------------------
	_expect(local.is_transformed(), true, "player is transformed")
	_expect(local.transform_id, &"gaseous_form", "transform id is synced")
	_expect(local.transform_time > 3500.0, true, "transform timer is one hour")
	_expect(local.can_attack_now(), false, "gaseous form cannot attack")
	_expect(local.can_use_abilities_now(), false, "gaseous form cannot use abilities")
	_expect(local.is_flying(), true, "gaseous form grants flight")
	_expect(is_equal_approx(local._effective_move_speed(), 2.0), true, "gaseous speed is 10 ft")
	_expect(local.armor_class, base_ac + profile.ac_bonus, "transformation AC bonus")
	_expect(is_equal_approx(local.body.scale.x, profile.scale), true, "body scale applied")
	_expect(local.visor.visible, false, "visor is hidden in gaseous form")

	var material := local.body.material_override as StandardMaterial3D
	if material == null:
		_fail("body material is missing")
	else:
		_expect(is_equal_approx(material.albedo_color.a, profile.visual_alpha), true, "body alpha applied")
		_expect(material.transparency, BaseMaterial3D.TRANSPARENCY_ALPHA, "body material is transparent")

	# --- attacks and abilities are blocked --------------------------------
	var dummy := _spawn_dummy(game, local.global_position + Vector3(1.2, 0.0, 0.0))
	await get_tree().physics_frame
	if dummy != null:
		var hp_before := dummy.current_hp
		local.perform_attack(dummy)
		_expect(dummy.current_hp, hp_before, "gaseous attack deals no damage")
	else:
		_fail("could not spawn the attack target")

	var ability := local.abilities.find(&"second_wind")
	if ability == null:
		_fail("fighter should have Second Wind")
	elif local.combat_use_ability(&"second_wind"):
		_fail("gaseous form should reject ability use")

	# --- flight suspends gravity ------------------------------------------
	local.global_position.y = 4.0
	await get_tree().process_frame
	await get_tree().process_frame
	if local.global_position.y < 3.5:
		_fail("gaseous form should suspend gravity")

	# --- expiry restores stats and visuals --------------------------------
	local.transform_time = 0.05
	for _index in 20:
		await get_tree().process_frame
		if not local.is_transformed():
			break
	_expect(local.is_transformed(), false, "transformation expires")
	_expect(local.can_attack_now(), true, "attack returns after expiry")
	_expect(local.can_use_abilities_now(), true, "abilities return after expiry")
	_expect(local.is_flying(), false, "flight ends after expiry")
	_expect(is_equal_approx(local._effective_move_speed(), local.move_speed), true, "speed restored")
	_expect(is_equal_approx(local.body.scale.x, 1.0), true, "body scale restored")
	var restored := local.body.material_override as StandardMaterial3D
	if restored != null:
		_expect(is_equal_approx(restored.albedo_color.a, 1.0), true, "body alpha restored")
	if not local.visor.visible:
		_fail("visor should return after expiry")
	local.global_position.y = 0.05
	await get_tree().physics_frame
	if dummy != null and is_instance_valid(dummy):
		dummy.queue_free()
	await get_tree().process_frame

	# --- long rest removes the transformation -----------------------------
	var second_uid := _uid_for(local, &"potion_of_gaseous_form")
	if not local.use_item(second_uid, null):
		_fail("second potion should apply")
	await get_tree().process_frame
	_expect(local.is_transformed(), true, "second transformation active")
	local.global_position = game.CAMP_POSITION
	await get_tree().process_frame
	local.request_rest(RestController.State.LONG)
	await get_tree().process_frame
	if not local.is_resting():
		_fail("long rest should start")
	else:
		local.rest.ends_at_ms = 0
		await get_tree().process_frame
		await get_tree().process_frame
		_expect(local.is_transformed(), false, "long rest removes the transformation")
		_expect(local.can_attack_now(), true, "long rest restores attacks")

	# --- death clears the state on any creature ---------------------------
	var victim := Creature.new()
	victim.name = "TransformVictim"
	victim.max_hp = 5
	game.add_child(victim)
	await get_tree().physics_frame
	var applied := TransformationService.apply(victim, profile)
	_expect(bool(applied.get("ok", false)), true, "dummy transformation applies")
	_expect(victim.is_transformed(), true, "dummy is transformed")
	victim.set_hp_local(0)
	_expect(victim.is_transformed(), false, "death clears the transformation")
	victim.queue_free()

	# --- growth / diminution: size, scale and weapon dice -----------------
	local.server_add_item(&"potion_of_growth", "Зелье роста", 1)
	local.server_add_item(&"potion_of_diminution", "Зелье уменьшения", 1)
	var growth_uid := _uid_for(local, &"potion_of_growth")
	var diminution_uid := _uid_for(local, &"potion_of_diminution")
	if growth_uid <= 0 or diminution_uid <= 0:
		_fail("growth/diminution potions are missing")
		_finish()
		return

	var base_size := local.resolved_size()
	_expect(base_size, &"medium", "dwarf base size is medium")
	var base_max_damage := 0
	for _index in 20:
		base_max_damage = maxi(base_max_damage, local.roll_damage(false))

	if not local.use_item(growth_uid, null):
		_fail("potion of growth should apply")
	await get_tree().process_frame
	await get_tree().process_frame
	_expect(local.is_transformed(), true, "growth transformation active")
	_expect(local.resolved_size(), &"large", "growth size is large")
	_expect(is_equal_approx(local.body.scale.x, 1.25), true, "growth scale applied")
	_expect(local.transformation_damage_bonus_dice(), "1d4", "growth damage dice")
	_expect(local.can_attack_now(), true, "growth keeps attacks")
	_expect(local.can_use_abilities_now(), true, "growth keeps abilities")
	_expect(local.is_flying(), false, "growth does not grant flight")

	var grown_max_damage := 0
	for _index in 40:
		grown_max_damage = maxi(grown_max_damage, local.roll_damage(false))
	if grown_max_damage <= base_max_damage:
		_fail("growth should add 1d4 to weapon damage")

	local.transform_time = 0.05
	for _index in 20:
		await get_tree().process_frame
		if not local.is_transformed():
			break
	_expect(local.is_transformed(), false, "growth expires")
	_expect(local.resolved_size(), base_size, "size returns after growth")
	_expect(is_equal_approx(local.body.scale.x, 1.0), true, "scale returns after growth")

	if not local.use_item(diminution_uid, null):
		_fail("potion of diminution should apply")
	await get_tree().process_frame
	_expect(local.is_transformed(), true, "diminution transformation active")
	_expect(local.resolved_size(), &"small", "diminution size is small")
	_expect(is_equal_approx(local.body.scale.x, 0.75), true, "diminution scale applied")
	_expect(local.transformation_damage_bonus_dice(), "-1d4", "diminution damage dice")
	_expect(local.can_attack_now(), true, "diminution keeps attacks")
	TransformationService.remove(local)
	await get_tree().process_frame
	_expect(local.is_transformed(), false, "diminution can be removed")
	_expect(local.resolved_size(), base_size, "size returns after diminution")

	# --- polymorph: full statblock replacement ---------------------------
	var original_max_hp := local.max_hp
	var original_ac := local.armor_class
	var original_speed := local.speed_ft
	var original_size := local.resolved_size()
	var original_attack := local.attack_bonus()
	var original_damage := local.damage_modifier()

	local.server_add_item(&"wand_of_polymorph", "Жезл превращения", 1)
	var wand_uid := _uid_for(local, &"wand_of_polymorph")
	var wand_instance := local.inventory.find_uid(wand_uid)
	if wand_instance == null:
		_fail("wand of polymorph is missing")
		_finish()
		return
	if not local.equipment.attune(wand_instance, local.inventory):
		_fail("wand of polymorph should attune")
	var wand_charges := wand_instance.charges
	if not local.use_item(wand_uid, local):
		_fail("wand of polymorph should transform its target")
	await get_tree().process_frame
	await get_tree().process_frame

	var beast := BeastCatalog.find(local.transform_beast)
	if beast == null:
		_fail("polymorph did not choose a beast")
	else:
		_expect(local.is_transformed(), true, "polymorph is active")
		_expect(local.transform_id, &"polymorph", "polymorph id is applied")
		_expect(local.max_hp, beast.max_hp, "polymorph replaces max HP")
		_expect(local.current_hp, beast.max_hp, "polymorph starts at beast HP")
		_expect(local.armor_class, beast.armor_class, "polymorph replaces AC")
		_expect(local.speed_ft, beast.speed_ft, "polymorph replaces speed")
		_expect(local.resolved_size(), beast.size, "polymorph replaces size")
		_expect(local.attack_bonus(), beast.attack_bonus, "polymorph replaces attack")
		_expect(local.damage_modifier(), beast.damage_bonus, "polymorph replaces damage bonus")
		_expect(local.can_use_abilities_now(), false, "polymorph blocks abilities")
		_expect(local.can_attack_now(), true, "polymorph keeps attacks")
		_expect(wand_instance.charges, wand_charges - 1, "wand spends one charge")

		var prey := _spawn_dummy(game, local.global_position + Vector3(1.0, 0.0, 0.0))
		await get_tree().physics_frame
		if prey != null:
			var prey_hp := prey.current_hp
			for _index in 10:
				if not prey.is_alive:
					break
				local.perform_attack(prey)
			if prey.is_alive and prey.current_hp >= prey_hp:
				_fail("polymorph beast attack should damage a target")
			prey.queue_free()

	TransformationService.remove(local)
	await get_tree().process_frame
	_expect(local.is_transformed(), false, "polymorph can be removed")
	_expect(local.max_hp, original_max_hp, "polymorph restores max HP")
	_expect(local.armor_class, original_ac, "polymorph restores AC")
	_expect(local.speed_ft, original_speed, "polymorph restores speed")
	_expect(local.resolved_size(), original_size, "polymorph restores size")
	_expect(local.attack_bonus(), original_attack, "polymorph restores attack")
	_expect(local.damage_modifier(), original_damage, "polymorph restores damage")
	_expect(local.can_use_abilities_now(), true, "polymorph restores abilities")
	_expect(local.transform_beast, &"", "polymorph clears the beast id")

	local.server_add_item(&"spell_scroll_polymorph", "Свиток превращения", 1)
	var scroll_uid := _uid_for(local, &"spell_scroll_polymorph")
	var scroll_count := local.inventory.get_item_count(&"spell_scroll_polymorph")
	if scroll_uid <= 0:
		_fail("polymorph scroll is missing")
	elif not local.use_item(scroll_uid, local):
		_fail("polymorph scroll should transform its target")
	else:
		await get_tree().process_frame
		await get_tree().process_frame
		_expect(local.is_transformed(), true, "scroll polymorph is active")
		_expect(
			local.inventory.get_item_count(&"spell_scroll_polymorph"),
			scroll_count - 1,
			"scroll is consumed"
		)
		TransformationService.remove(local)
		await get_tree().process_frame

	_finish()


func _spawn_dummy(game: Node, position: Vector3) -> Creature:
	var dummy := Creature.new()
	dummy.name = "GaseousTarget"
	dummy.display_name = "Манекен"
	dummy.nickname = "Манекен"
	dummy.faction = Creature.Faction.MONSTERS
	dummy.creature_kind = Creature.Kind.BEAST
	dummy.max_hp = 20
	dummy.armor_class = 10
	dummy.speed_ft = 30
	game.add_child(dummy)
	dummy.global_position = position
	dummy.current_hp = dummy.max_hp
	return dummy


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
	var index := player.inventory.find_slot(item_id)
	return player.inventory.slots[index].uid if index >= 0 else 0


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("Transformation smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Transformation smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
