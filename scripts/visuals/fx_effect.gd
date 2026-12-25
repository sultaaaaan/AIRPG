class_name FxEffect
extends Node3D
## One playing effect from assets/vfx/. Plays, fades and frees itself.
##
## Scenes come in two kinds: bursts have a "main" animation, lasting effects
## have "open" and "close". Every copy gets its own materials, because the
## animations drive shader parameters and each copy has its own colour.

const GROUP := &"fx"
const SCENES := {
	&"blast": preload("res://assets/vfx/blast.tscn"),
	&"explosion": preload("res://assets/vfx/explosion.tscn"),
	&"fire": preload("res://assets/vfx/fire.tscn"),
	&"flameball": preload("res://assets/vfx/flameball.tscn"),
	&"flamethrower": preload("res://assets/vfx/flamethrower.tscn"),
	&"ground_blast": preload("res://assets/vfx/ground_blast.tscn"),
	&"ground_explosion": preload("res://assets/vfx/ground_explosion.tscn"),
	&"hit_bits": preload("res://assets/vfx/hit_bits.tscn"),
	&"hit_mark": preload("res://assets/vfx/hit_mark.tscn"),
	&"mega_fire": preload("res://assets/vfx/mega_fire.tscn"),
	&"mega_projectile": preload("res://assets/vfx/mega_projectile.tscn"),
	&"muzzle_flash": preload("res://assets/vfx/muzzle_flash.tscn"),
	&"pillar": preload("res://assets/vfx/pillar.tscn"),
	&"projectile": preload("res://assets/vfx/projectile.tscn"),
	&"rune": preload("res://assets/vfx/rune.tscn"),
	&"rune_area": preload("res://assets/vfx/rune_area.tscn"),
	&"runespawn": preload("res://assets/vfx/runespawn.tscn"),
	&"swing": preload("res://assets/vfx/swing.tscn"),
}
const COLOR_KEYS := [&"primary_color", &"secondary_color", &"tertiary_color"]
## Their dark third colour is smoke and stays as it is.
const SMOKY := [&"explosion", &"ground_explosion"]
const MAX_LINGER: float = 2.0
## Opening animations are slow for a turn-based fight.
const OPEN_SPEED: float = 2.5

var effect: StringName = &"blast"
## Primary, secondary and tertiary colours; empty keeps the original ones.
var colors: Array = []
var size: float = 1.0
## Extra length along the local X axis, the direction effects point at.
var stretch: float = 1.0
## Seconds a lasting effect stays open; below zero it waits for finish().
var hold: float = 1.0
var follow: Node3D = null

var _scene: Node3D = null
var _player: AnimationPlayer = null
var _finished: bool = false


static func create(
	effect_id: StringName, palette: Array, effect_size: float, seconds: float = 1.0
) -> FxEffect:
	var node := FxEffect.new()
	node.effect = effect_id
	node.colors = palette
	node.size = effect_size
	node.hold = seconds
	return node


func _ready() -> void:
	add_to_group(GROUP)
	_scene = (SCENES[effect] as PackedScene).instantiate() as Node3D
	_scene.scale = Vector3(size * stretch, size, size)
	for child in _scene.get_children():
		if child is GeometryInstance3D:
			_dress(child as GeometryInstance3D)
		elif child is OmniLight3D:
			var light := child as OmniLight3D
			light.omni_range *= clampf(size, 0.6, 2.5)
			if not colors.is_empty():
				light.light_color = colors[1]
	add_child(_scene)
	_player = _scene.get_node("AnimationPlayer") as AnimationPlayer
	_start()


func _process(_delta: float) -> void:
	if follow == null:
		return
	if not is_instance_valid(follow):
		follow = null
		return
	global_position = (follow as PlayerCharacter).view_position() \
		if follow is PlayerCharacter else follow.global_position


## Fades a lasting effect out and frees it.
func finish() -> void:
	if _finished:
		return
	_finished = true
	var seconds := 0.1
	if _player.has_animation(&"close"):
		_player.play(&"close")
		seconds = _player.current_animation_length
	_free_after(seconds + _particle_seconds())


func lift(offset: Vector3) -> void:
	_scene.position = offset


func hide_meshes() -> void:
	for child in _scene.get_children():
		if child is MeshInstance3D:
			(child as MeshInstance3D).visible = false


func _start() -> void:
	if _player.has_animation(&"main") and not _player.has_animation(&"close"):
		_finished = true
		_player.play(&"main")
		_player.advance(0.0)
		_free_after(maxf(_player.current_animation_length, _particle_seconds()))
		return
	# A projectile (hold < 0) is already burning when it leaves the hand.
	if hold < 0.0:
		return
	_player.play(&"open" if _player.has_animation(&"open") else &"main", -1.0, OPEN_SPEED)
	_player.advance(0.0)
	get_tree().create_timer(maxf(0.05, hold)).timeout.connect(finish)


func _dress(geometry: GeometryInstance3D) -> void:
	geometry.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var material := geometry.material_override as ShaderMaterial
	if material == null:
		return
	material = material.duplicate() as ShaderMaterial
	geometry.material_override = material
	material.set_shader_parameter(&"fx_scale", size)
	# Pixels keep their size in the world, so a bigger effect has more of them.
	var pixels: Variant = material.get_shader_parameter(&"pixel_scale")
	if pixels != null:
		material.set_shader_parameter(&"pixel_scale", clampi(roundi(float(pixels) * size), 6, 128))
	if stretch != 1.0:
		var shape: Variant = material.get_shader_parameter(&"effect_scale")
		if shape is Vector2:
			material.set_shader_parameter(&"effect_scale", Vector2(shape.x * stretch, shape.y))
	for index in mini(colors.size(), COLOR_KEYS.size()):
		if index < 2 or effect not in SMOKY:
			material.set_shader_parameter(COLOR_KEYS[index], colors[index])


func _particle_seconds() -> float:
	var longest := 0.0
	for child in _scene.get_children():
		if child is GPUParticles3D:
			longest = maxf(longest, (child as GPUParticles3D).lifetime)
	return minf(longest, MAX_LINGER)


func _free_after(seconds: float) -> void:
	get_tree().create_timer(seconds).timeout.connect(queue_free)
