extends "res://scripts/world/houses/quarter_house.gd"

func _init() -> void:
	id = 2
	glb = "res://assets/models/world/smithy.glb"
	entry = 1.55
	orbit = 30.0
	focus_height = 3.6
	routes = [
		[Vector3(0,.12,4.6),Vector3(-.6,.12,-3.2),"gate-forge"],
		[Vector3(3.2,.12,.6),Vector3(-5.0,.12,.75),"hall"],
		[Vector3(-3.2,.12,2.9),Vector3(-6.4,.12,2.9),"tool-room"],
		[Vector3(3.6,.12,3.4),Vector3(6.4,.12,3.4),"iron-store"],
		[Vector3(4.6,.12,.7),Vector3(4.6,.12,-4.6),"bench-coal"],
		[Vector3(9.15,.12,6.6),Vector3(9.15,.12,-5.2),"yard"],
	]
	shots = [
		[Vector3(-.6,.12,-2.9),"forge"],
		[Vector3(-5.4,.12,2.9),"tools"],
		[Vector3(5.6,.12,3.3),"store"],
		[Vector3(11.8,.12,1.2),"yard"],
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
	var hall: Node3D = record.levels[0]
	var shell: Node3D = record.shells[0]
	var yard: Node3D = record.root.get_node("Yard")
	for body in [
		# Hearth, bellows, chimney side tools.
		[Vector3(-1.2,.8,-5.0),Vector3(3.7,1.6,2.5)],
		[Vector3(-4.5,.8,-5.05),Vector3(2.7,1.6,2.1)],
		[Vector3(-4.7,.9,-2.75),Vector3(.5,1.8,1.9)],
		[Vector3(1.15,.5,-4.75),Vector3(.9,1.0,.9)],
		[Vector3(2.8,.6,-5.2),Vector3(1.6,1.2,1.0)],
		[Vector3(3.1,1,-6.05),Vector3(2.2,2,.4)],
		# Anvils.
		[Vector3(-2.75,.55,-1.45),Vector3(1.1,1.1,.8)],
		[Vector3(1.55,.55,-1.5),Vector3(1.1,1.1,.8)],
		# Coal, bench.
		[Vector3(6.75,.5,-5.35),Vector3(2.8,1,1.8)],
		[Vector3(7.5,.5,-1.35),Vector3(1.1,1,4.6)],
		[Vector3(6.2,.5,-3.15),Vector3(.55,1,.55)],
		[Vector3(6.35,.33,-.55),Vector3(.6,.66,.6)],
		# Finished goods.
		[Vector3(-7.85,1,-.75),Vector3(.7,2,3.2)],
		[Vector3(-7.95,1,-4.2),Vector3(.6,2,3.6)],
		[Vector3(-6.1,1,.45),Vector3(.65,2,.6)],
		# Tool room.
		[Vector3(-6.35,1.1,1.6),Vector3(4.0,2.2,.18)],
		[Vector3(-4.35,1.1,5.05),Vector3(.18,2.2,2.6)],
		[Vector3(-3.85,1,3.9),Vector3(1.05,2,.2)],
		[Vector3(-7.85,1,4.05),Vector3(.7,2,3.9)],
		[Vector3(-5.5,.5,5.55),Vector3(1.5,1,.95)],
		# Iron store.
		[Vector3(6.4,.8,1.6),Vector3(4.0,1.6,.18)],
		[Vector3(7.75,1,4.15),Vector3(.95,2,4.0)],
		[Vector3(5.55,.35,5.55),Vector3(1.0,.7,1.1)],
		[Vector3(5.2,.7,2.1),Vector3(.5,1.4,.8)],
		[Vector3(-3.15,.5,5.45),Vector3(1.6,1,.9)],
		[Vector3(3.25,.5,4.85),Vector3(1.1,1,2.0)],
		[Vector3(3.1,.9,2.2),Vector3(.3,1.8,1.3)],
		[Vector3(5.2,1.3,-4.3),Vector3(.2,2.6,.2)],
	]:
		solid(hall,body[0],body[1])
	for s in [-1,1]:
		solid(shell,Vector3(s*2.12,1.4,7.07),Vector3(.95,2.8,1.24))
	solid(shell,Vector3(-1.2,1.6,-7.1),Vector3(3.1,3.2,1.35))
	solid(shell,Vector3(-5.5,.55,7.3),Vector3(.85,1.1,.85))
	solid(shell,Vector3(5.5,.6,7.27),Vector3(.9,1.2,.9))
	solid(shell,Vector3(7.0,.7,7.1),Vector3(1.7,1.4,.45))
	solid(shell,Vector3(-7.0,.8,7.07),Vector3(2.1,1.6,.45))
	for body in [
		[Vector3(17.05,.45,-.35),Vector3(.45,.9,12)],
		[Vector3(12.9,.45,-6.47),Vector3(8.5,.9,.45)],
		[Vector3(13.35,1.3,-5.82),Vector3(6.1,2.6,.25)],
		[Vector3(10.45,1.4,-2.75),Vector3(.3,2.8,.3)],
		[Vector3(13.35,1.4,-2.75),Vector3(.3,2.8,.3)],
		[Vector3(16.25,1.4,-2.75),Vector3(.3,2.8,.3)],
		[Vector3(14.88,.85,-4.55),Vector3(2.5,1.7,.2)],
		[Vector3(14.88,.85,-3.35),Vector3(2.5,1.7,.2)],
		[Vector3(11.1,.5,-3.5),Vector3(.8,1,.7)],
		[Vector3(12.4,.35,-3.3),Vector3(.7,.7,.5)],
		[Vector3(12.9,.6,-1.25),Vector3(4.9,1.2,.2)],
		[Vector3(13.2,.4,-.2),Vector3(3.2,.8,.9)],
		[Vector3(10.7,.8,2.6),Vector3(1.9,1.6,.9)],
		[Vector3(13.35,.25,2.85),Vector3(2.2,.5,2.2)],
		[Vector3(15.75,.6,1.2),Vector3(2.0,1.2,2.3)],
		[Vector3(15.9,.7,4.15),Vector3(1.2,1.4,2.8)],
		[Vector3(14.55,.4,5.0),Vector3(.8,.8,.8)],
		[Vector3(10,1.4,5.35),Vector3(.2,2.8,.2)],
		[Vector3(11.5,.5,5.6),Vector3(.8,1,.8)],
		[Vector3(-6.6,.5,-7.1),Vector3(3.1,1,.75)],
		[Vector3(1.85,.5,-7.2),Vector3(1.8,1,.85)],
		[Vector3(5.4,.25,-7.4),Vector3(2.5,.5,1.1)],
	]:
		solid(yard,body[0],body[1])
	fire(hall,Vector3(-1.2,1.9,-3.7),2.6,6.5)
	fire(yard,Vector3(13.35,.9,2.85),1.6,3.2)
	light(hall,Vector3(-3.8,2.2,1.6))
	light(hall,Vector3(3.95,2.2,1.6))
	light(hall,Vector3(5.2,2.2,-3.6))
	light(hall,Vector3(-6.2,2.3,3.9),2.4,4.5)
	fire(shell,Vector3(0,2.3,8.9),.9,6.0)
	light(shell,Vector3(0,2.6,9.3),2.6,8.0)
	# Hot bar on the great anvil and the glow of the smoke vent. The roof node starts at 3.2 m.
	light(record.roof,Vector3(.4,3.4,8.6),3.2,5.0)
	light(record.roof,Vector3(3.1,4.4,2.6),3.0,4.6)
	for i in [-2,-1]:
		map.lamps[i].light_color = Color("#ff7a2c")
	light(yard,Vector3(10.55,2.1,5.5),3.0,7.5)
