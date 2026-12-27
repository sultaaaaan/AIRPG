extends "res://scripts/world/houses/quarter_house.gd"
## Carpenter's workshop with a tool store and a board store. Two flats above.

func _init() -> void:
	id = 8
	glb = "res://assets/models/world/carpentry.glb"
	overhang = 2.5
	overhang_floor = 0
	entry = 1.55
	orbit = 32.0
	focus_height = 5.0
	routes = [
		[Vector3(0,.12,4.2),Vector3(-7.0,0,3.4),"gate-stairs"],
		[Vector3(0,.12,4.2),Vector3(-.85,0,-3.3),"gate-tools"],
		[Vector3(-.85,.12,-3.2),Vector3(-6.8,0,-3.2),"tools-landing"],
		[Vector3(2.0,.12,0),Vector3(2.0,0,-4.2),"shop-boards"],
		[Vector3(-1.5,.12,.2),Vector3(7.2,0,.2),"lathe"],
		[Vector3(-4.05,.12,3.2),Vector3(-4.05,0,-1.2),"benches"],
		[Vector3(-6.9,3.32,-3.5),Vector3(7.0,0,-3.5),"journeymen"],
		[Vector3(-5.35,3.32,-3.3),Vector3(-5.35,0,3.3),"hall"],
		[Vector3(-5.35,3.32,3.1),Vector3(6.6,0,3.1),"family"],
	]
	shots = [
		[Vector3(-4.0,.12,.6),"tools"],
		[Vector3(2.0,.12,-3.2),"stores"],
		[Vector3(1.0,3.32,3.1),"family"],
		[Vector3(1.6,3.32,-3.5),"journeymen"],
	]

func furnish() -> void:
	var shop: Node3D = record.levels[0]
	for wall in [
		[Vector3(-3.6,1,-1.8),Vector3(4,2,.2)],
		[Vector3(-5.78,1.15,.33),Vector3(.2,2.3,4.05)],
		[Vector3(.55,1,-1.8),Vector3(1.3,2,.2)],
		[Vector3(5.45,1,-1.8),Vector3(5.3,2,.2)],
		[Vector3(.6,1,-4),Vector3(.2,2,4.3)],
		[Vector3(-5.12,.47,.33),Vector3(.86,.95,3.3)],
		[Vector3(-2.95,.47,.4),Vector3(.95,.95,2.5)],
		[Vector3(3.6,.42,2.4),Vector3(2.2,.84,1.9)],
		[Vector3(5.8,.65,-1.05),Vector3(2.8,1.3,.7)],
		[Vector3(6.7,.4,2.4),Vector3(.9,.8,1.15)],
		[Vector3(7.35,.65,5.35),Vector3(.95,1.3,1.25)],
		[Vector3(3.6,.47,5.55),Vector3(2,.95,.8)],
		[Vector3(5.6,.5,5.65),Vector3(.7,1,.7)],
		[Vector3(1.95,1.25,4.4),Vector3(.3,2.5,.3)],
		[Vector3(-7.68,1,5.4),Vector3(.8,2,1.4)],
		[Vector3(-5.2,.5,5.75),Vector3(2.0,1,.55)],
		[Vector3(-3.1,.4,5.65),Vector3(.9,.8,.9)],
		[Vector3(-3.15,.9,-5.85),Vector3(2.2,1.8,.5)],
		[Vector3(-5.3,.75,-5.05),Vector3(.6,1.5,2.2)],
		[Vector3(-.4,.35,-5.8),Vector3(1.1,.7,.5)],
		[Vector3(-2.6,.55,-4.2),Vector3(1.1,1.1,.7)],
		[Vector3(-7.2,.45,-5.7),Vector3(1.4,.9,.75)],
		[Vector3(5.45,.95,-5.45),Vector3(4.8,1.9,1.2)],
		[Vector3(4.95,.4,-3.3),Vector3(2.9,.8,.85)],
		[Vector3(7.85,.95,-3.3),Vector3(.4,1.9,2.2)],
		[Vector3(1.4,.35,-5.5),Vector3(1.2,.7,1.2)],
		[Vector3(-7.12,.5,-1.5),Vector3(1.0,.95,1.4)],
	]:
		solid(shop,wall[0],wall[1])
	light(shop,Vector3(-1.7,2.2,-.7),3.2,6.4)
	light(shop,Vector3(2.5,2.1,4.1),3.2,6.4)
	light(shop,Vector3(5,2.1,-2.6),2.8,5.6)
	light(shop,Vector3(-.3,2.1,-2.7),2.6,5.6)

	var flats: Node3D = record.levels[1]
	for body in [
		[Vector3(-4.5,1,-5.17),Vector3(.2,2,1.95)],
		[Vector3(-4.5,1,-.1),Vector3(.2,2,5.4)],
		[Vector3(-4.5,1,5.07),Vector3(.2,2,2.15)],
		[Vector3(1.84,1,0),Vector3(12.5,2,.2)],
		[Vector3(-6.2,.25,5.7),Vector3(3.4,.5,.5)],
		[Vector3(-6.9,.4,-5.75),Vector3(1.3,.8,.65)],
		# Family of the master.
		[Vector3(3.2,1,1.14),Vector3(.2,2,2.1)],
		[Vector3(3.2,1,5.02),Vector3(.2,2,2.25)],
		[Vector3(2.35,1,.65),Vector3(1.25,2,.95)],
		[Vector3(-2.6,.47,.5),Vector3(2.6,.95,.8)],
		[Vector3(-4.1,.95,1.72),Vector3(.65,1.9,1.6)],
		[Vector3(.2,.3,.5),Vector3(1.2,.6,.6)],
		[Vector3(-.7,.47,5.0),Vector3(2.3,.95,1)],
		[Vector3(-.7,.25,5.88),Vector3(2.2,.5,.35)],
		[Vector3(-.67,.5,4.15),Vector3(2.0,1,.5)],
		[Vector3(-4.15,1,5.45),Vector3(.5,2,.65)],
		[Vector3(2.3,.75,5.8),Vector3(1.3,1.5,.45)],
		[Vector3(6.5,.4,1.25),Vector3(1.8,.8,2.15)],
		[Vector3(4.1,.4,.55),Vector3(1.2,.8,.65)],
		[Vector3(7.35,.4,4.9),Vector3(1,.8,1.95)],
		[Vector3(4.45,.4,5.55),Vector3(1.85,.8,.95)],
		[Vector3(6.1,.4,4.3),Vector3(.7,.8,.7)],
		# Journeymen.
		[Vector3(2.6,1,-5.2),Vector3(.2,2,1.9)],
		[Vector3(2.6,1,-1.42),Vector3(.2,2,2.65)],
		[Vector3(-3.7,.5,-5.55),Vector3(1.1,1,.9)],
		[Vector3(-.9,.5,-5.45),Vector3(2.3,1,1.05)],
		[Vector3(1.6,.8,-5.8),Vector3(1.5,1.6,.45)],
		[Vector3(-1,.4,-1.75),Vector3(1.3,.8,1.3)],
		[Vector3(4,.4,-5.05),Vector3(1,.8,2)],
		[Vector3(6,.4,-5.05),Vector3(1,.8,2)],
		[Vector3(7.55,.4,-5.7),Vector3(.95,.8,.65)],
		[Vector3(5.9,.6,-1.35),Vector3(3.6,1.2,.95)],
		[Vector3(7.4,.35,-2.7),Vector3(.8,.7,.55)],
	]:
		solid(flats,body[0],body[1])
	light(flats,Vector3(-1,2.1,.9),3.0,6.0)
	light(flats,Vector3(4.1,2.1,2.1),3.0,6.0)
	light(flats,Vector3(3.5,2.1,-1.9),3.0,6.0)
	light(flats,Vector3(-.6,2.1,-3.0),3.0,6.0)

	var street: Node3D = record.shells[0]
	for s in [-1,1]:
		solid(street,Vector3(s*2.25,1.4,8.0),Vector3(.34,2.8,.34))
		light(street,Vector3(s*2.62,2.1,8.4),2.4,5.5)
	var yard: Node3D = record.root.get_node("Yard")
	for body in [
		[Vector3(-6,.42,7.3),Vector3(3.9,.84,1)],
		[Vector3(-3.35,.42,7.45),Vector3(1.4,.84,.7)],
		[Vector3(4.15,.5,7.4),Vector3(2.2,1,.6)],
		[Vector3(6.15,.6,8.8),Vector3(3.7,1.2,1)],
		[Vector3(5.7,1,-8.7),Vector3(4.2,2,1.6)],
		[Vector3(-5.6,.7,-8.8),Vector3(4,1.4,2.2)],
		[Vector3(10.5,.5,-.4),Vector3(1.2,1,7.9)],
		[Vector3(-9.05,.4,-2.4),Vector3(.7,.8,3)],
		[Vector3(-2.2,.5,-7.25),Vector3(.8,1,.8)],
		[Vector3(0,.35,-9),Vector3(.7,.7,.7)],
	]:
		solid(yard,body[0],body[1])
