class_name NightLight
extends Node3D
## Torch, lantern or campfire: lights up at dusk and goes out in the morning.
##
## It follows the DayNightCycle found in the `day_night` group and has no
## collider, so it never blocks a path, a shot or a line of sight. Without a
## cycle (tests, other scenes) it always burns. VisibilityService asks
## `illuminates()`: a creature in the light is seen at night as far as by day.
##
## The model's `Flame` mesh is the part that glows and hides during the day.

## The glow is too faint to count near the very edge of the light's range.
const REVEAL_SHARE: float = 0.8

const FLAME_SHADER := preload("res://assets/materials/flame.gdshader")

## Light energy at full night.
@export var energy: float = 2.0
## How much the light trembles, as a share of `energy`.
@export_range(0.0, 0.5, 0.01) var flicker: float = 0.12
## How much the flame bends; 0 for the glass of a lantern.
@export_range(0.0, 0.5, 0.01) var flame_sway: float = 0.12

## Sound of the flame while it burns, see FxSound. Empty for a lantern.
@export var sound: String = ""

@onready var _light: OmniLight3D = $Light

var _flame: MeshInstance3D
## Everything but the flame. While the lamp burns these cast no shadow: the
## moon's shadow of a post right under its own light looks misplaced.
var _posts: Array[MeshInstance3D] = []
var _flame_material: ShaderMaterial
var _cycle: DayNightCycle
var _time: float = 0.0
var _voice: AudioStreamPlayer3D
var _voice_db: float = 0.0


func _ready() -> void:
	add_to_group(&"night_lights")
	# A phase taken from the position keeps neighbours from flickering in step.
	_time = fposmod(global_position.x * 3.7 + global_position.z * 5.3, 60.0)
	_flame = find_child("Flame", true, false) as MeshInstance3D
	if _flame != null:
		var bounds := _flame.get_aabb()
		_flame_material = ShaderMaterial.new()
		_flame_material.shader = FLAME_SHADER
		_flame_material.set_shader_parameter(&"base_height", bounds.position.y)
		_flame_material.set_shader_parameter(&"flame_height", bounds.size.y)
		_flame_material.set_shader_parameter(&"sway", flame_sway)
		_flame_material.set_shader_parameter(&"phase", _time)
		_flame.material_override = _flame_material
		_flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_voice = FxSound.place(self, sound)
	if _voice != null:
		_voice.position = _light.position
		_voice_db = _voice.volume_db
	for node in find_children("*", "MeshInstance3D", true, false):
		if node != _flame:
			_posts.append(node as MeshInstance3D)
	_update()


func _process(delta: float) -> void:
	_time += delta
	_update()


func is_lit() -> bool:
	return _light.visible


## Is this world position inside the bright part of a burning light?
func illuminates(point: Vector3) -> bool:
	return is_lit() \
		and _light.global_position.distance_to(point) <= _light.omni_range * REVEAL_SHARE


func _update() -> void:
	if _cycle == null:
		_cycle = get_tree().get_first_node_in_group(&"day_night") as DayNightCycle
	var amount := _cycle.night_amount() if _cycle != null else 1.0
	var lit := amount > 0.01
	_light.visible = lit
	if _flame != null:
		_flame.visible = lit
	var post_shadow := GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if amount > 0.5 \
		else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	for post in _posts:
		post.cast_shadow = post_shadow
	_update_voice(amount if lit else 0.0)
	if not lit:
		return
	var tremble := sin(_time * 9.0) * 0.5 + sin(_time * 14.3 + 1.7) * 0.3 + sin(_time * 23.1) * 0.2
	_light.light_energy = energy * amount * (1.0 + tremble * flicker)
	if _flame_material != null:
		_flame_material.set_shader_parameter(&"strength", amount)


func _update_voice(amount: float) -> void:
	if _voice == null:
		return
	if amount <= 0.0:
		_voice.stop()
		return
	_voice.volume_db = _voice_db + linear_to_db(amount)
	if not _voice.playing:
		# Neighbours start at different places, or they would crackle together.
		_voice.play(fposmod(_time, _voice.stream.get_length()))
