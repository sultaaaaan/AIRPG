extends Node
## Headless check of the last four data-only items: Rod of Absorption, Oathbow,
## Ammunition of Slaying and Plate Armor of Etherealness.
##
##   godot --headless --path . res://tools/D10cSmoke.tscn

var _failures := 0


func _ready() -> void:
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

	var local: PlayerCharacter = game._local_player
	if local == null:
		_fail("Game did not spawn the local player")
		_finish()
		return
	# The smoke uses one caster for rods and weapons; allow the martial test gear.
	if &"martial" not in local.weapon_training:
		local.weapon_training.append(&"martial")
	if &"heavy" not in local.armor_training:
		local.armor_training.append(&"heavy")

	await _check_absorption(local)
	await _check_oathbow(local, game)
	await _check_slaying_ammunition(local, game)
	await _check_ethereal_armor(local)
	_finish()


# --- rod of absorption -------------------------------------------------------

func _check_absorption(local: PlayerCharacter) -> void:
	local.server_add_item(&"rod_of_absorption", "Стержень поглощения", 1)
	var rod_uid := _uid_for(local, &"rod_of_absorption")
	var rod := local.inventory.find_uid(rod_uid)
	_expect(local.equipment.attune(rod, local.inventory), true, "absorption rod is attuned")
	_expect(local.try_absorb_spell(3, false), true, "a level-3 spell is absorbed")
	_expect(rod.absorbed_levels, 3, "the rod stores three levels")
	_expect(local.try_absorb_spell(2, true), false, "area spells cannot be absorbed")

	var saved := ItemInstance.from_dict(rod.to_dict())
	_expect(saved.absorbed_levels, 3, "absorbed levels survive serialization")

	var slots_before := local.abilities.spell_slot_count(1)
	var converted := local.convert_absorbed_levels(5, 2)
	_expect(bool(converted.get("ok", false)), true, "stored energy becomes a slot")
	_expect(rod.absorbed_levels, 1, "conversion spends two levels per slot level")
	_expect(
		local.abilities.spell_slot_count(1),
		slots_before + 1,
		"the rod grants a temporary first-level slot"
	)
	_expect(local.try_absorb_spell(60, false), true, "a large spell fills the rod")
	_expect(rod.absorbed_levels, 50, "the rod caps at fifty levels")
	_expect(local.try_absorb_spell(1, false), false, "a full rod absorbs nothing")

	local.equipment.unattune(rod_uid)
	local.server_remove_item(&"rod_of_absorption", 1)
	await get_tree().process_frame


# --- oathbow -----------------------------------------------------------------

func _check_oathbow(local: PlayerCharacter, game: Node) -> void:
	local.global_position = Vector3(0.0, 1.0, 0.0)
	var dragon := _spawn_creature(game, Creature.Kind.DRAGON, Vector3(0.0, 1.0, 3.0))
	await get_tree().physics_frame

	local.server_add_item(&"oathbow", "Клятвенный лук", 1)
	local.server_add_item(&"arrow", "Стрелы", 20)
	var bow_uid := _uid_for(local, &"oathbow")
	local.request_equip_slot(bow_uid, ItemCatalog.Slot.MAIN_HAND)
	local.equipment.attune(local.inventory.find_uid(bow_uid), local.inventory)
	await get_tree().process_frame
	_expect(local.weapon_id, &"oathbow", "the oathbow is equipped")

	local.oath_target_name = ""
	local._rng.seed = 7
	local.perform_attack(dragon)
	await get_tree().process_frame
	_expect(local.oath_target_name, str(dragon.name), "the first attack swears an oath")

	dragon.armor_class = -100
	local._rng.seed = 9
	var hp_before := dragon.current_hp
	local.perform_attack(dragon)
	await get_tree().process_frame
	_expect(dragon.current_hp < hp_before, true, "the sworn enemy is hit")
	_expect(
		hp_before - dragon.current_hp > 5,
		true,
		"the oathbow deals extra 3d6 damage"
	)

	# A different weapon is used with disadvantage while the enemy lives.
	local.equipment.unequip(ItemCatalog.Slot.MAIN_HAND)
	local.server_add_item(&"dagger", "Кинжал", 1)
	var sword_uid := _uid_for(local, &"dagger")
	local.request_equip_slot(sword_uid, ItemCatalog.Slot.MAIN_HAND)
	await get_tree().process_frame
	_expect(local._oath_other_weapon_disadvantage(), true, "other weapons are at disadvantage")

	dragon.is_alive = false
	local._on_oath_target_resolved(dragon)
	_expect(local.oath_target_name, "", "the oath ends when the enemy dies")

	local.equipment.unequip(ItemCatalog.Slot.MAIN_HAND)
	local.equipment.unattune(bow_uid)
	local.server_remove_item(&"oathbow", 1)
	local.server_remove_item(&"dagger", 1)
	local.server_remove_item(&"arrow", 20)
	dragon.queue_free()
	await get_tree().process_frame


# --- ammunition of slaying ---------------------------------------------------

func _check_slaying_ammunition(local: PlayerCharacter, game: Node) -> void:
	local.global_position = Vector3(0.0, 1.0, 0.0)
	var dragon := _spawn_creature(game, Creature.Kind.DRAGON, Vector3(0.0, 1.0, 3.0))
	var construct := _spawn_creature(game, Creature.Kind.CONSTRUCT, Vector3(0.0, 1.0, 3.0))
	dragon.armor_class = -100
	construct.armor_class = -100
	await get_tree().physics_frame

	local.server_add_item(&"longbow", "Длинный лук", 1)
	local.server_add_item(&"arrow", "Стрелы", 20)
	local.server_add_item(&"ammunition_of_slaying", "Боеприпас убийства", 1)
	var bow_uid := _uid_for(local, &"longbow")
	local.request_equip_slot(bow_uid, ItemCatalog.Slot.MAIN_HAND)
	await get_tree().process_frame
	_expect(local.weapon_id, &"longbow", "the longbow is equipped")

	# A non-dragon must not consume the magical ammunition.
	local._rng.seed = 11
	local.perform_attack(construct)
	await get_tree().process_frame
	_expect(
		local.inventory.get_item_count(&"ammunition_of_slaying"),
		1,
		"slaying ammunition is kept against the wrong kind"
	)

	# A dragon consumes it and takes the extra force damage.
	local.oath_target_name = ""
	local._rng.seed = 13
	var hp_before := dragon.current_hp
	local.perform_attack(dragon)
	await get_tree().process_frame
	_expect(
		local.inventory.get_item_count(&"ammunition_of_slaying"),
		0,
		"slaying ammunition is consumed against a dragon"
	)
	_expect(dragon.current_hp < hp_before, true, "the slaying ammunition hits")
	_expect(
		hp_before - dragon.current_hp > 10,
		true,
		"the slaying ammunition adds force damage"
	)

	local.equipment.unequip(ItemCatalog.Slot.MAIN_HAND)
	local.server_remove_item(&"longbow", 1)
	local.server_remove_item(&"arrow", 20)
	dragon.queue_free()
	construct.queue_free()
	await get_tree().process_frame


# --- plate armor of etherealness --------------------------------------------

func _check_ethereal_armor(local: PlayerCharacter) -> void:
	# 65 lb of plate can exceed the test wizard's carrying capacity; add the
	# instance directly so this smoke tests the magic, not encumbrance.
	var definition := ItemDatabase.find(&"plate_armor_of_etherealness")
	var armor := ItemInstance.create(definition)
	local.inventory.add_instance(armor)
	local._recalculate_capacity()
	local._broadcast_inventory()
	var armor_uid := armor.uid
	local.ability_scores["strength"] = 20
	local.request_equip_slot(armor_uid, ItemCatalog.Slot.ARMOR)
	await get_tree().process_frame
	_expect(local.equipment.attune(armor, local.inventory), true, "ethereal plate is attuned")
	_expect(
		local.equipment.is_uid_equipped(armor_uid),
		true,
		"ethereal plate is worn"
	)

	_expect(local.use_item(armor_uid, null), true, "ethereal plate is usable")
	await get_tree().process_frame
	_expect(local.is_ethereal(), true, "the wearer becomes ethereal")
	_expect(local.is_invisible(), true, "an ethereal creature is invisible")
	_expect(local.can_attack_now(), false, "an ethereal creature cannot attack")
	_expect(local.can_use_abilities_now(), false, "an ethereal creature cannot cast")
	_expect(local.modify_incoming_damage(20, &"slashing"), 0, "ethereal ignores damage")
	_expect(armor.charges, 0, "the plate spends its daily charge")

	local.ethereal_time = 0.01
	await get_tree().create_timer(0.08).timeout
	_expect(local.is_ethereal(), false, "etherealness expires")

	local.equipment.unattune(armor_uid)
	local.server_remove_item(&"plate_armor_of_etherealness", 1)
	await get_tree().process_frame


# --- helpers -----------------------------------------------------------------

func _spawn_creature(game: Node, kind: int, position: Vector3) -> Creature:
	var creature := Creature.new()
	creature.name = "TestCreature%d" % Time.get_ticks_usec()
	creature.display_name = "Цель"
	creature.nickname = "Цель"
	creature.creature_kind = kind
	creature.faction = Creature.Faction.MONSTERS
	creature.max_hp = 100
	creature.current_hp = 100
	game.add_child(creature)
	creature.global_position = position
	return creature


func _wizard_draft() -> CharacterDraft:
	var draft := CharacterDraft.new()
	draft.character_name = "Волшебник"
	draft.level = 4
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
	draft.set_asi_choice(4, [&"intelligence"])
	draft.learn_spell(&"magic_missile")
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
	printerr("D10c smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("D10c smoke OK — absorption, oathbow, slaying ammunition and ethereal armor")
	get_tree().quit(0 if _failures == 0 else 1)
