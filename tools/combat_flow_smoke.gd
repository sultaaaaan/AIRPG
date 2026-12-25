extends Node
## Headless end-to-end check of the arena's turn-based combat wiring.
##
##   godot --headless --path . res://tools/CombatFlowSmoke.tscn
##
## Spawns one player into Game.tscn, spawns a skeleton for the encounter,
## checks the queue/HUD and ends combat.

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
	var combat: CombatManager = game.combat_manager
	if combat == null:
		_fail("Game has no CombatManager")
		_finish()
		return

	# The test scene no longer bakes a skeleton into Game.tscn.
	var skeleton_scene: PackedScene = load("res://scenes/UndeadSkeleton.tscn")
	var skeleton: UndeadSkeleton = skeleton_scene.instantiate()
	game.add_child(skeleton)
	skeleton.global_position = local.global_position + Vector3(2.0, 0.0, 0.0)
	if local.name_label.visible or game.combat_hud._name.text != local.nickname:
		_fail("the local hero's name must be in the HUD, not overhead")
	if skeleton.health_label.visible or local.health_label.visible:
		_fail("HP should stay hidden before the fight")
	await get_tree().physics_frame

	for _index in 180:
		await get_tree().physics_frame
		if combat.active:
			break
	if not combat.active:
		_fail("skeleton should start combat near the player")
		_finish()
		return
	if not skeleton.health_label.visible or not local.health_label.visible:
		_fail("HP should show during the fight")
	if combat.queue_entries().is_empty():
		_fail("combat queue is empty")
	if combat.current_creature() == null:
		_fail("combat has no current creature")

	# process_frame fires before _process, so the HUD needs one more frame.
	await get_tree().process_frame
	await get_tree().process_frame
	if not game.combat_hud.turn_panel.visible:
		_fail("CombatHUD should show the turn panel during combat")
	if game.ability_bar._buttons.size() != 24:
		_fail("Action grid should have 24 slots, got %d" % game.ability_bar._buttons.size())
	if not game.ability_bar.has_action_text("АТАКА"):
		_fail("Action grid is missing Attack")
	if not game.ability_bar.has_action_text("ЗАВЕРШИТЬ"):
		_fail("Action grid is missing End Turn")
	if game.get_node_or_null("HUD/CombatLogPanel") == null:
		_fail("HUD is missing CombatLogPanel")
	if game.get_node_or_null("HUD/HintPlate") == null:
		_fail("HUD is missing the transient hint plate")

	game.inventory_panel.open_nearby()
	if not game.inventory_panel.visible:
		_fail("Inventory should open")
	if game.inventory_panel._equipment_grid.get_child_count() != 12:
		_fail("Inventory should show 12 equipment slots")
	if game.inventory_panel._level_button == null:
		_fail("Inventory should expose the level-up button")
	if game.inventory_panel._craft_box == null \
			or game.inventory_panel._craft_box.get_child_count() != 3:
		_fail("Inventory should show three crafting recipes")
	if not game.inventory_panel._level_button.disabled:
		_fail("Level-up should be disabled during combat")
	if game.get_node_or_null("HUD/TopRightMenu/LevelUpButton") == null:
		_fail("HUD should expose the level-up shortcut")
	elif not game.level_up_button.disabled:
		_fail("HUD level-up shortcut should be disabled during combat")

	# New equipment slots accept items and recalculate AC.
	local.request_equip_slot(_uid_for(local, &"chain_mail"), ItemCatalog.Slot.ARMOR)
	local.server_add_item(&"shield", "Щит", 1)
	var shield_uid := _uid_for(local, &"shield")
	var flail_uid := _uid_for(local, &"flail")
	var greatsword_uid := _uid_for(local, &"greatsword")
	local.request_equip(flail_uid)
	local.request_equip(shield_uid)
	if local.weapon_id != &"flail" or local.off_hand_id != &"shield":
		_fail("One-handed weapon and shield should coexist")
	local.request_equip(greatsword_uid)
	if local.weapon_id != &"greatsword" or local.off_hand_id != &"":
		_fail("Greatsword should replace both held items")
	if local.inventory.find_uid(shield_uid) == null or local.inventory.find_uid(flail_uid) == null:
		_fail("Replaced items must stay in the backpack")
	local.request_equip(flail_uid)
	if local.weapon_id != &"flail":
		_fail("Automatic one-handed equip should replace a greatsword")
	local.request_equip_slot(greatsword_uid, ItemCatalog.Slot.MAIN_HAND)
	local.server_remove_uid(shield_uid, 1)
	if local.armor_id != &"chain_mail":
		_fail("Armor slot did not accept chain mail")
	if local.weapon_id != &"greatsword":
		_fail("Main-hand slot did not accept the greatsword")
	local.request_unequip(ItemCatalog.Slot.ARMOR)
	if local.armor_id != &"":
		_fail("Armor slot did not unequip")

	if not game.try_close_top_ui() or game.inventory_panel.visible:
		_fail("Esc priority should close the inventory first")

	# Killing the last enemy must close combat without pressing End Turn.
	if skeleton == null:
		_fail("CombatFlowSmoke failed to spawn a skeleton")
	else:
		local.apply_invisible(60.0, false, false)
		await get_tree().process_frame
		if skeleton.find_nearest_hostile(200.0) == local:
			_fail("invisible player should not be targeted by the skeleton")
		local.clear_invisibility()
		await get_tree().process_frame
		if skeleton.find_nearest_hostile(200.0) != local:
			_fail("visible player should be targeted by the skeleton")
		skeleton.apply_charmed(60.0, local)
		await get_tree().process_frame
		if skeleton.find_nearest_hostile(200.0) == local:
			_fail("charmed skeleton should not target its charmer")
		skeleton.clear_statuses()
		await get_tree().process_frame
		if skeleton.find_nearest_hostile(200.0) != local:
			_fail("skeleton should target the player after charm ends")

		local.server_add_item(&"holy_avenger_longsword", "Святой мститель", 1)
		local.request_equip_slot(
			_uid_for(local, &"holy_avenger_longsword"), ItemCatalog.Slot.MAIN_HAND
		)
		await get_tree().process_frame
		var holy_bonus := local.weapon_bonus_damage(skeleton, false)
		if holy_bonus < 2 or holy_bonus > 20:
			_fail("Holy Avenger should add 2d10 radiant to an undead target")
		if local.weapon_bonus_damage(local, false) != 0:
			_fail("Holy Avenger should not add damage against a humanoid")

		local.server_add_item(&"flame_tongue_longsword", "Пламенный язык", 1)
		local.request_equip_slot(
			_uid_for(local, &"flame_tongue_longsword"), ItemCatalog.Slot.MAIN_HAND
		)
		await get_tree().process_frame
		var fire_bonus := local.weapon_bonus_damage(skeleton, false)
		if fire_bonus < 2 or fire_bonus > 12:
			_fail("Flame Tongue should add 2d6 fire damage")
		if local.weapon_bonus_damage_type() != &"fire":
			_fail("Flame Tongue bonus damage type should be fire")

		# Charged on-hit properties: spend a charge and fold extra damage into
		# the hit; crit-only properties stay silent on a normal hit.
		local.server_add_item(&"staff_of_withering", "Посох увядания", 1)
		local.request_equip_slot(
			_uid_for(local, &"staff_of_withering"), ItemCatalog.Slot.MAIN_HAND
		)
		await get_tree().process_frame
		var withering := local.inventory.find_uid(_uid_for(local, &"staff_of_withering"))
		if withering == null:
			_fail("staff of withering should be in the inventory")
		else:
			withering.charges = 3
			var wither_hit := local._apply_weapon_on_hit(skeleton, false, false)
			var wither_damage := int(wither_hit.get("damage", 0))
			if wither_damage < 2 or wither_damage > 20:
				_fail("staff of withering should add 2d10 necrotic")
			if withering.charges != 2:
				_fail("staff of withering should spend one charge")
			withering.charges = 0
			if int(local._apply_weapon_on_hit(skeleton, false, false).get("damage", 0)) != 0:
				_fail("staff of withering should not fire without charges")

		local.server_add_item(&"staff_of_striking", "Посох удара", 1)
		local.request_equip_slot(
			_uid_for(local, &"staff_of_striking"), ItemCatalog.Slot.MAIN_HAND
		)
		await get_tree().process_frame
		var striking := local.inventory.find_uid(_uid_for(local, &"staff_of_striking"))
		if striking == null:
			_fail("staff of striking should be in the inventory")
		else:
			striking.charges = 3
			var strike_damage := int(
				local._apply_weapon_on_hit(skeleton, false, false).get("damage", 0)
			)
			if strike_damage < 3 or strike_damage > 18:
				_fail("staff of striking should add 1d6 per spent charge")
			if striking.charges != 0:
				_fail("staff of striking should spend up to three charges")

		local.clear_temp_hp()
		local.server_add_item(&"sword_of_life_stealing", "Меч похищения жизни", 1)
		local.request_equip_slot(
			_uid_for(local, &"sword_of_life_stealing"), ItemCatalog.Slot.MAIN_HAND
		)
		await get_tree().process_frame
		var life_hit := local._apply_weapon_on_hit(skeleton, true, true)
		if int(life_hit.get("damage", 0)) != 15:
			_fail("Sword of Life Stealing should add 15 necrotic on a natural 20")
		if local.temp_hp != 15:
			_fail("Sword of Life Stealing should grant 15 temporary HP")
		local.clear_temp_hp()
		if int(local._apply_weapon_on_hit(skeleton, false, true).get("damage", 0)) != 0:
			_fail("Sword of Life Stealing should not fire without a natural 20")

		local.server_add_item(&"sword_of_sharpness", "Меч остроты", 1)
		local.request_equip_slot(
			_uid_for(local, &"sword_of_sharpness"), ItemCatalog.Slot.MAIN_HAND
		)
		await get_tree().process_frame
		if int(local._apply_weapon_on_hit(skeleton, true, true).get("damage", 0)) != 14:
			_fail("Sword of Sharpness should add 14 slashing on a natural 20")

		skeleton.receive_damage(skeleton.max_hp + 100)
		await get_tree().process_frame
		await get_tree().process_frame
		if combat.active:
			_fail("combat should end immediately after the last enemy dies")
	if game.dropped_items.get_child_count() == 0:
		_fail("skeleton should drop loot")
	if local.current_weight() <= 0.0:
		_fail("inventory weight should be positive")
	if local.carrying_capacity() <= 0.0:
		_fail("carrying capacity should be positive")
	var heavy := ItemInstance.create(ItemDatabase.find(&"chain_mail"), 10)
	if local.can_carry_instance(heavy):
		_fail("carrying capacity should reject a heavy stack")
	var base_capacity := local.inventory.capacity
	local.server_add_item(&"backpack", "Рюкзак", 1)
	await get_tree().process_frame
	if local.inventory.capacity != base_capacity + 10:
		_fail("backpack should add ten inventory slots")
	local.server_remove_item(&"backpack", 1)
	await get_tree().process_frame
	if local.inventory.capacity != base_capacity:
		_fail("removing a backpack should restore inventory slots")

	var base_attack := local.attack_bonus()
	var base_damage := local.damage_modifier()
	local.server_add_item(&"longsword_plus_1", "Длинный меч +1", 1)
	local.request_equip_slot(_uid_for(local, &"longsword_plus_1"), ItemCatalog.Slot.MAIN_HAND)
	await get_tree().process_frame
	if local.attack_bonus() != base_attack + 1:
		_fail("+1 weapon should add one to attack")
	if local.damage_modifier() != base_damage + 1:
		_fail("+1 weapon should add one to damage")

	# Oil of Sharpness: timed weapon bonus reaches attack and damage rolls.
	var buffed_attack := local.attack_bonus()
	var buffed_damage := local.damage_modifier()
	local.apply_weapon_bonus(3, 3, 60.0)
	if local.attack_bonus() != buffed_attack + 3:
		_fail("timed weapon bonus should add three to attack")
	if local.damage_modifier() != buffed_damage + 3:
		_fail("timed weapon bonus should add three to damage")
	local.clear_weapon_bonus()
	if local.attack_bonus() != buffed_attack:
		_fail("clearing the weapon bonus should restore attack")

	# Potion of Resistance and Oil of Slipperiness on the live player.
	local.apply_resistance(&"fire", 60.0)
	if local.modify_incoming_damage(10, &"fire") != 5:
		_fail("timed resistance should halve fire damage")
	if local.modify_incoming_damage(10, &"cold") != 10:
		_fail("timed resistance should not cover other types")
	local.clear_timed_resistances()
	local.apply_status_immunity(&"restrained", 60.0)
	local.apply_restrained(60.0)
	if local.is_restrained():
		_fail("timed immunity should block restrained")
	local.clear_timed_immunities()

	# Ring of Jumping and Eyes of the Eagle.
	local.apply_jump_boost(3.0, 60.0)
	if not is_equal_approx(local.jump_multiplier(), 3.0):
		_fail("ring of jumping should triple the jump multiplier")
	local.clear_jump_boost()
	var base_perception := local.passive_perception
	local.server_add_item(&"eyes_of_the_eagle", "Глаза орла", 1)
	local.request_equip_slot(_uid_for(local, &"eyes_of_the_eagle"), ItemCatalog.Slot.HEAD)
	await get_tree().process_frame
	if local.passive_perception != base_perception + 5:
		_fail("eyes of the eagle should add five passive perception")

	# Fall damage and Ring of Feather Falling.
	local.server_add_item(&"ring_of_feather_falling", "Кольцо падения пёрышком", 1)
	var feather_uid := _uid_for(local, &"ring_of_feather_falling")
	local.request_equip_slot(feather_uid, ItemCatalog.Slot.RING_1)
	await get_tree().process_frame
	if not local.equipment.attune(local.inventory.find_uid(feather_uid), local.inventory):
		_fail("ring of feather falling should attune")
	local.set_hp_local(local.max_hp)
	var pre_fall_hp := local.current_hp
	local._apply_fall_damage(20.0)
	if local.current_hp != pre_fall_hp:
		_fail("ring of feather falling should prevent fall damage")
	local.equipment.unequip(ItemCatalog.Slot.RING_1)
	local.equipment.unattune(feather_uid)
	local.server_remove_item(&"ring_of_feather_falling", 1)
	local.set_hp_local(local.max_hp)
	local._apply_fall_damage(7.0)
	if local.current_hp >= local.max_hp:
		_fail("a fall should deal bludgeoning damage")
	local.set_hp_local(local.max_hp)

	local.server_add_item(&"boots_of_the_winterlands", "Сапоги зимних земель", 1)
	var resistance_uid := _uid_for(local, &"boots_of_the_winterlands")
	local.request_equip_slot(resistance_uid, ItemCatalog.Slot.BOOTS)
	await get_tree().process_frame
	if local.modify_incoming_damage(10, &"cold") != 10:
		_fail("unattuned boots should not resist cold")
	if not local.equipment.attune(local.inventory.find_uid(resistance_uid), local.inventory):
		_fail("boots of the winterlands should attune")
	await get_tree().process_frame
	if local.modify_incoming_damage(10, &"cold") != 5:
		_fail("attuned boots should halve cold damage")
	if local.modify_incoming_damage(10, &"fire") != 10:
		_fail("boots of the winterlands should not resist fire")

	# Armor of Vulnerability and Adamantine: vulnerability doubles, resistance
	# halves, and critical hits become normal.
	local.server_add_item(&"armor_of_vulnerability", "Доспех уязвимости", 1)
	var vulnerable_uid := _uid_for(local, &"armor_of_vulnerability")
	local.request_equip_slot(vulnerable_uid, ItemCatalog.Slot.ARMOR)
	await get_tree().process_frame
	if not local.equipment.attune(
		local.inventory.find_uid(vulnerable_uid), local.inventory
	):
		_fail("armor of vulnerability should attune")
	await get_tree().process_frame
	if local.modify_incoming_damage(10, &"piercing") != 20:
		_fail("armor of vulnerability should double piercing damage")
	if local.modify_incoming_damage(10, &"slashing") != 5:
		_fail("armor of vulnerability should halve slashing damage")

	local.equipment.unattune(vulnerable_uid)
	local.equipment.unequip(ItemCatalog.Slot.ARMOR)
	local.server_remove_item(&"armor_of_vulnerability", 1)
	local.server_add_item(&"adamantine_chain_mail", "Адамантиновая кольчуга", 1)
	local.request_equip_slot(
		_uid_for(local, &"adamantine_chain_mail"), ItemCatalog.Slot.ARMOR
	)
	await get_tree().process_frame
	if not local.is_crit_immune():
		_fail("adamantine armor should stop critical hits (armor=%s, owned=%d)" % [
			local.equipment.equipped_def_id(ItemCatalog.Slot.ARMOR, local.inventory),
			local.inventory.get_item_count(&"adamantine_chain_mail"),
		])

	# Reaction and spell/ranged defense items.
	local.server_add_item(&"arrow_catching_shield", "Щит ловли стрел", 1)
	var arrow_uid := _uid_for(local, &"arrow_catching_shield")
	local.request_equip_slot(arrow_uid, ItemCatalog.Slot.OFF_HAND)
	await get_tree().process_frame
	if not local.equipment.attune(local.inventory.find_uid(arrow_uid), local.inventory):
		_fail("arrow-catching shield should attune")
	var shield_ac := local.armor_class
	if local.armor_class_against(true) != shield_ac + 2:
		_fail("arrow-catching shield should add two ranged AC")
	if local.armor_class_against(false) != shield_ac:
		_fail("arrow-catching shield should not add melee AC")
	local.equipment.unequip(ItemCatalog.Slot.OFF_HAND)
	local.equipment.unattune(arrow_uid)
	local.server_remove_item(&"arrow_catching_shield", 1)

	local.server_add_item(&"shield_of_missile_attraction", "Щит притяжения снарядов", 1)
	var missile_uid := _uid_for(local, &"shield_of_missile_attraction")
	local.request_equip_slot(missile_uid, ItemCatalog.Slot.OFF_HAND)
	await get_tree().process_frame
	if not local.equipment.attune(local.inventory.find_uid(missile_uid), local.inventory):
		_fail("missile attraction shield should attune")
	if local.modify_incoming_damage(10, &"piercing", true) != 5:
		_fail("missile shield should halve ranged damage")
	if local.modify_incoming_damage(10, &"piercing", false) != 10:
		_fail("missile shield should not halve melee damage")
	local.equipment.unequip(ItemCatalog.Slot.OFF_HAND)
	local.equipment.unattune(missile_uid)
	local.server_remove_item(&"shield_of_missile_attraction", 1)

	local.server_add_item(&"spellguard_shield", "Щит защиты от заклинаний", 1)
	var spellguard_uid := _uid_for(local, &"spellguard_shield")
	local.request_equip_slot(spellguard_uid, ItemCatalog.Slot.OFF_HAND)
	await get_tree().process_frame
	if not local.equipment.attune(
		local.inventory.find_uid(spellguard_uid), local.inventory
	):
		_fail("spellguard shield should attune")
	var save_rng := RandomNumberGenerator.new()
	save_rng.seed = 71
	var spell_save := local.roll_saving_throw(&"wisdom", 15, save_rng, true)
	if not bool(spell_save.get("advantage", false)):
		_fail("spellguard shield should grant spell save advantage")
	local.equipment.unequip(ItemCatalog.Slot.OFF_HAND)
	local.equipment.unattune(spellguard_uid)
	local.server_remove_item(&"spellguard_shield", 1)

	local.server_add_item(&"ring_of_evasion", "Кольцо уклонения", 1)
	var evasion_uid := _uid_for(local, &"ring_of_evasion")
	local.request_equip_slot(evasion_uid, ItemCatalog.Slot.RING_1)
	await get_tree().process_frame
	if not local.equipment.attune(local.inventory.find_uid(evasion_uid), local.inventory):
		_fail("ring of evasion should attune")
	var evasion_instance := local.inventory.find_uid(evasion_uid)
	evasion_instance.charges = 3
	var evasion_save := local.roll_saving_throw(&"dexterity", 30, save_rng, false)
	if not bool(evasion_save.get("success", false)) \
			or not bool(evasion_save.get("evaded", false)):
		_fail("ring of evasion should turn a failed Dex save into a success")
	if evasion_instance.charges != 2:
		_fail("ring of evasion should spend one charge")
	local.equipment.unequip(ItemCatalog.Slot.RING_1)
	local.equipment.unattune(evasion_uid)
	local.server_remove_item(&"ring_of_evasion", 1)

	local.server_add_item(&"ring_of_spell_turning", "Кольцо отражения заклинаний", 1)
	var turning_uid := _uid_for(local, &"ring_of_spell_turning")
	local.request_equip_slot(turning_uid, ItemCatalog.Slot.RING_1)
	await get_tree().process_frame
	if not local.equipment.attune(local.inventory.find_uid(turning_uid), local.inventory):
		_fail("ring of spell turning should attune")
	var turning_save := local.roll_saving_throw(&"wisdom", 15, save_rng, true)
	if not bool(turning_save.get("advantage", false)):
		_fail("ring of spell turning should grant spell save advantage")
	local.equipment.unequip(ItemCatalog.Slot.RING_1)
	local.equipment.unattune(turning_uid)
	local.server_remove_item(&"ring_of_spell_turning", 1)

	# Animated Shield and Ring of Regeneration.
	local.server_add_item(&"animated_shield", "Одушевлённый щит", 1)
	var animated_uid := _uid_for(local, &"animated_shield")
	local.request_equip_slot(animated_uid, ItemCatalog.Slot.OFF_HAND)
	await get_tree().process_frame
	if not local.equipment.attune(local.inventory.find_uid(animated_uid), local.inventory):
		_fail("animated shield should attune")
	var ac_with_shield := local.armor_class
	var animated := local.animate_shield(60.0)
	if not bool(animated.get("ok", false)):
		_fail("animated shield action should succeed")
	if local.equipment.equipped_uid(ItemCatalog.Slot.OFF_HAND) != 0:
		_fail("animated shield should free the off-hand")
	if local.timed_ac_bonus() != 2:
		_fail("animated shield should grant a timed AC bonus")
	if local.armor_class != ac_with_shield:
		_fail("animated shield should keep the same total AC")
	local.clear_timed_ac_bonus()
	if local.equipment.equipped_uid(ItemCatalog.Slot.OFF_HAND) != animated_uid:
		_fail("animated shield should return to the off-hand")
	local.equipment.unequip(ItemCatalog.Slot.OFF_HAND)
	local.equipment.unattune(animated_uid)
	local.server_remove_item(&"animated_shield", 1)

	local.server_add_item(&"ring_of_regeneration", "Кольцо регенерации", 1)
	var regen_uid := _uid_for(local, &"ring_of_regeneration")
	local.request_equip_slot(regen_uid, ItemCatalog.Slot.RING_1)
	await get_tree().process_frame
	if not local.equipment.attune(local.inventory.find_uid(regen_uid), local.inventory):
		_fail("ring of regeneration should attune")
	local.set_hp_local(local.max_hp - 10)
	var hp_before_regen := local.current_hp
	local._regen_timer = 0.0
	local._tick_regeneration(0.0)
	if local.current_hp <= hp_before_regen:
		_fail("ring of regeneration should heal over time")
	local.equipment.unequip(ItemCatalog.Slot.RING_1)
	local.equipment.unattune(regen_uid)
	local.server_remove_item(&"ring_of_regeneration", 1)
	local.set_hp_local(local.max_hp)

	local.apply_invisible(60.0, true, true)
	await get_tree().process_frame
	if not local.is_invisible():
		_fail("invisibility should apply to the player")
	if local.body.visible:
		_fail("invisible player should hide the body")
	local.break_invisibility()
	await get_tree().process_frame
	if local.is_invisible():
		_fail("break_invisibility should end the status")
	if not local.body.visible:
		_fail("visible player should show the body again")

	local.global_position.y = 4.0
	local.apply_flight(5.0, 30)
	await get_tree().process_frame
	await get_tree().process_frame
	if not local.is_flying():
		_fail("flight should apply to the player")
	if local.global_position.y < 3.5:
		_fail("flight should suspend gravity")
	local.clear_flight()

	local.apply_invulnerability(5.0)
	if local.modify_incoming_damage(10, &"fire") != 5:
		_fail("invulnerability should halve all damage")
	local.clear_invulnerability()
	if local.modify_incoming_damage(10, &"fire") != 10:
		_fail("invulnerability should stop after clearing")

	var base_ac := local.armor_class
	local.apply_haste(5.0)
	await get_tree().process_frame
	if local.armor_class != base_ac + 2:
		_fail("haste should add two AC")
	local.clear_haste()
	await get_tree().process_frame
	if local.armor_class != base_ac:
		_fail("haste AC should expire")

	local.apply_temp_hp(10, 5.0)
	if local.temp_hp != 10:
		_fail("temporary HP should apply to the player")
	local.clear_temp_hp()
	if local.temp_hp != 0:
		_fail("temporary HP should clear")

	local.apply_strength_override(25, 5.0)
	await get_tree().process_frame
	if local.ability_modifier_for(&"strength") != 7:
		_fail("strength override should set a +7 modifier")
	local.clear_strength_override()
	await get_tree().process_frame

	local.server_add_item(&"smiths_tools", "Инструменты кузнеца", 1)
	local.server_add_item(&"iron_ingot", "Железо", 2)
	local.server_add_item(&"longsword", "Длинный меч", 1)
	var durable_uid := _uid_for(local, &"longsword")
	local.request_equip_slot(durable_uid, ItemCatalog.Slot.MAIN_HAND)
	await get_tree().process_frame
	var full_attack := local.attack_bonus()
	local.server_wear_uid(durable_uid, 50)
	await get_tree().process_frame
	if local.inventory.find_uid(durable_uid).condition != ItemTypes.Condition.DAMAGED:
		_fail("wear should mark the weapon damaged")
	if local.attack_bonus() != full_attack - 1:
		_fail("damaged weapon should lose one attack")
	local.request_repair(durable_uid)
	await get_tree().process_frame
	await get_tree().process_frame
	if local.inventory.find_uid(durable_uid).durability != 100:
		_fail("repair should restore durability")
	if local.inventory.get_item_count(&"iron_ingot") != 1:
		_fail("repair should consume one iron ingot")
	if not local.inventory.has_item(&"smiths_tools"):
		_fail("repair should keep the tool")
	if local.attack_bonus() != full_attack:
		_fail("repair should restore the attack penalty")

	var merchant: Merchant = game.get_node_or_null("Merchant") as Merchant
	if merchant == null:
		_fail("Game should spawn a merchant")
	else:
		local.global_position = merchant.global_position
		local.server_adjust_balance(100000)
		var stock_before := merchant.inventory.get_item_count(&"potion_of_healing")
		var player_before := local.inventory.get_item_count(&"potion_of_healing")
		var balance_before := local.inventory.balance_cp
		var stock_slot := merchant.inventory.find_slot(&"potion_of_healing")
		var stock_uid := merchant.inventory.slots[stock_slot].uid if stock_slot >= 0 else 0
		merchant.request_buy(stock_uid, 1)
		await get_tree().process_frame
		await get_tree().process_frame
		if local.inventory.get_item_count(&"potion_of_healing") != player_before + 1:
			_fail("merchant buy should add the item")
		if merchant.inventory.get_item_count(&"potion_of_healing") != stock_before - 1:
			_fail("merchant buy should reduce stock")
		if local.inventory.balance_cp >= balance_before:
			_fail("merchant buy should spend money")
		var sale_uid := _uid_for(local, &"potion_of_healing")
		var balance_after_buy := local.inventory.balance_cp
		merchant.request_sell(sale_uid, 1)
		await get_tree().process_frame
		await get_tree().process_frame
		if local.inventory.get_item_count(&"potion_of_healing") != player_before:
			_fail("merchant sell should remove the item")
		if local.inventory.balance_cp <= balance_after_buy:
			_fail("merchant sell should add money")
		if merchant.inventory.get_item_count(&"potion_of_healing") != stock_before:
			_fail("merchant sell should restore stock")

	# After combat, the level-up button becomes usable and opens the editor.
	game.inventory_panel.open_nearby()
	await get_tree().process_frame
	if game.inventory_panel._level_button.disabled:
		_fail("Level-up should be available after combat")
	game.inventory_panel._on_level_up_pressed()
	await get_tree().process_frame
	if not game.level_up_panel.visible:
		_fail("Level-up should open the in-game character editor")
	# Esc closes the editor first, leaving the inventory open.
	if not game.try_close_top_ui() or game.level_up_panel.visible:
		_fail("Esc should close the level-up editor first")
	game.inventory_panel._on_level_up_pressed()
	await get_tree().process_frame
	# Spend the new level's learning picks before confirming.
	var learning_draft: CharacterDraft = game.level_up_panel._draft
	for option in learning_draft.learning_options(learning_draft.level + 1):
		game.level_up_panel._on_learn_pressed(option["kind"], option["id"])
	game.level_up_panel._on_confirm_pressed()
	await get_tree().process_frame
	await get_tree().process_frame
	if PlayerProfile.draft.level != 2 or local.level != 2:
		_fail("Level-up should raise the hero to level 2")
	await get_tree().create_timer(0.2).timeout
	for index in local.abilities.granted().size():
		var action: Button = game.ability_bar._buttons[game.ability_bar._slot_for_ability(index)]
		if action.mouse_filter == Control.MOUSE_FILTER_IGNORE \
				or action.pressed.get_connections().is_empty():
			_fail("the button of a newly learned ability should work: %s" % action.text)
	game.inventory_panel.close()

	combat.end_combat()
	if combat.active:
		_fail("combat should end")

	# Consumables, charges and identification on the live player node.
	local.server_add_item(&"potion_of_healing", "Зелье лечения", 1)
	var potion_uid := _uid_for(local, &"potion_of_healing")
	local.set_hp_local(1)
	local.request_use(potion_uid)
	await get_tree().process_frame
	await get_tree().process_frame
	if local.current_hp <= 1:
		_fail("potion should heal")
	if local.inventory.get_item_count(&"potion_of_healing") != 0:
		_fail("potion should be consumed")

	local.server_add_item(&"acid", "Кислота", 1)
	var acid_uid := _uid_for(local, &"acid")
	local.set_hp_local(local.max_hp)
	local.request_use(acid_uid, local)
	await get_tree().process_frame
	await get_tree().process_frame
	if local.current_hp >= local.max_hp:
		_fail("acid should deal damage to the target")
	if local.inventory.get_item_count(&"acid") != 0:
		_fail("acid should be consumed")

	local.server_add_item(&"healing_herb", "Лечебная трава", 2)
	local.server_add_item(&"herbalism_kit", "Набор травника", 1)
	if not bool(local.can_craft(CraftingCatalog.find(&"potion_of_healing"))["ok"]):
		_fail("potion recipe should be craftable")
	local.request_craft(&"potion_of_healing")
	await get_tree().process_frame
	await get_tree().process_frame
	if local.inventory.get_item_count(&"potion_of_healing") != 1:
		_fail("crafting should create a potion")
	if local.inventory.get_item_count(&"healing_herb") != 0:
		_fail("crafting should consume herbs")
	if not local.inventory.has_item(&"herbalism_kit"):
		_fail("crafting should keep the tool")

	local.server_add_item(&"wand_of_healing", "Жезл лечения", 1)
	var wand_uid := _uid_for(local, &"wand_of_healing")
	var wand := local.inventory.find_uid(wand_uid)
	var wand_charges := wand.charges
	local.set_hp_local(1)
	local.request_use(wand_uid)
	await get_tree().process_frame
	await get_tree().process_frame
	if wand.charges != wand_charges - 1:
		_fail("wand should spend one charge")

	var unknown := ItemInstance.create(ItemDatabase.find(&"ring_of_protection"), 1)
	unknown.identified = false
	unknown.custom_name = "Неизвестное кольцо"
	local.server_add_instance(unknown)
	local.request_identify(unknown.uid)
	await get_tree().process_frame
	if not unknown.identified:
		_fail("identify should reveal the item")

	# Rest and attunement flow on the live player node.
	local.global_position = game.CAMP_POSITION
	await get_tree().process_frame
	local.request_rest(RestController.State.SHORT)
	await get_tree().process_frame
	if not local.is_resting():
		_fail("short rest should start")
	local.rest.ends_at_ms = 0
	await get_tree().process_frame
	await get_tree().process_frame
	if local.is_resting():
		_fail("short rest should complete")

	local.server_add_item(&"ring_of_protection", "Кольцо защиты", 1)
	var ring_uid := _uid_for(local, &"ring_of_protection")
	local.request_rest(RestController.State.SHORT)
	await get_tree().process_frame
	local.request_attune(ring_uid)
	await get_tree().process_frame
	if not local.is_attunement_pending(ring_uid):
		_fail("attunement should be queued during a short rest")
	local.rest.ends_at_ms = 0
	await get_tree().process_frame
	await get_tree().process_frame
	if not local.is_attuned(ring_uid):
		_fail("attunement should apply when the short rest completes")

	local.set_hp_local(local.max_hp)
	local.request_rest(RestController.State.SHORT)
	await get_tree().process_frame
	local.receive_damage(1)
	await get_tree().process_frame
	if local.is_resting():
		_fail("damage should interrupt rest")

	local.set_hp_local(local.max_hp)
	local.global_position = game.CAMP_POSITION
	local.request_rest(RestController.State.SHORT)
	await get_tree().process_frame
	local.global_position += Vector3(2.0, 0.0, 0.0)
	await get_tree().process_frame
	if local.is_resting():
		_fail("movement should interrupt rest")

	local.global_position = game.CAMP_POSITION
	local.set_hp_local(1)
	await get_tree().process_frame
	local.request_rest(RestController.State.LONG)
	await get_tree().process_frame
	if not local.is_resting():
		_fail("long rest should start in camp")
	local.rest.ends_at_ms = 0
	await get_tree().process_frame
	await get_tree().process_frame
	if local.current_hp != local.max_hp:
		_fail("long rest should restore full HP")
	if not local.long_rest_used():
		_fail("long rest should mark the daily use")
	if wand.charges != 3:
		_fail("long rest should restore dawn charges")

	local.request_rest(RestController.State.LONG)
	await get_tree().process_frame
	if local.is_resting():
		_fail("long rest should not repeat in the same match")

	_finish()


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


func _fail(message: String) -> void:
	printerr("Combat flow smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Combat and rest flow smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
