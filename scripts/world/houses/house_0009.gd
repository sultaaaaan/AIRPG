extends "res://scripts/world/houses/quarter_house.gd"
## Wheelwrights and coopers: one open shop with a tool room and a timber store.

func _init() -> void:
	id = 9
	glb = "res://assets/models/world/wheelwrights.glb"
	entry = 1.55
	orbit = 25.0
	focus_height = 3.4
	routes = [
		[Vector3(0,.12,4.2),Vector3(0,0,-.2),"gate-cart"],
		[Vector3(0,.12,2.6),Vector3(-6.9,0,2.55),"coopers"],
		[Vector3(-2.8,.12,2.4),Vector3(-2.75,0,-3.85),"west aisle"],
		[Vector3(-2.8,.12,-.5),Vector3(-6.4,0,-.5),"steam box"],
		[Vector3(-2.4,.12,-3.85),Vector3(-6.7,0,-3.85),"tool room"],
		[Vector3(.3,.12,2.4),Vector3(7.0,0,2.3),"wheel racks"],
		[Vector3(3.3,.12,2.2),Vector3(3.2,0,-3.85),"east aisle"],
		[Vector3(3.0,.12,-3.85),Vector3(6.3,0,-3.85),"store"],
		[Vector3(6.3,.12,-4.4),Vector3(6.3,0,-.4),"spokes"],
		[Vector3(-12,.2,8.2),Vector3(-12,0,.6),"yard passage"],
		[Vector3(-12,.2,.6),Vector3(-16.4,0,.4),"yard to the west"],
	]
	shots = [
		[Vector3(-4.6,.12,2.55),"coopers"],
		[Vector3(4.6,.12,2.5),"wheels"],
		[Vector3(-5.0,.12,-3.8),"tools"],
		[Vector3(5.8,.12,-3.6),"store"],
		[Vector3(-11.6,.2,1.6),"yard"],
	]

func furnish() -> void:
	var shop: Node3D = record.levels[0]
	for body in [
		# Partitions of the tool room and the store.
		[Vector3(-5.8,1,-2.05),Vector3(4.8,2,.2)],
		[Vector3(-3.4,1,-5.4),Vector3(.2,2,1.6)],
		[Vector3(-3.4,1,-2.55),Vector3(.2,2,1.1)],
		[Vector3(4.4,1,-5.4),Vector3(.2,2,1.6)],
		[Vector3(4.4,1,-1.18),Vector3(.2,2,3.85)],
		[Vector3(6.3,1,.7),Vector3(3.8,2,.2)],
		[Vector3(-2.1,1.5,1.55),Vector3(.28,3,.28)],
		[Vector3(2.1,1.5,1.55),Vector3(.28,3,.28)],
		# Cart on trestles.
		[Vector3(.2,.75,-2.15),Vector3(4.2,1.5,2.1)],
		# Boiler, steam box and rim bender.
		[Vector3(-7.4,1.5,-1.6),Vector3(1.1,3,1)],
		[Vector3(-5.1,.7,-1.6),Vector3(2.7,1.4,.65)],
		[Vector3(-5.1,.5,.82),Vector3(2.8,1,1.36)],
		# Coopers.
		[Vector3(-3.15,.5,4.75),Vector3(1.2,1,1.2)],
		[Vector3(-4.75,.5,4.95),Vector3(1.1,1,1.1)],
		[Vector3(-6.2,.5,4.85),Vector3(.95,1,.95)],
		[Vector3(-7.4,.7,5.45),Vector3(1.4,1.4,.9)],
		[Vector3(-5.7,.4,3.6),Vector3(1.6,.8,.5)],
		[Vector3(-7.85,.7,2.75),Vector3(.5,1.4,1.9)],
		[Vector3(-2.0,.25,5.0),Vector3(.45,.5,1.4)],
		# Wheelwrights.
		[Vector3(3.85,.22,4.25),Vector3(2.2,.44,2.2)],
		[Vector3(2.35,.25,5.55),Vector3(.45,.5,.9)],
		[Vector3(6.55,.45,4.5),Vector3(1.4,.9,1.4)],
		[Vector3(5.35,.35,5.65),Vector3(.65,.7,.65)],
		[Vector3(6.3,.7,1.08),Vector3(3.5,1.4,.55)],
		[Vector3(7.98,1,4.2),Vector3(.4,2,3.9)],
		[Vector3(-1.25,.47,-5.65),Vector3(3.3,.95,.9)],
		[Vector3(2.55,.47,-5.65),Vector3(2.6,.95,.9)],
		[Vector3(3.85,.6,-5.0),Vector3(.7,1.2,.6)],
		# Tool room.
		[Vector3(-7.75,.55,-4.3),Vector3(.75,1.1,3.4)],
		[Vector3(-5.55,.55,-5.0),Vector3(1.0,1.1,.7)],
		[Vector3(-4.1,.45,-5.55),Vector3(1,.9,.7)],
		[Vector3(-6.1,.6,-2.42),Vector3(2.6,1.2,.45)],
		# Store.
		[Vector3(7.72,.75,-2.5),Vector3(.8,1.5,5.3)],
		[Vector3(4.98,.5,-1.15),Vector3(.8,1,3.4)],
		[Vector3(5.05,.4,-5.6),Vector3(1,.8,.9)],
		[Vector3(6.35,.4,-5.6),Vector3(.75,.8,.75)],
		[Vector3(6.3,.3,.28),Vector3(1.3,.6,.55)],
	]:
		solid(shop,body[0],body[1])
	light(shop,Vector3(-2.6,2.1,2.3),3.2,6.4)
	light(shop,Vector3(2.8,2.1,2.3),3.2,6.4)
	light(shop,Vector3(-4.2,2.1,-4.2),2.8,5.6)
	light(shop,Vector3(4.9,2.1,-4.0),2.8,5.6)

	var street: Node3D = record.shells[0]
	for s in [-1,1]:
		light(street,Vector3(s*1.95,2.1,7.3),2.4,5.5)
		for x in [4.8,7.12]:
			solid(street,Vector3(s*x,.4,6.95),Vector3(1.8,.8,.7))
	var yard: Node3D = record.root.get_node("Yard")
	for body in [
		[Vector3(-13.1,1.5,-2.9),Vector3(4.5,3,2.2)],
		[Vector3(-14.3,.25,3.4),Vector3(2.7,.5,2.7)],
		[Vector3(-15.95,.35,5.3),Vector3(.75,.7,.75)],
		[Vector3(-10.1,.9,5.75),Vector3(2.4,1.8,1.05)],
		[Vector3(-14.7,.75,-5.05),Vector3(3.3,1.5,2)],
		[Vector3(-9.5,.5,-4.55),Vector3(1.3,1,1.9)],
		[Vector3(-9.5,.5,-2.55),Vector3(1.3,1,1.9)],
		[Vector3(-9.6,.5,1.15),Vector3(.9,1,1.6)],
		[Vector3(-16.2,1.4,1.6),Vector3(.3,2.8,.3)],
		[Vector3(-15.1,.6,7.6),Vector3(3.4,1.2,.2)],
		[Vector3(-9.6,.6,7.6),Vector3(1.9,1.2,.2)],
		[Vector3(-16.8,.6,5.4),Vector3(.2,1.2,4.4)],
		[Vector3(-16.8,.6,-3.6),Vector3(.2,1.2,5.2)],
		[Vector3(-12.65,.6,-6.25),Vector3(8,1.2,.2)],
		[Vector3(-13.4,1.2,7.6),Vector3(.35,2.4,.35)],
		[Vector3(-10.6,1.2,7.6),Vector3(.35,2.4,.35)],
	]:
		solid(yard,body[0],body[1])
	light(yard,Vector3(-14.3,1.0,3.4),2.6,5.5)
	light(yard,Vector3(-15.7,2.1,1.6),2.2,5.5)
