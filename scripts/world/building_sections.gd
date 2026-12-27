extends RefCounted
## Keep collision bodies, lamps and controls while replacing the blockout meshes.
## Things from the shared library stand where the "Assets" node of the model lists them.
const CityAsset := preload("res://scripts/world/city_asset.gd")

static func mount(h: Dictionary, scene: PackedScene, extras: Dictionary) -> StandardMaterial3D:
	var house: Node3D = h.root
	var model := scene.instantiate()
	var glass: StandardMaterial3D
	var groups := {"Roof": h.roof}
	if model.has_node("Yard"):
		groups["Yard"] = house.get_node("Yard")
	for i in h.levels.size():
		groups["Exterior%d" % i] = h.shells[i]
		groups["Room%d" % i] = h.levels[i]
	for key in groups:
		if not model.has_node(key):
			continue
		var parent: Node3D = groups[key]
		for child in parent.find_children("*","GeometryInstance3D",true,false):
			child.free()
	groups.merge(extras)
	for node in model.get_children():
		if node.name=="Assets":
			var places: Dictionary = JSON.parse_string(node.get_meta("extras").places)
			for title in places:
				var section: Node3D = groups[title]
				CityAsset.place(section,section.global_transform.affine_inverse()*house.global_transform,places[title])
			continue
		var key := str(node.name).trim_suffix("Glow").trim_suffix("Glass")
		var target: Node3D = groups[key]
		node.owner = null
		model.remove_child(node)
		target.add_child(node)
		node.transform = target.global_transform.affine_inverse()*house.global_transform*node.transform
		if node is MeshInstance3D:
			node.lod_bias = 3.0
			var mat := node.mesh.surface_get_material(0) as StandardMaterial3D
			mat.vertex_color_use_as_albedo = true
			mat.vertex_color_is_srgb = false
			if str(node.name).ends_with("Glass"):
				glass = mat
				glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
				glass.cull_mode = BaseMaterial3D.CULL_DISABLED
				glass.emission_enabled = false
				node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	model.free()
	# A house whose every window comes from the library has no panes of its own.
	return glass if glass else CityAsset.glass()
