extends "res://scripts/world/houses/quarter_house.gd"
## Dye house. Stone baths, a winch over the rinsing channel, a drying gallery and a garden of dye plants.

func _init() -> void:
	id = 18
	glb = "res://assets/models/world/dye_house.glb"
	overhang = 2.5
	overhang_floor = 1
	entry = 1.1
	orbit = 33.0
	focus_height = 5.0
	routes = [
		[Vector3(0,.13,4.2),Vector3(-7.07,.13,3.6),"door-stairs"],
		[Vector3(0,.13,4.2),Vector3(0,.13,-5.0),"door-back"],
		[Vector3(4.9,.13,4.2),Vector3(4.9,.13,-3.0),"baths"],
		[Vector3(0,.13,-4.0),Vector3(4.2,.13,-4.0),"boiler"],
		[Vector3(-7.07,3.33,-3.9),Vector3(1.2,3.33,-4.1),"drying"],
		[Vector3(-.6,3.33,0),Vector3(3.6,3.33,.3),"store"],
		[Vector3(-.6,3.33,5.0),Vector3(-.6,3.33,-5.0),"loft"],
		[Vector3(9.3,.13,8.0),Vector3(9.3,.13,-5.6),"yard"],
	]
	shots = [
		[Vector3(4.9,.13,0),"baths"],
		[Vector3(-1.6,.13,1.9),"scales"],
		[Vector3(-1.2,3.33,3.0),"samples"],
		[Vector3(4.2,3.33,1.2),"store"],
		[Vector3(9.6,.13,.9),"yard"],
	]

func furnish() -> void:
	var w: float = record.w
	var d: float = record.d
	var ground: Node3D = record.levels[0]
	for z in [4.65,1.6,-1.45]:
		solid(ground,Vector3(7.12,.42,z),Vector3(1.7,.84,2.6))
	solid(ground,Vector3(3.3,.28,.3),Vector3(1.2,.54,6.8))
	for z in [-1.45,2.3]:
		solid(ground,Vector3(3.3,1.1,z),Vector3(1.65,2.2,.55))
	solid(ground,Vector3(3.3,.7,5.4),Vector3(.55,1.4,1.0))
	solid(ground,Vector3(4.2,.9,-5.35),Vector3(2.8,1.8,1.75))
	solid(ground,Vector3(7.2,.5,-5.5),Vector3(1.6,1.0,1.2))
	solid(ground,Vector3(7.4,.3,-3.85),Vector3(1.3,.6,.95))
	solid(ground,Vector3(5.75,1.25,-3.35),Vector3(.3,2.5,.3))
	solid(ground,Vector3(-4.2,.95,-5.6),Vector3(2.9,1.9,1.2))
	solid(ground,Vector3(-3.55,.47,-.1),Vector3(2.9,.94,1.35))
	solid(ground,Vector3(-1.75,1.25,-1.1),Vector3(.3,2.5,.3))
	solid(ground,Vector3(-5,.6,5.8),Vector3(5.9,1.2,.75))
	solid(ground,Vector3(5,.45,5.75),Vector3(1.3,.9,.65))
	for p in [Vector3(-.1,2.06,-5.75),Vector3(5.38,1.94,-3.35),Vector3(-2.17,1.94,-1.1),Vector3(4.2,1.5,-3.9)]:
		light(ground,p,3.4,6.4)

	var upper: Node3D = record.levels[1]
	for s in [-1,1]:
		solid(upper,Vector3(2,1.1,s*3.85),Vector3(.24,2.2,4.9))
		solid(upper,Vector3(2.5,.95,s*3.95),Vector3(.75,1.9,2.8))
	solid(upper,Vector3(5.1,.95,-5.75),Vector3(3.1,1.9,.7))
	for z in [-5.2,-.75]:
		solid(upper,Vector3(-3.6,.47,z),Vector3(3.0,.94,1.45))
	for z in [-3.0,1.35]:
		solid(upper,Vector3(-3.6,.8,z),Vector3(3.0,1.6,.85))
	solid(upper,Vector3(-3.7,.47,4.55),Vector3(3.5,.94,1.4))
	for z in [-3.0,1.0,4.6]:
		solid(upper,Vector3(7.25,.6,z),Vector3(1.45,1.2,2.0))
	solid(upper,Vector3(4.95,.6,3.95),Vector3(1.35,1.2,1.65))
	solid(upper,Vector3(5,.47,-.6),Vector3(1.7,.94,.9))
	for p in [Vector3(1.55,1.25,-1.25),Vector3(2.45,1.25,1.25),Vector3(-1.45,1.25,5.75)]:
		solid(upper,p,Vector3(.28,2.5,.28))
	for p in [Vector3(1.17,1.94,-1.25),Vector3(2.83,1.94,1.25),Vector3(-1.83,1.94,5.75)]:
		light(upper,p,3.4,6.6)

	# Posts of the drying gallery, the chimney breast and street furniture.
	var shell: Node3D = record.shells[0]
	for s in [-1,1]:
		for x in [2.5,5.4,8.2]:
			solid(shell,Vector3(s*x,1.5,d+1.35),Vector3(.3,3.0,.3))
		solid(shell,Vector3(s*3.9,.35,d+.72),Vector3(1.8,.7,.55))
		solid(shell,Vector3(s*7.75,.45,d+2.05),Vector3(.85,.9,.85))
	for s in [-1,1]:
		light(shell,Vector3(s*2.5,2.1,d+1.82),2.6,5.2)
	solid(shell,Vector3(4.2,1.6,-d-.36),Vector3(2.2,3.2,.78))

	var yard: Node3D = record.root.get_node("Yard")
	for x in [11.85,15.45]:
		for z in [5.0,2.3]:
			solid(yard,Vector3(x,.35,z),Vector3(3.4,.7,1.75))
	for z in [-.3,-2.5,-4.7]:
		solid(yard,Vector3(13.55,1.4,z),Vector3(6.4,2.8,.3))
	solid(yard,Vector3(13.65,.6,d-.1),Vector3(7.2,1.2,.2))
	solid(yard,Vector3(17.2,.6,0),Vector3(.2,1.2,2*d))
	solid(yard,Vector3(-4.2,1,-d-.7),Vector3(2.9,2.0,1.1))
	solid(yard,Vector3(0,.35,-8.25),Vector3(2.5,.7,1.4))
	solid(yard,Vector3(6.9,.5,-7.05),Vector3(1.8,1.0,.8))
