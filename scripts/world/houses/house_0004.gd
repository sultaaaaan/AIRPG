extends "res://scripts/world/houses/quarter_house.gd"
## Tenement: hall, shared kitchen and parlour below, four flats with 17 sleepers above.

func _init() -> void:
	id = 4
	glb = "res://assets/models/world/flats_house.glb"
	orbit = 37.0
	focus_height = 7.8
	overhang = .95
	overhang_floor = 1
	routes = [
		[Vector3(0,.12,3.2),Vector3(-5.27,0,3.2),"door to stairs"],
		[Vector3(-1.0,.12,3.2),Vector3(-1.0,0,-1.45),"hall to kitchen"],
		[Vector3(-1.0,.12,-1.45),Vector3(5.3,0,-1.45),"kitchen range"],
		[Vector3(0,.12,2.95),Vector3(3.6,0,2.95),"hall to parlour"],
		[Vector3(-3.6,3.32,-3.15),Vector3(-3.6,0,3.17),"second storey passage"],
		[Vector3(-3.6,3.32,1.6),Vector3(4.9,0,1.6),"family flat"],
		[Vector3(-3.6,3.32,-1.6),Vector3(5.2,0,-1.6),"fisher flat"],
		[Vector3(-3.6,6.52,-3.15),Vector3(-3.6,0,3.17),"third storey passage"],
		[Vector3(-3.6,6.52,1.6),Vector3(5.6,0,1.6),"musicians flat"],
		[Vector3(-3.6,6.52,-1.6),Vector3(5.0,0,-1.6),"herbalist flat"],
		[Vector3(0,.12,-7.4),Vector3(0,0,-13.4),"yard path"],
		[Vector3(7.95,.12,6.6),Vector3(7.95,0,-5.0),"side passage"],
	]
	shots = [
		[Vector3(2.6,.12,-1.45),"kitchen"],
		[Vector3(3.3,.12,2.9),"parlour"],
		[Vector3(2.6,3.32,1.6),"family"],
		[Vector3(2.6,3.32,-1.6),"fisher"],
		[Vector3(2.6,6.52,1.6),"music"],
		[Vector3(2.6,6.52,-1.6),"herbs"],
		[Vector3(0,.12,-9.4),"yard"],
		[Vector3(-.6,.12,3.0),"hall"],
		[Vector3(-3.6,3.32,0),"passage"],
		[Vector3(0,.12,6.0),"door"],
		[Vector3(7.95,.12,0),"side"],
	]

func bodies(parent: Node3D, list: Array) -> void:
	for body in list:
		solid(parent,body[0],body[1])

func furnish() -> void:
	var g: Node3D = record.levels[0]
	bodies(g,[
		[Vector3(-2.98,1.05,0),Vector3(2.45,2.1,.2)],
		[Vector3(3.1,1.05,0),Vector3(6.7,2.1,.2)],
		[Vector3(1.45,.75,1.15),Vector3(.2,1.5,2.1)],
		[Vector3(1.45,.75,4.5),Vector3(.2,1.5,1.5)],
		# Hall.
		[Vector3(1.1,.27,1.35),Vector3(.4,.54,1.4)],
		[Vector3(-2.35,.35,5.05),Vector3(2.2,.7,.42)],
		[Vector3(1.05,.4,4.85),Vector3(.55,.8,.55)],
		[Vector3(-5.6,.5,4.75),Vector3(1.3,1,.9)],
		# Kitchen.
		[Vector3(.6,.45,-2.95),Vector3(4.9,.9,2.05)],
		[Vector3(1.6,.45,-4.92),Vector3(5.7,.9,.66)],
		[Vector3(4.4,1.1,-.52),Vector3(1.7,2.2,.86)],
		[Vector3(1.85,.87,-.38),Vector3(2.8,1.74,.56)],
		[Vector3(5.97,.35,-.45),Vector3(.7,.7,.7)],
		[Vector3(6.0,.45,-1.5),Vector3(.7,.9,.7)],
		[Vector3(6.0,.42,-3.95),Vector3(.8,.84,2.3)],
		[Vector3(-6.18,.6,-4.0),Vector3(.5,1.2,2.0)],
		[Vector3(-4.78,.37,-4.85),Vector3(2.1,.75,.62)],
		[Vector3(-5.45,.4,-1.25),Vector3(1.7,.8,1.4)],
		# Parlour.
		[Vector3(4.4,1.1,.52),Vector3(1.7,2.2,.86)],
		[Vector3(2.4,1,.3),Vector3(1.6,2,.44)],
		[Vector3(5.97,.5,1.9),Vector3(.8,1,1.9)],
		[Vector3(4.35,.5,4.3),Vector3(2.2,1,.8)],
		[Vector3(2.45,.35,4.65),Vector3(.72,.7,.72)],
		[Vector3(5.95,.35,4.75),Vector3(.8,.7,.6)],
	])
	light(g,Vector3(-2.05,2.1,.5),3.0,6.0)
	light(g,Vector3(1.45,2.1,2.6),2.8,6.0)
	light(g,Vector3(-.25,2.1,-.7),3.0,6.4)
	light(g,Vector3(4.4,1.3,-1.3),3.0,5.6)

	for j in [1,2]:
		var f: Node3D = record.levels[j]
		bodies(f,[
			[Vector3(1.85,1.05,0),Vector3(9.2,2.1,.2)],
			[Vector3(-2.82,.75,0),Vector3(.2,1.5,1.9)],
			[Vector3(-2.82,.75,3.72),Vector3(.2,1.5,2.95)],
			[Vector3(-2.82,.75,-3.72),Vector3(.2,1.5,2.95)],
			[Vector3(4.4,1.05,.48),Vector3(1.4,2.1,.8)],
			[Vector3(4.4,1.05,-.48),Vector3(1.4,2.1,.8)],
			[Vector3(-2.1,.9,4.1),Vector3(1.05,1.8,2.1)],
			[Vector3(-2.1,.9,-4.1),Vector3(1.05,1.8,2.1)],
		])
		light(f,Vector3(-3.2,2.1,0),2.6,5.6)

	var a: Node3D = record.levels[1]
	bodies(a,[
		[Vector3(-4.41,.49,0),Vector3(.11,.98,4.8)],
		[Vector3(-4.0,.27,4.88),Vector3(1.7,.54,.42)],
		[Vector3(-5.95,.45,4.7),Vector3(.65,.9,.65)],
		[Vector3(-4.2,.35,-4.88),Vector3(1.36,.7,.6)],
		[Vector3(-5.75,.45,-4.7),Vector3(1.1,.9,.75)],
		# Family.
		[Vector3(-1.55,.95,.38),Vector3(1.5,1.9,.6)],
		[Vector3(.05,.6,.3),Vector3(1.5,1.2,.44)],
		[Vector3(2.2,.45,.4),Vector3(2.65,.9,.66)],
		[Vector3(.15,.45,3.25),Vector3(1.4,.9,1.4)],
		[Vector3(0,.42,4.85),Vector3(2.7,.85,.75)],
		[Vector3(1.75,.62,4.25),Vector3(.2,1.25,1.9)],
		[Vector3(2.85,.4,4.12),Vector3(1.75,.8,2.1)],
		[Vector3(5.15,.35,3.2),Vector3(.8,.7,.6)],
		[Vector3(5.85,.35,4.85),Vector3(1,.7,.6)],
		[Vector3(4.35,.3,4.9),Vector3(.55,.6,.5)],
		[Vector3(6.0,.5,.95),Vector3(.75,1,.75)],
		# Fisher.
		[Vector3(-.8,.33,-.42),Vector3(2.5,.66,.56)],
		[Vector3(2.2,.45,-.4),Vector3(2.45,.9,.66)],
		[Vector3(.35,.45,-3.5),Vector3(1.9,.9,1.1)],
		[Vector3(3.1,.35,-3.85),Vector3(1.6,.7,2.5)],
		[Vector3(5.95,.62,-3.9),Vector3(.6,1.25,2.2)],
		[Vector3(4.75,.3,-4.6),Vector3(.7,.6,.7)],
		[Vector3(6.05,.35,-.8),Vector3(.65,.7,.9)],
	])
	light(a,Vector3(3.4,2.2,2.4),3.6,7.0)
	light(a,Vector3(1.4,2.2,-2.4),3.6,7.0)
	light(a,Vector3(-.4,2.2,2.6),3.0,6.0)

	var b: Node3D = record.levels[2]
	bodies(b,[
		[Vector3(-3.95,.5,4.75),Vector3(1.75,1,.75)],
		[Vector3(-5.9,.45,4.65),Vector3(.72,.9,.72)],
		[Vector3(-4.1,.55,-5.0),Vector3(1.8,1.1,.42)],
		[Vector3(-5.5,.3,-4.65),Vector3(1.4,.6,.8)],
		# Musicians.
		[Vector3(-1.45,.85,.3),Vector3(1.6,1.7,.44)],
		[Vector3(.55,.46,.38),Vector3(1.8,.92,.58)],
		[Vector3(2.55,.45,.4),Vector3(1.75,.9,.66)],
		[Vector3(-.45,.4,4.12),Vector3(1.05,.8,2.1)],
		[Vector3(.8,.45,2.95),Vector3(.9,.9,.9)],
		[Vector3(2.75,.5,3.95),Vector3(2.1,1,1.0)],
		[Vector3(4.35,.9,4.6),Vector3(.95,1.8,.6)],
		[Vector3(5.55,.8,3.05),Vector3(.5,1.6,.7)],
		[Vector3(5.6,.35,4.7),Vector3(1.4,.7,.85)],
		[Vector3(5.9,.25,.4),Vector3(.7,.5,.55)],
		# Herbalist.
		[Vector3(-1.0,.72,-.38),Vector3(2.7,1.44,.56)],
		[Vector3(2.1,.45,-.4),Vector3(2.45,.9,.66)],
		[Vector3(.5,.45,-3.45),Vector3(2.2,.9,1.05)],
		[Vector3(2.75,.4,-4.12),Vector3(1.1,.8,2.1)],
		[Vector3(4.55,.4,-4.12),Vector3(1.1,.8,2.1)],
		[Vector3(3.65,.3,-4.9),Vector3(.55,.6,.5)],
		[Vector3(6.1,.45,-3.88),Vector3(.5,.9,2.6)],
		[Vector3(5.85,.33,-.55),Vector3(.56,.66,.56)],
		[Vector3(5.9,.5,-1.75),Vector3(.8,1,.8)],
	])
	light(b,Vector3(3.5,2.2,2.4),3.6,7.0)
	light(b,Vector3(2.6,2.2,-2.4),3.6,7.0)
	light(b,Vector3(-.6,2.2,2.6),3.0,6.0)

	var street: Node3D = record.shells[0]
	light(street,Vector3(1.95,2.1,6.5),2.4,5.5)
	bodies(street,[
		[Vector3(-4.4,.5,6.0),Vector3(2.1,1,.5)],
		[Vector3(-6.2,.5,6.05),Vector3(.9,1,.9)],
		[Vector3(6.2,.5,6.0),Vector3(.9,1,.9)],
		[Vector3(2.05,.35,5.95),Vector3(.5,.7,.5)],
		[Vector3(-2.35,.35,5.98),Vector3(.5,.7,.5)],
		[Vector3(-7.75,.35,6.4),Vector3(1.1,.7,.8)],
	])

	var yard: Node3D = record.root.get_node("Yard")
	light(yard,Vector3(1.75,2.0,-8.3),2.4,6.0)
	bodies(yard,[
		[Vector3(7.0,.25,2.6),Vector3(.62,.5,4.2)],
		[Vector3(7.0,.25,-2.6),Vector3(.62,.5,4.2)],
		[Vector3(-7.0,.25,2.6),Vector3(.62,.5,4.2)],
		[Vector3(-7.0,.25,-2.6),Vector3(.62,.5,4.2)],
		[Vector3(-4.95,1,-6.05),Vector3(2.9,2,1.0)],
		[Vector3(4.95,.5,-6.05),Vector3(2.2,1,.5)],
		[Vector3(7.9,.5,-5.9),Vector3(.8,1,.8)],
		[Vector3(1.55,.4,-6.05),Vector3(.7,.8,.7)],
		[Vector3(-1.55,.4,-6.05),Vector3(.7,.8,.7)],
		[Vector3(1.75,1.4,-7.7),Vector3(.2,2.8,.2)],
		[Vector3(1.9,1.5,-13.3),Vector3(.24,3,.24)],
		[Vector3(-7.6,1.2,-8.85),Vector3(.2,2.4,.2)],
		[Vector3(-2.2,1.2,-8.85),Vector3(.2,2.4,.2)],
		[Vector3(-5.0,.25,-8.85),Vector3(.8,.5,.8)],
		[Vector3(-6.7,.2,-12.0),Vector3(2.0,.4,2.7)],
		[Vector3(-4.1,.2,-12.0),Vector3(2.0,.4,2.7)],
		[Vector3(3.62,1.2,-9.4),Vector3(.25,2.4,1.4)],
		[Vector3(6.98,1.2,-9.4),Vector3(.25,2.4,1.4)],
		[Vector3(3.55,.17,-12.0),Vector3(2.1,.34,2.0)],
		[Vector3(7.1,1.2,-12.3),Vector3(.6,2.4,.6)],
	])
	for s in [-1,1]:
		solid(yard,Vector3(s*5.0,.55,-13.75),Vector3(7.2,1.1,.16))
		solid(yard,Vector3(s*8.55,.55,-11.35),Vector3(.16,1.1,4.7))
