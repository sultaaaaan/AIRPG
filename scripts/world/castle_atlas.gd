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
## Looks that shine on characters and weapons.
const METALS := ["iron", "steel", "brass", "mail"]

static var _looks: Array = []
static var _layers: Array = []
static var _shared := {}
static var _body_looks: Array[Vector4] = []
static var _body: ShaderMaterial
static var _body_index := {}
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


## The material of characters without colours of its own: props of the old kit and
## parts sewn in code. Their vertices carry the colour, body_uv() the look.
static func body_material() -> ShaderMaterial:
	if _body == null:
		_body = ShaderMaterial.new()
		_body.shader = load("res://assets/materials/creature.gdshader")
		dress(_body)
		var none := PackedColorArray()
		none.resize(16)
		none.fill(Color(0, 0, 0, 0))
		_body.set_shader_parameter("recolor", none)
	return _body


## UV of a vertex for body_material(); the slot is the one of wood, never recoloured.
static func body_uv(kind: String, shade := 0.9) -> Vector2:
	if not _body_index.has(kind):
		var found := 0
		for i in looks().size():
			if looks()[i]["name"] == kind:
				found = i
		_body_index[kind] = found
	return Vector2((12.0 + (float(_body_index[kind]) + 0.5) / MOST_KINDS) / 16.0, shade * 0.8)


## Dusty version of a colour, the same rule as grim() in tools/blender/kit.py.
static func grim(color: Color, keep := 0.44, top := 0.54) -> Color:
	var grey := 0.35 * color.r + 0.5 * color.g + 0.15 * color.b
	var made := Color(grey, grey, grey).lerp(color, keep)
	var k := minf(1.0, top / maxf(maxf(made.r, made.g), maxf(made.b, 0.01))) * 0.92
	return Color(made.r * k * 1.02, made.g * k, made.b * k * 0.95, color.a)


## Gives a material of assets/materials/creature*.gdshader the atlas. Such models
## pack the number of the look into UV.x, see tools/blender/kit.py.
static func dress(body: ShaderMaterial) -> void:
	if _body_looks.is_empty():
		for entry: Dictionary in looks():
			_body_looks.append(Vector4(
				_layers.find(entry["layer"]), entry["metres"], entry["relief"],
				1.0 if entry["name"] in METALS else 0.0
			))
		_body_looks.resize(MOST_KINDS)
	body.set_shader_parameter("albedo_atlas", load(COLOUR))
	body.set_shader_parameter("normal_atlas", load(RELIEF))
	body.set_shader_parameter("look", _body_looks)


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
