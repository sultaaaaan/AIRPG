extends "res://scripts/world/houses/quarter_house.gd"
## Crockery shop with a pantry below and two flats above.

func _init() -> void:
	id = 13
	glb = "res://assets/models/world/crockery_shop.glb"
	entry = 1.2
	orbit = 32.0
	focus_height = 6.4
	routes = [
		[Vector3(0,.12,3.2),Vector3(-5.27,0,3.2),"door to stairs"],
		[Vector3(0,.12,3.2),Vector3(-.7,0,-3.6),"door to pantry"],
		[Vector3(-.7,.12,-3.6),Vector3(4.7,0,-3.6),"pantry"],
		[Vector3(1.5,.12,1.55),Vector3(5.4,0,1.4),"along the counter"],
		[Vector3(5.45,.12,1.0),Vector3(5.3,0,-.75),"behind the counter"],
		[Vector3(-3.6,3.32,-3.15),Vector3(-3.6,0,3.17),"family hall"],
		[Vector3(-3.6,3.32,0),Vector3(4.2,0,0),"family kitchen"],
		[Vector3(4.2,3.32,0),Vector3(4.5,0,-3.4),"family hearth"],
		[Vector3(.45,3.32,0),Vector3(.3,0,2.5),"family bedrooms"],
		[Vector3(-3.6,6.52,-3.15),Vector3(-3.6,0,2.9),"painter landing"],
		[Vector3(-3.6,6.52,2.9),Vector3(4.6,0,3.1),"painter bench"],
		[Vector3(4.4,6.52,2.8),Vector3(2.6,0,-3.3),"painter stove"],
	]
	shots = [
		[Vector3(1.6,.12,1.5),"counter"],
		[Vector3(2.6,.12,-3.6),"pantry"],
		[Vector3(3.6,3.32,-1.2),"family"],
		[Vector3(1.4,6.52,2.8),"painter"],
	]

func furnish() -> void:
	# Shop and pantry.
	var g: Node3D = record.levels[0]
	for s in [-1,1]:
		solid(g,Vector3(s*4.1,.55,4.86),Vector3(4.0,1.1,.62))
	solid(g,Vector3(-2.45,.75,.1),Vector3(.96,1.5,2.8))
	solid(g,Vector3(3.0,.5,.4),Vector3(3.56,1.0,.76))
	solid(g,Vector3(3.3,.85,-2.12),Vector3(6.3,1.7,1.08))
	solid(g,Vector3(6.05,.9,3.05),Vector3(.48,1.8,2.7))
	solid(g,Vector3(3.65,.45,2.75),Vector3(1.3,.9,1.3))
	solid(g,Vector3(2.58,.6,-4.78),Vector3(4.2,1.2,.8))
	solid(g,Vector3(5.85,1.1,-3.55),Vector3(.95,2.2,1.6))
	solid(g,Vector3(-3.6,.6,-4.72),Vector3(2.4,1.2,.82))
	solid(g,Vector3(-5.75,.6,-4.72),Vector3(.95,1.2,.8))
	solid(g,Vector3(5.95,.5,1.25),Vector3(.7,1.0,.7))
	for s in [-1,1]:
		solid(g,Vector3(s*1.62,.5,4.75),Vector3(.7,1.0,.7))
	light(g,Vector3(.32,2.3,-1.7))
	light(g,Vector3(3.9,2.6,2.6))
	light(g,Vector3(-3.6,2.6,3.0),2.6)
	light(g,Vector3(3.2,2.5,-3.8),2.8)
	# Family flat.
	var f: Node3D = record.levels[1]
	solid(f,Vector3(-4.41,.49,0),Vector3(.11,.98,4.8))
	for s in [-1,1]:
		solid(f,Vector3(-2.82,1.05,s*2.975),Vector3(.2,2.1,4.45))
	solid(f,Vector3(5.85,1.1,-3.55),Vector3(.95,2.2,1.6))
	solid(f,Vector3(3.1,.45,-4.9),Vector3(3.7,.9,.68))
	solid(f,Vector3(-2.5,.85,-3.6),Vector3(.46,1.7,2.4))
	solid(f,Vector3(.9,.45,-2.35),Vector3(2.0,.9,1.1))
	solid(f,Vector3(-1.55,.65,1.35),Vector3(2.4,1.3,.2))
	solid(f,Vector3(3.75,.65,1.35),Vector3(5.2,1.3,.2))
	solid(f,Vector3(1.32,.65,4.2),Vector3(.2,1.3,2.0))
	solid(f,Vector3(-2.12,.4,4.1),Vector3(1.0,.8,2.05))
	solid(f,Vector3(.72,.4,4.1),Vector3(1.0,.8,2.05))
	solid(f,Vector3(-.7,.35,4.85),Vector3(1.0,.7,.5))
	solid(f,Vector3(3.6,.4,4.05),Vector3(1.8,.8,2.15))
	solid(f,Vector3(6.0,.95,3.3),Vector3(.62,1.9,1.6))
	solid(f,Vector3(-4.2,.35,4.9),Vector3(1.06,.7,.6))
	solid(f,Vector3(-5.9,.5,4.75),Vector3(.75,1.0,.75))
	solid(f,Vector3(-4.1,.35,-4.88),Vector3(1.26,.7,.6))
	light(f,Vector3(-2.4,2.3,-.85))
	light(f,Vector3(1.3,2.3,1.75))
	light(f,Vector3(4.6,1.2,-3.5),3.0)
	light(f,Vector3(4.0,2.6,3.4),2.4)
	# Painter's flat.
	var p: Node3D = record.levels[2]
	solid(p,Vector3(-2.82,1.05,-3.4),Vector3(.2,2.1,3.6))
	solid(p,Vector3(-5.7,.4,4.02),Vector3(1.05,.8,2.1))
	solid(p,Vector3(-4.35,.35,4.9),Vector3(1.06,.7,.6))
	solid(p,Vector3(1.0,.45,4.72),Vector3(4.2,.9,.82))
	solid(p,Vector3(4.1,.45,4.6),Vector3(.7,.9,.7))
	solid(p,Vector3(6.03,.95,3.45),Vector3(.5,1.9,3.0))
	solid(p,Vector3(.6,.45,.55),Vector3(1.15,.9,1.15))
	solid(p,Vector3(5.85,1.1,-3.55),Vector3(.95,2.2,1.6))
	solid(p,Vector3(3.1,.4,-4.62),Vector3(2.15,.8,1.1))
	solid(p,Vector3(4.55,.5,-1.0),Vector3(.8,1.0,.8))
	solid(p,Vector3(6.0,.35,-1.35),Vector3(.6,.7,1.06))
	solid(p,Vector3(5.98,.45,.85),Vector3(.68,.9,1.6))
	solid(p,Vector3(-1.95,.4,-4.1),Vector3(1.25,.8,2.15))
	solid(p,Vector3(.17,.65,-2.67),Vector3(1.95,1.3,.3))
	solid(p,Vector3(.6,.45,-4.9),Vector3(2.5,.9,.6))
	solid(p,Vector3(-5.9,.5,-4.75),Vector3(.75,1.0,.75))
	solid(p,Vector3(-4.47,.3,-4.8),Vector3(1.6,.6,.72))
	light(p,Vector3(-2.4,2.3,-1.7))
	light(p,Vector3(3.35,2.3,4.55))
	light(p,Vector3(4.6,1.4,-3.0),3.0)
	light(p,Vector3(.6,2.7,.8),2.4)
	# Street stands and jars.
	var e: Node3D = record.shells[0]
	for s in [-1,1]:
		solid(e,Vector3(s*4.42,.4,6.2),Vector3(2.75,.8,.9))
		solid(e,Vector3(s*6.75,.55,6.35),Vector3(1.0,1.1,1.0))
		solid(e,Vector3(s*2.42,.4,6.12),Vector3(.6,.8,.6))
		light(e,Vector3(s*1.42,2.2,6.4),2.6,5.0)
	# Trade yard.
	var y: Node3D = record.root.get_node("Yard")
	solid(y,Vector3(-4.3,.6,-6.28),Vector3(4.8,1.2,1.1))
	solid(y,Vector3(2.28,.6,-6.27),Vector3(2.1,1.2,.85))
	solid(y,Vector3(-1.95,.35,-7.55),Vector3(1.05,.7,.85))
	solid(y,Vector3(4.95,.6,-7.15),Vector3(2.4,1.2,1.5))
	for s in [-1,1]:
		solid(y,Vector3(s*4.97,.5,-8.42),Vector3(3.95,1.0,.16))
		solid(y,Vector3(s*6.9,.5,-7.25),Vector3(.16,1.0,2.4))
	solid(y,Vector3(-1.55,1.4,-6.1),Vector3(.18,2.8,.18))
