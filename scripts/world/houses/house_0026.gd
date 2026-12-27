extends "res://scripts/world/houses/quarter_house.gd"
## Stable with four stalls, a tack corner and a paddock.
## Everything else comes from the plan in the GLB, see tools/blender/stable.py.

func _init() -> void:
	id = 26
	glb = "res://assets/models/world/stable.glb"
