@tool
extends MeshInstance3D
## One thing from the shared city library, made in tools/blender/city_assets.py.
## Houses list their copies in the GLB, building_sections.gd calls place() for them.
## To set a thing by hand, add a MeshInstance3D with this script and choose its title.

const FOLDER := "res://assets/models/city/"
const TINTED := preload("res://assets/materials/city_asset.gdshader")

static var meshes := {}
static var dyes := {}
static var catalog := {}

@export var title := "barrel":
	set(value):
		title = value
		refresh()
## Empty means the usual colours of the thing.
@export var tints: Array[Color] = []:
	set(value):
		tints = value
		refresh()

func _ready() -> void:
	refresh()

func refresh() -> void:
	if not is_inside_tree() or not things().has(title):
		return
	var colors := []
	for c in tints:
		var l := c.srgb_to_linear()
		colors.append([l.r,l.g,l.b])
	dress(self,title,colors)

static func things() -> Dictionary:
	if catalog.is_empty():
		catalog = (load(FOLDER+"catalog.json") as JSON).data
	return catalog

## Copies of a thing share the mesh and, for equal colours, the material. Forward+ draws them together.
static func mesh_of(thing: String) -> Mesh:
	if not meshes.has(thing):
		var model := (load(FOLDER+thing+".glb") as PackedScene).instantiate()
		var found: Mesh = model.find_children("*","MeshInstance3D",true,false)[0].mesh
		for i in found.get_surface_count():
			var mat := found.surface_get_material(i) as StandardMaterial3D
			var key := mat.resource_name
			if not dyes.has(key):
				mat.vertex_color_use_as_albedo = true
				mat.vertex_color_is_srgb = false
				if key=="WindowGlass":
					mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
					mat.cull_mode = BaseMaterial3D.CULL_DISABLED
					mat.emission_enabled = false
				dyes[key] = mat
			found.surface_set_material(i,dyes[key])
		meshes[thing] = found
		model.free()
	return meshes[thing]

static func glass() -> StandardMaterial3D:
	mesh_of("window_tall")
	return dyes["WindowGlass"]

static func dress(node: MeshInstance3D, thing: String, colors: Array) -> void:
	node.mesh = mesh_of(thing)
	var usual: Array = things()[thing].tints
	if usual.is_empty():
		return
	var pair := []
	for i in 2:
		var c: Array = colors[i] if i<colors.size() else usual[mini(i,usual.size()-1)]
		pair.append(Vector3(c[0],c[1],c[2]))
	if not dyes.has(pair):
		var mat := ShaderMaterial.new()
		mat.shader = TINTED
		mat.set_shader_parameter("first",pair[0])
		mat.set_shader_parameter("second",pair[1])
		dyes[pair] = mat
	for i in node.mesh.get_surface_count():
		if node.mesh.surface_get_material(i)==dyes.get("Gouache"):
			node.set_surface_override_material(i,dyes[pair])

## spots: {thing: [[12 numbers of the transform by rows, colour, colour], ...]}
static func place(parent: Node3D, base: Transform3D, spots: Dictionary) -> void:
	for thing in spots:
		for s in spots[thing]:
			var node := MeshInstance3D.new()
			node.name = thing
			node.transform = base*Transform3D(Vector3(s[0],s[4],s[8]),Vector3(s[1],s[5],s[9]),Vector3(s[2],s[6],s[10]),Vector3(s[3],s[7],s[11]))
			node.lod_bias = 3.0
			dress(node,thing,s.slice(12))
			parent.add_child(node,true)
