extends RefCounted
## Blender meshes use the house pivot, while game visibility follows individual floors.
const MODEL := preload("res://assets/models/world/cloth_shop.glb")

static func install(h: Dictionary, door: StaticBody3D) -> StandardMaterial3D:
	var house: Node3D = h.root
	var glass := preload("res://scripts/world/building_sections.gd").mount(h, MODEL, {
		"Door":door, "Street":house, "Display":h.shells[0]
	})
	for x in [-1.58,1.58]:
		var lantern := OmniLight3D.new()
		h.shells[0].add_child(lantern)
		lantern.position = Vector3(x,2.04,h.d+1.03)
		lantern.light_color = Color("#ffad54")
		lantern.light_energy = 1.45
		lantern.omni_range = 4.5
	# Display stand, pavement rolls, side cabinet, trunks and planted urns.
	for spec in [
		[Vector3(3.72,.48,7.55),Vector3(3.69,.96,1.08)],
		[Vector3(-3.37,.69,7.13),Vector3(2,1.38,.72)],
		[Vector3(-7.7,.55,7.43),Vector3(1,1.1,1)],
		[Vector3(6.98,.55,7.43),Vector3(1,1.1,1)],
		[Vector3(7.87,1.23,.71),Vector3(.89,2.46,9.18)],
		[Vector3(-2.64,3.69,-3.51),Vector3(1.04,.98,1.59)],
		[Vector3(3.13,3.69,-3.51),Vector3(1.04,.98,1.59)]
	]:
		var body := StaticBody3D.new()
		house.add_child(body)
		body.position = spec[0]
		var collision := CollisionShape3D.new()
		var shape := BoxShape3D.new()
		shape.size = spec[1]
		collision.shape = shape
		body.add_child(collision)
	return glass
