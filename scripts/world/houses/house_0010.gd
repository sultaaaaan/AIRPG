extends "res://scripts/world/houses/quarter_house.gd"
## Carpet weavers: looms below, knotting and finished carpets above.
## Everything else comes from the plan in the GLB, see tools/blender/carpet_house.py.

func _init() -> void:
	id = 10
	glb = "res://assets/models/world/carpet_house.glb"
