class_name FxSound
extends RefCounted
## Sounds of effects, weapons, creatures and places.
##
## Files are assets/sfx/magic/<name>_<n>.wav, made by tools/sounds/synth.py.
## A sound without a file is silent and reports nothing.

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

## Everyday sounds leave the last voices to the fight.
const QUIET := [
	"step", "step_water", "stroke", "climb", "wing", "air", "moan", "growl", "rattle", "wail",
]
const MAX_QUIET_VOICES: int = 10
## Fires and water fade sooner than blows, or all of them would be heard at once.
const PLACE_UNIT_SIZE: float = 10.0
const PLACE_DISTANCE: float = 34.0

const BASE_DB: float = 0.0
## Balance between groups; the files themselves are equally loud.
const VOLUME := {
	"swing": -9.0, "swing_heavy": -7.0, "swing_quick": -10.0, "shoot": -7.0,
	"stick": -7.0, "fizzle": -10.0, "hurt": 5.0, "critical": 8.0, "flurry": 5.0, "fall": -2.0,
	"blood": 1.0, "bones": -2.0,
	"step": -4.0, "step_water": -4.0, "stroke": -5.0, "splash": -1.0, "climb": -5.0,
	"wing": -7.0, "air": -10.0,
	"moan": -7.0, "growl": -5.0, "rattle": -8.0, "wail": -8.0,
	"campfire": -9.0, "torch": -14.0, "water": -15.0,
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


## gain is added to the volume of the sound, pitch multiplies its random pitch.
static func play(
	parent: Node, sound: String, at: Vector3, delay: float = 0.0, gain: float = 0.0,
	pitch: float = 1.0
) -> void:
	if sound.is_empty() or not has(sound) or parent == null or not parent.is_inside_tree():
		return
	if delay > 0.0:
		parent.get_tree().create_timer(delay).timeout.connect(
			_play_late.bind(parent.get_instance_id(), sound, at, gain, pitch)
		)
		return
	if not _has_room(parent.get_tree(), sound):
		return
	var stream := _pick(sound)
	if stream == null:
		return
	var player := AudioStreamPlayer3D.new()
	player.stream = stream
	player.bus = BUS
	player.volume_db = BASE_DB + float(VOLUME.get(sound, 0.0)) + gain
	player.pitch_scale = randf_range(0.94, 1.06) * pitch
	player.unit_size = UNIT_SIZE
	player.max_db = 9.0
	player.max_distance = MAX_DISTANCE
	player.panning_strength = 0.6
	player.attenuation_filter_db = 0.0
	player.set_meta(&"sound", sound)
	player.add_to_group(GROUP)
	player.finished.connect(player.queue_free)
	parent.add_child(player)
	player.global_position = at
	player.play()


## Endless sound of a place, as a child of `parent`; it is silent until played.
## Null when there is no file for it.
static func place(parent: Node3D, sound: String) -> AudioStreamPlayer3D:
	if sound.is_empty() or not has(sound):
		return null
	var stream := _pick(sound).duplicate() as AudioStreamWAV
	stream.loop_mode = AudioStreamWAV.LOOP_FORWARD
	stream.loop_begin = 0
	stream.loop_end = roundi(stream.get_length() * stream.mix_rate)
	var player := AudioStreamPlayer3D.new()
	player.stream = stream
	player.bus = BUS
	player.volume_db = BASE_DB + float(VOLUME.get(sound, 0.0))
	player.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_SQUARE_DISTANCE
	player.unit_size = PLACE_UNIT_SIZE
	player.max_distance = PLACE_DISTANCE
	player.panning_strength = 0.6
	player.attenuation_filter_db = 0.0
	parent.add_child(player)
	return player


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


static func _play_late(parent_id: int, sound: String, at: Vector3, gain: float, pitch: float) -> void:
	play(instance_from_id(parent_id) as Node, sound, at, 0.0, gain, pitch)


static func _has_room(tree: SceneTree, sound: String) -> bool:
	var now := Time.get_ticks_msec()
	if now - int(_last_played.get(sound, -SAME_GAP_MS)) < SAME_GAP_MS:
		return false
	var playing := tree.get_nodes_in_group(GROUP)
	var copies := 0
	for node in playing:
		if node.get_meta(&"sound") == sound:
			copies += 1
	if playing.size() >= (MAX_QUIET_VOICES if QUIET.has(sound) else MAX_VOICES) or copies >= MAX_COPIES:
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
