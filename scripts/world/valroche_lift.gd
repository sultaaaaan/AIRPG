extends Node3D
## Port freight only. The fenced track stays solid while its cargo is in motion.
const Map = preload("res://scripts/world/valroche_map.gd")
const RISE := 21.0
const TRAVEL := 12.0
const TRANSFER := 2.5
const WOOD := Color(.48,.36,.24)
const METAL := Color(.28,.29,.3)
const ROPE := Color(.68,.54,.36)
enum Phase { READY, LOADING, RAISING, UNLOADING, TOP, RETURNING }
var phase := Phase.READY
var elapsed := 0.0
var delivered := 0
var deck: MeshInstance3D
var cargo: MeshInstance3D
var wheel: MeshInstance3D
var lines: MeshInstance3D
var builder := Map.new()
var atlas: Material

func mesh_part() -> MeshInstance3D:
	builder.surface.generate_tangents()
	var part := MeshInstance3D.new()
	part.mesh=builder.surface.commit()
	part.material_override=atlas
	add_child(part)
	builder.surface=SurfaceTool.new()
	builder.surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	return part

func beam(a: Vector3,b: Vector3,w: float,kind: String="wood",col: Color=WOOD) -> void:
	var axis := (b-a).normalized()
	var u := axis.cross(Vector3.UP if absf(axis.y)<.98 else Vector3.RIGHT).normalized()*w*.5
	var v := axis.cross(u)
	var corners := [-u-v,u-v,u+v,-u+v]
	for i in 4:
		var p: Vector3 = corners[i]
		var q: Vector3 = corners[(i+1)%4]
		builder.quad(a+p,b+p,b+q,a+q,kind,col)
	builder.quad(a-u-v,a+u-v,a+u+v,a-u+v,kind,col)
	builder.quad(b-u-v,b-u+v,b+u+v,b+u-v,kind,col)

func barrier(at_point: Vector3,size: Vector3) -> void:
	var body := StaticBody3D.new()
	var col := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size=size
	col.shape=shape
	body.add_child(col)
	body.position=at_point
	add_child(body)

func build(city: Map) -> void:
	position=city.at(city.data.lift,3)
	atlas=city.atlas
	builder.kinds=city.kinds
	builder.surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	# Four braced oak uprights, stone feet and banded joints.
	for x in [-3,3]:
		for z in [-2.65,2.65]:
			var foot := Vector3(x,0,z)
			builder.box(foot,1.1,1.1,1.25,"ashlar",builder.stone)
			builder.box(foot+Vector3.UP*1.25,1.2,1.2,.22,"trim",builder.stone)
			builder.box(foot+Vector3.UP,.58,.58,25.4,"wood",WOOD)
			for y in [1.6,5,10,15,20.6,25.6]:
				builder.box(foot+Vector3.UP*y,.67,.67,.27,"iron",METAL)
		for i in 5:
			var y := i*5.0+.55
			builder.box(Vector3(x,y,0),.48,5.5,.36,"wood",WOOD)
			for sign_z in [-1,1]:
				beam(Vector3(x,y,2.6*sign_z),Vector3(x,y+5,-2.6*sign_z),.25)
		for y in [3.2,23.6]:
			builder.box(Vector3(x,y,3.12),.45,.44,.7,"lamp",ROPE)
			builder.box(Vector3(x,y+.7,3.12),.63,.64,.12,"iron",METAL)
		builder.box(Vector3(x,25.8,0),.65,7,.52,"wood",WOOD)
	for z in [-2.65,0,2.65]:
		builder.box(Vector3(0,25.4,z),7.5,.54,.65,"wood",WOOD)
		beam(Vector3(0,25.6,z),Vector3(0,29.9,z),.28)
		for side in [-1,1]:
			beam(Vector3(3.7*side,25.7,z),Vector3(0,30,z),.38)
			beam(Vector3(3*side,23.8,z),Vector3(1.4*side,25.6,z),.27)
	for side in [-1,1]:
		var ridge := Vector3(0,30.25,0)
		var eave := Vector3(side*4.25,25.42,0)
		var dz := Vector3.BACK*3.7
		builder.quad(ridge-dz,ridge+dz,eave+dz,eave-dz,"dark",Color(.35,.38,.42))
		for i in 12:
			var r := eave.lerp(ridge,i/12.0)
			beam(r-dz,r+dz,.105,"iron",METAL)
		for z in [-3.7,3.7]:
			beam(eave+Vector3.BACK*z,ridge+Vector3.BACK*z,.23)
	beam(Vector3(0,30.3,-3.8),Vector3(0,30.3,3.8),.28,"iron",METAL)
	# Two roller beds. Exclude the shaft and both loading lanes from foot traffic.
	barrier(Vector3(0,13,0),Vector3(7.05,26,6.55))
	for side in [-1,1]:
		var h := RISE if side<0 else 0.0
		var base := Vector3(0,h,side*5.25)
		barrier(base+Vector3.UP*.8,Vector3(4.8,1.6,4.7))
		builder.box(base-Vector3.UP*.83,4.7,4.8,.91,"ashlar",builder.stone)
		for i in 12:
			builder.box(base+Vector3(0,.08,i*.38-2.1),4.6,.32,.22,"wood",WOOD)
		for x in [-2.25,2.25]:
			builder.box(base+Vector3(x,0,0),.18,4.8,.43,"iron",METAL)
		var lever := Vector3(2.7,h,side*5.6)
		builder.box(lever,.5,.5,1,"wood",WOOD)
		beam(lever+Vector3.UP,lever+Vector3(.3,1.55,0),.13,"brass",ROPE)
		builder.box(lever+Vector3(.3,1.55,0),.25,.25,.25,"brass",ROPE)
	mesh_part()
	for i in 14:
		builder.box(Vector3(0,-.12,i*.345-2.24),5,.335,.3,"wood",WOOD)
	for x in [-2.3,2.3]:
		builder.box(Vector3(x,-.31,0),.28,4.95,.61,"iron",METAL)
		builder.box(Vector3(x,.82,0),.17,4.5,.18,"wood",WOOD)
		for z in [-2.1,2.1]:
			builder.box(Vector3(x,0,z),.22,.22,1.13,"iron",METAL)
	deck=mesh_part()
	for x in [-2.3,2.3]:
		for z in [-2.1,2.1]:
			builder.box(Vector3(x,0,z),.105,.105,1,"haft",ROPE)
	lines=mesh_part()
	for i in 24:
		var p := Vector3.RIGHT.rotated(Vector3.BACK,TAU*i/24)*2.14
		var q := p.rotated(Vector3.BACK,TAU/24)
		beam(p,q,.32)
		if i%3==0:beam(Vector3.ZERO,p,.22)
	beam(Vector3(0,0,-1.9),Vector3(0,0,.4),.68,"iron",METAL)
	wheel=mesh_part()
	wheel.position=Vector3(0,26,4.05)
	for x in [-1.4,0,1.4]:
		for z in [-.78,.78]:
			for level in (2 if x!=1.4 else 1):
				var base := Vector3(x,level*1.18,z)
				builder.box(base,1.34,1.46,1.14,"wood",Color(.7,.54,.32)*(1+x*.085+z*.09-level*.13))
				for k in [-1,1]:
					beam(base+Vector3(k*.67,.1,-.68),base+Vector3(k*.67,1.05,.68),.09)
					builder.box(base+Vector3(k*.49,0,0),.1,1.5,1.17,"iron",METAL)
					beam(base+Vector3(-.61,.08,k*.74),base+Vector3(.61,1.08,k*.74),.105)
	cargo=mesh_part()
	builder.free()
	pose(0)

func pose(t: float) -> void:
	var h := RISE*t
	deck.position.y=h+.17
	lines.position.y=h+1.1
	lines.scale.y=25.65-lines.position.y
	wheel.rotation.z=-h/1.5
	match phase:
		Phase.READY: cargo.position=Vector3(0,.3,5.6)
		Phase.LOADING: cargo.position=Vector3(0,.3,5.6*(1-smoothstep(0,TRANSFER,elapsed)))
		Phase.RAISING: cargo.position=Vector3(0,h+.3,0)
		Phase.UNLOADING: cargo.position=Vector3(0,h+.3,-5.6*smoothstep(0,TRANSFER,elapsed))
		_: cargo.position=Vector3(0,RISE+.3,-5.6)

func station(p: Vector3) -> int:
	var local := p-position
	for side in [-1,1]:
		if local.distance_to(Vector3(2.7,RISE if side<0 else 0.0,side*5.6))<4:return side
	return 0

func operate(p: Vector3) -> bool:
	if not station(p):return false
	if phase==Phase.READY:phase=Phase.LOADING
	elif phase==Phase.TOP:phase=Phase.RETURNING
	else:return false
	elapsed=0
	return true

func tick(delta: float) -> void:
	if phase==Phase.READY or phase==Phase.TOP:return
	elapsed+=delta
	var duration := TRANSFER if phase==Phase.LOADING or phase==Phase.UNLOADING else TRAVEL
	var t := smoothstep(0,duration,elapsed)
	match phase:
		Phase.LOADING:pose(0)
		Phase.RAISING:pose(t)
		Phase.UNLOADING:pose(1)
		Phase.RETURNING:pose(1-t)
	if elapsed>=duration:
		elapsed=0
		match phase:
			Phase.LOADING:phase=Phase.RAISING
			Phase.RAISING:phase=Phase.UNLOADING
			Phase.UNLOADING:
				delivered+=1
				phase=Phase.TOP
			Phase.RETURNING:
				phase=Phase.READY
				pose(0)

func status() -> String:
	var action: String = ["F  Отправить груз наверх","Погрузка","Подъём","Выгрузка","F  Вернуть пустую платформу","Возврат платформы"][phase]
	return "Подъёмник  ·  %s  ·  %.1f / 21 м  ·  Доставлено партий — %d"%[action,deck.position.y-.17,delivered]
