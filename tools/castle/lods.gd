@tool
extends RefCounted
## Levels of detail for the models of tools/castle, put in by tools/castle/post_import.gd.
## The importer welds nothing here, its own levels start hundreds of metres away. These models are heaps of
## separate beams, boards and stones, so a level simply leaves out the pieces thinner than a pixel.

## Pieces thinner than this are missing in a level, in metres.
const STEPS: Array[float] = [0.02, 0.035, 0.055, 0.085, 0.13, 0.2, 0.3, 0.45]
## A piece goes when it is as thin as a pixel divided by this.
const MARGIN := 1.4
## Twigs are thin but make up the crown together.
const TREE_MARGIN := 3.0
## Most triangles of a board, box or shingle.
const BOARD := 12
## Faces narrower than this share of the widest one are its rim.
const RIM := 0.6
## Many thin boards make up a picture long after one of them is thinner than a pixel.
const FACE := 3.0
## A level must save this share of the one before.
const WORTH := 0.82


static func thinned(mesh: ArrayMesh, margin: float) -> ArrayMesh:
	var made := ArrayMesh.new()
	made.resource_name = mesh.resource_name
	var shade := ArrayMesh.new()
	for surface in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(surface)
		var points: PackedVector3Array = arrays[Mesh.ARRAY_VERTEX]
		var index: PackedInt32Array = arrays[Mesh.ARRAY_INDEX]
		if index.is_empty():
			index = PackedInt32Array(range(points.size()))
		# One number for each place, shared by the corners that meet there.
		var places := {}
		var weld := PackedInt32Array()
		weld.resize(points.size())
		var spots := PackedVector3Array()
		for i in points.size():
			var key := Vector3i((points[i] * 1000.0).round())
			if not places.has(key):
				places[key] = spots.size()
				spots.append(points[i])
			weld[i] = places[key]
		var thick := _thickness(spots, weld, index)
		var foliage := mesh.surface_get_material(surface) != null and mesh.surface_get_material(surface).resource_name == "leaves"
		var own := {} if foliage else _levels(index, thick, margin)
		# The importer's levels follow where they still save something.
		var info := RenderingServer.mesh_get_surface(mesh.get_rid(), surface)
		var least := index.size()
		var far := 0.0
		for edge: float in own:
			least = mini(least, own[edge].size())
			far = maxf(far, edge)
		for level: Dictionary in info.get("lods", []):
			var bytes: PackedByteArray = level["index_data"]
			var some := PackedInt32Array()
			var wide: bool = info["vertex_count"] > 65535
			some.resize(bytes.size() / (4 if wide else 2))
			for i in some.size():
				some[i] = bytes.decode_u32(i * 4) if wide else bytes.decode_u16(i * 2)
			if some.size() < least * WORTH and some.size() > 0:
				far = maxf(far + 0.01, level["edge_length"])
				own[far] = some
				least = some.size()
		arrays[Mesh.ARRAY_INDEX] = index
		var format := mesh.surface_get_format(surface) & Mesh.ARRAY_FLAG_COMPRESS_ATTRIBUTES
		made.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays, [], own, format)
		made.surface_set_name(surface, mesh.surface_get_name(surface))
		made.surface_set_material(surface, mesh.surface_get_material(surface))
		# Depth and shadows need places alone. Both meshes must have the same levels.
		var plain := []
		plain.resize(Mesh.ARRAY_MAX)
		plain[Mesh.ARRAY_VERTEX] = spots
		plain[Mesh.ARRAY_INDEX] = _welded(index, weld)
		var plain_levels := {}
		for edge: float in own:
			plain_levels[edge] = _welded(own[edge], weld)
		shade.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, plain, [], plain_levels, format)
	made.shadow_mesh = shade
	return made


static func _welded(index: PackedInt32Array, weld: PackedInt32Array) -> PackedInt32Array:
	var out := PackedInt32Array()
	out.resize(index.size())
	for i in index.size():
		out[i] = weld[index[i]]
	return out


## For every triangle the thickness of the piece it belongs to. The area over the length serves for
## slanting ones, whose box is thicker than they are.
static func _thickness(spots: PackedVector3Array, weld: PackedInt32Array, index: PackedInt32Array) -> PackedFloat32Array:
	var root := PackedInt32Array(range(spots.size()))
	for i in range(0, index.size(), 3):
		var a := _root(root, weld[index[i]])
		for k in [1, 2]:
			var b := _root(root, weld[index[i + k]])
			root[b] = a
	var area := PackedFloat32Array()
	area.resize(spots.size())
	var low := spots.duplicate()
	var high := spots.duplicate()
	for i in spots.size():
		var r := _root(root, i)
		low[r] = low[r].min(spots[i])
		high[r] = high[r].max(spots[i])
	var many := PackedInt32Array()
	many.resize(spots.size())
	var widest := PackedFloat32Array()
	widest.resize(spots.size())
	var width := PackedFloat32Array()
	width.resize(index.size() / 3)
	var owner_ := PackedInt32Array()
	owner_.resize(index.size() / 3)
	for t in owner_.size():
		var a := spots[weld[index[t * 3]]]
		var b := spots[weld[index[t * 3 + 1]]]
		var c := spots[weld[index[t * 3 + 2]]]
		var r := _root(root, weld[index[t * 3]])
		owner_[t] = r
		many[r] += 1
		var twice := (b - a).cross(c - a).length()
		area[r] += twice * 0.5
		width[t] = twice / maxf(0.001, maxf(a.distance_to(b), maxf(b.distance_to(c), c.distance_to(a))))
		widest[r] = maxf(widest[r], width[t])
	var out := PackedFloat32Array()
	out.resize(owner_.size())
	for t in out.size():
		var r := owner_[t]
		var size := high[r] - low[r]
		var middle := size.x + size.y + size.z - size[size.max_axis_index()] - size[size.min_axis_index()]
		out[t] = minf(middle, area[r] / maxf(0.001, 2.0 * size.length()))
		if many[r] > BOARD:
			continue
		# The rim of a board goes early, its face carries the colour of a wall or a roof and stays.
		out[t] = width[t] if width[t] < RIM * widest[r] else out[t] * FACE
	return out


static func _root(root: PackedInt32Array, i: int) -> int:
	while root[i] != i:
		root[i] = root[root[i]]
		i = root[i]
	return i


static func _levels(index: PackedInt32Array, thick: PackedFloat32Array, margin: float) -> Dictionary:
	var out := {}
	var before := index.size()
	for step in STEPS:
		var some := PackedInt32Array()
		for t in thick.size():
			if thick[t] >= step:
				some.append_array(index.slice(t * 3, t * 3 + 3))
		if some.is_empty():
			break
		if some.size() < before * WORTH:
			out[step * margin] = some
			before = some.size()
	return out
