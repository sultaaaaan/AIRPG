class_name CastleHouseMap
extends CastleMap
## Poor family's house in the castle style. Geometry comes from
## tools/castle/house.py, stone, tiles and wood share the CastleAtlas material.

const HOUSE := "res://assets/castle/house.glb"


func _ready() -> void:
	super()
	# Gentle hills would only draw noisy shadows on themselves.
	for mesh: MeshInstance3D in model.find_children("ground*", "MeshInstance3D", true, false):
		mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_smoke(_mark("smoke"))
	var lamp := OmniLight3D.new()
	lamp.light_color = Color(1.0, 0.62, 0.28)
	lamp.light_energy = 0.9
	lamp.omni_range = 3.2
	lamp.position = _mark("lamp")
	add_child(lamp)


func _mark(mark: String) -> Vector3:
	return (model.find_child(mark, true, false) as Node3D).position


func _model_path() -> String:
	return HOUSE


## The plot lies in a patch of sun, the land around it sinks into shade.
func _open_light() -> float:
	return 0.22


func _patches() -> Array:
	return [
		[Vector2(960, 540), Vector2(390, 265), 0.72],
		[Vector2(640, 330), Vector2(150, 110), -0.25],
		[Vector2(1290, 700), Vector2(150, 100), -0.20],
	]


func _material(key: String, light_map: Texture2D, noise: Texture2D) -> ShaderMaterial:
	if key != "castle_atlas":
		return super(key, light_map, noise)
	var material := CastleAtlas.material()
	material.set_shader_parameter("light_map", light_map)
	material.set_shader_parameter("noise_map", noise)
	return material


## Thin smoke from the chimney: somebody is at home.
func _smoke(from: Vector3) -> void:
	var smoke := GPUParticles3D.new()
	smoke.amount = 36
	smoke.lifetime = 6.0
	smoke.preprocess = 6.0
	smoke.visibility_aabb = AABB(Vector3(-2, -1, -3), Vector3(9, 9, 6))
	var process := ParticleProcessMaterial.new()
	process.direction = Vector3(0.25, 1.0, 0.0)
	process.spread = 7.0
	process.initial_velocity_min = 0.45
	process.initial_velocity_max = 0.7
	process.gravity = Vector3(0.10, 0.02, 0.0)
	process.angle_min = -180.0
	process.angle_max = 180.0
	process.scale_min = 0.8
	process.scale_max = 1.2
	var growth := Curve.new()
	growth.max_value = 2.0
	growth.add_point(Vector2(0.0, 0.25))
	growth.add_point(Vector2(1.0, 1.7))
	var growth_texture := CurveTexture.new()
	growth_texture.curve = growth
	process.scale_curve = growth_texture
	var fade := Gradient.new()
	fade.offsets = PackedFloat32Array([0.0, 0.12, 1.0])
	fade.colors = PackedColorArray([Color(0.5, 0.48, 0.45, 0.0), Color(0.5, 0.48, 0.45, 0.20), Color(0.42, 0.42, 0.43, 0.0)])
	var fade_texture := GradientTexture1D.new()
	fade_texture.gradient = fade
	process.color_ramp = fade_texture
	smoke.process_material = process
	var puff := GradientTexture2D.new()
	puff.fill = GradientTexture2D.FILL_RADIAL
	puff.fill_from = Vector2(0.5, 0.5)
	puff.fill_to = Vector2(0.5, 0.0)
	puff.gradient = Gradient.new()
	puff.gradient.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CUBIC
	puff.gradient.colors = PackedColorArray([Color.WHITE, Color(1, 1, 1, 0)])
	var look := StandardMaterial3D.new()
	look.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	look.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	look.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	look.vertex_color_use_as_albedo = true
	look.albedo_texture = puff
	var quad := QuadMesh.new()
	quad.size = Vector2(0.8, 0.8)
	quad.material = look
	smoke.draw_pass_1 = quad
	smoke.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	smoke.position = from
	add_child(smoke)
