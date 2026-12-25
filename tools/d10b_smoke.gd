extends Node
## Headless check of D10b: spell storing, telekinesis, shelter, talismans and
## the Sphere of Annihilation.
##
##   godot --headless --path . res://tools/D10bSmoke.tscn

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
	var dummy := game.get_node_or_null("TrainingDummy") as Creature
	if local == null or dummy == null:
		_fail("Game did not spawn the player or the dummy")
		_finish()
		return

	_expect(game.spell_storing_panel != null, true, "the arena has a spell storing panel")
	await _check_spell_storing(local, dummy)
	await _check_telekinesis(local, dummy)
	await _check_talismans(local, game)
	await _check_shelter(local)
	await _check_sphere(local, game)
	_finish()


# --- ring of spell storing ---------------------------------------------------

func _check_spell_storing(local: PlayerCharacter, dummy: Creature) -> void:
	local.global_position = Vector3(0.0, 1.0, 0.0)
	dummy.global_position = Vector3(0.0, 1.0, 3.0)
	dummy.current_hp = dummy.max_hp
	await get_tree().physics_frame

	local.server_add_item(&"ring_of_spell_storing", "Кольцо хранения заклинаний", 1)
	var ring_uid := _uid_for(local, &"ring_of_spell_storing")
	local.request_equip_slot(ring_uid, ItemCatalog.Slot.RING_1)
	var ring := local.inventory.find_uid(ring_uid)
	_expect(local.equipment.attune(ring, local.inventory), true, "spell storing ring is attuned")
	await get_tree().process_frame
	_expect(ring.charges, 5, "the ring starts with five free levels")

	var slots_before := local.abilities.spell_slot_count(1)
	_expect(
		local.store_spell_in_ring(ring_uid, &"magic_missile"),
		true,
		"Magic Missile is stored in the ring"
	)
	_expect(ring.stored_spells.size(), 1, "the ring holds one spell")
	_expect(ring.charges, 4, "storing a level-1 spell spends one free level")
	_expect(local.abilities.spell_slot_count(1), slots_before - 1, "storing spends a spell slot")

	var payload := ItemInstance.from_dict(ring.to_dict())
	_expect(payload.stored_spells.size(), 1, "stored spells survive serialization")

	var before_hp := dummy.current_hp
	_expect(local.cast_stored_spell(ring_uid, 0, dummy), true, "the stored spell is castable")
	await get_tree().process_frame
	_expect(dummy.current_hp < before_hp, true, "the stored Magic Missile damages the target")
	_expect(ring.stored_spells.is_empty(), true, "casting empties the stored spell")
	_expect(ring.charges, 5, "casting returns the stored levels")

	local.equipment.unequip(ItemCatalog.Slot.RING_1)
	local.equipment.unattune(ring_uid)
	local.server_remove_item(&"ring_of_spell_storing", 1)
	await get_tree().process_frame


# --- telekinesis -------------------------------------------------------------

func _check_telekinesis(local: PlayerCharacter, dummy: Creature) -> void:
	local.global_position = Vector3(0.0, 1.0, 0.0)
	dummy.global_position = Vector3(0.0, 1.0, 3.0)
	dummy.saves = {&"strength": -100}
	await get_tree().physics_frame

	local.server_add_item(&"ring_of_telekinesis", "Кольцо телекинеза", 1)
	var ring_uid := _uid_for(local, &"ring_of_telekinesis")
	local.request_equip_slot(ring_uid, ItemCatalog.Slot.RING_1)
	var ring := local.inventory.find_uid(ring_uid)
	_expect(local.equipment.attune(ring, local.inventory), true, "telekinesis ring is attuned")
	await get_tree().process_frame

	var before_z := dummy.global_position.z
	_calm_dice(local)
	_expect(local.use_item(ring_uid, dummy), true, "telekinesis ring is usable")
	await get_tree().physics_frame
	_expect(
		dummy.global_position.z > before_z + 5.0,
		true,
		"a failed Strength save pushes the target about 30 feet"
	)

	local.equipment.unequip(ItemCatalog.Slot.RING_1)
	local.equipment.unattune(ring_uid)
	local.server_remove_item(&"ring_of_telekinesis", 1)
	await get_tree().process_frame


# --- talismans ---------------------------------------------------------------

func _check_talismans(local: PlayerCharacter, game: Node) -> void:
	local.server_add_item(&"talisman_of_pure_good", "Талисман чистого добра", 1)
	var talisman_uid := _uid_for(local, &"talisman_of_pure_good")
	local.request_equip_slot(talisman_uid, ItemCatalog.Slot.NECKLACE)
	var talisman := local.inventory.find_uid(talisman_uid)
	_expect(local.equipment.attune(talisman, local.inventory), true, "pure good talisman is attuned")
	await get_tree().process_frame
	_expect(
		local.equipment.total_bonus(&"spell_attack", local.inventory, {}),
		2,
		"talisman of pure good adds two to spell attacks"
	)

	var victim := _spawn_creature(game, Creature.Kind.FIEND, Vector3(0.0, 1.0, 4.0))
	victim.saves = {&"dexterity": -100}
	await get_tree().physics_frame
	_calm_dice(local)
	_expect(local.use_item(talisman_uid, victim), true, "talisman destroy is usable")
	await get_tree().process_frame
	_expect(victim.is_alive, false, "a failed DC 20 save destroys the fiend")
	_expect(talisman.charges, 6, "the talisman spends one charge")
	victim.queue_free()

	local.equipment.unequip(ItemCatalog.Slot.NECKLACE)
	local.equipment.unattune(talisman_uid)
	local.server_remove_item(&"talisman_of_pure_good", 1)

	local.server_add_item(&"talisman_of_ultimate_evil", "Талисман абсолютного зла", 1)
	var evil_uid := _uid_for(local, &"talisman_of_ultimate_evil")
	local.request_equip_slot(evil_uid, ItemCatalog.Slot.NECKLACE)
	var evil := local.inventory.find_uid(evil_uid)
	_expect(local.equipment.attune(evil, local.inventory), true, "ultimate evil talisman is attuned")
	await get_tree().process_frame
	_expect(evil.charges, 6, "ultimate evil starts with six charges")
	local.equipment.unequip(ItemCatalog.Slot.NECKLACE)
	local.equipment.unattune(evil_uid)
	local.server_remove_item(&"talisman_of_ultimate_evil", 1)
	await get_tree().process_frame


# --- rod of security ---------------------------------------------------------

func _check_shelter(local: PlayerCharacter) -> void:
	local.server_add_item(&"rod_of_security", "Стержень безопасности", 1)
	var rod_uid := _uid_for(local, &"rod_of_security")
	local.current_hp = 1
	var food_before := local.food_days
	local.abilities.spend_spell_slot(1)
	_expect(local.use_item(rod_uid, null), true, "rod of security is usable")
	await get_tree().process_frame
	_expect(local.current_hp, local.max_hp, "the shelter restores all hit points")
	_expect(local.food_days, food_before, "the shelter does not consume food")
	_expect(local.inventory.find_uid(rod_uid).charges, 0, "the rod spends its charge")
	local.server_remove_item(&"rod_of_security", 1)
	await get_tree().process_frame


# --- sphere of annihilation --------------------------------------------------

func _check_sphere(local: PlayerCharacter, game: Node) -> void:
	local.global_position = Vector3(-20.0, 1.0, -20.0)
	await get_tree().physics_frame

	local.server_add_item(&"sphere_of_annihilation", "Сфера аннигиляции", 1)
	var sphere_uid := _uid_for(local, &"sphere_of_annihilation")
	_expect(local.use_item(sphere_uid, null), true, "the sphere deploys")
	await get_tree().process_frame
	_expect(game.has_annihilation_sphere(), true, "the arena owns the sphere")
	var first_position: Vector3 = game.annihilation_sphere_position()
	_expect(
		first_position.distance_to(local.global_position) > 1.5,
		true,
		"the sphere appears ahead of the user"
	)

	# Guarantee a successful control check: skills["arcana"] is the flat bonus.
	local.skills["arcana"] = 40
	_calm_dice(local)
	_expect(local.use_item(sphere_uid, null), true, "the sphere can be controlled")
	await get_tree().process_frame
	var second_position: Vector3 = game.annihilation_sphere_position()
	_expect(
		second_position.distance_to(first_position) > 5.0,
		true,
		"a successful check moves the sphere about 30 feet"
	)

	local.server_add_item(&"talisman_of_the_sphere", "Талисман сферы", 1)
	var talisman_uid := _uid_for(local, &"talisman_of_the_sphere")
	local.request_equip_slot(talisman_uid, ItemCatalog.Slot.NECKLACE)
	var talisman := local.inventory.find_uid(talisman_uid)
	_expect(local.equipment.attune(talisman, local.inventory), true, "sphere talisman is attuned")
	await get_tree().process_frame
	_expect(local.sphere_control_advantage(), true, "the talisman grants control advantage")
	_calm_dice(local)
	_expect(local.use_item(sphere_uid, null), true, "the talisman moves the sphere further")
	await get_tree().process_frame
	var third_position: Vector3 = game.annihilation_sphere_position()
	_expect(
		third_position.distance_to(second_position) > 7.0,
		true,
		"the talisman adds 10 feet per five points over the DC"
	)

	# Touch damage: 8d10 force, checked twice a second.
	var victim := _spawn_creature(
		game, Creature.Kind.CONSTRUCT, third_position + Vector3(0.0, 0.0, 0.2)
	)
	await get_tree().create_timer(0.8).timeout
	_expect(victim.current_hp < victim.max_hp, true, "touching the sphere deals force damage")
	victim.queue_free()

	game.clear_annihilation_sphere()
	local.equipment.unequip(ItemCatalog.Slot.NECKLACE)
	local.equipment.unattune(talisman_uid)
	local.server_remove_item(&"sphere_of_annihilation", 1)
	local.server_remove_item(&"talisman_of_the_sphere", 1)
	await get_tree().process_frame


# --- helpers -----------------------------------------------------------------

## The checks force results with huge modifiers, but a natural 1 or 20 ignores
## them: pick a seed whose next rolls are ordinary.
func _calm_dice(local: PlayerCharacter) -> void:
	for seed_value in 1000:
		local._rng.seed = seed_value
		var calm := true
		for _index in 3:
			calm = calm and local._rng.randi_range(1, 20) in range(5, 16)
		if calm:
			local._rng.seed = seed_value
			return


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
	printerr("D10b smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("D10b smoke OK — spell storing, telekinesis, shelter, talismans and sphere")
	get_tree().quit(0 if _failures == 0 else 1)
