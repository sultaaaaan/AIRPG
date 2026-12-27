extends RefCounted
## AIRPG biped, in metres. Sculpt the rim from the icon outline and use the
## corresponding patch of the original 128px artwork as the enamel inlay.

const GOLD := Color("#d89e54")
const SILVER := Color("#c5b5ab")
const BRONZE := Color("#bf9877")
const SILVER_ITEMS := [
	"ring_of_invisibility", "ring_of_mind_shielding", "periapt_of_wound_closure"
]
const BRONZE_RINGS := [
	"protection", "free_action", "evasion", "shooting_stars", "feather_falling",
	"water_walking", "swimming", "x_ray_vision", "resistance", "telekinesis"
]

static func build(id: String, rig: Skeleton3D, second: bool) -> Array[Node3D]:
	var result: Array[Node3D] = []
	if rig == null or id.is_empty():
		return result
	var ring := id == "ring" or id.begins_with("ring_")
	var bone := ("Hand.L" if second else "Hand.R") if ring else "Chest"
	var idx := rig.find_bone(bone)
	if idx < 0:
		idx = rig.find_bone(bone.replace(".", "_"))
	if idx < 0:
		return result
	var mount := BoneAttachment3D.new()
	mount.name = "Jewelry_" + id
	rig.add_child(mount)
	mount.bone_idx = idx
	result.append(mount)
	var frame := Node3D.new()
	mount.add_child(frame)
	# Work in model rest axes even on hands with nonzero bone roll.
	frame.basis = rig.get_bone_global_rest(idx).basis.inverse()
	var metal := StandardMaterial3D.new()
	metal.albedo_color = SILVER if id in SILVER_ITEMS else GOLD
	if id.trim_prefix("ring_of_") in BRONZE_RINGS:
		metal.albedo_color = BRONZE
	metal.metallic = 0.28
	metal.roughness = 0.48
	var enamel := StandardMaterial3D.new()
	var path := "res://assets/items/icons/%s.png" % id
	if ResourceLoader.exists(path):
		enamel.albedo_texture = load(path)
	else:
		enamel.albedo_color = Color("#31567b")
	enamel.roughness = 0.52
	if ring:
		_ring(frame, id, metal, enamel)
		update_grip(result, rig, second)
	else:
		_neck(frame, id, metal, enamel)
	return result


static func _mesh(parent: Node3D, shape: Mesh, mat: Material) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = shape
	part.material_override = mat
	parent.add_child(part)
	return part


static func update_grip(parts: Array[Node3D], rig: Skeleton3D, second: bool) -> void:
	if parts.is_empty() or not is_instance_valid(parts[0]) or rig == null:
		return
	var frame := parts[0].get_child(0) as Node3D
	var band := frame.get_child(0) as MeshInstance3D
	var face := frame.get_child(1) as Node3D
	var side := -1.0 if second else 1.0
	var model := rig.get_parent()
	var suffix := "L" if second else "R"
	var opened := model.find_child("Open" + suffix, true, false) as Node3D if model else null
	var grip := model.find_child("Grip" + suffix, true, false) as Node3D if model else null
	# Third curled finger from tools/blender/biped.py::hands.
	var arm := Vector3(0.094 * side, -0.988, -0.060).normalized()
	var finger := (arm * 0.032 - Vector3.RIGHT * side * 0.010).normalized()
	var centre := arm * 0.078 + Vector3.BACK * 0.012 + finger * 0.015
	if opened or grip:
		var open_hand := opened != null and opened.visible and not (grip and grip.visible)
		# Match palm(length,forward,curl) for the third finger on both
		# hero meshes. The shorter heroine also uses a slimmer hand.
		var elbow := rig.find_bone("LowerArm." + suffix)
		var wrist := rig.get_bone_global_rest((parts[0] as BoneAttachment3D).bone_idx).origin
		if elbow >= 0:
			arm = (wrist - rig.get_bone_global_rest(elbow).origin).normalized()
		var unit := 0.000905 if absf(wrist.x) < 0.260 else 0.001064
		var inward := Vector3.LEFT * side
		if open_hand:
			finger = (arm * 23.0 + inward * 6.0).normalized()
			centre = (arm * 103.0 + Vector3.BACK * 11.4 + inward * 6.8) * unit
		else:
			finger = (arm * 19.0 + inward * 6.0).normalized()
			centre = (arm * 84.0 + Vector3.BACK * 10.0 - inward * 20.0) * unit
	band.position = centre
	band.basis = Basis(Quaternion(Vector3.UP, finger)).scaled_local(Vector3(1, 1.65, 1))
	face.basis = Basis.looking_at(Vector3.RIGHT * side, -finger)
	face.position = centre + face.basis.z * -0.015


static func _ring(parent: Node3D, id: String, metal: Material, enamel: Material) -> void:
	var torus := TorusMesh.new()
	torus.inner_radius = 0.012
	torus.outer_radius = 0.018
	torus.rings = 16
	torus.ring_segments = 6
	_mesh(parent, torus, metal)
	var face := Node3D.new()
	parent.add_child(face)
	var outline := _oval(64, 48, 36, 28)
	match id:
		"ring":
			outline = _oval(63, 33, 25, 20)
		"ring_of_protection":
			outline = [54,25, 77,30, 76,48, 65,72, 45,59, 39,36]
		"ring_of_resistance":
			outline = [64,19, 90,32, 86,63, 64,89, 42,63, 38,32]
		"ring_of_animal_influence", "ring_of_warmth", "ring_of_the_ram":
			outline = _oval(64, 47, 35, 28)
		"ring_of_spell_storing", "ring_of_three_wishes", "ring_of_djinni_summoning":
			outline = [64,16, 90,26, 101,52, 93,70, 64,89, 35,70, 27,52, 38,26]
		"ring_of_elemental_command", "ring_of_regeneration":
			outline = _oval(64, 51, 36, 32)
	_inlay(face, outline, 0.00031, 0.004, metal, enamel)


static func _neck(parent: Node3D, id: String, metal: Material, enamel: Material) -> void:
	var face := Node3D.new()
	parent.add_child(face)
	face.position = Vector3(0, 0.073, -0.176)
	var outline := _oval(64, 76, 40, 41)
	var scale_px := 0.00092
	var anchor := 0.0
	match id:
		"amulet":
			outline = _oval(64, 85, 34, 34)
		"necklace":
			for i in range(-2, 3):
				var stone := Node3D.new()
				face.add_child(stone)
				stone.position = Vector3(i * 0.028, absf(i) * 0.012, 0)
				_inlay(stone, [64,59, 72,70, 64,82, 56,70], 0.00135, 0.009, metal, enamel)
			face.position.y = 0.099
			var drop := Node3D.new()
			face.add_child(drop)
			drop.position.y = -0.031
			_inlay(drop, [64,82, 75,101, 64,118, 53,101], 0.00112, 0.010, metal, enamel)
			_chain(parent, 0.0, metal)
			return
		"amulet_of_health":
			outline = [64,25, 71,41, 93,57, 99,79, 92,99, 64,117, 36,99, 29,79, 35,57, 57,41]
		"periapt_of_health", "periapt_of_wound_closure":
			outline = [64,30, 72,46, 87,59, 93,82, 86,103, 64,117, 42,103, 35,82, 41,59, 56,46]
		"stone_of_good_luck":
			outline = [27,37, 50,16, 81,11, 101,29, 116,79, 102,98, 54,117, 19,101, 11,82]
			scale_px = 0.00067
		"talisman_of_pure_good", "talisman_of_ultimate_evil", "talisman_of_the_sphere":
			outline = _oval(64, 76, 42, 42)
		"amulet_of_proof_against_detection_and_location":
			outline = [64,28, 72,38, 91,47, 99,66, 107,73, 99,79, 89,98, 71,106, 64,117, 57,106, 39,98, 29,79, 21,73, 29,66, 37,47, 56,38]
		"necklace_of_adaptation":
			outline = [25,38, 45,57, 64,65, 83,57, 103,38, 115,66, 99,70, 86,90, 64,117, 42,90, 29,70, 13,66]
			scale_px = 0.00132
			anchor = 0.050
		"brooch_of_shielding":
			outline = [64,11, 84,25, 106,31, 114,52, 102,82, 64,117, 26,82, 14,52, 22,31, 44,25]
			face.position = Vector3(-0.097, 0.116, -0.165)
			face.rotation.y = 0.40
			scale_px = 0.00064
		"scarab_of_protection":
			outline = [64,16, 75,36, 84,56, 96,33, 111,24, 117,58, 103,85, 81,98, 64,111, 47,98, 25,85, 11,58, 17,24, 32,33, 44,56, 53,36]
	_inlay(face, outline, scale_px, 0.011, metal, enamel)
	if id != "brooch_of_shielding":
		_chain(parent, anchor, metal)


static func _oval(x: int, y: int, rx: int, ry: int) -> Array:
	var points := []
	for i in 20:
		var angle := TAU * i / 20.0
		points.append(x + rx * cos(angle))
		points.append(y + ry * sin(angle))
	return points


# Clockwise outlines in icon coordinates. A shallow dome catches light on the
# enamel while the raised, bevelled metal rim remains visible from the side.
static func _inlay(parent: Node3D, outline: Array, unit: float, depth: float, metal: Material, enamel: Material) -> void:
	var points := PackedVector2Array()
	for i in range(0, outline.size(), 2):
		points.append(Vector2(outline[i], outline[i + 1]))
	var centre := Rect2(points[0], Vector2.ZERO)
	for p in points:
		centre = centre.expand(p)
	var mid := centre.get_center()
	var rim := SurfaceTool.new()
	var face := SurfaceTool.new()
	for tool: SurfaceTool in [rim, face]:
		tool.begin(Mesh.PRIMITIVE_TRIANGLES)
		tool.set_smooth_group(-1)
	var front := Vector3.FORWARD * depth
	for i in points.size():
		var a := points[i] - mid
		var b := points[(i + 1) % points.size()] - mid
		var va := -Vector3(a.x, a.y, 0) * unit
		var vb := -Vector3(b.x, b.y, 0) * unit
		var lip_a := va * 1.08 + front * 0.72
		var lip_b := vb * 1.08 + front * 0.72
		_tri(rim, Vector3.ZERO, vb, va)
		_quad(rim, va, vb, lip_b, lip_a)
		_quad(rim, lip_a, lip_b, vb + front, va + front)
		face.set_uv(mid / 128.0)
		face.add_vertex(front * 1.16)
		face.set_uv((mid + a) / 128.0)
		face.add_vertex(va + front)
		face.set_uv((mid + b) / 128.0)
		face.add_vertex(vb + front)
	rim.generate_normals()
	face.generate_normals()
	_mesh(parent, rim.commit(), metal)
	_mesh(parent, face.commit(), enamel)


static func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3) -> void:
	st.add_vertex(a)
	st.add_vertex(b)
	st.add_vertex(c)


static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	_tri(st, a, b, c)
	_tri(st, a, c, d)


static func _chain(parent: Node3D, anchor: float, metal: Material) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	for side: float in [-1.0, 1.0]:
		var path := PackedVector3Array([
			Vector3(anchor * side, 0.104, -0.180),
			Vector3((0.061 + anchor * 0.44) * side, 0.143, -0.171),
			Vector3(0.115 * side, 0.192, -0.147),
			Vector3(0.112 * side, 0.223, -0.084),
			Vector3(0.103 * side, 0.235, 0.0),
			Vector3(0.078 * side, 0.226, 0.080),
			Vector3(0, 0.219, 0.118)
		])
		for i in range(1, path.size()):
			var a := path[i - 1]
			var b := path[i]
			var axis := (b - a).normalized()
			var u := axis.cross(Vector3.UP).normalized() * 0.0045
			var v := axis.cross(u)
			for j in 6:
				var t := TAU * j / 6.0
				var p := u * cos(t) + v * sin(t)
				var q := u * cos(t + TAU / 6) + v * sin(t + TAU / 6)
				_quad(st, a + p, b + p, b + q, a + q)
	st.generate_normals()
	_mesh(parent, st.commit(), metal)
