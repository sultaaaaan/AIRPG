@tool
class_name GroundWithBasin
extends StaticBody3D
## Flat ground with one rectangular basin whose four sides are walkable slopes.
##
## The top of the ground is this node's local Y = 0. Mesh and collision are
## built from the same numbers, so what you see is what you stand on. The parts
## are generated children without an owner: they never end up in the scene file.

const THICKNESS: float = 1.0
## Metres between the vertices of the visible ground.
const CELL: float = 1.0

@export var ground_size: Vector2 = Vector2(80.0, 80.0):
	set(value):
		ground_size = value
		_rebuild()
## Basin centre on the local XZ plane.
@export var basin_center: Vector2 = Vector2.ZERO:
	set(value):
		basin_center = value
		_rebuild()
## Outer edge of the basin, slopes included.
@export var basin_size: Vector2 = Vector2(12.0, 12.0):
	set(value):
		basin_size = value
		_rebuild()
@export var basin_depth: float = 3.0:
	set(value):
		basin_depth = value
		_rebuild()
## Horizontal run of a slope. Keep it above `basin_depth`: characters cannot
## walk up anything steeper than 45 degrees.
@export var shore_width: float = 4.5:
	set(value):
		shore_width = value
		_rebuild()
## Trodden places without grass: x, z and radius.
@export var worn: PackedVector3Array = []:
	set(value):
		worn = value
		_rebuild()

var _parts: Array[Node] = []


func _ready() -> void:
	_rebuild()


func _rebuild() -> void:
	if not is_node_ready():
		return
	for part in _parts:
		part.free()
	_parts.clear()

	var ground := Rect2(-ground_size * 0.5, ground_size)
	var rim := Rect2(basin_center - basin_size * 0.5, basin_size)
	var bed := rim.grow(-shore_width)
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)

	# Flat ground: full-width strips north and south, short ones west and east.
	for rect: Rect2 in [
		_rect(ground.position.x, ground.position.y, ground.end.x, rim.position.y),
		_rect(ground.position.x, rim.end.y, ground.end.x, ground.end.y),
		_rect(ground.position.x, rim.position.y, rim.position.x, rim.end.y),
		_rect(rim.end.x, rim.position.y, ground.end.x, rim.end.y),
	]:
		_add_slab(surface, _corners(rect, 0.0))
	_add_slab(surface, _corners(bed, -basin_depth))
	var outer := _corners(rim, 0.0)
	var inner := _corners(bed, -basin_depth)
	for index in 4:
		var next := (index + 1) % 4
		_add_slab(surface, PackedVector3Array([
			outer[index], outer[next], inner[next], inner[index],
		]))

	var mesh_instance := MeshInstance3D.new()
	mesh_instance.mesh = surface.commit()
	mesh_instance.material_override = CastleAtlas.ground()
	_add_part(mesh_instance)


## One top face plus a convex collider reaching below the basin floor. Thick
## convex pieces do not let fast bodies tunnel the way a bare trimesh can.
func _add_slab(surface: SurfaceTool, top: PackedVector3Array) -> void:
	surface.set_normal((top[2] - top[0]).cross(top[1] - top[0]).normalized())
	# Fine enough for the vertex colours, which hold grass and fallen leaves.
	var columns := maxi(1, ceili(top[0].distance_to(top[1]) / CELL))
	var rows := maxi(1, ceili(top[0].distance_to(top[3]) / CELL))
	for row in rows:
		for column in columns:
			for corner: Vector2 in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 0), Vector2(1, 1), Vector2(0, 1)]:
				var across := (column + corner.x) / columns
				var down := (row + corner.y) / rows
				var point := top[0].lerp(top[1], across).lerp(top[3].lerp(top[2], across), down)
				surface.set_color(_cover(point))
				surface.add_vertex(point)
	var points := top.duplicate()
	for point in top:
		points.append(Vector3(point.x, -basin_depth - THICKNESS, point.z))
	var shape := ConvexPolygonShape3D.new()
	shape.points = points
	var collider := CollisionShape3D.new()
	collider.shape = shape
	_add_part(collider)


## Vertex colour for ground.gdshader: r grass, g fallen leaves, half strength.
func _cover(point: Vector3) -> Color:
	var bare := smoothstep(0.0, -0.7, point.y)
	for place in worn:
		var away := Vector2(point.x - place.x, point.z - place.y).length_squared()
		bare = maxf(bare, exp(-away / (place.z * place.z)))
	var wave := sin(point.x * 0.37 + 2.0) * sin(point.z * 0.31)
	return Color(maxf(0.0, 0.92 + 0.15 * wave - bare), 0.3 + 0.12 * wave, 0.5) * 0.5


func _add_part(part: Node) -> void:
	add_child(part, false, Node.INTERNAL_MODE_BACK)
	_parts.append(part)


func _rect(left: float, top: float, right: float, bottom: float) -> Rect2:
	return Rect2(left, top, right - left, bottom - top)


## Clockwise when seen from above, which is a front face in Godot.
func _corners(rect: Rect2, height: float) -> PackedVector3Array:
	return PackedVector3Array([
		Vector3(rect.position.x, height, rect.position.y),
		Vector3(rect.end.x, height, rect.position.y),
		Vector3(rect.end.x, height, rect.end.y),
		Vector3(rect.position.x, height, rect.end.y),
	])
