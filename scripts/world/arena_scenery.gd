class_name ArenaScenery
extends Node3D
## Ruined walls, trees and the camp around the arena. Model — tools/castle/arena.py,
## walls between the camera and the hero open like those of the castle.

const MODEL := "res://assets/castle/arena.glb"
const WINDOW := 3.4

var _materials: Array[ShaderMaterial] = []
var _hero: PlayerCharacter


func _ready() -> void:
	var model := (load(MODEL) as PackedScene).instantiate()
	var made := {}
	for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
		for surface in mesh.mesh.get_surface_count():
			var key := mesh.mesh.surface_get_material(surface).resource_name
			if not made.has(key):
				var material: ShaderMaterial = CastleAtlas.shared(key).duplicate()
				material.set_shader_parameter(&"perspective", true)
				material.set_shader_parameter(&"preserve_window_shadows", true)
				material.set_shader_parameter(&"window_near", 0.15)
				made[key] = material
				_materials.append(material)
			mesh.set_surface_override_material(surface, made[key])
	for shape: CollisionShape3D in model.find_children("*", "CollisionShape3D", true, false):
		if shape.shape is ConcavePolygonShape3D:
			(shape.shape as ConcavePolygonShape3D).backface_collision = true
	add_child(model)


func _process(_delta: float) -> void:
	if not is_instance_valid(_hero):
		_hero = null
		for player in get_tree().get_nodes_in_group(&"players"):
			if player is PlayerCharacter and player.is_multiplayer_authority():
				_hero = player
	var camera := get_viewport().get_camera_3d()
	var follows := _hero != null and camera != null and camera.name == &"ArenaCamera"
	for material in _materials:
		material.set_shader_parameter(&"window_size", WINDOW if follows else 0.0)
		if follows:
			material.set_shader_parameter(&"hero", _hero.global_position + Vector3.UP * 0.9)
