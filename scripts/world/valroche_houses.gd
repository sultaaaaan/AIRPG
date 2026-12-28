extends Node3D
## Finished houses of Valroche, models from tools/castle/city_houses.py.
## +Z of a model leads out of its door. Numbers without a model stay plain blocks in valroche_map.gd.
const MODEL := "res://assets/castle/city/house_%03d.glb"
var city: Node3D

func has(number: int) -> bool:
	return ResourceLoader.exists(MODEL%number)

func build(b: Dictionary) -> void:
	var number := int(b.id)
	var poly: Array=b.polygon
	var entry: Vector3=city.at(b.entry)
	var centre: Vector3=(city.at(poly[0])+city.at(poly[2]))*.5
	# The door is on side 0 or on the opposite side 2 of the plan.
	var near: Vector3=(city.at(poly[0])+city.at(poly[1]))*.5
	var far: Vector3=(city.at(poly[2])+city.at(poly[3]))*.5
	var front := near if near.distance_to(entry)<far.distance_to(entry) else far
	var outside: Vector3=city.flat(front-centre).normalized()
	var node: Node3D=city.town_wall.place(MODEL%number,Vector3(centre.x,front.y+.03,centre.z),outside)
	node.name="House%03d"%number
	city.town_wall.fires.append_array(node.find_children("Flame*","MeshInstance3D",true,false))
	if number==120:
		# The harbour light is seen from the whole bay.
		var beacon := OmniLight3D.new()
		beacon.light_color=Color(1.0,.62,.28)
		beacon.light_energy=7.0
		beacon.omni_range=70
		beacon.position=Vector3(-4.65,27.5,-.4)
		node.add_child(beacon)
		city.town_wall.fires.append(beacon)
