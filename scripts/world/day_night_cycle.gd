class_name DayNightCycle
extends Node
## Simple sun cycle for the arena. It drives the DirectionalLight3D and the
## WorldEnvironment ambient/background colours; other scripts ask `is_dark()`
## to decide whether darkvision should be active.

@export var sun_path: NodePath = ^"../Sun"
@export var environment_path: NodePath = ^"../WorldEnvironment"
## Real seconds for a full 24-hour cycle.
@export var cycle_seconds: float = 180.0
## Below 1 the sky is overcast: less sun on open ground.
@export_range(0.0, 1.0, 0.05) var sun_strength: float = 1.0
@export_range(0.0, 24.0, 0.5) var start_hour: float = 9.0

const DAY_BACKGROUND := Color(0.012, 0.012, 0.013, 1.0)
const NIGHT_BACKGROUND := Color(0.006, 0.008, 0.014, 1.0)
const DAY_AMBIENT := Color(0.70, 0.69, 0.68, 1.0)
const NIGHT_AMBIENT := Color(0.43, 0.5, 0.66, 1.0)
const DAY_LIGHT := Color(1.0, 0.93, 0.87, 1.0)
const MOON_LIGHT := Color(0.68, 0.79, 1.0, 1.0)

const DAY_AMBIENT_ENERGY: float = 0.7
## Night must stay readable without darkvision or a torch nearby: raise these
## two to make it brighter.
const NIGHT_AMBIENT_ENERGY: float = 0.75
const SUN_ENERGY: float = 2.9
const MOON_ENERGY: float = 0.9
## The sun and the moon never sink lower than this: a shadow stays at most as
## long as the thing that casts it.
const LOWEST_PITCH_DEGREES: float = 45.0

var time_hours: float = 9.0
var _sun: DirectionalLight3D
var _world_environment: WorldEnvironment


func _ready() -> void:
	add_to_group(&"day_night")
	_sun = get_node_or_null(sun_path) as DirectionalLight3D
	_world_environment = get_node_or_null(environment_path) as WorldEnvironment
	time_hours = start_hour
	_apply()


func _process(delta: float) -> void:
	if cycle_seconds <= 0.0:
		return
	time_hours = fmod(time_hours + delta * 24.0 / cycle_seconds, 24.0)
	_apply()


## 0 at night, 1 at noon.
func daylight() -> float:
	if time_hours < 6.0 or time_hours > 18.0:
		return 0.0
	var angle := (time_hours - 6.0) / 12.0 * PI
	return clampf(sin(angle), 0.0, 1.0)


func is_dark() -> bool:
	return daylight() < 0.18


## 0 in daylight, 1 at night; lamps fade in and out with it at dusk and dawn.
func night_amount() -> float:
	return 1.0 - smoothstep(0.12, 0.42, daylight())


func set_hour(hour: float) -> void:
	time_hours = fmod(maxf(0.0, hour), 24.0)
	_apply()


func advance_hours(hours: float) -> void:
	set_hour(time_hours + hours)


func _apply() -> void:
	var light := daylight()
	if _sun != null:
		_sun.rotation_degrees.x = _light_pitch()
		if light > 0.0:
			_sun.light_energy = SUN_ENERGY * sun_strength * light
			_sun.light_color = DAY_LIGHT
		else:
			# The same lamp plays the moon; it takes over at zero energy.
			_sun.light_energy = MOON_ENERGY * _moonlight()
			_sun.light_color = MOON_LIGHT
	if _world_environment == null or _world_environment.environment == null:
		return
	var environment := _world_environment.environment
	environment.ambient_light_energy = lerpf(
		NIGHT_AMBIENT_ENERGY, DAY_AMBIENT_ENERGY, light
	)
	environment.ambient_light_color = NIGHT_AMBIENT.lerp(DAY_AMBIENT, light)
	environment.background_color = NIGHT_BACKGROUND.lerp(DAY_BACKGROUND, light)


## The sun crosses the sky by day and the moon goes the same way back at night,
## so shadows never jump to the other side at sunset or sunrise.
func _light_pitch() -> float:
	var hours_from_dawn := fposmod(time_hours - 6.0, 24.0)
	var across := 1.0 - absf(hours_from_dawn - 12.0) / 12.0
	return lerpf(-LOWEST_PITCH_DEGREES, LOWEST_PITCH_DEGREES - 180.0, across)


## Rises during the first hour after sunset and fades in the last one before dawn.
func _moonlight() -> float:
	var hours_of_night := fposmod(time_hours - 18.0, 24.0)
	return smoothstep(0.0, 1.0, minf(hours_of_night, 12.0 - hours_of_night))
