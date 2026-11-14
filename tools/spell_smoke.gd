extends Node
## Headless check of the spell data layer (D1).
##
##   godot --headless --path . res://tools/SpellSmoke.tscn

var _failures := 0


func _ready() -> void:
	await _run()
	_finish()


func _run() -> void:
	_expect(SpellCatalog.load_all().size(), 6, "spell catalog loads the D1 batch")
	_expect(SpellCatalog.find(&"fire_bolt") != null, true, "Fire Bolt is a spell")
	_expect(AbilityCatalog.find(&"fire_bolt") == null, true, "Fire Bolt no longer lives in data/abilities")

	var wizard_abilities := AbilityCatalog.for_character({"class": "wizard", "level": 1})
	_expect(wizard_abilities.size(), 4, "wizard gets four spells")
	if not wizard_abilities.is_empty():
		_expect(wizard_abilities[0].id, &"fire_bolt", "Fire Bolt is the wizard's first spell")
		_expect(wizard_abilities[0].at_will, true, "Fire Bolt is a cantrip")
		_expect(wizard_abilities[0].spell_damage_type, &"fire", "Fire Bolt deals fire")
		_expect(wizard_abilities[0].spell_ability, &"intelligence", "wizard casts with Intelligence")

	var sorcerer_abilities := AbilityCatalog.for_character({"class": "sorcerer", "level": 1})
	_expect(sorcerer_abilities.size(), 3, "sorcerer gets three spells")
	if not sorcerer_abilities.is_empty():
		_expect(sorcerer_abilities[0].id, &"magic_missile", "Magic Missile is the sorcerer's first spell")
		_expect(sorcerer_abilities[0].spell_slot_level, 1, "Magic Missile spends a level-1 slot")
		_expect(sorcerer_abilities[0].spell_upcast_dice, 1, "Magic Missile upcasts with one die")

	var cleric_abilities := AbilityCatalog.for_character({"class": "cleric", "level": 1})
	_expect(cleric_abilities.size(), 1, "cleric gets Guiding Bolt")
	if not cleric_abilities.is_empty():
		_expect(cleric_abilities[0].id, &"guiding_bolt", "cleric spell is Guiding Bolt")
		_expect(cleric_abilities[0].spell_ability, &"wisdom", "cleric casts with Wisdom")

	# --- server cast and upcast math ------------------------------------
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
		_fail("Game.tscn is missing the local player or the dummy")
		return

	var missile := local.abilities.find(&"magic_missile")
	_expect(missile != null, true, "the wizard knows Magic Missile at level 3")
	if missile == null:
		return

	local._rng.seed = 2024
	var mirror := RandomNumberGenerator.new()
	mirror.seed = 2024
	var expected := 3
	for _index in 4:
		expected += mirror.randi_range(1, 4)
	var upcast_damage := local._roll_spell_damage(missile, false, 2)
	_expect(upcast_damage, expected, "level-2 slot adds one d4 to Magic Missile")

	local.global_position = dummy.global_position + Vector3(0.0, 0.0, 2.0)
	await get_tree().physics_frame
	var slots_before := local.abilities.spell_slot_count(1)
	var hp_before := dummy.current_hp
	var cast := local.combat_use_ability(&"magic_missile", dummy)
	_expect(cast, true, "Magic Missile casts on the server")
	_expect(dummy.current_hp < hp_before, true, "Magic Missile damages the target")
	_expect(local.abilities.spell_slot_count(1), slots_before - 1, "casting spends a level-1 slot")


func _wizard_draft() -> CharacterDraft:
	var draft := CharacterDraft.new()
	draft.character_name = "Волшебник"
	draft.level = 3
	draft.class_data = ClassRepository.find(&"wizard")
	draft.subclass = SubclassRepository.find(&"evocation")
	draft.background = BackgroundRepository.find(&"sage")
	draft.species = SpeciesRepository.find(&"human")
	draft.apply_standard_array({
		&"strength": 8, &"dexterity": 14, &"constitution": 13,
		&"intelligence": 15, &"wisdom": 12, &"charisma": 10,
	})
	draft.background_targets = [&"intelligence", &"constitution", &"dexterity"]
	draft.skill_choices = [&"arcana", &"investigation"]
	return draft


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("Spell smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("Spell smoke OK")
	get_tree().quit(0 if _failures == 0 else 1)
