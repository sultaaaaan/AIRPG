class_name PropVisual
extends Node3D
## Shows a static model. A file with the same name in assets/models/custom wins.
##
## Models of the gothic style get the shared materials of CastleAtlas, older ones
## one plain material, so OccluderFade can treat them like any other mesh.

const MATERIAL := preload("res://assets/materials/prop.tres")

@export_file("*.glb") var model_file: String = ""


func _ready() -> void:
	var scene := load(VisualCatalog.model_path(model_file)) as PackedScene
	if scene == null:
		return
	var model := scene.instantiate()
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for surface in mesh.get_surface_override_material_count():
			var own := mesh.mesh.surface_get_material(surface)
			if own != null and own.resource_name == "Creature":
				mesh.set_surface_override_material(surface, MATERIAL)
			elif own != null and CastleAtlas.shared(own.resource_name) != null:
				mesh.set_surface_override_material(surface, CastleAtlas.shared(own.resource_name))
	add_child(model)
