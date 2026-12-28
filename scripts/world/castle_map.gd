class_name CastleMap
extends Node3D
## Ruined gothic castle. Geometry and plan come from tools/castle/build.py, this
## script gives it materials, daylight painted over the reference, and dust.

const MODEL := "res://assets/castle/castle.glb"
const TEXTURES := "res://assets/castle/textures/%s.png"
## mesh material -> texture, metres per tile, tint, relief, moss, stains
const STONE := {
	"ashlar": ["ashlar", 8.0, Color(2.0, 1.99, 1.95), 0.8, 0.20, 0.40],
	"flags": ["flags", 10.0, Color(1.62, 1.62, 1.58), 0.8, 0.22, 0.0],
	"trim": ["grain", 2.6, Color(0.42, 0.415, 0.40), 1.0, 0.22, 0.3],
	"cloth_stone": ["grain", 1.6, Color(0.62, 0.60, 0.56), 0.8, 0.25, 0.4],
	"grain": ["grain", 1.7, Color(0.95, 0.95, 0.95), 0.9, 0.12, 0.0],
	"rock": ["rock", 7.0, Color(1.22, 1.36, 1.55), 1.3, 0.12, 0.2],
	"swirl": ["swirl", 3.2, Color(1.7, 1.6, 1.45), 1.6, 0.35, 0.0],
	"wood": ["wood", 2.2, Color(0.80, 0.76, 0.72), 0.8, 0.1, 0.2],
	"bark": ["bark", 1.9, Color(0.76, 0.80, 0.85), 1.2, 0.12, 0.0],
	"cloth": ["cloth", 1.6, Color(0.95, 0.95, 0.90), 0.6, 0.1, 0.3],
	"clod": ["grain", 1.2, Color(0.16, 0.115, 0.085), 1.0, 0.0, 0.0],
	"dark": ["grain", 2.0, Color(0.012, 0.011, 0.010), 0.0, 0.0, 0.0],
}
## Cloud shadows and sun patches in reference pixels: centre, radius, change.
const PATCHES := [
	[Vector2(90, 120), Vector2(520, 330), -0.75], [Vector2(300, 330), Vector2(260, 170), -0.45],
	[Vector2(150, 640), Vector2(300, 200), -0.50], [Vector2(230, 940), Vector2(260, 170), -0.55],
	[Vector2(1320, 200), Vector2(170, 330), -0.85], [Vector2(690, 80), Vector2(110, 160), -0.6],
	[Vector2(650, 960), Vector2(150, 160), -0.70], [Vector2(560, 860), Vector2(110, 90), -0.4],
	[Vector2(1300, 1060), Vector2(420, 60), -0.35], [Vector2(1900, 420), Vector2(110, 130), -0.6],
	[Vector2(1780, 1010), Vector2(210, 90), -0.35], [Vector2(790, 610), Vector2(90, 100), -0.45],
	[Vector2(470, 640), Vector2(70, 160), 0.6], [Vector2(20, 1000), Vector2(90, 120), 0.7],
	[Vector2(530, 130), Vector2(80, 110), 0.45], [Vector2(125, 150), Vector2(60, 50), 0.3],
	[Vector2(970, 170), Vector2(190, 210), 0.2], [Vector2(480, 1010), Vector2(60, 80), 0.5],
	[Vector2(1650, 180), Vector2(130, 200), 0.2], [Vector2(1500, 640), Vector2(330, 200), 0.12],
	[Vector2(985, 200), Vector2(30, 60), -0.6], [Vector2(330, 60), Vector2(230, 130), -0.3],
	[Vector2(1310, 330), Vector2(120, 150), -0.35], [Vector2(330, 880), Vector2(300, 260), -0.25],
]

var materials: Array[ShaderMaterial] = []
var model: Node3D


func _ready() -> void:
	model = (load(_model_path()) as PackedScene).instantiate()
	add_child(model)
	var light_map := _paint_light()
	var noise := _noise()
	var made := {}
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for surface in mesh.mesh.get_surface_count():
			var source := mesh.mesh.surface_get_material(surface)
			var key := source.resource_name if source else "trim"
			if not made.has(key):
				made[key] = _material(key, light_map, noise)
			mesh.set_surface_override_material(surface, made[key])
	materials.assign(made.values())
	# Collision faces of the model look both ways.
	for shape: CollisionShape3D in model.find_children("*", "CollisionShape3D", true, false):
		if shape.shape is ConcavePolygonShape3D:
			(shape.shape as ConcavePolygonShape3D).backface_collision = true
	_dust()


func _model_path() -> String:
	return MODEL


## Daylight before the patches, 0..1.
func _open_light() -> float:
	return 0.86


func _patches() -> Array:
	return PATCHES


## Point on the map under a reference pixel at height h, metres.
static func spot(u: float, v: float, h: float) -> Vector3:
	return Vector3((u - 960.0) / 20.0, h, (v - 540.0 + 16.33 * h) / 11.547)


## Cuts a window in whatever hides the hero. Radius 0 closes it.
func show_hero(position_: Vector3, radius: float) -> void:
	for material in materials:
		material.set_shader_parameter("hero", position_ + Vector3.UP * 0.9)
		material.set_shader_parameter("window_size", radius)


func _material(key: String, light_map: Texture2D, noise: Texture2D) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	if key in ["ground", "dirt"]:
		material.shader = load("res://assets/castle/ground.gdshader")
		material.set_shader_parameter("grass_map", load(TEXTURES % "grass"))
		material.set_shader_parameter("grass_bump", load(TEXTURES % "grass_n"))
		material.set_shader_parameter("litter_map", load(TEXTURES % "litter"))
		material.set_shader_parameter("litter_bump", load(TEXTURES % "litter_n"))
	elif key == "leaves":
		material.shader = load("res://assets/castle/leaves.gdshader")
		material.set_shader_parameter("albedo_map", load(TEXTURES % "leaves"))
	else:
		var look: Array = STONE.get(key, STONE["trim"])
		material.shader = load("res://assets/castle/stone.gdshader")
		material.set_shader_parameter("albedo_map", load(TEXTURES % look[0]))
		material.set_shader_parameter("normal_map", load(TEXTURES % (look[0] + "_n")))
		material.set_shader_parameter("metres", look[1])
		var tint: Color = look[2]
		material.set_shader_parameter("tint", Vector3(tint.r, tint.g, tint.b))
		material.set_shader_parameter("relief", look[3])
		material.set_shader_parameter("moss", look[4])
		material.set_shader_parameter("stains", look[5])
	material.set_shader_parameter("light_map", light_map)
	material.set_shader_parameter("noise_map", noise)
	return material


func _paint_light() -> ImageTexture:
	var size := Vector2i(192, 108)
	var open := _open_light()
	var patches := _patches()
	var image := Image.create(size.x, size.y, false, Image.FORMAT_L8)
	for y in size.y:
		for x in size.x:
			var pixel := (Vector2(x, y) + Vector2(0.5, 0.5)) * 20.0 - Vector2(960, 540)
			var value := open
			for patch: Array in patches:
				var d: Vector2 = (pixel - patch[0]) / patch[1]
				value += patch[2] * exp(-d.length_squared() * 1.1)
			image.set_pixel(x, y, Color.WHITE * clampf(value, 0.10, 1.0))
	return ImageTexture.create_from_image(image)


func _noise() -> ImageTexture:
	var noise := FastNoiseLite.new()
	noise.seed = 4
	noise.frequency = 0.011
	noise.fractal_octaves = 5
	var image := noise.get_seamless_image(512, 512)
	image.generate_mipmaps()
	return ImageTexture.create_from_image(image)


## Slow motes and a few falling leaves over the yard.
func _dust() -> void:
	var motes := GPUParticles3D.new()
	motes.amount = 260
	motes.lifetime = 14.0
	motes.preprocess = 14.0
	motes.visibility_aabb = AABB(Vector3(-50, -10, -50), Vector3(100, 40, 100))
	var process := ParticleProcessMaterial.new()
	process.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	process.emission_box_extents = Vector3(42, 6, 36)
	process.gravity = Vector3(0.05, -0.09, 0.02)
	process.initial_velocity_min = 0.1
	process.initial_velocity_max = 0.45
	process.spread = 180.0
	process.angular_velocity_min = -60.0
	process.angular_velocity_max = 60.0
	process.scale_min = 0.5
	process.scale_max = 1.4
	motes.process_material = process
	var quad := QuadMesh.new()
	quad.size = Vector2(0.09, 0.07)
	var look := StandardMaterial3D.new()
	look.albedo_color = Color(0.62, 0.36, 0.10)
	look.cull_mode = BaseMaterial3D.CULL_DISABLED
	quad.material = look
	motes.draw_pass_1 = quad
	motes.position = Vector3(2, 9, 8)
	add_child(motes)
