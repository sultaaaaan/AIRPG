class_name WaterVolume
extends Node3D
## Axis-aligned water body used by the movement code.
##
## There is no collision: swimming is a gameplay state, not a physics body.
## The node only answers "is this point inside?" and "where is the surface?".

@export var size: Vector3 = Vector3(10.0, 3.0, 10.0)


func _ready() -> void:
	add_to_group(&"water")


func contains_point(point: Vector3) -> bool:
	var local := to_local(point)
	return absf(local.x) <= size.x * 0.5 \
		and absf(local.y) <= size.y * 0.5 \
		and absf(local.z) <= size.z * 0.5


## World Y of the water surface (the top face of the box).
func surface_y() -> float:
	return global_position.y + size.y * 0.5
