extends RefCounted
## Shared frame for the detailed quarter houses that follow the first four.
## Each house script extends this file, sets the values in _init() and overrides furnish().
## Local axes: X right, Y up, Z towards the entrance. The origin is the centre of the floor.
const H := 3.2
var id := 0
var glb := ""
## Half width of the entrance opening.
var entry := .79
## Camera distance and target height of the F4 view.
var orbit := 31.2
var focus_height := 4.0
## Depth of a porch or gallery over the pavement and the storey section it belongs to.
var overhang := 0.0
var overhang_floor := 0
## Walk checks: [start, end, label]. Both points on the same floor, straight free path.
var routes: Array = []
## Extra pictures from the game camera: [hero position, label].
var shots: Array = []
var map: Node3D
var record: Dictionary

## Solid box. The visible mesh is dropped when the GLB section is mounted.
func solid(parent: Node3D, pos: Vector3, size: Vector3) -> Node3D:
	return map.block(parent,pos,size,Color("#a2683f"))

func light(parent: Node3D, pos: Vector3, energy := 3.4, reach := 5.8) -> void:
	var node := OmniLight3D.new()
	parent.add_child(node)
	node.position = pos
	node.light_color = Color("#ffbd74")
	node.light_energy = energy
	node.omni_range = reach
	map.lamps.append(node)

func build(owner_map: Node3D, row: Dictionary) -> void:
	map = owner_map
	record = row
	var w: float = row.w
	var d: float = row.d
	var count: int = row.levels.size()
	for j in count:
		var shell: Node3D = row.shells[j]
		for s in [-1,1]:
			solid(shell,Vector3(s*(w-.14),1.6,0),Vector3(.28,3.2,2*d))
			if j==0:
				solid(shell,Vector3(s*(w+entry)*.5,1.6,d-.14),Vector3(w-entry,3.2,.28))
		solid(shell,Vector3(0,1.6,-d+.14),Vector3(2*w,3.2,.28))
		if j:
			solid(shell,Vector3(0,1.6,d-.14),Vector3(2*w,3.2,.28))
		else:
			solid(shell,Vector3(0,2.85,d-.14),Vector3(2*entry,.7,.28))
		stairs(row.levels[j],j,w,d,count)
	var rise := minf(4.4,d*.6)
	var pitch := atan2(rise,d)
	solid(row.roof,Vector3(0,-.09,0),Vector3(w*2,.18,d*2))
	for s in [-1,1]:
		solid(row.roof,Vector3(0,rise*.5-.06,s*d*.5),Vector3(2*w,.16,d/cos(pitch))).rotation.x = s*pitch
	furnish()

## The flight runs along the left wall and climbs from Z +2.4 to Z -2.4.
func stairs(level: Node3D, j: int, w: float, d: float, count: int) -> void:
	var sx := -w+1.33
	if j>0:
		solid(level,Vector3(1.1,-.1,0),Vector3(2*w-2.2,.2,2*d))
		for s in [-1,1]:
			solid(level,Vector3(sx-.23,-.1,s*(d+2.4)*.5),Vector3(2.2,.2,d-2.4))
	if j<count-1:
		solid(level,Vector3(sx,1.52,0),Vector3(1.76,.15,5.8)).rotation.x = atan2(3.2,4.8)
	elif j:
		solid(level,Vector3(sx+.86,.49,0),Vector3(.11,.98,4.8))

## Furniture, partitions, yard bodies and lights.
func furnish() -> void:
	pass
