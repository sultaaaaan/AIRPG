extends "res://scripts/world/houses/quarter_house.gd"
## Armourers and bladesmiths. Workshop, tool room and metal store below, two flats above.

func _init() -> void:
	id = 14
	glb = "res://assets/models/world/armoury.glb"
	entry = 1.55
	overhang = 1.5
	overhang_floor = 1
	orbit = 32.0
	focus_height = 4.6
	routes = [
		[Vector3(0,.12,3.3),Vector3(-7.0,0,3.2),"gate-stairs"],
		[Vector3(.6,.12,3.3),Vector3(3.3,0,.5),"gate-forge"],
		[Vector3(2.9,.12,.3),Vector3(2.9,0,-4.4),"store"],
		[Vector3(3.2,.12,-.3),Vector3(-4.0,0,-.3),"armour"],
		[Vector3(-4.0,.12,-.6),Vector3(-4.0,0,-4.7),"tools"],
		[Vector3(1.6,.12,3.2),Vector3(6.2,0,3.4),"polish"],
		[Vector3(-5.45,3.32,-3.3),Vector3(7.0,0,-3.3),"journeymen"],
		[Vector3(-5.45,3.32,-3.2),Vector3(-5.45,0,3.4),"hall"],
		[Vector3(-5.4,3.32,3.35),Vector3(6.6,0,3.35),"family"],
		[Vector3(11.6,.12,8.2),Vector3(11.6,0,4.2),"yard"],
	]
	shots = [
		[Vector3(3.6,.12,3.3),"forge"],
		[Vector3(-1.4,.12,-4.6),"tools"],
		[Vector3(.8,3.32,3.35),"family"],
		[Vector3(1.4,3.32,-3.3),"journeymen"],
		[Vector3(12.0,.12,3.9),"yard"],
	]

## Fire burns by day as well, so it stays out of the lamp list.
func fire(parent: Node3D, pos: Vector3, energy: float, reach: float) -> void:
	var node := OmniLight3D.new()
	parent.add_child(node)
	node.position = pos
	node.light_color = Color("#ff7a2c")
	node.light_energy = energy
	node.omni_range = reach

func furnish() -> void:
	var shop: Node3D = record.levels[0]
	for body in [
		# Partitions.
		[Vector3(-5.41,1,-2.2),Vector3(1.38,2,.2)],
		[Vector3(-.57,1.27,-2.2),Vector3(5.45,2.55,.2)],
		[Vector3(5.85,1,-2.2),Vector3(4.5,2,.2)],
		[Vector3(.62,1,-4.2),Vector3(.2,2,3.9)],
		# Show armour, mail bench, swords, counter.
		[Vector3(-.57,1.1,-1.45),Vector3(5.3,2.2,1.0)],
		[Vector3(-2.95,.47,1.1),Vector3(2.7,.95,1.0)],
		[Vector3(-5.78,1,.05),Vector3(.55,2,3.15)],
		[Vector3(-4.1,.5,4.75),Vector3(3.1,1,.86)],
		[Vector3(-7.75,.9,5.2),Vector3(.45,1.8,1.6)],
		[Vector3(-6.35,.42,5.75),Vector3(1.1,.85,.7)],
		# Grindstone, polishing bench, forge.
		[Vector3(3.1,.7,4.75),Vector3(1.9,1.4,.85)],
		[Vector3(7.5,.6,4.65),Vector3(1.0,1.2,2.7)],
		[Vector3(5.55,.5,5.65),Vector3(.7,1,.7)],
		[Vector3(7.02,.8,-.1),Vector3(2.2,1.6,3.2)],
		[Vector3(7.3,.6,2.55),Vector3(.85,1.2,1.7)],
		[Vector3(4.6,.55,-.35),Vector3(.85,1.1,.8)],
		[Vector3(4.75,.7,1.35),Vector3(.8,1.4,.8)],
		[Vector3(5.5,.45,-1.6),Vector3(.7,.9,.7)],
		[Vector3(1.95,1.3,5.75),Vector3(.3,2.6,.3)],
		# Tool room.
		[Vector3(-5.0,1.05,-5.95),Vector3(3.0,2.1,.3)],
		[Vector3(-2.05,.9,-5.85),Vector3(2.4,1.8,.5)],
		[Vector3(-1.25,.47,-3.15),Vector3(2.3,.95,.95)],
		[Vector3(-7.35,.42,-5.72),Vector3(1.2,.85,.7)],
		[Vector3(-7.4,.5,-4.4),Vector3(.7,1,.7)],
		# Metal and leather store.
		[Vector3(5.35,.75,-5.75),Vector3(3.4,1.5,.8)],
		[Vector3(7.72,.9,-3.9),Vector3(.6,1.8,2.2)],
		[Vector3(1.6,.45,-5.45),Vector3(1.5,.9,1.3)],
		[Vector3(5.6,.6,-2.75),Vector3(2.7,1.2,.5)],
		[Vector3(1.2,.4,-3.0),Vector3(.65,.8,.65)],
	]:
		solid(shop,body[0],body[1])
	fire(shop,Vector3(5.9,1.9,-.1),2.4,5.5)
	light(shop,Vector3(-4.3,2.1,-1.5),3.2,6.2)
	light(shop,Vector3(2.3,2.0,5.2),3.2,6.4)
	light(shop,Vector3(3.68,2.1,-1.7),2.8,5.6)
	light(shop,Vector3(-1.5,2.3,-3.9),2.6,5.2)

	var flats: Node3D = record.levels[1]
	for body in [
		[Vector3(-4.7,1,-5.1),Vector3(.2,2,2.1)],
		[Vector3(-4.7,1,0),Vector3(.2,2,5.2)],
		[Vector3(-4.7,1,5.15),Vector3(.2,2,2.0)],
		[Vector3(1.74,1,-1.2),Vector3(12.7,2,.2)],
		[Vector3(2.5,1,.74),Vector3(.2,2,3.7)],
		[Vector3(2.5,1,5.15),Vector3(.2,2,2.0)],
		[Vector3(7.6,1.1,-.1),Vector3(1.0,2.2,1.6)],
		[Vector3(-6.6,.25,5.85),Vector3(2.2,.5,.45)],
		[Vector3(-7.45,.42,-5.75),Vector3(1.1,.85,.7)],
		# Living room.
		[Vector3(-1.2,.47,1.35),Vector3(1.7,.95,1.05)],
		[Vector3(-3.4,1,-.62),Vector3(1.5,2,.95)],
		[Vector3(1.35,.9,-.88),Vector3(1.7,1.8,.45)],
		[Vector3(-1.45,.27,-.72),Vector3(1.5,.55,.55)],
		[Vector3(-.2,.47,5.45),Vector3(1.9,.95,.85)],
		[Vector3(-3.6,.4,5.2),Vector3(.8,.8,.6)],
		[Vector3(1.95,.5,5.6),Vector3(.7,1,.7)],
		# Bedroom.
		[Vector3(4.9,.35,.12),Vector3(1.85,.7,2.25)],
		[Vector3(3.65,.3,-.7),Vector3(.5,.6,.45)],
		[Vector3(6.15,.3,-.7),Vector3(.5,.6,.45)],
		[Vector3(7.45,.35,4.95),Vector3(1,.7,1.9)],
		[Vector3(5.6,.35,4.95),Vector3(1,.7,1.9)],
		[Vector3(3.1,1,5.45),Vector3(.65,2,1.25)],
		[Vector3(7.55,.42,1.55),Vector3(.7,.85,1.1)],
		# Journeymen.
		[Vector3(1.2,.35,-5.05),Vector3(1,.7,2)],
		[Vector3(3.6,.35,-5.05),Vector3(1,.7,2)],
		[Vector3(6.0,.35,-5.05),Vector3(1,.7,2)],
		[Vector3(2.38,.42,-5.75),Vector3(.9,.85,.7)],
		[Vector3(4.78,.42,-5.75),Vector3(.9,.85,.7)],
		[Vector3(7.18,.42,-5.75),Vector3(.9,.85,.7)],
		[Vector3(-1.9,.47,-5.0),Vector3(1.6,.95,1.0)],
		[Vector3(2.6,.9,-1.45),Vector3(2.8,1.8,.35)],
		[Vector3(5.35,1,-1.95),Vector3(.9,2,.7)],
		[Vector3(-2.6,.47,-1.62),Vector3(2.2,.95,.7)],
		[Vector3(7.7,.6,-2.6),Vector3(.3,1.2,1.4)],
	]:
		solid(flats,body[0],body[1])
	light(flats,Vector3(-5.12,2.1,0),2.6,5.6)
	light(flats,Vector3(-.9,2.2,2.3),3.0,6.0)
	light(flats,Vector3(5.2,2.2,2.6),3.0,6.0)
	light(flats,Vector3(.8,2.1,-3.2),3.2,6.8)

	var street: Node3D = record.shells[0]
	for s in [-1,1]:
		solid(street,Vector3(s*5.58,.7,6.87),Vector3(1.05,1.4,.45))
		solid(street,Vector3(s*7.75,.55,7.07),Vector3(.8,1.1,.8))
		light(street,Vector3(s*3.28,2.1,7.5),2.6,6.0)
	var yard: Node3D = record.root.get_node("Yard")
	for body in [
		[Vector3(9.8,.65,7.7),Vector3(1.7,1.3,.2)],
		[Vector3(14.7,.65,7.7),Vector3(4.2,1.3,.2)],
		[Vector3(16.8,.65,.72),Vector3(.2,1.3,14.0)],
		[Vector3(12.75,.65,-6.25),Vector3(8.1,1.3,.2)],
		[Vector3(10.6,1.5,7.7),Vector3(.24,3,.24)],
		[Vector3(12.6,1.5,7.7),Vector3(.24,3,.24)],
		[Vector3(11.75,1,-.35),Vector3(.8,2,.7)],
		[Vector3(14.15,1,-.2),Vector3(.8,2,.7)],
		[Vector3(14.9,1,-5.4),Vector3(1.6,2,.9)],
		[Vector3(16.3,.9,3.9),Vector3(.5,1.8,2.9)],
		[Vector3(9.2,.5,2.7),Vector3(.95,1,.95)],
		[Vector3(9.15,.4,3.75),Vector3(.7,.8,.7)],
		[Vector3(9.4,1,-3.7),Vector3(1.4,2,3.3)],
		[Vector3(10.9,.35,-4.6),Vector3(.8,.7,.8)],
		[Vector3(15.6,.3,6.6),Vector3(1.7,.6,.45)],
		[Vector3(13.3,.5,6.9),Vector3(.9,1,.9)],
		[Vector3(9.0,1.7,6.0),Vector3(.16,3.4,.16)],
		[Vector3(16.5,1.7,-3.2),Vector3(.16,3.4,.16)],
		[Vector3(-5.0,.4,-7.05),Vector3(1.7,.8,.4)],
		[Vector3(3.0,.4,-7.0),Vector3(.7,.8,.7)],
	]:
		solid(yard,body[0],body[1])
	light(yard,Vector3(11.6,2.1,7.3),2.8,7.0)
