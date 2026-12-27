extends Node3D
## Survey units are 3 m. World X/Z is centred around the cathedral bridge.
const ORIGIN := Vector3(1200, 0, 1026)
const STEP := 6
const MAP_SIZE := Vector2i(401, 241)
const BASE_Z := 432
const BRICK := Color("#b38264")
const STONE := Color("#ceae86")
const TILE := Color("#8c4435")
const OAK := Color("#724630")
const BONE := Color("#efe0bc")
const GOLD := Color("#efbd61")
var data: Dictionary
var path := PackedVector3Array()
var materials := {}
var cube := BoxMesh.new()
var shop := Node3D.new()
var shutter: StaticBody3D
var door_open := false
var arena := Node3D.new()
var basement: Node3D
var actors: Array[Node3D] = []
var floors: Array[Node3D] = []
var roofs: Array[Node3D] = []
var surface := MeshInstance3D.new()
var sky := Node3D.new()
var bones := Node3D.new()
var road_batches := {}

class Sea extends WaterVolume:
	func _ready() -> void:
		add_to_group(&"water")
	func _process(_delta: float) -> void:
		pass
	func contains_point(point: Vector3) -> bool:
		var p := point + ORIGIN
		return point.y <= 0 and point.y >= -10 and get_parent().wet(p.x, p.z)
	func surface_y() -> float:
		return 0.0

static func river(z: float) -> float:
	if z < 966:
		return 1248 - (z - 762) * 19 / 68
	if z < 1149:
		return 1191 + (z - 966) * 15 / 61
	if z < 1383:
		return 1236 - (z - 1149) * 11 / 78
	return 1203 + (z - 1383) * 5 / 94

static func wet(x: float, z: float) -> bool:
	return absf(x - river(z)) < 38 or z > 1650 or (z > 1366 and (
		absf(z - 1389) < 19 or absf(x - 855) < 19 or absf(x - 1665) < 19 or x < 195 or x > 2220))

static func elevation(x: float, z: float) -> float:
	var west := clampf((1150 - x) / 880, 0, 1) * 38.0
	var east := clampf((x - 1260) / 600, 0, 1) * 18.0
	return 5.0 + maxf(west,east) * smoothstep(0, 520, 1260 - z)

func at(x: float, z: float, dy := 0.0) -> Vector3:
	return Vector3(x, elevation(x,z) + dy, z) - ORIGIN

func point(a: Array, dy := 0.0) -> Vector3:
	return at(a[0]*3,a[1]*3,dy)

func material(c: Color) -> StandardMaterial3D:
	if not materials.has(c):
		var mat := StandardMaterial3D.new()
		mat.albedo_color = c
		mat.roughness = 0.95
		materials[c] = mat
	return materials[c]

func block(parent: Node3D, pos: Vector3, size: Vector3, color: Color, solid := true, yaw := 0.0) -> Node3D:
	var body := StaticBody3D.new() if solid else Node3D.new()
	parent.add_child(body)
	body.position = pos
	body.rotation.y = yaw
	var vis := MeshInstance3D.new()
	vis.mesh = cube
	vis.scale = size
	vis.material_override = material(color)
	body.add_child(vis)
	if solid:
		var col := CollisionShape3D.new()
		var shape := BoxShape3D.new()
		shape.size = size
		col.shape = shape
		body.add_child(col)
	return body

func batch(a: Vector3, b: Vector3, width: float, c: Color, depth := 0.055) -> void:
	if a.distance_squared_to(b) < 0.001:
		return
	var tr := Transform3D(Basis.looking_at((b-a).normalized()).scaled_local(Vector3(width,depth,a.distance_to(b)+0.02)),(a+b)*0.5)
	if not road_batches.has(c):
		road_batches[c] = []
	road_batches[c].append(tr)

func finish_batches() -> void:
	for color: Color in road_batches:
		var inst := MultiMeshInstance3D.new()
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = cube
		mm.instance_count = road_batches[color].size()
		for i in mm.instance_count:
			mm.set_instance_transform(i,road_batches[color][i])
		inst.multimesh = mm
		inst.material_override = material(color)
		inst.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(inst)
	road_batches.clear()

## Cells of the ground this many metres wide, override it to follow the land more closely.
func ground_step(_x: float, _z: float) -> int:
	return STEP

## Longest straight piece of a road.
func road_step(_from: Vector3, _to: Vector3) -> float:
	return 14.0

func terrain() -> void:
	var verts := PackedVector3Array()
	var indices := PackedInt32Array()
	var normals := PackedVector3Array()
	var colors := PackedColorArray()
	var fine := PackedVector2Array()
	for j in MAP_SIZE.y:
		for i in MAP_SIZE.x:
			var x := float(i*STEP)
			var z := float(BASE_Z+j*STEP)
			var pos := at(x,z)
			if wet(x,z):
				pos.y = -5
			verts.append(pos)
			normals.append(Vector3.UP)
			colors.append(Color("#55795e") if pos.y > 0 else Color("#554947"))
			if i*j != 0:
				var k := j*MAP_SIZE.x+i
				var n := MAP_SIZE.x
				if ground_step(x-STEP*.5,z-STEP*.5)==STEP:
					indices.append_array(PackedInt32Array([k-n-1,k-n,k,k-n-1,k,k-1]))
				else:
					fine.append(Vector2(x-STEP,z-STEP))
	for corner in fine:
		var side := ground_step(corner.x+STEP*.5,corner.y+STEP*.5)
		var n := STEP/side+1
		var first := verts.size()
		for j in n:
			for i in n:
				verts.append(at(corner.x+i*side,corner.y+j*side))
				normals.append(Vector3.UP)
				colors.append(Color("#55795e"))
				if i*j != 0:
					var k := first+j*n+i
					indices.append_array(PackedInt32Array([k-n-1,k-n,k,k-n-1,k,k-1]))
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_INDEX] = indices
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_COLOR] = colors
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	surface.mesh = mesh
	surface.material_override = mat
	add_child(surface)
	surface.create_trimesh_collision()
	var sea := Sea.new()
	add_child(sea)
	var water := block(self,Vector3(0,-0.06,90),Vector3(2400,.1,1440),Color("#347786"),false)
	water.name = "Water"
	for b in data.bridges:
		var a := point(b[0])
		var end := point(b[1])
		var length := a.distance_to(end)
		var dir := (end-a).normalized()
		var size := Vector3(11,.8,length+1)
		var deck := block(self,(a+end)*.5-Vector3.UP*.39,size,Color("#a57b50"))
		deck.basis = Basis.looking_at(dir)
		for side in [-1,1]:
			block(deck,Vector3(5.2*side,.77,0),Vector3(.35,.82,length),STONE)
	for key in ["primary","secondary","small","alleys","steps","paths"]:
		var width: float = {"primary":10,"secondary":6,"small":4,"alleys":2,"steps":3,"paths":2}[key]
		for line in data[key]:
			for i in range(1,line.size()):
				var a := point(line[i-1])
				var b := point(line[i])
				var count := ceili(a.distance_to(b)/road_step(a,b))
				for j in count:
					var start := a.lerp(b,float(j)/count)+ORIGIN
					var end := a.lerp(b,float(j+1)/count)+ORIGIN
					if not wet((start.x+end.x)/2,(start.z+end.z)/2):
						batch(at(start.x,start.z,.01),at(end.x,end.z,.01),width,Color("#a68e71") if width>4 else Color("#968366"))
	for square in data.sq:
		block(self,point(square,-.04),Vector3(26,.13,26),STONE,false)
	for a in data.routes[0]:
		path.append(point(a))
	for i in range(1,path.size()):
		var a := path[i-1]
		var b := path[i]
		for j in range(0,int(a.distance_to(b)),5):
			var p := a.move_toward(b,j)+ORIGIN
			var q := a.move_toward(b,j+1.5)+ORIGIN
			batch(at(p.x,p.z,.095),at(q.x,q.z,.095),.55,GOLD)
	finish_batches()

func buildings() -> void:
	add_child(sky)
	add_child(bones)
	for h in data.houses:
		var id := int(h[0])
		var zone := int(h[1])
		var outline: Array = h[3]
		var a := point(outline[0])
		var b := point(outline[1])
		var c := point(outline[2])
		var center := (a+c)*.5
		var yaw := atan2(b.x-a.x,b.z-a.z)
		var size := Vector3(b.distance_to(c),float(h[2])*3.2,a.distance_to(b))
		if id == 19:
			add_child(shop)
			shop.position = center
			shop.rotation.y = yaw
			storefront()
			continue
		if id in [16,561]:
			var hall := arena if id == 16 else Node3D.new()
			add_child(hall)
			hall.position = center
			hall.rotation.y = yaw
			# Face local +X toward the entrance recorded by the survey.
			if hall.to_local(point(h[5])).x < 0:
				hall.rotate_y(PI)
			if absf(hall.to_local(point(h[5])).z) > size.z*.4:
				var side := signf(hall.to_local(point(h[5])).z)
				hall.rotate_y(-side*PI/2)
				size = Vector3(size.z,size.y,size.x)
			hall.name = "Hall%d" % id
			var room := Node3D.new()
			add_child(room)
			room.name = "Lower%d" % id
			room.position = center-Vector3.UP*(5 if id==16 else 3)
			room.rotation.y = hall.rotation.y
			for level in [hall,room]:
				var depth := 2.6 if level==room else 3.0
				for s in [-1,1]:
					block(level,Vector3(0,depth*.5,s*size.z*.5),Vector3(size.x,depth,.25),BRICK)
				block(level,Vector3(-size.x*.5,depth*.5,0),Vector3(.24,depth,size.z),BRICK)
				for s in [-1,1]:
					block(level,Vector3(size.x*.5,depth*.5,s*(size.z+2)*.25),Vector3(.24,depth,(size.z-2)*.5),STONE)
				block(level,Vector3(0,.035,0),Vector3(1.6,.05,1.6),GOLD,false)
			block(room,Vector3(0,-.15,0),Vector3(size.x,.3,size.z),OAK)
			block(room,Vector3(size.x*.5,1.3,0),Vector3(.25,2.6,2.2),BRICK)
			for s in [-1,1]:
				block(room,Vector3(0,.34,s*size.z*.32),Vector3(size.x*.75,.68,1.1),OAK)
			if id==16:
				basement = room
			continue
		if zone == 6:
			center.y = 52
		var parent := sky if zone==6 else self
		var base := block(parent,center+Vector3.UP*(size.y*.5-.75),size+Vector3.UP*1.5,[STONE,BRICK,Color("#ac8f76")][id%3],true,yaw)
		block(base,Vector3.UP*(size.y*.5+1.1),Vector3(size.x,.7,size.z),TILE if id%4 else Color("#574954"),false)
	block(sky,Vector3(741,50.5,3),Vector3(244,3,221),Color("#667950"))
	# Vertebrae, paired ribs and jaws. Keep the street below clear.
	fortifications()
	for j in 33:
		var x := 584.0+sin(j*.32)*26
		var z := 615.0+j*30
		var spine := at(x,z,27)
		block(bones,spine,Vector3(13+j*.23,13,32),BONE)
		if j in range(7,28,2):
			for side in [-1,1]:
				for k in 5:
					var p := spine+Vector3(side*(18+k*27),22*sin((k+.5)*PI/5)-k*3,(k*k)*2.1)
					var rib := block(bones,p,Vector3(32,7,9),BONE)
					rib.rotation.z = side*(.45-k*.3)
					rib.rotation.y = -side*.145*k
	block(bones,at(565,1590,25),Vector3(115,32,98),BONE)
	for s in [-1,1]:
		block(bones,at(565+s*31,1596,41),Vector3(24,1,34),Color("#49383c"),false)
		block(bones,at(565+s*45,1527,38),Vector3(13,16,78),BONE,true,-.49*s)
		block(bones,at(565+s*42,1650,19),Vector3(26,22,82),BONE,true,.21*s)
		for j in 4:
			block(bones,at(565+s*40,1620+j*15,9),Vector3(6,11,6),BONE)
	for i in 36:
		var person := block(self,Vector3.ZERO,Vector3(.53,1.42,.46),[OAK,Color("#495a69"),Color("#762e36")][i%3],false)
		block(person,Vector3.UP*.89,Vector3(.4,.4,.4),STONE,false)
		actors.append(person)

func storefront() -> void:
	for j in 2:
		var level := Node3D.new()
		shop.add_child(level)
		floors.append(level)
		level.position.y = j*3.2
		for s in [-1,1]:
			block(level,Vector3(0,1.6,s*8.26),Vector3(12.9,3.2,.24),STONE)
		block(level,Vector3(-6.32,1.6,0),Vector3(.24,3.2,16.6),BRICK)
		for s in [-1,1]:
			block(level,Vector3(6.32,1.6,s*4.5),Vector3(.24,3.2,7.4),BRICK)
		block(level,Vector3(6.32,2.82,0),Vector3(.25,.76,1.6),OAK)
		for z in [-5,5]:
			block(level,Vector3(6.46,1.65,z),Vector3(.08,1.5,1.25),Color("#395566"),false)
			block(level,Vector3(6.51,1.65,z),Vector3(.1,1.55,.08),GOLD,false)
		block(level,Vector3(0,.5,-3.4),Vector3(4,1,1),OAK)
		for k in 5:
			block(level,Vector3(-1.6+k*.76,1.15,-3.4),Vector3(.6,.3,.8),[TILE,GOLD,Color("#42726d")][k%3],false)
		if j==0:
			block(level,Vector3(6.54,.86,5),Vector3(.38,.14,1.52),GOLD,false)
		if j==1:
			block(level,Vector3(1,-.1,0),Vector3(10.9,.2,16.5),OAK)
			for s in [-1,1]:
				block(level,Vector3(-5.4,-.1,s*5.35),Vector3(2,.2,5.8),OAK)
			block(level,Vector3(6.95,-.1,0),Vector3(1.4,.2,4),OAK)
			block(level,Vector3(7.58,.48,0),Vector3(.13,1,4),OAK)
	shutter = block(floors[0],Vector3(6.32,1.2,0),Vector3(.18,2.4,1.56),OAK) as StaticBody3D
	block(shutter,Vector3(.12,0,.54),Vector3(.16,.16,.16),GOLD,false)
	var stair := block(floors[0],Vector3(-5.3,1.52,0),Vector3(1.65,.15,5.8),OAK)
	stair.rotation.x = atan2(3.2,4.8)
	for i in 18:
		block(floors[0],Vector3(-5.3,.05+i*3.2/18,2.32-i*4.8/18),Vector3(1.67,.1,.27),STONE,false)
	roofs.append(block(shop,Vector3(0,6.32,0),Vector3(13,.16,16.9),TILE))
	for i in 10:
		block(floors[0],Vector3(7.2,2.64,-4.6+i*.33),Vector3(1.8,.095,.34),GOLD if i%2 else TILE,false).rotation.z = -.22
	block(shop,Vector3(7,.03,0),Vector3(1.2,.05,1.6),GOLD,false)
	for k in 9:
		block(floors[0],Vector3(6.52,1.55,-7.5+1.86*k),Vector3(.16,3.1,.19),OAK,false)
	for z in [-.91,.91]:
		block(floors[0],Vector3(6.54,1.28,z),Vector3(.24,2.56,.16),OAK,false)
	for i in 3:
		for j in 4:
			block(floors[0],Vector3(6.78,.42+i*.4,-4.4+j*.6),Vector3(.8,.36,.55),[TILE,GOLD,Color("#446264")][(i+j)%3])
	for z in [-6.8,2.9]:
		block(floors[0],Vector3(6.7,1.91,z),Vector3(.31,.48,.32),GOLD,false)
		block(floors[0],Vector3(6.7,2.18,z),Vector3(.41,.1,.42),OAK,false)
	for i in 9:
		block(floors[0],Vector3(-1.82+i*.44,.018,0),Vector3(.436,.035,3.36),Color("#904335") if i%4 else GOLD,false)

func cutaway(pos: Vector3) -> void:
	var local := shop.to_local(pos)
	var inside := absf(local.x)<8.35 and absf(local.z)<8.4
	roofs[0].visible = not inside or local.y>=6.35
	floors[1].visible = not inside or local.y>2.99
	var below := pos.y < 3 and (pos.distance_to(basement.position)<16 or pos.distance_to($Lower561.position)<23)
	surface.visible = not below
	$Water.visible = not below
	arena.visible = not below
	$Hall561.visible = not below
	sky.visible = pos.y>45 or pos.distance_to(sky.get_child(-1).position)>160
	bones.visible = pos.y>18 or absf(pos.x+616)>170

func assemble() -> void:
	data = JSON.parse_string(FileAccess.get_file_as_string("res://data/city_v3.json"))
	terrain()
	buildings()

func fortifications() -> void:
	var line := [[30,448],[30,330],[30,319],[81,232],[233,192],[369,231],[465,232],[619,194],[732,243],[773,381],[752,450]]
	for i in range(1,line.size()):
		var a := point(line[i-1])
		var b := point(line[i])
		var n := ceili(a.distance_to(b)/15)
		for j in n:
			var start := a.lerp(b,float(j)/n)
			var end := a.lerp(b,float(j+1)/n)
			var p := (start+end)*.5+ORIGIN
			if absf(p.x-river(p.z))<52 or (p.x<120 and absf(p.z-975)<28) or (p.x>2100 and (absf(p.z-750)<38 or absf(p.z-1227)<38)) or absf(p.x-1521)<25 or absf(p.x-1074)<28:
				continue
			var height := 14 if j%7==0 else 9
			block(self,at(p.x,p.z,height*.5-1),Vector3(6 if j%7==0 else 3,height,start.distance_to(end)+.1),Color("#897a66"),true,atan2(end.x-start.x,end.z-start.z))
	# Sloped landing beside bridge 9. River water and the quay remain separate.
	var ramp := block(self,Vector3(704,1.41,352),Vector3(5,.32,21.2),OAK)
	ramp.rotation.x = atan2(7.26,20)

