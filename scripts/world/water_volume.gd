class_name WaterVolume
extends Node3D
## Axis-aligned water body used by the movement code.
##
## There is no collision: swimming is a gameplay state, not a physics body.
## The node only answers "is this point inside?" and "where is the surface?".

@export var size: Vector3 = Vector3(10.0, 3.0, 10.0)

var _voice: AudioStreamPlayer3D


func _ready() -> void:
	add_to_group(&"water")
	var surface := get_node_or_null(^"WaterMesh") as MeshInstance3D
	if surface != null:
		surface.material_override = CastleAtlas.shared("water")
	_voice = FxSound.place(self, "water")
	if _voice != null:
		_voice.position.y = size.y * 0.5
		_voice.play()


## The sound comes from the surface nearest to the view, not from the middle.
func _process(_delta: float) -> void:
	var camera := get_viewport().get_camera_3d()
	if _voice == null or camera == null:
		return
	var near := to_local(camera.global_position)
	_voice.position.x = clampf(near.x, -size.x * 0.5, size.x * 0.5)
	_voice.position.z = clampf(near.z, -size.z * 0.5, size.z * 0.5)


func contains_point(point: Vector3) -> bool:
	var local := to_local(point)
	return absf(local.x) <= size.x * 0.5 \
		and absf(local.y) <= size.y * 0.5 \
		and absf(local.z) <= size.z * 0.5


## World Y of the water surface (the top face of the box).
func surface_y() -> float:
	return global_position.y + size.y * 0.5


## `ground_y` raised to the surface of any water above it at this XZ. Flyers use
## it so that they hover over a pond instead of over its bed.
static func ground_or_surface(node: Node3D, ground_y: float) -> float:
	var height := ground_y
	for other in node.get_tree().get_nodes_in_group(&"water"):
		var water := other as WaterVolume
		if water != null and water.contains_point(Vector3(
			node.global_position.x, water.global_position.y, node.global_position.z
		)):
			height = maxf(height, water.surface_y())
	return height
