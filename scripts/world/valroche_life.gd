extends Node3D
## Small life of the air and the edge of the sea: flies over fish and dung by day, moths at the lamps and
## fireflies in the grass by night, waves that break against the quay.
## Every kind is one MultiMesh that moves in its shader. Here only the nearest places are chosen, twice a second.
const SWARM := preload("res://assets/castle/swarm.gdshader")
const SOLID := preload("res://assets/castle/swarm_solid.gdshader")
const SPRAY := preload("res://assets/castle/spray.gdshader")
## Kinds in the order of the shader: swarms at once, creatures in one, metres from the eye, room around the middle.
const KINDS := [[8,14,32.0,1.0],[8,14,38.0,1.2],[10,8,40.0,3.4]]
const FLIES := 0
const MOTHS := 1
const FIREFLIES := 2
## What draws flies: [height over the foot, one of so many]. The whole town for dung, the harbour for the rest.
const SMELLS := {"dung":[.75,1],"fish_table":[1.2,1],"crabs":[.7,1],"nets":[1.2,2],"pots":[1.0,3],"baskets":[.6,3],"fishrack":[1.5,1],"drying":[1.7,2]}
const BUSHES := {"bush_a":3,"bush_b":3,"hedge":4,"tree_oak":1,"tree_willow":1,"tree_apple":3,"tree_lime":5}
const PIERS := [170,370,555,945,1130,1330]
const LAND := [[110,490],[550,950],[1010,1390]]
const BURSTS := 4
const DROPS := 60
const PUFFS := 12
var city: Node3D
var air: Node3D
var rng := RandomNumberGenerator.new()
## One per kind: places, what every slot holds (-1 nothing), spots for the shader, who is wanted, the drawing.
var swarms := []
var pause := 0.0
var turn := 0
## Where waves break: [foot, away from the stone]. near holds those around the eye.
var stones := []
var near := []
var sea: MultiMeshInstance3D
var shore: MeshInstance3D
var bursts := PackedVector4Array()
var looks := PackedVector4Array()
var next := 1.5

func build() -> void:
	rng.seed=97
	for kind in KINDS.size():
		var item: Array=KINDS[kind]
		var custom: Array[Color]=[]
		for slot in item[0]:
			for i in item[1]:custom.append(Color(slot,rng.randf(),float(i)/item[1],rng.randf()))
		var drawing := crowd(custom,SWARM if kind==FIREFLIES else SOLID)
		drawing.material_override.set_shader_parameter("kind",kind)
		if get_viewport().use_taa:drawing.material_override.set_shader_parameter("boost",3.5)
		drawing.name=["Flies","Moths","Fireflies"][kind]
		var held := PackedInt32Array()
		held.resize(item[0])
		held.fill(-1)
		var spots := PackedVector4Array()
		spots.resize(12)
		swarms.append({"places":PackedVector3Array(),"held":held,"spots":spots,"wanted":[],"drawing":drawing,"level":0.0})
	smells()
	lamps()
	glades()
	waterfront()
	rng.randomize()

## Quads that the shader puts in their places.
func crowd(custom: Array[Color],shader: Shader) -> MultiMeshInstance3D:
	var quad := QuadMesh.new()
	quad.size=Vector2(2,2)
	var many := MultiMesh.new()
	many.transform_format=MultiMesh.TRANSFORM_3D
	many.use_custom_data=true
	many.mesh=quad
	many.instance_count=custom.size()
	for i in custom.size():
		many.set_instance_transform(i,Transform3D())
		many.set_instance_custom_data(i,custom[i])
	var node := MultiMeshInstance3D.new()
	node.multimesh=many
	node.material_override=paint(shader)
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visible=false
	add_child(node)
	return node

func paint(shader: Shader) -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader=shader
	# After the water, which does not write its depth.
	material.render_priority=1
	return material

## Where the copies of a model stand, as town_wall.scatter() has put them.
func standing(part: String) -> PackedVector3Array:
	var out := PackedVector3Array()
	var copies: Array=city.town_wall.copies.get(part,[])
	if copies.is_empty():return out
	var back: Transform3D=copies[0][1].affine_inverse()
	for node in city.town_wall.get_children():
		if not node is MultiMeshInstance3D or node.multimesh.mesh!=copies[0][0]:continue
		for i in node.multimesh.instance_count:out.append((node.multimesh.get_instance_transform(i)*back).origin)
	return out

## Keeps a place unless another of the kind is closer than `gap`.
func settle(kind: int,p: Vector3,gap: float) -> void:
	for other: Vector3 in swarms[kind].places:
		if other.distance_squared_to(p)<gap*gap:return
	swarms[kind].places.append(p)

func smells() -> void:
	for part: String in SMELLS:
		var spots := standing("street_"+part)
		for i in spots.size():
			if i%SMELLS[part][1]==0 and (part=="dung" or spots[i].z>183):settle(FLIES,spots[i]+Vector3.UP*SMELLS[part][0],2.4)

func lamps() -> void:
	for light in city.town_wall.fires:
		# Torches in the towers and small shrines draw nobody.
		if not light is OmniLight3D or light.omni_range<7.0:continue
		var p: Vector3=light.global_position
		settle(MOTHS,p,1.5)
		var q := p+Vector3(1.7,0,0).rotated(Vector3.UP,rng.randf()*TAU)
		var low: float=city.ground(q.x,q.z)
		if absf(p.y-low)<6 and low>1:settle(FIREFLIES,Vector3(q.x,low+1.3,q.z),5.0)

## Fireflies: the park, bushes and old trees, the meadow over the harbour, the hills before both gates.
func glades() -> void:
	var grass := func(p: Vector3) -> void:
		if city.vacant(p,.6):settle(FIREFLIES,Vector3(p.x,city.ground(p.x,p.z)+.95,p.z),5.0)
	var park: Vector3=city.polar(244,-.8)
	# The whole park counts as built over, so nobody asks there.
	for i in 60:
		var p := park+Vector3(sqrt(rng.randf())*18,0,0).rotated(Vector3.UP,rng.randf()*TAU)
		settle(FIREFLIES,Vector3(p.x,city.ground(p.x,p.z)+.95,p.z),5.0)
	for part: String in BUSHES:
		var spots := standing(part)
		for i in range(0,spots.size(),BUSHES[part]):
			var p := spots[i]+Vector3(1.4,0,0).rotated(Vector3.UP,rng.randf()*TAU)
			settle(FIREFLIES,Vector3(p.x,city.ground(p.x,p.z)+1.0,p.z),9.0)
	for i in 90:grass.call(Vector3(rng.randf_range(-205,205),0,rng.randf_range(152,176)))
	for i in 80:
		var p: Vector3=city.polar(rng.randf_range(525,640),(PI if i%3 else 0.0)+rng.randf_range(-.28,.28))
		grass.call(p)

## The stones that meet the open water, and the foam along them.
func waterfront() -> void:
	var u: float=city.unit
	var lines := []
	for span in LAND:
		var at: float=span[0]
		for pier in PIERS:
			if pier<span[0] or pier>span[1]:continue
			lines.append([at,1397,pier-12,1397])
			lines.append([pier-12,1397,pier-12,1449.5])
			lines.append([pier-12,1449.5,pier+12,1449.5])
			lines.append([pier+12,1449.5,pier+12,1397])
			at=pier+12
		lines.append([at,1397,span[1],1397])
	lines.append([110,1360,110,1397])
	lines.append([1390,1397,1390,1360])
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for line in lines:
		var a := Vector3((line[0]-750)*u,.03,(line[1]-565)*u)
		var b := Vector3((line[2]-750)*u,.03,(line[3]-565)*u)
		var along := (b-a).normalized()
		var out := Vector3.UP.cross(along)*-1.0
		var long := a.distance_to(b)
		strip_of(tool,a,b,out)
		var many := maxi(1,int(long/2.2))
		for i in many:stones.append([a.lerp(b,(i+.5)/many)+out*.1,out])
	shore=MeshInstance3D.new()
	shore.name="Foam"
	shore.mesh=tool.commit()
	shore.material_override=paint(SPRAY)
	shore.material_override.set_shader_parameter("shore",true)
	shore.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(shore)
	var custom: Array[Color]=[]
	for n in BURSTS:
		custom.append(Color(n,1,rng.randf(),rng.randf()))
		for i in PUFFS:custom.append(Color(n,.5,rng.randf(),rng.randf()))
		for i in DROPS:custom.append(Color(n,0,rng.randf(),rng.randf()))
		bursts.append(Vector4(0,0,0,-1))
		looks.append(Vector4(0,1,1,0))
	sea=crowd(custom,SPRAY)
	sea.name="Spray"
	sea.material_override.set_shader_parameter("wind",air.WIND)

func strip_of(tool: SurfaceTool,a: Vector3,b: Vector3,out: Vector3) -> void:
	const WIDE := 1.4
	for k in [[a,0],[b,0],[b+out*WIDE,1],[a,0],[b+out*WIDE,1],[a+out*WIDE,1]]:
		tool.set_uv(Vector2(0,k[1]))
		tool.add_vertex(k[0])

func tick(delta: float) -> void:
	pause-=delta
	if pause<=0:
		# One part at a time, all of them within half a second.
		pause=.125
		turn=(turn+1)%4
		if turn==3:look_at_sea()
		else:choose(turn)
	for swarm in swarms:drift(swarm,delta)
	if sea:waves(delta)

## How many of a kind are out at this hour, 0..1.
func out_now(kind: int) -> float:
	if kind==FLIES:return smoothstep(7.5,8.5,air.hour)*(1.0-smoothstep(19.5,20.5,air.hour))
	return smoothstep(.4,.8,air.dark) if kind==MOTHS else smoothstep(.55,.95,air.dark)

func choose(kind: int) -> void:
	var swarm: Dictionary=swarms[kind]
	var level := out_now(kind)
	var found := []
	if level>0:
		var reach: float=KINDS[kind][2]
		var places: PackedVector3Array=swarm.places
		for i in places.size():
			var d := places[i].distance_squared_to(air.eye)
			# Who is out already gives way only to somebody clearly closer.
			if i in swarm.held:d*=.8
			if d<reach*reach:found.append([d,i])
		found.sort()
	swarm.wanted=found.slice(0,KINDS[kind][0]).map(func(k: Array) -> int: return k[1])
	if level!=swarm.level:
		swarm.level=level
		swarm.stale=true

## Slots fade out, change their place and fade in again.
func drift(swarm: Dictionary,delta: float) -> void:
	var held: PackedInt32Array=swarm.held
	var spots: PackedVector4Array=swarm.spots
	var stale: bool=swarm.get("stale",false)
	var moved := false
	var alive := false
	for slot in held.size():
		var spot := spots[slot]
		if held[slot]<0:
			for i: int in swarm.wanted:
				if i in held:continue
				held[slot]=i
				var p: Vector3=swarm.places[i]
				spot=Vector4(p.x,p.y,p.z,0)
				moved=true
				break
			if held[slot]<0:continue
		alive=true
		var goal: float=swarm.level if held[slot] in swarm.wanted else 0.0
		if spot.w==goal and goal>0:
			spots[slot]=spot
			continue
		spot.w=move_toward(spot.w,goal,delta/1.2)
		if spot.w==0 and goal==0:held[slot]=-1
		spots[slot]=spot
		stale=true
	swarm.held=held
	swarm.spots=spots
	swarm.drawing.visible=alive
	if stale and alive:
		swarm.drawing.material_override.set_shader_parameter("spots",spots)
		swarm.stale=false
	if moved:
		var box := AABB()
		for slot in held.size():
			if held[slot]<0:continue
			var room := AABB(Vector3(spots[slot].x,spots[slot].y,spots[slot].z),Vector3.ZERO).grow(KINDS[swarms.find(swarm)][3])
			box=box.merge(room) if box.has_volume() else room
		swarm.drawing.custom_aabb=box

func look_at_sea() -> void:
	near.clear()
	shore.visible=air.eye.z>180
	if not shore.visible:return
	near=stones.filter(func(k: Array) -> bool: return k[0].distance_squared_to(air.eye)<34*34)
	# Grey foam, at night only a little lighter than the water.
	var tint := Color("#7d8583").lerp(Color("#272f38"),air.dark)
	shore.material_override.set_shader_parameter("tint",tint)
	sea.material_override.set_shader_parameter("tint",tint)

func waves(delta: float) -> void:
	var alive := false
	next-=delta
	for n in BURSTS:
		if bursts[n].w>=0:
			bursts[n].w+=delta
			if bursts[n].w>4.0:bursts[n].w=-1
		elif next<=0 and near:
			next=rng.randf_range(2.0,6.0)
			var stone: Array=near[rng.randi()%near.size()]
			var high := rng.randf_range(1.6,2.0) if rng.randf()<.15 else rng.randf_range(.5,1.2)
			bursts[n]=Vector4(stone[0].x,0,stone[0].z,0)
			looks[n]=Vector4(stone[1].x,stone[1].z,high,rng.randf())
			sea.material_override.set_shader_parameter("looks",looks)
			var box := AABB()
			for k in BURSTS:
				if k!=n and bursts[k].w<0:continue
				var room := AABB(Vector3(bursts[k].x,1,bursts[k].z),Vector3.ZERO).grow(4)
				box=box.merge(room) if box.has_volume() else room
			sea.custom_aabb=box
		alive=alive or bursts[n].w>=0
	sea.visible=alive
	if alive:sea.material_override.set_shader_parameter("bursts",bursts)
