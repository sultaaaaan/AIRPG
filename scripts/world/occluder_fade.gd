class_name OccluderFade
extends RefCounted
## Makes scenery between the follow camera and the player see-through, so a hero
## climbing the far side of a mountain stays visible.
##
## Uses a camera-only shader cut for Gothic materials. Forward+ instance
## transparency preserves the original material's shadows on ordinary meshes.

const FADED_ALPHA: float = 0.35
const SCENERY_MASK: int = 1
const MAX_OCCLUDERS: int = 4
const TARGET_HEIGHT: float = 1.2
## Gothic materials (castle.gdshaderinc) open a wide window around the hero instead.
const WINDOW: float = 13.0

## Enabled by the test arena; other maps retain their existing cut behaviour.
var preserve_shadows: bool = false

## MeshInstance3D -> original transparency and material overrides.
var _faded: Dictionary = {}


func update(camera: Camera3D, target: Node3D) -> void:
	var wanted := {}
	for body in _occluders(camera, target):
		for node in body.find_children("*", "MeshInstance3D", true, false):
			wanted[node] = true
			if not _faded.has(node):
				_fade(node as MeshInstance3D)
	for node in _faded.keys():
		if not is_instance_valid(node):
			_faded.erase(node)
		elif not wanted.has(node):
			_restore(node as MeshInstance3D)
		else:
			_follow(node as MeshInstance3D, target.global_position + Vector3.UP * 0.9)


func _occluders(camera: Camera3D, target: Node3D) -> Array[Node]:
	var out: Array[Node] = []
	var space := camera.get_world_3d().direct_space_state
	var query := PhysicsRayQueryParameters3D.create(
		camera.global_position,
		target.global_position + Vector3.UP * TARGET_HEIGHT,
		SCENERY_MASK
	)
	# Beside a mountain the follow camera itself can end up inside the rock.
	query.hit_from_inside = true
	var excluded: Array[RID] = []
	for _index in MAX_OCCLUDERS:
		query.exclude = excluded
		var hit := space.intersect_ray(query)
		if hit.is_empty():
			break
		excluded.append(hit["rid"])
		var body: Variant = hit["collider"]
		# Scripted bodies are chests and merchants, not scenery.
		if body is StaticBody3D and (body as Node).get_script() == null:
			out.append(body)
	return out


func _fade(mesh: MeshInstance3D) -> void:
	var originals := {}
	_faded[mesh] = {"materials": originals, "transparency": mesh.transparency}
	# Unlike switching a material to alpha blend, instance transparency keeps
	# an opaque mesh in the shadow pass. Compatibility still needs material copies.
	if preserve_shadows and RenderingServer.get_current_rendering_method() == "forward_plus":
		for surface in mesh.get_surface_override_material_count():
			if mesh.get_active_material(surface) is BaseMaterial3D:
				mesh.transparency = maxf(mesh.transparency, 1.0 - FADED_ALPHA)
				return
	if mesh.material_override != null:
		originals[-1] = mesh.material_override
		mesh.material_override = _transparent(mesh.material_override)
	else:
		for surface in mesh.get_surface_override_material_count():
			originals[surface] = mesh.get_surface_override_material(surface)
			mesh.set_surface_override_material(
				surface, _transparent(mesh.get_active_material(surface))
			)


func _restore(mesh: MeshInstance3D) -> void:
	var state: Dictionary = _faded[mesh]
	var originals: Dictionary = state["materials"]
	mesh.transparency = state["transparency"]
	for surface: int in originals:
		if surface < 0:
			mesh.material_override = originals[surface]
		elif surface < mesh.get_surface_override_material_count():
			mesh.set_surface_override_material(surface, originals[surface])
	_faded.erase(mesh)


## Keeps the window of the gothic materials on the hero.
func _follow(mesh: MeshInstance3D, hero: Vector3) -> void:
	var originals: Dictionary = _faded[mesh]["materials"]
	for surface: int in originals:
		var material := (mesh.material_override if surface < 0 else mesh.get_surface_override_material(surface)) as ShaderMaterial
		if material != null:
			material.set_shader_parameter(&"hero", hero)


func _transparent(material: Material) -> Material:
	if material is ShaderMaterial and material.shader.resource_path.begins_with("res://assets/castle/"):
		var cut := material.duplicate() as ShaderMaterial
		cut.set_shader_parameter(&"window_size", WINDOW)
		cut.set_shader_parameter(&"perspective", true)
		if preserve_shadows:
			cut.set_shader_parameter(&"preserve_window_shadows", true)
			cut.set_shader_parameter(&"window_near", 0.15)
		return cut
	if not (material is BaseMaterial3D):
		return material
	var copy := material.duplicate() as BaseMaterial3D
	copy.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	copy.albedo_color.a = FADED_ALPHA
	return copy
