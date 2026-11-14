class_name SpellTemplate
extends Node3D
## Flat ground preview for area spells.
##
## Built from an ImmediateMesh so it needs no assets: a disc for a sphere, a fan
## for a cone, a rectangle for a line and a square for a cube.

const HEIGHT: float = 0.08
const SEGMENTS: int = 32

var active: bool = false
var _mesh_instance: MeshInstance3D
var _mesh: ImmediateMesh
var _material: StandardMaterial3D


func _ready() -> void:
	_mesh_instance = MeshInstance3D.new()
	_mesh = ImmediateMesh.new()
	_mesh_instance.mesh = _mesh
	_material = StandardMaterial3D.new()
	_material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	_material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_material.albedo_color = Color(1.0, 0.55, 0.15, 0.35)
	_material.cull_mode = BaseMaterial3D.CULL_DISABLED
	_mesh_instance.material_override = _material
	add_child(_mesh_instance)
	visible = false


func show_for(ability: AbilityData, origin: Vector3, point: Vector3) -> void:
	if ability == null or ability.spell_area_shape == SpellDefinition.AreaShape.NONE:
		clear()
		return
	active = true
	visible = true
	var size := float(ability.spell_area_size_ft) * 0.2
	var width := float(ability.spell_area_width_ft) * 0.2
	var center := point
	var direction := point - origin
	direction.y = 0.0
	if direction.length_squared() < 0.0001:
		direction = Vector3.FORWARD
	direction = direction.normalized()
	if ability.range_ft <= 0:
		center = origin

	_mesh.clear_surfaces()
	_mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES, _material)
	match ability.spell_area_shape:
		SpellDefinition.AreaShape.SPHERE:
			_draw_disc(center, size)
		SpellDefinition.AreaShape.CONE:
			_draw_cone(origin, direction, size)
		SpellDefinition.AreaShape.LINE:
			_draw_line(origin, direction, size, width)
		SpellDefinition.AreaShape.CUBE:
			_draw_square(center, size)
	_mesh.surface_end()


func clear() -> void:
	active = false
	visible = false
	if _mesh != null:
		_mesh.clear_surfaces()


func _vertex(point: Vector3) -> void:
	_mesh.surface_add_vertex(Vector3(point.x, HEIGHT, point.z))


func _draw_disc(center: Vector3, radius: float) -> void:
	for index in SEGMENTS:
		var first := TAU * float(index) / float(SEGMENTS)
		var second := TAU * float(index + 1) / float(SEGMENTS)
		_vertex(center)
		_vertex(center + Vector3(cos(first), 0.0, sin(first)) * radius)
		_vertex(center + Vector3(cos(second), 0.0, sin(second)) * radius)


func _draw_cone(origin: Vector3, direction: Vector3, length: float) -> void:
	var angle := atan2(direction.x, direction.z)
	var half := SpellArea.CONE_HALF_ANGLE
	for index in SEGMENTS:
		var first_angle := angle - half + (2.0 * half) * float(index) / float(SEGMENTS)
		var second_angle := angle - half + (2.0 * half) * float(index + 1) / float(SEGMENTS)
		_vertex(origin)
		_vertex(origin + Vector3(sin(first_angle), 0.0, cos(first_angle)) * length)
		_vertex(origin + Vector3(sin(second_angle), 0.0, cos(second_angle)) * length)


func _draw_line(origin: Vector3, direction: Vector3, length: float, width: float) -> void:
	var side := Vector3(-direction.z, 0.0, direction.x) * (width * 0.5)
	var start := origin
	var end := origin + direction * length
	_vertex(start - side)
	_vertex(end - side)
	_vertex(end + side)
	_vertex(start - side)
	_vertex(end + side)
	_vertex(start + side)


func _draw_square(center: Vector3, side: float) -> void:
	var half := side * 0.5
	_vertex(center + Vector3(-half, 0.0, -half))
	_vertex(center + Vector3(half, 0.0, -half))
	_vertex(center + Vector3(half, 0.0, half))
	_vertex(center + Vector3(-half, 0.0, -half))
	_vertex(center + Vector3(half, 0.0, half))
	_vertex(center + Vector3(-half, 0.0, half))
