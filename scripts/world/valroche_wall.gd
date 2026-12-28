extends Node3D
## Outer wall and gatehouses of Valroche from the parts of tools/castle/city_wall.py.
## The outer face of every part looks to its +Z.
const PARTS := "res://assets/castle/city/%s.glb"
const STRETCH := 12.0
const HIGH := 7.2
const FACE := 1.7
## One stretch out of six is under the timber gallery, one is crumbling.
const ORDER := ["wall_a","wall_c","wall_a","wall_b","wall_a","wall_a"]
var city: Node3D
var looks := {}
var fires: Array[Node3D] = []

## Looks of the shared atlas without the cloud map, which covers one courtyard only.
func look(key: String) -> ShaderMaterial:
	if not looks.has(key):
		looks[key]=CastleAtlas.shared(key).duplicate()
		looks[key].set_shader_parameter("light_map",null)
	return looks[key]

func place(part: String,p: Vector3,outside: Vector3,stretch: float=1.0) -> Node3D:
	var node: Node3D=(load(part if part.begins_with("res:") else PARTS%part) as PackedScene).instantiate()
	add_child(node)
	node.transform=Transform3D(Basis(Vector3.UP.cross(outside)*stretch,Vector3.UP,outside),p)
	for mesh: MeshInstance3D in node.find_children("*","MeshInstance3D",true,false):
		for surface in mesh.mesh.get_surface_count():
			mesh.set_surface_override_material(surface,look(mesh.mesh.surface_get_material(surface).resource_name))
	for shape: CollisionShape3D in node.find_children("*","CollisionShape3D",true,false):
		if shape.shape is ConcavePolygonShape3D:shape.shape.backface_collision=true
	return node

func gate(p: Vector3,outside: Vector3,part: String="gate") -> void:
	var node := place(part,p,outside)
	var spot := Vector3(3.18,3.5,3.6) if part=="gate" else Vector3(3.05,3.3,2.5)
	fires.append_array(node.find_children("Flame*","MeshInstance3D",true,false))
	for side in [-1,1]:
		var lamp := OmniLight3D.new()
		lamp.light_color=Color(1.0,.60,.26)
		lamp.light_energy=2.6
		lamp.omni_range=11
		lamp.position=spot*Vector3(side,1,1)
		node.add_child(lamp)
		fires.append(lamp)

func lamp(p: Vector3) -> void:
	# The arm reaches out over the street, towards the middle of the town.
	var node := place("lamp",p,(-city.flat(p)).normalized() if city.flat(p).length()>1 else Vector3.BACK)
	fires.append_array(node.find_children("Flame*","MeshInstance3D",true,false))
	var light := OmniLight3D.new()
	light.light_color=Color(1.0,.66,.32)
	light.light_energy=1.9
	light.omni_range=10
	light.position=Vector3(.68,2.9,0)
	node.add_child(light)
	fires.append(light)

## Many copies of one model without collision.
func scatter(part: String,spots: Array) -> void:
	var node: Node3D=(load(PARTS%part) as PackedScene).instantiate()
	for source: MeshInstance3D in node.find_children("*","MeshInstance3D",true,false):
		var mesh: Mesh=source.mesh.duplicate()
		for surface in mesh.get_surface_count():
			mesh.surface_set_material(surface,look(mesh.surface_get_material(surface).resource_name))
		var many := MultiMesh.new()
		many.transform_format=MultiMesh.TRANSFORM_3D
		many.mesh=mesh
		many.instance_count=spots.size()
		for i in spots.size():many.set_instance_transform(i,spots[i]*source.transform)
		var holder := MultiMeshInstance3D.new()
		holder.multimesh=many
		add_child(holder)
	node.free()

func night(on: bool) -> void:
	for fire in fires:fire.visible=on

## Points at even steps along an arc of the plan.
func joints_of(path: Array,step: float) -> PackedVector3Array:
	var points := PackedVector3Array()
	var along := PackedFloat32Array([0])
	for p in path:points.append(city.at(p))
	for i in range(1,points.size()):along.append(along[-1]+points[i].distance_to(points[i-1]))
	var count := roundi(along[-1]/step)
	var joints := PackedVector3Array()
	var next := 1
	for k in count+1:
		var goal := along[-1]*k/count
		while next<points.size()-1 and along[next]<goal:next+=1
		joints.append(points[next-1].lerp(points[next],(goal-along[next-1])/(along[next]-along[next-1])))
	return joints

## Low wall around the upper town, a turret every third joint.
func crown(path: Array) -> void:
	var joints := joints_of(path,8.0)
	for k in joints.size()-1:
		var a := joints[k]
		var b := joints[k+1]
		var dir: Vector3=city.flat(b-a).normalized()
		var outside := dir.cross(Vector3.UP)
		if outside.dot(city.flat(a))<0:outside=-outside
		place("crown_b" if k%3==1 else "crown_a",(a+b)*.5,outside,a.distance_to(b)/8.0)
		city.block((a+b)*.5-Vector3.UP*1.6,dir*(a.distance_to(b)*.5),outside*1.35,8.2)
		if k and k%3==0:
			place("crown_tower",a,city.flat(a/Vector3(1.14*1.14,1,1)).normalized())
			city.block(a-Vector3.UP*1.6,dir*1.75,outside*1.75,9)

## Wall along one arc of the plan. Stretches lie on chords, piers hide the joints.
func arc(path: Array) -> void:
	var joints := joints_of(path,STRETCH)
	var count := joints.size()-1
	for k in count:
		var a := joints[k]
		var b := joints[k+1]
		var dir: Vector3=city.flat(b-a).normalized()
		var outside := dir.cross(Vector3.UP)
		if outside.dot(city.flat(a))<0:outside=-outside
		place(ORDER[(k*5+count)%ORDER.size()],(a+b)*.5,outside,a.distance_to(b)/STRETCH)
		city.block((a+b)*.5-Vector3.UP*1.6,dir*(a.distance_to(b)*.5),outside*FACE,HIGH+1.6)
		# Kept off the parapets, nobody climbs up here yet.
		city.block((a+b)*.5+Vector3.UP*HIGH+outside*(FACE+.08),dir*(a.distance_to(b)*.5),outside*.28,1.6)
	for k in range(0,count+1,5):
		var last := k+5>count
		tower(joints[count] if last else joints[k],k/5)
	
func tower(p: Vector3,number: int) -> void:
	# The gatehouses have towers of their own.
	if absf(p.z)<16:return
	var outside: Vector3=city.flat(p/Vector3(1.14*1.14,1,1)).normalized()
	place("tower_b" if number%3==1 else "tower_a",p,outside)
	city.block(p+outside*.5-Vector3.UP*1.6,Vector3.UP.cross(outside)*3.0,outside*3.0,12.2)
