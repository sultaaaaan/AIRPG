class_name CastleAtlas
extends RefCounted
## The gothic look of the game as one material. assets/castle/atlas/atlas.json lists
## the looks, models made by tools/castle/*.py keep the number of a look in UV2.x.
## How to add a texture or a look: tools/castle/atlas.py.

const SHEET := "res://assets/castle/atlas/atlas.json"
const COLOUR := "res://assets/castle/atlas/atlas.png"
const RELIEF := "res://assets/castle/atlas/atlas_n.png"
const TEXTURES := "res://assets/castle/textures/%s.png"
## Length of the look arrays in atlas.gdshader.
const MOST_KINDS := 64

static var _looks: Array = []
static var _layers: Array = []
static var _shared := {}
static var _noise: Texture2D
static var _clouds: Texture2D


static func looks() -> Array:
	if _looks.is_empty():
		var sheet: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(SHEET))
		_layers = sheet["layers"]
		_looks = sheet["kinds"]
	return _looks


## A look by its name; unknown names come out as cut stone.
static func look(kind: String) -> Dictionary:
	var plain: Dictionary = {}
	for entry: Dictionary in looks():
		if entry["name"] == kind:
			return entry
		if entry["name"] == "trim":
			plain = entry
	return plain


static func material() -> ShaderMaterial:
	var tints: Array[Vector4] = []
	var wears: Array[Vector4] = []
	var layers := PackedFloat32Array()
	for entry: Dictionary in looks():
		var tint: Array = entry["tint"]
		tints.append(Vector4(tint[0], tint[1], tint[2], entry["metres"]))
		wears.append(Vector4(entry["relief"], entry["moss"], entry["stains"], entry["glow"]))
		layers.append(_layers.find(entry["layer"]))
	assert(tints.size() <= MOST_KINDS)
	tints.resize(MOST_KINDS)
	wears.resize(MOST_KINDS)
	layers.resize(MOST_KINDS)
	var made := ShaderMaterial.new()
	made.shader = load("res://assets/castle/atlas/atlas.gdshader")
	made.set_shader_parameter("albedo_atlas", load(COLOUR))
	made.set_shader_parameter("normal_atlas", load(RELIEF))
	made.set_shader_parameter("look_tint", tints)
	made.set_shader_parameter("look_wear", wears)
	made.set_shader_parameter("look_layer", layers)
	made.set_shader_parameter("noise_map", noise())
	made.set_shader_parameter("light_map", clouds())
	return made


static func ground() -> ShaderMaterial:
	var made := ShaderMaterial.new()
	made.shader = load("res://assets/castle/ground.gdshader")
	made.set_shader_parameter("grass_map", load(TEXTURES % "grass"))
	made.set_shader_parameter("grass_bump", load(TEXTURES % "grass_n"))
	made.set_shader_parameter("litter_map", load(TEXTURES % "litter"))
	made.set_shader_parameter("litter_bump", load(TEXTURES % "litter_n"))
	made.set_shader_parameter("noise_map", noise())
	made.set_shader_parameter("light_map", clouds())
	return made


static func water() -> ShaderMaterial:
	var made := ShaderMaterial.new()
	made.shader = load("res://assets/castle/water.gdshader")
	made.set_shader_parameter("litter_map", load(TEXTURES % "litter"))
	made.set_shader_parameter("noise_map", noise())
	return made


static func leaves() -> ShaderMaterial:
	var made := ShaderMaterial.new()
	made.shader = load("res://assets/castle/leaves.gdshader")
	made.set_shader_parameter("albedo_map", load(TEXTURES % "leaves"))
	made.set_shader_parameter("light_map", clouds())
	return made


## One material for all small props, by the name it has in the model.
## Null when the name is not one of this style.
static func shared(key: String) -> ShaderMaterial:
	if not _shared.has(key):
		match key:
			"castle_atlas":
				_shared[key] = material()
			"leaves":
				_shared[key] = leaves()
			"ground":
				_shared[key] = ground()
			"water":
				_shared[key] = water()
			_:
				return null
	return _shared[key]


## Broad blotches of colour that hide the tiling.
static func noise() -> Texture2D:
	if _noise == null:
		var source := FastNoiseLite.new()
		source.seed = 4
		source.frequency = 0.011
		source.fractal_octaves = 5
		var image := source.get_seamless_image(512, 512)
		image.generate_mipmaps()
		_noise = ImageTexture.create_from_image(image)
	return _noise


## Slow patches of sun and shade over the land. Maps with a plan of their own
## (CastleMap._patches) paint another one.
static func clouds() -> Texture2D:
	if _clouds == null:
		var source := FastNoiseLite.new()
		source.seed = 9
		source.frequency = 0.055
		source.fractal_octaves = 2
		var image := Image.create(192, 108, false, Image.FORMAT_L8)
		for y in 108:
			for x in 192:
				image.set_pixel(x, y, Color.WHITE * clampf(0.80 + source.get_noise_2d(x, y * 1.7) * 1.1, 0.38, 1.0))
		_clouds = ImageTexture.create_from_image(image)
	return _clouds
