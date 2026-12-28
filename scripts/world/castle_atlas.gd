class_name CastleAtlas
extends RefCounted
## The castle look as one material. Buildings made by tools/castle/*.py keep the
## number of a look from KINDS in UV2.x, tools/castle/atlas.py packs the textures.

const COLOUR := "res://assets/castle/atlas/atlas.png"
const RELIEF := "res://assets/castle/atlas/atlas_n.png"
## Cells of the atlas, row by row.
const LAYERS: Array[String] = ["ashlar", "flags", "grain", "wood", "bark", "cloth", "rock", "swirl"]
## The same order as KINDS in tools/castle/atlas.py. Looks come from CastleMap.STONE.
const KINDS: Array[String] = [
	"ashlar", "flags", "trim", "cloth_stone", "grain", "rock", "swirl", "wood", "bark", "cloth", "clod", "dark", "lamp",
]
## Lit window: the only look the castle itself does not have.
const LAMP := ["grain", 1.3, Color(1.5, 0.72, 0.22), 0.3, 0.0, 0.0]
const LAMP_GLOW := 1.0


static func material() -> ShaderMaterial:
	var tints: Array[Vector4] = []
	var wears: Array[Vector4] = []
	var layers := PackedFloat32Array()
	for kind in KINDS:
		var look: Array = LAMP if kind == "lamp" else CastleMap.STONE[kind]
		var tint: Color = look[2]
		tints.append(Vector4(tint.r, tint.g, tint.b, look[1]))
		wears.append(Vector4(look[3], look[4], look[5], LAMP_GLOW if kind == "lamp" else 0.0))
		layers.append(LAYERS.find(look[0]))
	var made := ShaderMaterial.new()
	made.shader = load("res://assets/castle/atlas/atlas.gdshader")
	made.set_shader_parameter("albedo_atlas", load(COLOUR))
	made.set_shader_parameter("normal_atlas", load(RELIEF))
	made.set_shader_parameter("look_tint", tints)
	made.set_shader_parameter("look_wear", wears)
	made.set_shader_parameter("look_layer", layers)
	return made
