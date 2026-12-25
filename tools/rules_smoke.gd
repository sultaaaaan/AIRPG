extends Node
## Headless check of rules that used to be wrong: dice, concentration, spell
## saves, casting outside combat, dead bodies, warlock slots and saved items.
##
##   godot --headless --path . res://tools/RulesSmoke.tscn

const SKELETON: PackedScene = preload("res://scenes/UndeadSkeleton.tscn")

var _failures := 0


func _ready() -> void:
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	var draft := _draft(&"wizard", 5)
	for spell_id in [&"invisibility", &"hold_person", &"fly", &"fireball"]:
		draft.learn_spell(spell_id)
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

	_check_warlock_slots()
	_check_saved_uids(local)
	await _check_skeleton(game, local)
	await _check_body(game)
	_check_concentration(local, dummy)
	await _check_fly_toggle(game, local)
	_check_free_casting(local, dummy)
	_check_spell_saves(local)
	_check_absorption(local)
	_finish()


func _check_warlock_slots() -> void:
	var slots: Array = _draft(&"warlock", 5).to_payload()["derived"]["spell_slots_by_level"]
	_expect(slots.map(func(v: Variant) -> int: return int(v)), [0, 0, 2],
		"a level-5 warlock has two level-3 slots")
	var typed: Array[int] = [0, 0, 2]
	var pact := AbilityComponent.new()
	var known: Array[AbilityData] = []
	pact.setup(known, 5, typed)
	_expect(pact.spend_spell_slot(1), 3, "a level-1 spell uses a pact slot")
	pact.restore_short_rest(true)
	_expect(pact.spell_slot_count(3), 2, "a short rest restores pact slots")
	pact.free()


## Uids restart every match; items loaded from a file must not keep old ones.
func _check_saved_uids(local: PlayerCharacter) -> void:
	local.server_add_item(&"dagger", "Кинжал", 1)
	var dagger := local.inventory.slots[local.inventory.find_slot(&"dagger")]
	var chest: LootChest = null
	for node in get_tree().get_nodes_in_group("loot_chests"):
		chest = node
	dagger.uid = chest.inventory.slots[0].uid
	local.equipment.slots[ItemCatalog.Slot.MAIN_HAND] = dagger.uid
	var path := "user://rules_smoke_inventory.json"
	InventoryPersistence.save(path, "Тест", local.inventory, local.equipment)
	InventoryPersistence.load(path, local.inventory, local.equipment)
	InventoryPersistence.clear(path)
	dagger = local.inventory.slots[local.inventory.find_slot(&"dagger")]
	for other in chest.inventory.slots:
		_expect(other.uid != dagger.uid, true, "a loaded item shares no uid with chest loot")
	_expect(local.equipment.equipped_uid(ItemCatalog.Slot.MAIN_HAND), dagger.uid,
		"the loaded item stays equipped")


## README: skeleton hits for 1d6 + 2, a critical rolls the die twice.
func _check_skeleton(game: Node, local: PlayerCharacter) -> void:
	var skeleton := SKELETON.instantiate() as UndeadSkeleton
	game.add_child(skeleton)
	skeleton.global_position = Vector3(30.0, 1.0, 30.0)
	await get_tree().process_frame
	local.max_hp = 1000
	var worst := 0
	for _index in 200:
		local.current_hp = 1000
		skeleton._attack(local)
		worst = maxi(worst, 1000 - local.current_hp)
	_expect(worst > 0 and worst <= 14, true, "a skeleton hit is at most 2d6+2 (got %d)" % worst)
	skeleton.queue_free()


func _check_body(game: Node) -> void:
	var goblin: Creature = game.world_master.spawn_creature("goblin", Vector3(20, 0.1, 20))["creature"]
	var layer := goblin.collision_layer
	goblin.receive_damage(999)
	_expect(goblin.is_alive, false, "the goblin dies")
	_expect(goblin.collision_layer, 0, "a hidden body does not block the way")
	goblin.revive_at(Vector3(20, 0.1, 20), 5)
	_expect(goblin.collision_layer, layer, "a revived creature is solid again")
	goblin.queue_free()
	await get_tree().process_frame


func _check_concentration(local: PlayerCharacter, dummy: Creature) -> void:
	local.revive_at(Vector3(0, 0.1, 0), local.max_hp)
	_expect(local.combat_use_ability(&"invisibility", local), true, "Invisibility is cast")
	_expect(local.is_invisible(), true, "the caster is invisible")
	local.abilities.break_concentration()
	_expect(local.is_invisible(), false, "losing concentration ends Invisibility")

	local.combat_use_ability(&"fly", local)
	_expect(local.has_flight(), true, "Fly works")
	local.combat_use_ability(&"invisibility", local)
	_expect(local.has_flight(), false, "a new concentration spell ends the old one")
	_expect(local.is_invisible(), true, "the new concentration spell works")

	dummy.saves = {&"wisdom": -100}
	local.abilities.reset_uses()
	for _index in 20:
		local.combat_use_ability(&"hold_person", dummy)
		if dummy.is_paralyzed():
			break
		local.abilities.reset_uses()
	_expect(dummy.is_paralyzed(), true, "Hold Person paralyzes")
	local.abilities.break_concentration()
	_expect(dummy.is_paralyzed(), false, "losing concentration frees the target")


## Using Fly again ends it for free, and the hero lands unhurt.
func _check_fly_toggle(game: Node, local: PlayerCharacter) -> void:
	local.revive_at(Vector3(0, 0.1, 0), local.max_hp)
	local.abilities.reset_uses()
	var bar: Node = game.find_children("*", "AbilityBar", true, false)[0]
	bar._on_ability_pressed(&"fly")
	_expect(local.is_flying(), true, "the first press starts Fly")
	while local.abilities.spend_spell_slot(1) > 0:
		pass
	bar._refresh()
	var index: int = bar._ids(bar._visible_abilities()).find(&"fly")
	_expect(bar._buttons[bar._slot_for_ability(index)].disabled, false,
		"Fly can be ended without slots")
	local.global_position.y = 9.0
	local.velocity = Vector3.ZERO
	# Not the hero's turn and no action left: ending the spell still works.
	local.in_combat = true
	bar._on_ability_pressed(&"fly")
	local.in_combat = false
	_expect(local.is_flying(), false, "the second press ends Fly")
	_expect(local.abilities.is_concentrating(), false, "ending Fly ends concentration")
	# is_on_floor() is stale until the body has moved from its new height.
	for _index in 3:
		await get_tree().physics_frame
	_expect(local.is_on_floor(), false, "the hero is still in the air")
	for _index in 400:
		await get_tree().physics_frame
		if local.is_on_floor():
			break
	_expect(local.is_on_floor(), true, "the hero comes down")
	_expect(local.global_position.y < 1.0, true, "the hero reaches the ground")
	await get_tree().physics_frame
	_expect(local.current_hp, local.max_hp, "the descent does not hurt")
	_expect(local._gentle_descent, false, "the next fall is a normal one")
	local.abilities.reset_uses()

	var panel := game.find_children("*", "SpellPanel", true, false)[0] as SpellPanel
	panel.press_spell(&"fly")
	_expect(local.is_flying(), true, "the spell panel starts Fly")
	var slots := local.abilities.spell_slots_text()
	panel.press_spell(&"fly")
	_expect(local.is_flying(), false, "the spell panel ends Fly")
	_expect(local.abilities.spell_slots_text(), slots, "ending Fly costs no slot")


func _check_free_casting(local: PlayerCharacter, dummy: Creature) -> void:
	local.revive_at(Vector3(0, 0.1, 0), local.max_hp)
	dummy.global_position = Vector3(60, 0.1, 0)
	var before := local.abilities.spell_slot_count(2)
	local._server_cast_out_of_combat(&"hold_person", "", 0)
	_expect(local.abilities.spell_slot_count(2), before, "no slot is spent without a target")
	local._server_cast_out_of_combat(&"hold_person", str(dummy.name), 0)
	_expect(local.abilities.spell_slot_count(2), before, "no slot is spent out of range")
	before = local.abilities.spell_slot_count(3)
	local._server_cast_area_out_of_combat(&"fireball", Vector3(60, 0.1, 0), 0)
	_expect(local.abilities.spell_slot_count(3), before, "an area out of range is refused")
	dummy.global_position = Vector3(0, 0.1, 3)


## Items that help against spells only work when the roll is marked as a spell.
func _check_spell_saves(local: PlayerCharacter) -> void:
	var target := _SaveProbe.new()
	add_child(target)
	target.current_hp = 50
	target.max_hp = 50
	local._resolve_spell_condition(local.abilities.find(&"hold_person"), target, 2)
	_expect(target.spell_saves, 1, "the save against Hold Person counts as a spell save")
	local.add_combat_enemy(target)
	local._resolve_divine_spark(AbilityCatalog.find(&"divine_spark"), 10, target)
	_expect(target.current_hp, 50, "Divine Spark respects damage immunity")
	target.queue_free()


func _check_absorption(local: PlayerCharacter) -> void:
	var target := _SaveProbe.new()
	add_child(target)
	local._absorb_if_possible(target, AbilityData.new(), 0)
	_expect(target.absorb_level, 0, "a cantrip carries no spell levels to absorb")
	target.queue_free()


class _SaveProbe extends Creature:
	var spell_saves := 0
	var absorb_level := -1

	func roll_saving_throw(
		ability: StringName, dc: int, rng: RandomNumberGenerator, is_spell: bool = false
	) -> Dictionary:
		if is_spell:
			spell_saves += 1
		return super.roll_saving_throw(ability, dc, rng, is_spell)

	func try_absorb_spell(level: int, _area: bool = false) -> bool:
		absorb_level = level
		return false

	func modify_incoming_damage(
		amount: int, damage_type: StringName = &"", _ranged: bool = false
	) -> int:
		return 0 if damage_type == &"radiant" else amount


func _draft(class_id: StringName, level: int) -> CharacterDraft:
	var draft := CharacterDraft.new()
	draft.character_name = "Тест"
	draft.level = level
	draft.class_data = ClassRepository.find(class_id)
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
	return draft


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("Rules smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Rules smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
