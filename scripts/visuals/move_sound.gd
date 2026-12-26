class_name MoveSound
extends RefCounted
## Sounds a creature makes on its own: steps, strokes, wing beats and the voice
## of the undead. CreatureVisual calls `update()` every frame.
##
## Steps follow the running clip, so they land with the feet at any speed.

## Clip -> how many times it sounds in one cycle.
const BEATS := {
	&"walk": 2, &"run": 2, &"swim": 2, &"swim_idle": 1, &"fly": 1, &"fly_idle": 1,
}
## Models that never touch the ground.
const FLOATING := ["ghost", "specter", "wraith", "djinni", "weapon:sword"]
## Their walk, run and idle clips are flight.
const WINGED := ["bat", "stirge", "owl", "raven", "fly"]
const HEAVY := [
	"ogre", "hill_giant", "ettin", "troll", "bulette", "flesh_golem", "owlbear", "bear",
	"shambling_mound", "elephant", "trex", "giant_ape", "horse", "griffon", "manticore",
]
const LIGHT := [
	"rat", "spider", "scorpion", "fire_beetle", "python", "kobold", "goblin", "raven", "owl",
	"bat", "fly", "stirge",
]
## Model -> [idle voice, voice of an attack].
const VOICES := {
	"zombie": ["moan", "growl"], "wight": ["moan", "growl"],
	"ghoul": ["growl", "growl"], "vampire_spawn": ["growl", "growl"],
	"skeleton": ["rattle", "rattle"],
	"ghost": ["wail", "wail"], "specter": ["wail", "wail"], "wraith": ["wail", "wail"],
}
const VOICE_EVERY := Vector2(9.0, 22.0)
const VOICE_REST: float = 3.0
const MIN_GAP: float = 0.16
const WING_GAP: float = 0.4
## One stroke has its bubbles heard out before the next.
const SWIM_GAP: float = 0.75
const AIR_EVERY: float = 1.5
const MOVING: float = 0.25
const SPLASH_REST: float = 1.0
## Sinking faster than this is a fall into the water, not wading in.
const FALL_SPEED: float = 2.0

var _visual: CreatureVisual
var _host: Node3D
var _phase: float = 0.0
var _clip: StringName = &""
var _since: float = 1.0
var _since_splash: float = 0.0
var _since_voice: float = VOICE_REST
var _next_voice: float = 0.0
var _swam: bool = false


func _init(visual: CreatureVisual, host: Node3D) -> void:
	_visual = visual
	_host = host
	_next_voice = randf_range(2.0, VOICE_EVERY.y)
	_swam = _swims()


func update(delta: float, speed: float, rise: float) -> void:
	_since += delta
	_since_splash += delta
	_since_voice += delta
	_next_voice -= delta
	_update_splash(rise)
	if _next_voice <= 0.0:
		_next_voice = randf_range(VOICE_EVERY.x, VOICE_EVERY.y)
		_speak(0)
	if _host.has_method(&"is_flying") and bool(_host.call(&"is_flying")) \
			and not WINGED.has(_model()) and not _visual.has_own_clip(&"fly"):
		if speed > MOVING and _since >= AIR_EVERY:
			_play("air")
		return
	# Climbing is silent, also for a model that shows it with its walk.
	if _host.has_method(&"is_climbing") and bool(_host.call(&"is_climbing")):
		return
	_update_beat(speed)


func attack() -> void:
	if _since_voice >= VOICE_REST:
		_speak(1)


func _update_beat(speed: float) -> void:
	var player := _visual.player
	var clip := _visual.current_clip
	var winged := WINGED.has(_model()) and clip in [&"walk", &"run", &"idle", &"combat_idle"]
	if player == null or not player.is_playing() or not (BEATS.has(clip) or winged):
		_clip = &""
		return
	var length := maxf(0.01, player.current_animation_length)
	var beats := int(BEATS.get(clip, 1)) if not winged else 1
	var phase := fposmod(player.current_animation_position / length * beats, 1.0)
	var beat := _clip == clip and phase < _phase - 0.5
	_clip = clip
	_phase = phase
	var flies := winged or clip in [&"fly", &"fly_idle"]
	var gap := WING_GAP if flies else (SWIM_GAP if clip in [&"swim", &"swim_idle"] else MIN_GAP)
	if not beat or _since < gap:
		return
	if flies:
		_play("wing", 0.0 if speed > MOVING else -6.0)
	elif clip in [&"swim", &"swim_idle"]:
		_play("stroke", 0.0 if clip == &"swim" else -6.0)
	elif speed > MOVING and not FLOATING.has(_model()):
		_play("step_water" if _wades() else "step", (1.5 if clip == &"run" else 0.0) - randf() * 3.0)


func _update_splash(rise: float) -> void:
	var swims := _swims()
	if swims and not _swam and _since_splash >= SPLASH_REST:
		_since_splash = 0.0
		_play("splash", 0.0 if rise < -FALL_SPEED else -6.0)
	_swam = swims


func _speak(kind: int) -> void:
	if VOICES.has(_model()):
		_since_voice = 0.0
		FxSound.play(_scene(), VOICES[_model()][kind], _host.global_position)


func _play(sound: String, gain: float = 0.0) -> void:
	_since = 0.0
	var pitch := 1.0
	if HEAVY.has(_model()):
		pitch = 0.86
		gain += 3.0
	elif LIGHT.has(_model()):
		pitch = 1.2
		gain -= 5.0
	FxSound.play(_scene(), sound, _host.global_position, 0.0, gain, pitch)


## Fog of war hides a creature together with its sounds.
func _scene() -> Node:
	return _host.get_tree().current_scene if _visual.is_visible_in_tree() else null


func _model() -> String:
	return str(_visual.look.get("model", ""))


func _swims() -> bool:
	return _host.has_method(&"is_swimming") and bool(_host.call(&"is_swimming"))


func _wades() -> bool:
	for node in _host.get_tree().get_nodes_in_group(&"water"):
		var water := node as WaterVolume
		if water != null and water.contains_point(_host.global_position + Vector3.UP * 0.1):
			return true
	return false
