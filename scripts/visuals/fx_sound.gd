class_name FxSound
extends RefCounted
## Sounds of effects, weapons and falling bodies.
##
## Files are assets/sfx/magic/<name>_<n>.wav, built by tools/sounds/build.py.
## They are licensed and stay out of git, so any of them may be missing: then
## the game is silent there and reports nothing.

const FOLDER := "res://assets/sfx/magic"
const BUS := &"SFX"
const GROUP := &"fx_sounds"
## The camera hears, and it hangs about 14 units above the fight.
const UNIT_SIZE: float = 14.0
const MAX_DISTANCE: float = 70.0
const MAX_VOICES: int = 20
const MAX_COPIES: int = 3
## A second copy this soon would only make the first one louder.
const SAME_GAP_MS: int = 60
## A blow within this time after a magic impact is already heard in it.
const IMPACT_COVER_MS: int = 450
const IMPACT_COVER_RADIUS: float = 3.0

const BASE_DB: float = 0.0
## Balance between groups; the files themselves are equally loud.
const VOLUME := {
	"swing": -9.0, "swing_heavy": -7.0, "swing_quick": -10.0, "shoot": -7.0,
	"stick": -10.0, "fizzle": -10.0, "hurt": -5.0, "critical": 3.0, "fall": -6.0,
	"missile": -5.0, "missile_hit": -4.0, "explosion": 4.0, "lightning_bolt": 1.0,
	"hit_thunder": 1.0, "shatter": 1.0, "smite": 1.0, "dash": -5.0,
	"cast_fire": -4.0, "cast_cold": -4.0, "cast_lightning": -4.0, "cast_liquid": -4.0,
	"cast_dark": -4.0, "cast_holy": -4.0, "cast_force": -4.0, "cast_arcane": -4.0,
	"heal": -3.0, "great_heal": -2.0, "blessing": -3.0, "inspire": -3.0, "bind": -3.0,
}

## Damage type or palette of the effect -> [cast, impact].
const BY_TYPE := {
	&"fire": ["cast_fire", "hit_fire"], &"cold": ["cast_cold", "hit_cold"],
	&"lightning": ["cast_lightning", "hit_lightning"],
	&"thunder": ["cast_force", "hit_thunder"],
	&"acid": ["cast_liquid", "hit_liquid"], &"poison": ["cast_liquid", "hit_liquid"],
	&"necrotic": ["cast_dark", "hit_dark"], &"radiant": ["cast_holy", "hit_holy"],
	&"force": ["cast_force", "hit_force"], &"psychic": ["cast_arcane", "mind"],
	&"heal": ["cast_holy", "heal"], &"arcane": ["cast_arcane", "hit_arcane"],
	&"nature": ["cast_arcane", "mark"], &"rage": ["cast_dark", "rage"],
	&"air": ["wind", "wind"], &"steel": ["swing", "critical"],
}
## Effects with a voice of their own: [cast, impact], "" is silence.
## Only shots, streams and lines have a cast sound; the rest sound on impact.
const BY_ID := {
	&"magic_missile": ["missile", "missile_hit"],
	&"fireball": ["cast_fire", "explosion"],
	&"flask": ["swing_quick", "hit_fire"],
	&"burning_hands": ["flames", ""],
	&"poison_spray": ["spray", ""],
	&"cone_of_cold": ["frost_wave", ""],
	&"lightning_bolt": ["lightning_bolt", ""],
	&"shatter": ["", "shatter"],
	&"sacred_flame": ["", "holy_fire"],
	&"toll_the_dead": ["", "toll"],
	&"heal": ["", "great_heal"],
	&"potion": ["", "drink"],
	&"hold_person": ["", "bind"],
	&"guidance": ["", "blessing"],
	&"invisibility": ["", "vanish"],
	&"second_wind": ["", "breath"],
	&"action_surge": ["", "surge"],
	&"bardic_inspiration": ["", "inspire"],
	&"cunning_action": ["", "dash"],
	&"flurry_of_blows": ["", "flurry"],
	&"patient_defense": ["", "ward"],
	&"paladins_smite": ["", "oath"],
	&"turn_undead": ["", "holy_wave"],
	&"abjure_foes": ["", "holy_wave"],
	&"wild_shape": ["", "transform"],
	&"summon": ["", "summon"],
	&"smite_hit": ["", "smite"],
}

static var _variants: Dictionary = {}
static var _scanned: bool = false
static var _last_variant: Dictionary = {}
static var _last_played: Dictionary = {}
static var _impact_ms: int = -IMPACT_COVER_MS
static var _impact_at: Vector3 = Vector3.INF


static func cast_of(id: StringName, type: StringName) -> String:
	return _pair(id, type)[0]


static func impact_of(id: StringName, type: StringName) -> String:
	return _pair(id, type)[1]


static func _pair(id: StringName, type: StringName) -> Array:
	if BY_ID.has(id):
		return BY_ID[id]
	var known := FxCatalog.recipe_id(id)
	return BY_ID.get(known, BY_TYPE.get(type, BY_TYPE[&"arcane"]))


static func has(sound: String) -> bool:
	_scan()
	return _variants.has(sound)


static func play(parent: Node, sound: String, at: Vector3, delay: float = 0.0) -> void:
	if sound.is_empty() or not has(sound) or parent == null or not parent.is_inside_tree():
		return
	if delay > 0.0:
		parent.get_tree().create_timer(delay).timeout.connect(_play_late.bind(parent.get_instance_id(), sound, at))
		return
	if not _has_room(parent.get_tree(), sound):
		return
	var stream := _pick(sound)
	if stream == null:
		return
	var player := AudioStreamPlayer3D.new()
	player.stream = stream
	player.bus = BUS
	player.volume_db = BASE_DB + float(VOLUME.get(sound, 0.0))
	player.pitch_scale = randf_range(0.94, 1.06)
	player.unit_size = UNIT_SIZE
	player.max_db = 6.0
	player.max_distance = MAX_DISTANCE
	player.panning_strength = 0.6
	player.attenuation_filter_db = 0.0
	player.set_meta(&"sound", sound)
	player.add_to_group(GROUP)
	player.finished.connect(player.queue_free)
	parent.add_child(player)
	player.global_position = at
	player.play()


## Impact of a spell or ability; it covers the plain blow that follows.
static func play_impact(parent: Node, sound: String, at: Vector3) -> void:
	if sound.is_empty() or not has(sound):
		return
	_impact_ms = Time.get_ticks_msec()
	_impact_at = at
	play(parent, sound, at)


## A creature takes damage from anything.
static func play_blow(parent: Node, at: Vector3) -> void:
	if Time.get_ticks_msec() - _impact_ms < IMPACT_COVER_MS \
			and _impact_at.distance_to(at) < IMPACT_COVER_RADIUS:
		return
	play(parent, "hurt", at)


static func _play_late(parent_id: int, sound: String, at: Vector3) -> void:
	play(instance_from_id(parent_id) as Node, sound, at)


static func _has_room(tree: SceneTree, sound: String) -> bool:
	var now := Time.get_ticks_msec()
	if now - int(_last_played.get(sound, -SAME_GAP_MS)) < SAME_GAP_MS:
		return false
	var playing := tree.get_nodes_in_group(GROUP)
	var copies := 0
	for node in playing:
		if node.get_meta(&"sound") == sound:
			copies += 1
	if playing.size() >= MAX_VOICES or copies >= MAX_COPIES:
		return false
	_last_played[sound] = now
	return true


## A random variant, but not the same one twice in a row.
static func _pick(sound: String) -> AudioStream:
	var paths: Array = _variants[sound]
	var index := randi() % paths.size()
	if paths.size() > 1 and index == int(_last_variant.get(sound, -1)):
		index = (index + 1) % paths.size()
	_last_variant[sound] = index
	return load(paths[index]) as AudioStream


static func _scan() -> void:
	if _scanned:
		return
	_scanned = true
	if not DirAccess.dir_exists_absolute(FOLDER):
		return
	for file in ResourceLoader.list_directory(FOLDER):
		var path := FOLDER.path_join(file)
		# A file that Godot has not imported yet cannot be loaded.
		if file.get_extension() != "wav" or not ResourceLoader.exists(path):
			continue
		var sound := file.get_basename()
		sound = sound.left(sound.rfind("_"))
		if not _variants.has(sound):
			_variants[sound] = []
		(_variants[sound] as Array).append(path)
