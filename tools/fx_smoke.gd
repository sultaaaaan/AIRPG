extends Node
## Headless check of spell and ability effects (assets/vfx).
##
##   godot --headless --path . res://tools/FxSmoke.tscn

var _failures := 0


func _ready() -> void:
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	var draft := CharacterDraft.new()
	draft.character_name = "Волшебник"
	draft.level = 1
	draft.class_data = ClassRepository.find(&"wizard")
	draft.background = BackgroundRepository.find(&"sage")
	draft.species = SpeciesRepository.find(&"human")
	draft.chosen_size = &"medium"
	draft.chosen_languages = [&"common"]
	draft.apply_standard_array({
		&"strength": 8, &"dexterity": 14, &"constitution": 13,
		&"intelligence": 15, &"wisdom": 12, &"charisma": 10,
	})
	PlayerProfile.draft = draft
	NetworkManager.players = {1: "Тест"}
	NetworkManager.characters = {1: draft.to_payload()}

	var game: Node = (load("res://scenes/Game.tscn") as PackedScene).instantiate()
	add_child(game)
	await get_tree().process_frame
	await get_tree().physics_frame
	await get_tree().physics_frame
	var hero: PlayerCharacter = game._local_player
	var dummy := game.get_node_or_null("TrainingDummy") as Creature
	if hero == null or dummy == null:
		_fail("Game.tscn is missing the hero or the dummy")
	else:
		_check_sounds()
		await _check_blow(hero, dummy)
		await _check_moves(hero)
		await _check_recipes()
		await _check_landing(game.combat_manager, hero, dummy)
	if _failures == 0:
		print("Fx smoke OK")
	await preload("res://tools/sounds/mixer.gd").drain(get_tree())
	get_tree().quit(0 if _failures == 0 else 1)


## Check both directions: game events have sounds and all variants load.
func _check_sounds() -> void:
	FxSound.play(self, "no_such_sound", Vector3.ZERO)
	_expect(get_tree().get_node_count_in_group(FxSound.GROUP), 0, "a missing sound is silent")
	_expect(FxCatalog.is_drink(&"potion_of_speed"), true, "non-healing potion")
	_expect(FxCatalog.is_drink(&"elixir_of_health"), true, "drinkable elixir")
	_expect(FxCatalog.is_drink(&"holy_water"), false, "thrown flask")
	var names := ["fizzle", "hurt", "shoot", "stick", "blood"]
	names.append_array(CreatureVisual.DEATH_SOUNDS.values())
	names.append_array(CreatureVisual.SWING_SOUNDS.values())
	names.append_array(FxSound.QUIET)
	for pair: Array in MoveSound.VOICES.values():
		names.append_array(pair)
	names.append_array(FxSound.VOLUME.keys())
	for pairs: Dictionary in [FxSound.BY_ID, FxSound.BY_TYPE]:
		for pair: Array in pairs.values():
			names.append_array(pair)
	for name in names:
		if not name.is_empty():
			_expect(FxSound.has(name), true, "missing sound %s" % name)
	for sound: String in FxSound._variants:
		if sound != "water":
			_expect(FxSound._variants[sound].size() >= 2, true, "%s has variants" % sound)
		for path: String in FxSound._variants[sound]:
			var clip := load(path) as AudioStreamWAV
			_expect(clip != null and clip.get_length() > 0 and not clip.stereo, true, path)
		_expect(names.has(sound), true, "sound %s is in use" % sound)
	for type: StringName in FxCatalog.PALETTES:
		_expect(FxSound.BY_TYPE.has(type), true, "%s effects have a sound" % type)
	if not FxSound.has("hurt"):
		return
	# Reading the file first keeps a slow disk from stretching the volley.
	var warm := FxSound._pick("hurt")
	_expect(warm != null, true, "the hurt sound loads")
	for index in 10:
		FxSound.play(self, "hurt", Vector3.ZERO)
	_expect(get_tree().get_node_count_in_group(FxSound.GROUP), 1, "copies of a sound do not pile up")


## The very first wound of a creature must be heard and marked too.
func _check_blow(hero: PlayerCharacter, dummy: Creature) -> void:
	if not FxSound.has("hurt"):
		return
	for sound in get_tree().get_nodes_in_group(FxSound.GROUP):
		sound.free()
	# Out of sight the dummy would be hidden and silent.
	hero.global_position = dummy.global_position + Vector3(0.0, 0.0, 2.0)
	await get_tree().create_timer(0.5).timeout
	dummy.receive_damage(1)
	var heard := false
	var until := Time.get_ticks_msec() + 1000
	while not heard and Time.get_ticks_msec() < until:
		await get_tree().process_frame
		for sound in get_tree().get_nodes_in_group(FxSound.GROUP):
			heard = heard or sound.get_meta(&"sound") == "hurt"
	_expect(heard, true, "the first blow on a creature is heard")
	if not FxSound.has(dummy.get_node("Visual").death_sound()):
		return
	dummy.receive_damage(dummy.current_hp)
	heard = false
	until = Time.get_ticks_msec() + 1000
	while not heard and Time.get_ticks_msec() < until:
		await get_tree().process_frame
		for sound in get_tree().get_nodes_in_group(FxSound.GROUP):
			heard = heard or sound.get_meta(&"sound") == dummy.get_node("Visual").death_sound()
	_expect(heard, true, "a death is heard")
	dummy.revive_at(dummy.global_position, dummy.max_hp)


## Steps, flight, the undead and places have a sound of their own.
func _check_moves(hero: PlayerCharacter) -> void:
	if not FxSound.has("step"):
		return
	var start := hero.global_position
	hero.set_physics_process(false)
	_expect(await _hears(hero, "step", 0.02), true, "a walking hero makes steps")
	hero.flying_time = 30.0
	_expect(await _hears(hero, "air", 0.02), true, "a flying hero stirs the air")
	hero.flying_time = 0.0
	hero.set_physics_process(true)
	hero.global_position = start
	var zombie: MonsterCreature = (load("res://scenes/monsters/Monster.tscn") as PackedScene).instantiate()
	zombie.setup_from_payload({"definition_id": "zombie", "position": start})
	add_child(zombie)
	zombie.set_physics_process(false)
	(zombie.get_node("Visual") as CreatureVisual)._moves._next_voice = 0.0
	_expect(await _hears(zombie, "moan", 0.0), true, "a zombie moans")
	zombie.free()
	for water: WaterVolume in get_tree().get_nodes_in_group(&"water"):
		_expect(water._voice != null and water._voice.playing, FxSound.has("water"), "water sounds")


## Moves the creature by `step` a frame until the sound is heard or 4 s pass.
func _hears(who: Creature, sound: String, step: float) -> bool:
	var until := Time.get_ticks_msec() + 4000
	while Time.get_ticks_msec() < until:
		who.global_position.x += step
		await get_tree().process_frame
		for node in get_tree().get_nodes_in_group(FxSound.GROUP):
			if node.get_meta(&"sound") == sound:
				return true
	return false


## Every spell and class ability shows something, and nothing stays behind.
func _check_recipes() -> void:
	var ids: Array[StringName] = []
	for spell: SpellDefinition in SpellCatalog.load_all():
		ids.append(spell.id)
	for file in ResourceLoader.list_directory("res://data/abilities"):
		if file.ends_with(".tres"):
			ids.append(StringName(file.get_basename()))
	for id in ids:
		_expect(FxCatalog.recipe_id(id) != &"", true, "%s has an effect" % id)
		var before := _live()
		FxCatalog.play(
			self, id, &"fire", Vector3(0, 1, 0), Vector3(5, 1, 0),
			FxCatalog.shot_seconds(id, 5.0)
		)
		_expect(_live() > before, true, "%s puts an effect into the world" % id)
	var until := Time.get_ticks_msec() + 15000
	while _live() > 0 and Time.get_ticks_msec() < until:
		await get_tree().process_frame
	_expect(_live(), 0, "finished effects free themselves")


## In the hero's own turn the damage waits for the projectile.
func _check_landing(combat: CombatManager, hero: PlayerCharacter, dummy: Creature) -> void:
	hero.global_position = dummy.global_position + Vector3(0.0, 0.0, 9.0)
	await get_tree().physics_frame
	dummy.practice_target = false
	hero.initiative_bonus = 100
	combat.start_combat(hero, dummy)
	var until := Time.get_ticks_msec() + 10000
	while combat.current_creature() != hero and Time.get_ticks_msec() < until:
		combat.end_turn()
		await get_tree().process_frame
	_expect(hero.is_current_turn, true, "the hero gets a turn")
	var missile := SpellAdapter.to_ability(SpellCatalog.find(&"magic_missile"), &"wizard")
	var hp := dummy.current_hp
	hero._resolve_auto_damage(missile, dummy, 1)
	_expect(dummy.current_hp, hp, "no damage while Magic Missile flies")
	_expect(combat.shots.is_busy(), true, "the turn waits for Magic Missile")
	_expect(
		get_tree().get_nodes_in_group(FxShot.GROUP).size(), missile.spell_dice_count,
		"one projectile per missile"
	)
	await combat.shots.wait_until_settled()
	_expect(dummy.current_hp < hp, true, "Magic Missile damages on arrival")
	combat.end_combat()


func _live() -> int:
	return get_tree().get_node_count_in_group(FxEffect.GROUP) \
		+ get_tree().get_node_count_in_group(FxShot.GROUP)


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("Fx smoke FAILED: %s" % message)
	_failures += 1
