extends "res://scripts/world/houses/quarter_house.gd"
## Pottery with a wheel room, a tool store and a store of fired ware. Two flats above, kilns in the yard.

func _init() -> void:
	id = 24
	glb = "res://assets/models/world/pottery.glb"
	orbit = 32.0
	focus_height = 5.0
	entry = 1.55
	overhang = 1.5
	overhang_floor = 1
	routes = [
		[Vector3(0,.12,3.2),Vector3(-7.0,0,3.2),"gate-stairs"],
		[Vector3(1.4,.12,2.55),Vector3(7.2,0,2.55),"wheels"],
		[Vector3(-1.1,.12,3.4),Vector3(-1.2,0,-4.4),"gate-tools"],
		[Vector3(1.45,.12,-.6),Vector3(1.45,0,-4.6),"shop-store"],
		[Vector3(1.6,.12,-4.95),Vector3(6.9,0,-4.95),"store-racks"],
		[Vector3(-1.2,.12,-3.9),Vector3(-6.4,0,-3.9),"tools"],
		[Vector3(-6.0,3.32,3.1),Vector3(6.2,0,3.0),"master"],
		[Vector3(-6.0,3.32,-3.4),Vector3(7.4,0,-3.4),"painters"],
		[Vector3(-5.35,3.32,-3.4),Vector3(-5.35,0,3.2),"hall"],
		[Vector3(-.2,.12,-7.6),Vector3(-.2,0,-15.0),"yard"],
		[Vector3(-4.6,.12,-8.0),Vector3(3.2,0,-8.0),"yard-house"],
	]
	shots = [
		[Vector3(-1.3,.12,.6),"clay"],
		[Vector3(4.9,.12,2.5),"wheels"],
		[Vector3(-3.0,.12,-3.9),"tools"],
		[Vector3(4.6,.12,-4.95),"store"],
		[Vector3(.4,3.32,3.0),"master"],
		[Vector3(5.9,3.32,3.2),"bedroom"],
		[Vector3(-1.5,3.32,-3.2),"painters"],
		[Vector3(-.2,.12,-9.8),"yard"],
		[Vector3(-.4,.12,-14.6),"kilns"],
	]

func furnish() -> void:
	var shop: Node3D = record.levels[0]
	for body in [
		[Vector3(-4.02,1,-2),Vector3(4.15,2,.2)],
		[Vector3(.15,1,-2),Vector3(1.2,2,.2)],
		[Vector3(5.2,1,-2),Vector3(6,2,.2)],
		[Vector3(.15,1,-4.1),Vector3(.2,2,4.2)],
		# Wheel room.
		[Vector3(2.75,.45,4.35),Vector3(1.35,.9,1.6)],
		[Vector3(4.9,.45,4.35),Vector3(1.35,.9,1.6)],
		[Vector3(7.05,.45,4.35),Vector3(1.35,.9,1.6)],
		[Vector3(-2.6,.45,1.0),Vector3(1.35,.9,1.6)],
		[Vector3(4.95,.45,6.0),Vector3(5.9,.9,.45)],
		[Vector3(-4.1,.45,6.0),Vector3(3.3,.9,.45)],
		[Vector3(-2.05,.5,5.9),Vector3(.7,1,.6)],
		[Vector3(-7.45,.5,5.5),Vector3(1.3,1,1.1)],
		[Vector3(-4.9,.45,1.35),Vector3(1.6,.9,1.6)],
		[Vector3(-5.15,.5,-.95),Vector3(1.75,1,1.45)],
		[Vector3(-3.15,.45,-1.4),Vector3(2.05,.9,.9)],
		[Vector3(-7.2,.6,-1.3),Vector3(1.7,1.2,1.1)],
		[Vector3(4.9,.45,.75),Vector3(3.2,.9,1.15)],
		[Vector3(4.2,.32,-.25),Vector3(.6,.64,.6)],
		[Vector3(5.8,.32,-.25),Vector3(.6,.64,.6)],
		[Vector3(7.98,.8,.55),Vector3(.5,1.6,2.65)],
		[Vector3(4.97,.9,-1.62),Vector3(5.2,1.8,.5)],
		[Vector3(1.55,1.25,.35),Vector3(.2,2.5,.2)],
		[Vector3(-3.75,1.25,2.45),Vector3(.2,2.5,.2)],
		# Tools and pigments.
		[Vector3(-3.0,.45,-5.8),Vector3(2.9,.9,.75)],
		[Vector3(-5.5,.4,-5.35),Vector3(1.1,.8,1.1)],
		[Vector3(-7.4,.45,-5.9),Vector3(1.5,.9,.7)],
		[Vector3(-7.8,.45,-4.65),Vector3(.7,.9,1.5)],
		[Vector3(-7.98,.8,-3.1),Vector3(.45,1.6,1.35)],
		[Vector3(-.18,.8,-4.2),Vector3(.45,1.6,1.75)],
		[Vector3(-5.7,.25,-2.55),Vector3(.9,.5,.45)],
		# Fired ware.
		[Vector3(5.45,.75,-5.92),Vector3(5.15,1.5,.55)],
		[Vector3(3.65,.4,-3.75),Vector3(1.4,.8,1)],
		[Vector3(5.55,.4,-3.7),Vector3(1.5,.8,1.1)],
		[Vector3(4.6,.35,-2.6),Vector3(1.55,.7,.75)],
		[Vector3(7.75,.55,-3.5),Vector3(.95,1.1,2.6)],
		[Vector3(.85,.45,-5.55),Vector3(1,.9,.8)],
	]:
		solid(shop,body[0],body[1])
	light(shop,Vector3(-2.4,2.2,2.2),3.0,6.2)
	light(shop,Vector3(3.8,2.2,2.2),3.2,6.6)
	light(shop,Vector3(-3.4,2.1,-3.8),2.8,5.6)
	light(shop,Vector3(4.4,2.1,-3.7),2.8,5.8)

	var flats: Node3D = record.levels[1]
	for body in [
		[Vector3(-4.5,1,-5.12),Vector3(.2,2,2.25)],
		[Vector3(-4.5,1,-.15),Vector3(.2,2,5.2)],
		[Vector3(-4.5,1,5.0),Vector3(.2,2,2.5)],
		[Vector3(1.9,1,.3),Vector3(12.6,2,.2)],
		[Vector3(3.1,1,1.35),Vector3(.2,2,1.9)],
		[Vector3(3.1,1,4.95),Vector3(.2,2,2.6)],
		[Vector3(1.2,1,-5.2),Vector3(.2,2,2.1)],
		[Vector3(1.2,1,-1.3),Vector3(.2,2,3)],
		[Vector3(-6.4,.25,5.85),Vector3(2.6,.5,.5)],
		[Vector3(-7.9,.4,4.95),Vector3(.5,.8,.5)],
		[Vector3(-7.0,.7,-5.92),Vector3(2.25,1.4,.5)],
		[Vector3(-5.05,.4,-5.85),Vector3(.5,.8,.5)],
		# Master's family.
		[Vector3(1.75,1,.85),Vector3(1.65,2,.95)],
		[Vector3(-1.4,.45,.75),Vector3(2.8,.9,.7)],
		[Vector3(-4.12,.9,1.55),Vector3(.45,1.8,1.45)],
		[Vector3(-1,.45,4.85),Vector3(1.75,.9,1.75)],
		[Vector3(.05,.45,5.26),Vector3(.55,.9,.55)],
		[Vector3(-1.41,.45,5.82),Vector3(.55,.9,.55)],
		[Vector3(-2.05,.45,4.44),Vector3(.55,.9,.55)],
		[Vector3(-.55,.45,3.88),Vector3(.55,.9,.5)],
		[Vector3(2.55,.5,5.75),Vector3(.65,1,.65)],
		[Vector3(-3.75,.35,5.75),Vector3(1.15,.7,.65)],
		[Vector3(7.05,.35,1.6),Vector3(2.15,.7,1.65)],
		[Vector3(4,1,.72),Vector3(1.3,2,.65)],
		[Vector3(5.35,.35,.72),Vector3(1,.7,.65)],
		[Vector3(7.95,.3,2.85),Vector3(.5,.6,.5)],
		[Vector3(7.6,.35,4.95),Vector3(1,.7,1.95)],
		[Vector3(3.85,.35,5.05),Vector3(1,.7,1.9)],
		[Vector3(5.75,.42,5.9),Vector3(1.8,.84,.48)],
		# Tile painters.
		[Vector3(-1.55,.45,-.62),Vector3(2.7,.9,1.25)],
		[Vector3(-2.3,.32,-1.75),Vector3(.6,.64,.6)],
		[Vector3(-1.0,.32,-1.8),Vector3(.6,.64,.6)],
		[Vector3(.35,1,-.35),Vector3(1.25,2,.95)],
		[Vector3(-3.45,.45,-5.85),Vector3(1.9,.9,.7)],
		[Vector3(-1,.45,-5.2),Vector3(1.5,.9,.95)],
		[Vector3(-1.95,.45,-5.2),Vector3(.5,.9,.5)],
		[Vector3(-.02,.45,-5.2),Vector3(.5,.9,.5)],
		[Vector3(-4.12,.85,-.95),Vector3(.45,1.7,1.65)],
		[Vector3(2.4,.35,-5.08),Vector3(1,.7,2.05)],
		[Vector3(4.9,.35,-5.08),Vector3(1,.7,2.05)],
		[Vector3(7.4,.35,-5.08),Vector3(1,.7,2.05)],
		[Vector3(3.65,.3,-5.85),Vector3(.55,.6,.5)],
		[Vector3(6.15,.3,-5.85),Vector3(.55,.6,.5)],
		[Vector3(2.35,1,-.15),Vector3(1.3,2,.65)],
		[Vector3(4.75,.35,-.12),Vector3(2.7,.7,.65)],
		[Vector3(7.4,.45,-.15),Vector3(1.2,.9,.6)],
	]:
		solid(flats,body[0],body[1])
	light(flats,Vector3(-.8,2.1,2.7),3.0,6.0)
	light(flats,Vector3(5.6,2.1,3.2),3.0,6.0)
	light(flats,Vector3(-1.5,2.1,-3.0),3.0,6.0)
	light(flats,Vector3(4.9,2.1,-2.8),3.0,6.0)

	var street: Node3D = record.shells[0]
	for s in [-1,1]:
		light(street,Vector3(s*2.0,2.1,7.5),2.4,5.5)
	var yard: Node3D = record.root.get_node("Yard")
	for body in [
		[Vector3(-7.9,.6,7.2),Vector3(1.1,1.2,1.0)],
		[Vector3(7.9,.6,7.2),Vector3(1.1,1.2,1.0)],
		[Vector3(4.75,.5,7.37),Vector3(2.9,1,1.0)],
		[Vector3(-5.3,.35,7.2),Vector3(2.7,.7,.5)],
		[Vector3(2.6,3,-12.4),Vector3(3.6,6,3.6)],
		[Vector3(2.6,1,-12.4),Vector3(1.8,2,5.6)],
		[Vector3(-3.2,1.2,-12.3),Vector3(2.9,2.4,2.9)],
		[Vector3(-2.8,.7,-14.0),Vector3(1.5,1.4,.8)],
		[Vector3(7.3,1.2,-12.4),Vector3(2.8,2.4,2.8)],
		[Vector3(-7.6,1.2,-10.6),Vector3(3.0,2.4,5.6)],
		[Vector3(7.15,.25,-9.0),Vector3(3.0,.5,2.5)],
		[Vector3(4.7,.45,-8.45),Vector3(1.9,.9,1.2)],
		[Vector3(-6.9,.55,-15.1),Vector3(3.9,1.1,.9)],
		[Vector3(4.9,.4,-15.35),Vector3(1.8,.8,.9)],
		[Vector3(7.0,.7,-14.1),Vector3(1.5,1.4,.8)],
		[Vector3(-5.4,.3,-9.0),Vector3(.65,.6,.65)],
		[Vector3(8.35,.3,-15.1),Vector3(1.6,.6,1.3)],
		[Vector3(5.25,.4,-10.75),Vector3(.8,.8,2.3)],
		[Vector3(-6.2,.5,-7.05),Vector3(1.5,1,.75)],
		[Vector3(2.62,.5,-7.0),Vector3(1.8,1,.9)],
		[Vector3(-.75,1.4,-9.6),Vector3(.2,2.8,.2)],
		[Vector3(-5.2,.6,-15.9),Vector3(8,1.2,.15)],
		[Vector3(5.05,.6,-15.9),Vector3(8.3,1.2,.15)],
	]:
		solid(yard,body[0],body[1])
	light(yard,Vector3(2.6,1.1,-9.6),3.2,6.5)
	light(yard,Vector3(-1.6,1.0,-14.9),3.0,6.0)
