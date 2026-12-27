extends Node
## Headless check of the character models: every monster, summon, villager,
## species and weapon has a model, and the clips play when something happens.
##
##   godot --headless --path . res://tools/ModelsSmoke.tscn

const MONSTER := preload("res://scenes/monsters/Monster.tscn")
const REQUIRED: Array[StringName] = [&"idle", &"walk", &"run", &"attack", &"hit", &"death"]
const HUMANOID: Array[StringName] = [
	&"idle", &"combat_idle", &"walk", &"run", &"attack_slash", &"attack_heavy", &"attack_stab",
	&"attack_punch", &"shoot_bow", &"shoot_crossbow", &"throw", &"cast", &"hit", &"death",
	&"jump", &"fall", &"swim", &"swim_idle", &"climb",
]
const GAITS: Array[StringName] = [&"walk", &"run", &"fly"]

var _failures := 0
var _checked := 0


func _ready() -> void:
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	await _check_monsters()
	await _check_scenes()
	await _check_summons()
	_check_species_and_weapons()
	await _check_player()
	if _failures == 0:
		print("MODELS SMOKE PASSED: %d checks" % _checked)
	else:
		push_error("MODELS SMOKE FAILED: %d of %d" % [_failures, _checked])
	get_tree().quit(1 if _failures > 0 else 0)


func _check_monsters() -> void:
	for definition: MonsterDefinition in MonsterCatalog.load_all():
		var id := definition.id
		_expect(VisualCatalog.MONSTERS.has(id), "%s has a catalog entry" % id)
		var monster := MONSTER.instantiate() as MonsterCreature
		monster.setup_from_payload({"definition_id": id, "position": Vector3(0, 0.1, 0)})
		add_child(monster)
		monster.set_physics_process(false)
		await get_tree().process_frame
		var visual := _visual_of(monster, String(id))
		if visual == null:
			continue
		for clip in REQUIRED:
			_expect(visual.has_clip(clip), "%s has the clip %s" % [id, clip])

		for _step in 12:
			monster.global_position.x += 0.06
			await get_tree().process_frame
		_expect(visual.current_clip in GAITS, "%s moves with a gait (%s)" % [id, visual.current_clip])

		for action: MonsterAction in definition.actions:
			if action.kind == MonsterAction.Kind.MULTIATTACK:
				continue
			visual._action = {}
			visual._queue.clear()
			monster.show_action(action.id, Vector3(5, 0, 0))
			var clip := String(visual.current_clip)
			_expect(
				_is_strike(clip) and visual.player.is_playing(),
				"%s plays %s (%s)" % [id, action.id, clip]
			)
		monster.receive_damage(monster.max_hp + 1)
		await get_tree().create_timer(0.3).timeout
		_expect(visual.current_clip == &"death", "%s falls (%s)" % [id, visual.current_clip])
		_expect(visual.visible, "%s stays visible while it falls" % id)
		monster.queue_free()


func _check_scenes() -> void:
	for file in ["UndeadSkeleton", "Merchant", "DialogueNpc", "TrainingDummy"]:
		var host := (load("res://scenes/%s.tscn" % file) as PackedScene).instantiate() as Node3D
		add_child(host)
		host.set_physics_process(false)
		await get_tree().process_frame
		var visual := _visual_of(host, file)
		if visual != null and visual.player != null:
			_expect(visual.current_clip == &"idle", "%s stands idle" % file)
		host.queue_free()
	for file in ["LootChest", "ItemPickup", "SkillChallenge", "visuals/Arrow", "visuals/Bolt"]:
		var prop := (load("res://scenes/%s.tscn" % file) as PackedScene).instantiate()
		add_child(prop)
		_expect(
			not prop.find_children("*", "MeshInstance3D", true, false).is_empty(),
			"%s has a mesh" % file
		)
		prop.queue_free()
	for id: StringName in VisualCatalog.NPCS:
		_expect_look(VisualCatalog.NPCS[id], "villager %s" % id)


func _check_summons() -> void:
	for id: StringName in VisualCatalog.SUMMONS:
		_expect_look(VisualCatalog.SUMMONS[id], "summon %s" % id)
	for key: Variant in VisualCatalog.SUMMON_NAMES:
		_expect_look(VisualCatalog.SUMMON_NAMES[key], "summon «%s»" % key)
	for key: Variant in VisualCatalog.SUMMON_KINDS:
		_expect_look(VisualCatalog.SUMMON_KINDS[key], "summon kind %s" % key)
	for item: ItemDefinition in ItemDatabase.load_all():
		if item.summon != null:
			_expect(VisualCatalog.SUMMONS.has(item.id), "summon item %s has an entry" % item.id)
		if item.weapon != null and not String(item.id).contains("sling") \
				and not String(item.id).contains("blowgun") and not item.tags.has(&"ammunition") \
				and item.equip_slots.size() > 0:
			_expect(
				not VisualCatalog.weapon_model(item.id).is_empty(),
				"weapon item %s has a model" % item.id
			)

	var beast := (load("res://scenes/summons/SummonedBeast.tscn") as PackedScene).instantiate()
	beast.setup_from_payload({
		"item_id": "figurine_of_wondrous_power_onyx_dog", "position": Vector3.ZERO,
		"stats": {"max_hp": 5},
	})
	add_child(beast)
	await get_tree().process_frame
	var visual := _visual_of(beast, "summon")
	if visual != null:
		beast.show_action(&"attack", Vector3(3, 0, 0))
		_expect(visual.current_clip == &"attack", "summon attacks")
	beast.queue_free()


func _check_species_and_weapons() -> void:
	for file in ResourceLoader.list_directory("res://data/species"):
		if file.ends_with(".tres"):
			var id := StringName(file.get_basename())
			_expect(VisualCatalog.SPECIES.has(id), "species %s has a look" % id)
	for file in ResourceLoader.list_directory("res://data/beasts"):
		if file.ends_with(".tres"):
			var id := StringName(file.get_basename())
			_expect(VisualCatalog.BEASTS.has(id), "beast form %s has a model" % id)
	for id: StringName in VisualCatalog.BEASTS:
		_expect_look(VisualCatalog.BEASTS[id], "beast form %s" % id)
	for pair: Array in VisualCatalog.WEAPON_KEYWORDS:
		_expect_file(VisualCatalog.model_path("weapon:" + pair[1]), "weapon %s" % pair[0])


func _check_player() -> void:
	var hero := (load("res://scenes/Player.tscn") as PackedScene).instantiate() as PlayerCharacter
	add_child(hero)
	hero.set_physics_process(false)
	await get_tree().process_frame
	var visual := _visual_of(hero, "hero")
	if visual == null:
		return
	for clip in HUMANOID:
		_expect(visual._clips.has(clip), "hero has the clip %s" % clip)
	for entry in ClassRepository.load_all():
		for gender in ["male", "female"]:
			hero.character = {"class": String(entry.id), "gender": gender}
			var look := VisualCatalog._player_look(hero)
			_expect(VisualCatalog.CLASS_LOOK.has(String(entry.id)), "class style %s" % entry.id)
			_expect(look.model == ("heroine" if gender == "female" else "hero"), "body %s" % gender)
			_expect(not look.show.has("Hood"), "uncovered head %s" % entry.id)
			_expect(look.show.has("Scar") == (entry.id == &"fighter"), "fighter scar %s" % entry.id)
			if entry.id == &"barbarian":
				_expect(look.scale.x > 1 and look.scale.y > 1, "barbarian build %s" % gender)
	visual._refresh_timer = 0.0
	await get_tree().process_frame
	_expect(visual.look.model == "heroine", "female model loaded")
	for clip in HUMANOID:
		_expect(visual._clips.has(clip), "heroine has the clip %s" % clip)
	var weapons := {
		&"longsword": [&"swing", "attack_slash"], &"greataxe": [&"swing", "attack_heavy"],
		&"dagger": [&"swing", "attack_stab"], &"longbow": [&"shoot", "shoot_bow"],
		&"light_crossbow": [&"shoot", "shoot_crossbow"], &"unarmed": [&"swing", "attack_punch"],
	}
	for id: StringName in weapons:
		hero.weapon_id = id
		visual._refresh_timer = 0.0
		visual._action = {}
		await get_tree().process_frame
		var held := str(visual._held.get("Prop.R", "")) + str(visual._held.get("Prop.L", ""))
		_expect(held == VisualCatalog.weapon_model(id), "hero holds %s (%s)" % [id, held])
		for side in ["R", "L"]:
			var grip := visual.model.find_child("Grip" + side, true, false) as MeshInstance3D
			var relaxed := visual.model.find_child("Open" + side, true, false) as MeshInstance3D
			var armed := str(visual._held.get("Prop." + side, "")) != ""
			_expect(grip != null and relaxed != null and grip.visible == armed and relaxed.visible != armed,
				"hand pose %s %s" % [id, side])
		hero.acted.emit(weapons[id][0], Vector3(4, 0, 0))
		_expect(
			String(visual.current_clip).begins_with(weapons[id][1]),
			"%s plays %s (%s)" % [id, weapons[id][1], visual.current_clip]
		)
	hero.body.visible = false
	await get_tree().process_frame
	_expect(not visual.visible, "an invisible hero is not drawn")
	hero.queue_free()


func _is_strike(clip: String) -> bool:
	for word in ["attack", "shoot", "throw", "cast"]:
		if clip.contains(word):
			return true
	return false


func _visual_of(host: Node, label: String) -> CreatureVisual:
	var visual := host.get_node_or_null(CreatureVisual.NODE_NAME) as CreatureVisual
	_expect(visual != null, "%s has a visual" % label)
	if visual == null:
		return null
	var meshes := visual.model.find_children("*", "MeshInstance3D", true, false)
	_expect(not meshes.is_empty(), "%s has a model" % label)
	return visual if not meshes.is_empty() else null


func _expect_look(look: Dictionary, label: String) -> void:
	_expect_file(VisualCatalog.model_path(str(look["model"])), label)


func _expect_file(path: String, label: String) -> void:
	_expect(ResourceLoader.exists(path), "%s: %s exists" % [label, path])


func _expect(passed: bool, label: String) -> void:
	_checked += 1
	if not passed:
		_failures += 1
		push_error("FAILED: " + label)
