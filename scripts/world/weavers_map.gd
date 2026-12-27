extends "res://scripts/world/city_map.gd"
## The front of every detailed house faces local +Z. Dimensions come from V3.
const IDS := [19,20,21,1]
const WOOD := Color("#513026")
const PINE := Color("#a2683f")
const CREAM := Color("#ebca93")
const INK := Color("#30303a")
const BLUE := Color("#245665")
const RED := Color("#942f3b")
const MOSS := Color("#52683d")
const FABRIC := [RED,BLUE,Color("#d89137"),Color("#775079"),Color("#488276"),CREAM]
const HEIGHT := 3.2
## Houses built on scripts/world/houses/quarter_house.gd.
const LATER := [13,8,18,2,4,14,24,9,5,10,22,26,11,12,647,661,663,664,662,660,659,680,679,673]
## Centre of the shared courts and lanes in V3 metres.
const COURTS := Vector3(1768,5,1296)
## Level ground under a house on a slope: flat to PAD metres from the walls, then PAD_EDGE metres back to the hill.
const PAD := 4.5
const PAD_EDGE := 5.0
var pads: Array[Dictionary] = []
var later := {}
var courts: RefCounted
var panes: Array[StandardMaterial3D] = []
var houses := {}
var deco := {}
var shapes := [BoxMesh.new(),CylinderMesh.new(),SphereMesh.new()]
var lamps: Array[OmniLight3D] = []
var shop_glass: StandardMaterial3D
var warehouse_glass: StandardMaterial3D
var home_glass: StandardMaterial3D
var workshop_glass: StandardMaterial3D
var current_house := 0
var current_floor := 0
var survey := false
## From the hero to the game camera, turned by the player.
var camera_arm := Vector3(0,11.23,7.8)

func terrain() -> void:
	for row in data.houses:
		if int(row[0]) not in LATER and int(row[0]) not in IDS:
			continue
		var p: Array[Vector2] = []
		for q in row[3]:
			p.append(Vector2(q[0],q[1])*3)
		var center := (p[0]+p[2])*.5
		var y := elevation(center.x,center.y)
		if p.all(func(q: Vector2): return absf(elevation(q.x,q.y)-y)<.04):
			continue
		pads.append({"center":center,"x":(p[1]-p[0]).normalized(),"z":(p[2]-p[1]).normalized(),
			"half":Vector2(p[0].distance_to(p[1]),p[1].distance_to(p[2]))*.5,"y":y})
	super()

## Metres from the walls of a house on a pad.
func pad_distance(pad: Dictionary, x: float, z: float) -> float:
	var p: Vector2 = Vector2(x,z)-pad.center
	var out: Vector2 = Vector2(absf(p.dot(pad.x)),absf(p.dot(pad.z)))-pad.half
	return out.max(Vector2.ZERO).length()

func at(x: float, z: float, dy := 0.0) -> Vector3:
	var y := elevation(x,z)
	var total := 0.0
	var shift := 0.0
	var most := 0.0
	for pad in pads:
		var off := pad_distance(pad,x,z)
		var part := 1-smoothstep(PAD,PAD+PAD_EDGE,off)
		# Between two pads the nearer house decides.
		var weight := part/pow(off+.05,2)
		most = maxf(most,part)
		total += weight
		shift += weight*(pad.y-y)
	return Vector3(x,y+(most*shift/total if total else 0.0)+dy,z)-ORIGIN

func ground_step(x: float, z: float) -> int:
	for pad in pads:
		if pad_distance(pad,x,z)<PAD+PAD_EDGE+STEP:
			return 1
	return STEP

func road_step(from: Vector3, to: Vector3) -> float:
	for pad in pads:
		var p := Geometry3D.get_closest_point_to_segment(Vector3(pad.center.x,from.y+ORIGIN.y,pad.center.y)-ORIGIN,from,to)+ORIGIN
		if pad_distance(pad,p.x,p.z)<PAD+PAD_EDGE+STEP:
			return 1.5
	return super(from,to)

func buildings() -> void:
	for id in LATER:
		# "house-check=8" loads one house only, so unfinished neighbours cannot break it.
		var only := ""
		for flag in OS.get_cmdline_user_args():
			if flag.begins_with("house-check="):
				only = flag.trim_prefix("house-check=")
		if only.is_empty() or only==str(id) or (only=="yards" and id in LATER.slice(0,4)):
			var script := load("res://scripts/world/houses/house_%04d.gd"%id) as GDScript
			if script and script.can_instantiate():
				later[id] = script.new()
	shapes[1].height = 1
	shapes[1].radial_segments = 12
	shapes[2].radial_segments = 10
	shapes[2].rings = 5
	var all: Array = data.houses
	data.houses = all.filter(func(row): return int(row[0]) not in IDS and int(row[0]) not in later)
	super()
	data.houses = all
	for h in all:
		var id := int(h[0])
		if id not in IDS and id not in later:
			continue
		var a := point(h[3][0])
		var b := point(h[3][1])
		var c := point(h[3][2])
		var center := (a+c)*.5
		var normal := point(h[5])-center
		var house := Node3D.new()
		house.name = "House%04d"%id
		if id==19:
			add_child(shop)
			shop.position = center
			shop.rotation.y = atan2(b.x-a.x,b.z-a.z)
			shop.add_child(house)
			house.rotation.y = PI/2
		else:
			add_child(house)
			house.position = center
			house.rotation.y = atan2(normal.x,normal.z)
		var w := a.distance_to(b)*.5
		var d := b.distance_to(c)*.5
		var count := int(h[2])
		var record := {"root":house,"w":w,"d":d,"title":h[4],"levels":[],"shells":[],"id":id}
		houses[id] = record
		for j in count:
			var level := group(house,"Level%d"%(j+1),Vector3.UP*j*HEIGHT)
			var shell := group(level,"Exterior")
			record.levels.append(level)
			record.shells.append(shell)
			if id in later:
				continue
			facade(shell,id,j,w,d)
			interior(level,id,j,w,d,count)
		var cap := group(house,"Roof",Vector3.UP*HEIGHT*count)
		record.roof = cap
		if id in later:
			group(house,"Yard")
			later[id].build(self,record)
			var model := house_scene(later[id].glb)
			if model:
				panes.append(preload("res://scripts/world/building_sections.gd").mount(record,model,{"Street":house}))
			continue
		roof_geometry(cap,id,w,d)
		if id==19:
			roofs.append(cap)
			floors.assign(record.levels)
		yard(group(house,"Yard"),id,w,d)
	build_courts()
	flush_decor()
	panes.append(preload("res://scripts/world/city_asset.gd").glass())
	shop_glass = preload("res://scripts/world/cloth_shop.gd").install(houses[19],shutter)

	warehouse_glass = preload("res://scripts/world/building_sections.gd").mount(
		houses[21], preload("res://assets/models/world/cloth_warehouse.glb"), {})
	for point_local in [Vector3(-3.7,2.46,1.08),Vector3(4.5,2.48,-2.81),Vector3(3.6,2.4,3.6)]:
		var room_light := OmniLight3D.new()
		houses[21].levels[0].add_child(room_light)
		room_light.position = point_local
		room_light.light_color = Color("#ffbd74")
		room_light.light_energy = 3.5
		room_light.omni_range = 5.65
		room_light.shadow_enabled = true
		lamps.append(room_light)
	workshop_solids(houses[1])
	workshop_glass = preload("res://scripts/world/building_sections.gd").mount(
		houses[1], preload("res://assets/models/world/weaving_workshop.glb"), {})
	for j in 2:
		for x in [-9.4,-3.6,3.6,9.4]:
			for z in [-6.3,6.6]:
				var work_light := OmniLight3D.new()
				houses[1].levels[j].add_child(work_light)
				work_light.position = Vector3(x,2.5,z)
				work_light.light_color = Color("#ffbd74")
				work_light.light_energy = 3.4
				work_light.omni_range = 6.4
				lamps.append(work_light)
	home_glass = preload("res://scripts/world/building_sections.gd").mount(
		houses[20], preload("res://assets/models/world/weavers_house.glb"), {"Street":houses[20].root})
	for j in 3:
		for x in [-3.5,3.5]:
			var light := OmniLight3D.new()
			houses[20].levels[j].add_child(light)
			light.position = Vector3(x,2.17,2.63)
			light.light_color = Color("#ffbe78")
			light.light_energy = 3.7
			light.omni_range = 5.3
			light.shadow_enabled = true
			lamps.append(light)

	# The warm light comes from the room behind the transparent pane.
	for j in 2:
		for x in [-4.7,4.7]:
			var glow := OmniLight3D.new()
			houses[19].levels[j].add_child(glow)
			glow.position = Vector3(x,2.2,3.45)
			glow.light_color = Color("#ffbb70")
			glow.light_energy = 3.8
			glow.omni_range = 6.0
			glow.shadow_enabled = true
			lamps.append(glow)

# Bodies for the workshop furniture that the blockout did not have.
func workshop_solids(h: Dictionary) -> void:
	var hall: Node3D = h.levels[0]
	var loft: Node3D = h.levels[1]
	for s in [-1,1]:
		block(h.shells[0],Vector3(s*(h.w-.7),.6,h.d+1.32),Vector3(1.0,1.2,1.0),WOOD)
		block(hall,Vector3(s*13.3,.45,8.9),Vector3(2.24,.9,.94),STONE)
		block(hall,Vector3(s*13.94,.35,6.54),Vector3(.7,.7,2.4),WOOD)
		block(hall,Vector3(s*7.62,1.12,-7.45),Vector3(1.5,2.24,1.5),WOOD)
		for x in [4.05,11.3]:
			block(hall,Vector3(s*x,.46,-8.95),Vector3(2.5,.92,1.0),WOOD)
		for x in [2.55,7.62,12.65]:
			block(hall,Vector3(s*x,1.4,7.2),Vector3(.17,2.8,.17),WOOD)
		for k in 3:
			block(loft,Vector3(s*(4.1+3.52*k),.95,-7.9),Vector3(.7,1.9,.6),WOOD)
			block(loft,Vector3(s*(4.6+3.6*k),.65,7.9),Vector3(1.7,1.3,1.2),WOOD)

func group(parent: Node3D, title: String, offset := Vector3.ZERO) -> Node3D:
	var n := Node3D.new()
	parent.add_child(n)
	n.name = title
	n.position = offset
	return n

# Group decorative elements by visibility section, with independent collision bodies.
func part(parent: Node3D, pos: Vector3, size: Vector3, tint: Color, rot := Vector3.ZERO, kind := 0) -> void:
	if not deco.has(parent):
		deco[parent] = [[],[],[]]
	deco[parent][kind].append([Transform3D(Basis.from_euler(rot).scaled_local(size),pos),tint])

func flush_decor() -> void:
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.roughness = .9
	for parent: Node3D in deco:
		for k in 3:
			var items: Array = deco[parent][k]
			if items.is_empty():
				continue
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.mesh = shapes[k]
			mm.instance_count = items.size()
			for i in items.size():
				mm.set_instance_transform(i,items[i][0])
				mm.set_instance_color(i,items[i][1].srgb_to_linear())
			var inst := MultiMeshInstance3D.new()
			inst.multimesh = mm
			inst.material_override = mat
			parent.add_child(inst)
	deco.clear()

func lamp(parent: Node3D, p: Vector3) -> void:
	for y in [-.25,.25]:
		part(parent,p+Vector3.UP*y,Vector3(.41,.09,.41),INK)
	part(parent,p,Vector3(.29,.45,.29),Color("#ffe08b"))
	var light := OmniLight3D.new()
	parent.add_child(light)
	light.position = p
	light.light_color = Color("#ffb561")
	light.light_energy = 2.4
	light.omni_range = 6
	lamps.append(light)

func facade(shell: Node3D,id: int,j: int,w: float,d: float) -> void:
	var plaster := {1:Color("#c19372"),19:Color("#edc484"),20:Color("#e0b48c"),21:Color("#999084")}
	var paint: Color = plaster[id]
	var entry := 1.55 if id in [1,21] else .79
	for side in [-1,1]:
		var wing := group(shell,"Side"+str(side),Vector3(side*(w-.14),0,0))
		wing.rotation.y = side*PI/2
		if id==21 and side<0:
			# Yard opening between local Z 2.3 and 4.9.
			block(wing,Vector3(-1.55,1.6,0),Vector3(7.7,3.2,.28),paint)
			block(wing,Vector3(5.15,1.6,0),Vector3(.5,3.2,.28),paint)
			block(wing,Vector3(3.6,2.85,0),Vector3(2.6,.7,.28),paint)
			lamp(wing,Vector3(1.94,2.31,.93))
		else:
			wall(wing,d,paint,id)
	var rear := group(shell,"Rear",Vector3(0,0,-d+.14))
	rear.rotation.y = PI
	wall(rear,w,paint,id)
	if j>0:
		var front := group(shell,"Front",Vector3(0,0,d-.14))
		wall(front,w,paint,id)
	else:
		for side in [-1,1]:
			var front := group(shell,"Wing"+str(side),Vector3(side*(w+entry)*.5,0,d-.14))
			wall(front,(w-entry)*.5,paint,id)
			part(shell,Vector3(side*(entry+.09),1.3,d+.04),Vector3(.18,2.6,.3),WOOD)
		block(shell,Vector3(0,2.85,d-.14),Vector3(2*entry,.7,.28),paint)
		part(shell,Vector3(0,2.52,d+.08),Vector3(entry*2+.6,.22,.36),WOOD)
		part(shell,Vector3(0,.064,d+.4),Vector3(2*entry,.08,.87),GOLD)
		if id==19:
			shutter = block(shell,Vector3(0,1.24,d-.12),Vector3(1.55,2.48,.17),OAK) as StaticBody3D
			for i in 7:
				part(shutter,Vector3((i-3)*.218,0,.096),Vector3(.205,2.42,.025),PINE)
			for y in [-.82,.82]:
				part(shutter,Vector3(0,y,.13),Vector3(1.5,.1,.09),INK)
			part(shutter,Vector3(.49,0,.17),Vector3.ONE*.17,GOLD,Vector3.ZERO,2)
			part(shell,Vector3(-5,.86,d+.16),Vector3(1.7,.16,.43),GOLD)
		if id==21:
			for side in [-1,1]:
				lamp(shell,Vector3(side*1.96,2.31,d+.79))
			block(shell,Vector3(4.34,.78,d+1.11),Vector3(3.56,.26,1.06),WOOD)
			block(shell,Vector3(-3.14,.646,d+.96),Vector3(1.25,1.14,1.18),WOOD)
			for p in [Vector3(-4.58,.64,d+.88),Vector3(-5.5,.64,d+1.29)]:
				block(shell,p,Vector3(.9,1.18,.9),WOOD)
			return
		lamp(shell,Vector3(1.32,2.15,d+.92) if id==20 else Vector3(entry+.34,2.16,d+.42))
		if id==20:
			lamp(shell,Vector3(-1.32,2.15,d+.92))
			return
		var sign := group(shell,"GuildSign",Vector3(-entry-1.24,2.35,d+.77))
		part(sign,Vector3(0,.5,0),Vector3(.12,.12,1.85),INK)
		part(sign,Vector3.ZERO,Vector3(.16,.8,1.17),WOOD)
		for n in 3:
			part(sign,Vector3(0,0,(n-1)*.28),Vector3(.19,.56,.19),FABRIC[(n+id)%6])
		if id in [19,21]:
			for i in 12:
				var tint := CREAM if i%2 else (RED if id==19 else BLUE)
				var x := 1.85+i*.36
				part(shell,Vector3(x,2.6,d+1),Vector3(.362,.11,2.25),tint,Vector3(.28,0,0))
				part(shell,Vector3(x,2.18,d+2.07),Vector3(.36,.29,.09),tint)
		if id==1:
			for b in [-1,1]:
				var x: float = b*4.92
				part(shell,Vector3(x,5.48,d+.52),Vector3(2.11,.11,.16),GOLD)
				for a in [-1,1]:
					part(shell,Vector3(x+a*.75,5.48,d+.22),Vector3(.1,.11,.69),WOOD)
				part(shell,Vector3(x,3.93,d+.54),Vector3(1.5,3.15,.095),BLUE)
				for a in [-1,1]:
					part(shell,Vector3(x+a*.64,3.93,d+.61),Vector3(.06,3.1,.05),GOLD)
				part(shell,Vector3(x,3.96,d+.62),Vector3(.61,.61,.06),GOLD,Vector3(0,0,.785))
				for y in [2.62,5.25]:
					part(shell,Vector3(x,y,d+.62),Vector3(1.46,.095,.06),GOLD)
			for x in [-2.2,2.2]:
				part(shell,Vector3(x,1.21,d+.17),Vector3(.92,2.45,.14),BLUE)
				for y in [.4,1.8]:
					part(shell,Vector3(x,y,d+.28),Vector3(.96,.1,.1),INK)

func wall(side: Node3D, half: float, paint: Color, id: int) -> void:
	block(side,Vector3(0,1.6,0),Vector3(half*2,3.2,.28),paint)
	for y in [.22,3.03]:
		part(side,Vector3(0,y,.145),Vector3(half*2+.12,.26,.19),WOOD)
	var bays := maxi(1,roundi(half*2/3.25))
	var step := half*2/bays
	for i in bays+1:
		var x := -half+step*i
		part(side,Vector3(x,1.57,.15),Vector3(.17,3.14,.18),WOOD)
		if i==bays:
			continue
		x += step*.5
		var high := id in [1,21]
		var y := 1.92 if high else 1.63
		var glass := Color("#395765") if i%3 else Color("#cb9253")
		part(side,Vector3(x,y,.16),Vector3(1.39,1.72,.1),WOOD)
		part(side,Vector3(x,y,.225),Vector3(1.15,1.46,.05),glass)
		part(side,Vector3(x,y,.27),Vector3(.086,1.51,.08),WOOD)
		part(side,Vector3(x,y+.23,.27),Vector3(1.2,.086,.08),WOOD)
		part(side,Vector3(x,y-.88,.25),Vector3(1.58,.13,.36),STONE)
		for s in [-1,1]:
			part(side,Vector3(x+s*.87,y,.2),Vector3(.32,1.54,.15),BLUE if id!=20 else RED)
			part(side,Vector3(x+s*(step*.5-.34),2.56,.18),Vector3(.12,1.02,.14),WOOD,Vector3(0,0,-s*.72))

func roof_geometry(cap: Node3D,id: int,w: float,d: float) -> void:
	var rise := minf(4.4,d*.6)
	var pitch := atan2(rise,d)
	block(cap,Vector3(0,-.09,0),Vector3(w*2,.18,d*2),OAK)
	for s in [-1,1]:
		var slope := block(cap,Vector3(0,rise*.5-.06,s*d*.5),Vector3(2*w,.16,d/cos(pitch)),TILE)
		slope.rotation.x = s*pitch
		slope.visible = false
		var n := ceili(d/.42)
		for j in n+1:
			var t := (j+.5)/n
			var tile := Color("#724644") if id==21 else Color("#a3422e")
			part(cap,Vector3(0,rise*(1-t),s*d*t),Vector3(w*2+1,.13,d/n/cos(pitch)+.08),tile.lightened((j%3)*.033),Vector3(s*(pitch-.095),0,0))
		for k in 18:
			var t := (k+.5)/18
			part(cap,Vector3(s*(w-.1),rise*t,0),Vector3(.21,rise/18+.008,2*d*(1-t)),BRICK)
		for x in [-w-.34,w+.34]:
			part(cap,Vector3(x,rise*.48,s*d*.52),Vector3(.19,.25,(d+.8)/cos(pitch)),WOOD,Vector3(s*pitch,0,0))
	part(cap,Vector3(0,rise+.07,0),Vector3(w*2+1.23,.3,.36),TILE)
	if id==21:
		part(cap,Vector3(0,2.1,d+.33),Vector3(.25,.25,5.6),WOOD)
		part(cap,Vector3(0,1.28,d+2.89),Vector3(.12,1.6,.12),INK)
		part(cap,Vector3(0,1.86,d+2.89),Vector3(.6,.19,.6),GOLD,Vector3(0,0,PI/2),1)
		part(cap,Vector3(0,1.35,d+1.02),Vector3(.19,.19,2.66),WOOD,Vector3(-.55,0,0))
	for j in (2 if id==1 else 1):
		var x := w*.62*(1 if j==0 else -1)
		part(cap,Vector3(x,rise-.28,-1.7),Vector3(.9,3.48,.82),BRICK)
		part(cap,Vector3(x,rise+1.47,-1.7),Vector3(1.12,.24,1.01),WOOD)

func interior(level: Node3D,id: int,j: int,w: float,d: float,count: int) -> void:
	var oak := Color("#a87550")
	for s in [-1,1]:
		part(level,Vector3(s*(w-.14),.21,0),Vector3(.28,.43,2*d),WOOD)
		part(level,Vector3(s*(w+1.56)*.5,.21,d-.14),Vector3(w-1.56,.43,.28),WOOD)
	part(level,Vector3(0,.21,-d+.14),Vector3(w*2,.43,.28),WOOD)
	var sx := -w+1.33
	if j>0:
		block(level,Vector3(1.1,-.1,0),Vector3(2*w-2.2,.2,2*d),oak)
		for s in [-1,1]:
			block(level,Vector3(sx-.23,-.1,s*(d+2.4)*.5),Vector3(2.2,.2,d-2.4),oak)
	for k in ceili(d*4):
		var z := (k+.5)*.5-d
		var trim := 2.2 if j and absf(z)<2.55 else .0
		part(level,Vector3(trim*.5,.045,z),Vector3(w*2-trim,.055,.491),oak.darkened((k%4)*.028))
	if j<count-1:
		var stair := block(level,Vector3(sx,1.52,0),Vector3(1.76,.15,5.8),OAK)
		stair.rotation.x = atan2(3.2,4.8)
		for k in 18:
			part(level,Vector3(sx,.081+k*3.2/18,2.31-k*4.8/18),Vector3(1.64,.165,.27),PINE)
			if k%3==0:
				part(level,Vector3(sx+.79,.5+k*3.2/18,2.31-k*4.8/18),Vector3(.08,.92,.08),WOOD)
		part(level,Vector3(sx+.79,2.48,0),Vector3(.12,.12,5.76),WOOD,Vector3(.588,0,0))
	elif j:
		block(level,Vector3(sx+.86,.49,0),Vector3(.11,.98,4.8),WOOD)
	rug(level,Vector3(0,.093,.1),2.3,4.8,BLUE if id==20 else RED)
	lamp(level,Vector3(0,2.55,-d+.64))
	if id==1:
		for s in [-1,1]:
			for k in 3:
				var p := Vector3(s*(4.1+3.52*k),0,-3.6)
				if j==0:
					loom(level,p,k)
				else:
					table(level,p,2.65,1.32)
					part(level,p+Vector3(0,.97,0),Vector3(2,.07,1.04),FABRIC[k])
				if j:
					shelf(level,Vector3(p.x,0,4.4),k)
				else:
					vat(level,Vector3(p.x,0,4.4),k+1)
		for s in [-1,1]:
			block(level,Vector3(s*7,1.1,0),Vector3(10.4,2.2,.18),OAK)
			lamp(level,Vector3(s*7,2.54,.25))
		return
	if j>0:
		# Two independent apartments with a through corridor to the return landing.
		for s in [-1,1]:
			var x: float = s*1.05
			for k in [-1,1]:
				block(level,Vector3(x,1.16,k*(d-1.12)*.5),Vector3(.14,2.32,d-2.72),STONE)
			var cx: float = (w*.5+(.06 if s<0 else .55))*s
			bed(level,Vector3(cx,0,-d+2.93),FABRIC[(j+s+id)%6])
			kitchen(level,Vector3(cx,0,d-1.08))
			table(level,Vector3(cx,0,1.32),1.44,.8)
			rug(level,Vector3(cx,.093,-.15),1.6,1.23,MOSS)
	elif id==19:
		table(level,Vector3(1.63,0,-1.68),4.1,1.04)
		for i in 7:
			bolt(level,Vector3(.03+i*.53,1.16,-1.68),i)
		for x in [-3.4,0,3.4]:
			shelf(level,Vector3(x,0,-d+.87),int(x+4))
		block(level,Vector3(3.18,1.26,-3.65),Vector3(5.78,2.52,.18),BRICK)
		crate(level,Vector3(4.94,0,-4.7))
	elif id==20:
		block(level,Vector3(-2.66,1.12,-4.71),Vector3(2.92,2.24,.78),WOOD)
		block(level,Vector3(5.9,1.12,-.77),Vector3(.78,2.24,2.92),WOOD)
		block(level,Vector3(-2.51,.51,4.62),Vector3(2.27,.95,.89),WOOD)
		kitchen(level,Vector3(2.8,0,-d+.94))
		table(level,Vector3(2.8,0,-1.4),2.92,1.22)
		for s in [-1,1]:
			block(level,Vector3(2.85,.26,-1.4+s*1.15),Vector3(2.5,.52,.47),OAK)
		block(level,Vector3(3.8,1.15,2.46),Vector3(5.29,2.3,.16),BRICK)
		loom(level,Vector3(3.4,0,3.78),1)
	else:
		for i in 3:
			for k in 4:
				crate(level,Vector3(-w+1.25+i*1.52,0,-3.44+k*1.59))
		block(level,Vector3(2.01,1.17,-4.15),Vector3(.17,2.34,2.1),OAK)
		block(level,Vector3(4.23,.56,-.84),Vector3(4.44,1.12,.36),BRICK)
		table(level,Vector3(4.5,0,-2.91),2.54,1.22)
		scale_beam(level,Vector3(4.5,.94,-2.91))
		shelf(level,Vector3(4.58,0,2.72),2)

func rug(n: Node3D,p: Vector3,w: float,d: float,c: Color) -> void:
	part(n,p,Vector3(w,.02,d),c)
	for s in [-1,1]:
		part(n,p+Vector3(s*(w*.5-.12),.014,0),Vector3(.06,.015,d),GOLD)
		part(n,p+Vector3(0,.014,s*(d*.5-.13)),Vector3(w,.015,.066),GOLD)

func table(n: Node3D,p: Vector3,w: float,d: float) -> void:
	block(n,p+Vector3.UP*.78,Vector3(w,.26,d),PINE)
	for s in [-1,1]:
		for t in [-1,1]:
			part(n,p+Vector3(s*(w*.5-.12),.36,t*(d*.5-.12)),Vector3(.15,.7,.15),WOOD)

func bolt(n: Node3D,p: Vector3,i: int) -> void:
	part(n,p,Vector3(.42,.88,.42),FABRIC[i%6],Vector3(PI/2,0,0),1)
	part(n,p,Vector3(.1,.95,.1),WOOD,Vector3(PI/2,0,0),1)
	part(n,p,Vector3(.434,.09,.434),GOLD,Vector3(PI/2,0,0),1)

func shelf(n: Node3D,p: Vector3,i: int) -> void:
	block(n,p+Vector3.UP*1.1,Vector3(2.92,2.2,.76),WOOD)
	for j in 3:
		part(n,p+Vector3(0,.3+j*.62,.24),Vector3(3,.13,.76),PINE)
		for k in 5:
			bolt(n,p+Vector3((k-2)*.54,.59+j*.62,.35),i+j+k)

func kitchen(n: Node3D,p: Vector3) -> void:
	block(n,p+Vector3.UP*.49,Vector3(2.32,.98,.92),BRICK)
	part(n,p+Vector3.UP*1.01,Vector3(2.4,.1,.96),INK)
	for s in [-1,1]:
		part(n,p+Vector3(.53*s,1.28,0),Vector3(.6,.52,.6),OAK,Vector3.ZERO,1)
		part(n,p+Vector3(.53*s,1.54,0),Vector3(.64,.07,.64),GOLD,Vector3.ZERO,1)

func bed(n: Node3D,p: Vector3,c: Color) -> void:
	block(n,p+Vector3.UP*.28,Vector3(1.56,.56,2.2),WOOD)
	part(n,p+Vector3.UP*.62,Vector3(1.46,.24,2.1),CREAM)
	part(n,p+Vector3(0,.76,.34),Vector3(1.5,.14,1.4),c)
	part(n,p+Vector3(0,.84,-.69),Vector3(1.04,.26,.52),CREAM,Vector3.ZERO,2)

func crate(n: Node3D,p: Vector3) -> void:
	block(n,p+Vector3.UP*.56,Vector3(1.25,1.12,1.18),PINE)
	for s in [-1,1]:
		part(n,p+Vector3(s*.47,.58,0),Vector3(.12,1.18,1.22),WOOD)
		part(n,p+Vector3(0,.6,s*.6),Vector3(.12,1.38,.06),WOOD,Vector3(0,0,.78))

func loom(n: Node3D,p: Vector3,i: int) -> void:
	block(n,p+Vector3.UP*.42,Vector3(2.5,.84,1.6),OAK)
	for s in [-1,1]:
		part(n,p+Vector3(s*1.12,1.44,-.52),Vector3(.16,2.43,.19),WOOD)
	for y in [1.16,2.47]:
		part(n,p+Vector3(0,y,-.52),Vector3(.18,2.65,.18),PINE,Vector3(0,0,PI/2),1)
	for k in 19:
		part(n,p+Vector3((k-9)*.106,1.78,-.51),Vector3(.034,1.4,.035),CREAM)
	part(n,p+Vector3(0,.92,.21),Vector3(2,.08,1.46),FABRIC[i])
	part(n,p+Vector3(0,.66,.93),Vector3(2,.6,.08),FABRIC[i])
	part(n,p+Vector3(0,.54,.98),Vector3(2,.085,.04),GOLD)

func vat(n: Node3D,p: Vector3,i: int) -> void:
	var bin := StaticBody3D.new()
	n.add_child(bin)
	bin.position = p+Vector3.UP*.61
	var col := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 1.01
	shape.height = 1.22
	col.shape = shape
	bin.add_child(col)
	part(n,p+Vector3.UP*.61,Vector3(2,1.22,2),PINE,Vector3.ZERO,1)
	for y in [.21,1.08]:
		part(n,p+Vector3.UP*y,Vector3(2.04,.12,2.04),INK,Vector3.ZERO,1)
	part(n,p+Vector3.UP*1.23,Vector3(1.82,.04,1.82),FABRIC[i],Vector3.ZERO,1)
	part(n,p+Vector3(.39,1.65,.19),Vector3(.1,1.62,.1),WOOD,Vector3(.32,0,.35))

func scale_beam(n: Node3D,p: Vector3) -> void:
	part(n,p+Vector3.UP*.54,Vector3(.09,1.08,.09),INK)
	part(n,p+Vector3.UP*1.08,Vector3(1.52,.09,.09),GOLD)
	for s in [-1,1]:
		part(n,p+Vector3(.63*s,.67,0),Vector3(.034,.8,.034),INK)
		part(n,p+Vector3(.63*s,.28,0),Vector3(.56,.1,.56),GOLD,Vector3.ZERO,1)

func yard(n: Node3D,id: int,w: float,d: float) -> void:
	# North-facing workshop has a service yard to the west. Other yards face the canal.
	var side := 1 if id==1 else -1
	var x := side*(w+6.3)
	var z := -3.0
	# Stone apron and a cobbled lane leading to the side yard.
	for j in (0 if id in [19,20] else 8):
		for k in range(-ceili(w)-2,ceili(w)+2):
			var tint := Color("#967e69").lightened(((j*3+k+50)%7)*.024)
			part(n,Vector3(k+.27+(j%2)*.46,.055,d+j*.49+.23),Vector3(.98,.062,.48),tint)
	for j in ceili((d+3)*2):
		for k in 4:
			part(n,Vector3(side*(w+.35+k*.72),.055,d-.27-j*.48),Vector3(.7,.061,.47),STONE.darkened(.07*((k+j)%4)))
	for s in [-1,1]:
		var foot := Vector3(s*(w-.7),.05,d+1.32)
		if id not in [19,20] and (id!=21 or s<0):
			part(n,foot+Vector3.UP*.49,Vector3(.84,.95,.84),PINE,Vector3.ZERO,1)
			for y in [.21,.81]:
				part(n,foot+Vector3.UP*y,Vector3(.87,.09,.87),INK,Vector3.ZERO,1)
			for k in 5:
				part(n,foot+Vector3(.27*sin(k*1.3),1.14+k*.055,.27*cos(k*1.3)),Vector3(.58,.78,.58),MOSS.lightened(.06*k),Vector3.ZERO,2)
	var court := group(n,"Court",Vector3(x,0,z))
	for j in 24:
		for k in 12:
			var c := Color("#958372").lightened(float((j*31+k*11)%7)*.024)
			part(court,Vector3(k-5.5+(j%2)*.45,.047,j*.5-5.75),Vector3(.974,.074,.481),c)
	for s in [-1,1]:
		block(court,Vector3(s*5.75,.45,-4.5),Vector3(.18,.9,2.42),WOOD)
		for k in 4:
			part(court,Vector3(s*5.75,.59,-5.57+.68*k),Vector3(.22,1.18,.22),OAK)
		var p := Vector3(s*4.72,0,-4.62)
		block(court,p+Vector3.UP*.42,Vector3(1.25,.84,1.25),OAK)
		for i in 6:
			part(court,p+Vector3(.39*cos(i),1.22+.14*(i%3),.39*sin(i)),Vector3(.82,1.12,.76),MOSS.lightened(i*.035),Vector3.ZERO,2)
	if id==19:
		for i in 2:
			table(court,Vector3(-2.9,0,i*3-1.5),3.54,1.22)
			for k in 6:
				bolt(court,Vector3(-4.23+k*.53,1.17,i*3-1.5),i+k)
		for s in [-1,1]:
			for t in [-1,1]:
				block(court,Vector3(-3+s*1.97,1.45,t*2.54),Vector3(.15,2.9,.15),WOOD)
			for i in 10:
				part(court,Vector3(-3+s*1.05,3.19,i*.55-2.5),Vector3(2.33,.13,.56),RED if i%2 else CREAM,Vector3(0,0,-s*.32))
		# The street display is in the Blender asset.
	elif id==21:
		for j in 3:
			for k in 2:
				crate(court,Vector3(-4+k*1.39,0,1.5*j-2))
		block(court,Vector3(2,.8,1),Vector3(2.1,.3,3.6),PINE)
		for s in [-1,1]:
			for t in [-1,1]:
				part(court,Vector3(2+s*1.1,.64,1+t*1.24),Vector3(1.23,.17,1.23),WOOD,Vector3(0,0,PI/2),1)
			part(court,Vector3(2+s*.85,.69,3.7),Vector3(.13,.13,3),OAK)
			crate(court,Vector3(2,.96,1+s*.8))
	else:
		for s in [-1,1]:
			block(court,Vector3(s*4,1.66,-2.4),Vector3(.19,3.32,.19),OAK)
		part(court,Vector3(0,3.21,-2.4),Vector3(8.32,.05,.05),WOOD)
		for i in 6:
			part(court,Vector3(-3.18+i*1.25,2.34,-2.4),Vector3(1.05,1.72,.06),FABRIC[i])
		if id==1:
			for i in 3:
				vat(court,Vector3(i*3-3,0,2),i)
		else:
			table(court,Vector3(0,0,1.42),3.2,1.5)
			for s in [-1,1]:
				block(court,Vector3(0,.33,1.42+s*1.27),Vector3(3.1,.48,.46),OAK)
	lamp(court,Vector3(4.14,2.29,4) if id==21 else Vector3(4.7,2.52,4))
	block(court,Vector3(4.7,1.21,4),Vector3(.15,2.42,.15),WOOD)

## Unimported files are read directly, so a fresh Blender export can be checked at once.
func house_scene(path: String) -> PackedScene:
	if not FileAccess.file_exists(path) or "house-raw" in OS.get_cmdline_user_args():
		if not FileAccess.file_exists(ProjectSettings.globalize_path(path)):
			return null
		var document := GLTFDocument.new()
		var state := GLTFState.new()
		if document.append_from_file(ProjectSettings.globalize_path(path),state)!=OK:
			return null
		var root := document.generate_scene(state)
		for child in root.get_children():
			child.owner = root
		var packed := PackedScene.new()
		packed.pack(root)
		root.free()
		return packed
	return load(path) as PackedScene

## Lanes, shared yards and greenery between the houses. Axes: X east, Z south.
func build_courts() -> void:
	for flag in OS.get_cmdline_user_args():
		if flag.begins_with("house-check=") and flag!="house-check=yards":
			return
	courts = preload("res://scripts/world/houses/quarter_yards.gd").new()
	var root := group(self,"Courts",COURTS-ORIGIN)
	courts.build(self,root)
	var model := house_scene(courts.glb)
	if model:
		var record := {"root":root,"levels":[],"shells":[],"roof":group(root,"Unused")}
		panes.append(preload("res://scripts/world/building_sections.gd").mount(record,model,
			{"West":root.get_node("West"),"Centre":root.get_node("Centre"),"East":root.get_node("East")}))

func cutaway(pos: Vector3) -> void:
	super(pos)
	current_house = 0
	for id in houses:
		var h: Dictionary = houses[id]
		var p: Vector3 = h.root.to_local(pos)
		var inside: bool = not survey and absf(p.x)<h.w+.15 and absf(p.z)<h.d+.15 and p.y<h.levels.size()*HEIGHT-.08
		var floor_index := maxi(0,floori((p.y+.082)/HEIGHT))
		if inside:
			current_house = id
			current_floor = floor_index
		var hidden: int = 99 if inside or survey else screened(h,pos)
		h.roof.visible = not inside and hidden==99
		for j in h.levels.size():
			h.levels[j].visible = j<=floor_index if inside else j<maxi(1,hidden)
			h.shells[j].visible = j<floor_index if inside else j<hidden

# Lowest storey standing between the game camera and a hero outside, 99 when the view is clear.
func screened(h: Dictionary, pos: Vector3) -> int:
	var root: Node3D = h.root
	var hero := root.to_local(pos+Vector3.UP)
	var eye := root.to_local(pos+camera_arm)
	var result := 99
	var top: float = h.levels.size()*HEIGHT
	for i in range(1,32):
		var p := hero.lerp(eye,i/32.0)
		if later.has(h.id) and p.y>2.2 and p.z>h.d and p.z<h.d+later[h.id].overhang and absf(p.x)<h.w+.55 and p.y<top+1:
			result = mini(result,later[h.id].overhang_floor)
		if absf(p.x)>h.w+.55 or absf(p.z)>h.d+.65:
			continue
		if p.y<top+minf(4.4,h.d*.6)*(1-absf(p.z)/h.d)+1.2:
			result = mini(result,clampi(floori(p.y/HEIGHT),0,h.levels.size()))
	return result
