extends Node3D
## Houses of Valroche with their rooms, models from tools/castle/city_houses.py.
## +Z of a model leads out of its door. Furniture, lights and doors follow the player.
const MODEL := "res://assets/castle/city/house_%03d.glb"
const THING := "res://assets/castle/city/things/%s.glb"
## Written by tools/castle/city_rooms.py: rooms, things [name, x, y, z, yaw], lights, hinge of the door, way in.
const ROOMS = preload("res://data/valroche_rooms.json")
## Furniture comes and goes at these distances from the walls, lights burn close by only.
const NEAR := 16.0
const FAR := 28.0
const LIT := 9.0
## Rooms behind doors that always stand open are seen from this far.
const OPEN_FAR := 90.0
## Yards and ivy are small, they fade out behind the next street.
const YARD_FAR := 170.0
const DOOR_REACH := 2.6
const PER_FRAME := 10
var city: Node3D
## The hero in the game. Without one the rooms follow the camera.
var viewer: Node3D
## number: {node, half, door, hinge, open, things, lights, ready, next}
var homes := {}
## Panes that show the day from inside.
var days: Array[Node3D] = []
var wait := 0.0

func has(number: int) -> bool:
	return ResourceLoader.exists(MODEL%number)

var levels := {}

## The street before the door counts. Where another one passes a side wall at a different height, the house meets both halfway.
func street_level(b: Dictionary,front: Vector3) -> float:
	if levels.has(b.id):return levels[b.id]
	var level: float=city.bed(Vector2(front.x,front.z),front.y)
	var most := 0.0
	for m in 4:
		for f in 5:
			var p: Array=b.polygon[m]
			var q: Array=b.polygon[(m+1)%4]
			var at: Vector2=Vector2(lerpf(p[0],q[0],f*.25)-750,lerpf(p[1],q[1],f*.25)-565)*city.unit
			if city.road_gap(at)>2.5:continue
			var gap: float=city.bed(at,level)-level
			if absf(gap)>absf(most):most=gap
	if absf(most)>1.2:level+=most*.5
	levels[b.id]=level
	return level

## Where a house stands: its centre, the way out of the door and the height of the ground there.
func spot(b: Dictionary) -> Dictionary:
	var poly: Array=b.polygon
	var ground := func(p) -> Vector3: return city.at(p,city.natural(p[0],p[1]))
	var entry: Vector3=ground.call(b.entry)
	var centre: Vector3=(ground.call(poly[0])+ground.call(poly[2]))*.5
	# The door is on side 0 or on the opposite side 2 of the plan.
	var near: Vector3=(ground.call(poly[0])+ground.call(poly[1]))*.5
	var far: Vector3=(ground.call(poly[2])+ground.call(poly[3]))*.5
	var front := near if near.distance_to(entry)<far.distance_to(entry) else far
	# Houses keep to the level of their street.
	var level: float=street_level(b,front) if b.y<1090 else front.y
	if int(b.id)==72:
		# The market hall opens with broad steps right on the street.
		var street: Vector3=front+city.flat(front-centre).normalized()*4.6
		level=city.bed(Vector2(street.x,street.z),city.natural(street.x/city.unit+750,street.z/city.unit+565))
	return {"centre":centre,"level":level,"outside":city.flat(front-centre).normalized()}

func build(b: Dictionary) -> void:
	var number := int(b.id)
	var place := spot(b)
	var node: Node3D=city.town_wall.place(MODEL%number,Vector3(place.centre.x,place.level+.03,place.centre.z),place.outside)
	node.name="House%03d"%number
	city.town_wall.fires.append_array(node.find_children("Flame*","MeshInstance3D",true,false))
	days.append_array(node.find_children("Daylight*","MeshInstance3D",true,false))
	if ROOMS.data.has(str(number)):
		var poly: Array=b.polygon
		var plan: Dictionary=ROOMS.data[str(number)]
		var doors: Array=node.find_children("Door*","MeshInstance3D",true,false)
		homes[number]={"node":node,"plan":plan,"half":Vector2(city.at(poly[0],0).distance_to(city.at(poly[1],0)),city.at(poly[1],0).distance_to(city.at(poly[2],0)))*.5,
			"rooms":node.find_children("inside*","MeshInstance3D",true,false),"doors":doors,"open":0.0,"things":null,"lights":null,"next":0}
		for mesh: MeshInstance3D in homes[number].rooms:mesh.visible=false
	for part in ["yard*","leaves*"]:
		for mesh: MeshInstance3D in node.find_children(part,"MeshInstance3D",true,false):mesh.visibility_range_end=YARD_FAR
	if number==120:
		# The harbour light is seen from the whole bay.
		var beacon := OmniLight3D.new()
		beacon.light_color=Color(1.0,.62,.28)
		beacon.light_energy=7.0
		beacon.omni_range=70
		beacon.position=Vector3(-4.65,27.5,-.4)
		node.add_child(beacon)
		city.town_wall.fires.append(beacon)

func night(on: bool) -> void:
	for pane in days:pane.visible=not on

func _process(delta: float) -> void:
	var eye: Node3D=viewer if is_instance_valid(viewer) else get_viewport().get_camera_3d()
	if not eye:return
	var seen := eye.global_position+(Vector3.UP*1.6 if eye==viewer else Vector3.ZERO)
	wait-=delta
	for number: int in homes:
		var home: Dictionary=homes[number]
		if home.next>0:furnish(home,PER_FRAME)
	if wait<=0:
		wait=.25
		for number: int in homes:follow(homes[number],seen)
	for number: int in homes:
		var home: Dictionary=homes[number]
		if home.things or home.open>0:swing(home,seen,delta)

func gap(home: Dictionary,p: Vector3) -> float:
	var q: Vector3=home.node.to_local(p)
	var out := Vector2(maxf(0,absf(q.x)-home.half.x),maxf(0,absf(q.z)-home.half.y)).length()
	return maxf(out,q.y-25.0)

func follow(home: Dictionary,p: Vector3) -> void:
	var away := gap(home,p)
	for mesh: MeshInstance3D in home.rooms:mesh.visible=away<(FAR if home.plan.door!=null else OPEN_FAR)
	if away>FAR and home.things:
		home.things.queue_free()
		home.things=null
		home.lights=null
		home.next=0
	elif away<NEAR and not home.things:
		home.things=Node3D.new()
		home.node.add_child(home.things)
		home.lights=Node3D.new()
		home.things.add_child(home.lights)
		for item in home.plan.lights:
			var lamp := OmniLight3D.new()
			lamp.light_color=Color(1.0,.73,.46)
			lamp.position=Vector3(item[0],item[1],item[2])
			lamp.light_energy=item[3]
			lamp.omni_range=item[4]
			lamp.light_volumetric_fog_energy=0.0
			home.lights.add_child(lamp)
		home.next=1
	if home.lights:home.lights.visible=away<LIT

## Puts in the next few things. The count starts at one, zero means the rooms are done.
func furnish(home: Dictionary,count: int) -> void:
	var list: Array=home.plan.things
	for i in range(home.next-1,mini(list.size(),home.next-1+count)):
		var item: Array=list[i]
		var node: Node3D=(load(THING%item[0]) as PackedScene).instantiate()
		for mesh: MeshInstance3D in node.find_children("*","MeshInstance3D",true,false):
			for surface in mesh.mesh.get_surface_count():
				mesh.set_surface_override_material(surface,city.town_wall.look(mesh.mesh.surface_get_material(surface).resource_name))
			mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		node.set_meta(&"kind",item[0])
		node.transform=Transform3D(Basis(Vector3.UP,deg_to_rad(item[4])),Vector3(item[1],item[2],item[3]))
		home.things.add_child(node)
	home.next=home.next+count if home.next-1+count<list.size() else 0

## The door opens into the house in front of the player and falls shut behind.
func swing(home: Dictionary,p: Vector3,delta: float) -> void:
	if home.plan.door==null:return
	var hinge := Vector3(home.plan.door[0],home.plan.door[1],home.plan.door[2])
	var q: Vector3=home.node.to_local(p)
	var near := Vector2(q.x-hinge.x-.6,q.z-hinge.z).length()<DOOR_REACH and absf(q.y-1.7)<2.0
	var turn := move_toward(home.open,1.0 if near else 0.0,delta*2.2)
	if turn==home.open:return
	home.open=turn
	var basis := Basis(Vector3.UP,smoothstep(0,1,turn)*1.6)
	for leaf: MeshInstance3D in home.doors:leaf.transform=Transform3D(basis,hinge-basis*hinge)

## Heights of the floors in the model, from the ground up.
func floors(home: Dictionary) -> Array:
	if not home.has("floors"):
		var list := []
		for room: Array in home.plan.rooms:
			if not room[5] in list:list.append(room[5])
		list.sort()
		home.floors=list
	return home.floors

## The storey somebody stands on: {floor, top, loft, area}, in the model. Empty on a roof. On the stairs the next one counts from the middle.
func storey(home: Dictionary,p: Vector3) -> Dictionary:
	var y: float=home.node.to_local(p).y
	var list := floors(home)
	var k := 0
	for i in list.size():
		if y>list[i]-1.4:k=i
	if y>list[-1]+3.2:return {}
	var loft := false
	var area := Rect2()
	for room: Array in home.plan.rooms:
		if room[5]!=list[k]:continue
		if str(room[0]).begins_with("loft"):loft=true
		var part := Rect2(room[1],room[3],room[2]-room[1],room[4]-room[3])
		area=area.merge(part) if area.has_area() else part
	return {"floor":list[k],"top":list[k]+2.5 if k==list.size()-1 else minf(list[k]+2.6,list[k+1]-.46),"loft":loft,"area":area}

## Lamps shine and things on the walls hang only where the storey is seen. An empty storey shows all of them.
func only(home: Dictionary,at: Dictionary,eye: Vector2) -> void:
	if not home.things or home.next>0:return
	var i := 0
	for child: Node3D in home.things.get_children():
		if child==home.lights:
			for lamp: Node3D in child.get_children():lamp.visible=at.is_empty() or (lamp.position.y>at.floor-.2 and lamp.position.y<at.floor+3.05)
			continue
		var kind := str(child.get_meta(&"kind",""))
		var here: bool=at.is_empty() or (child.position.y>at.floor-.3 and child.position.y<at.floor+3.0)
		if here and not at.is_empty() and (kind in ["sconce","chandelier"] or kind.begins_with("tapestry")):
			# The wall behind is gone, or the ceiling.
			here=kind!="chandelier" and not ((eye.x>.22 and at.area.end.x-child.position.x<.7) or (eye.x<-.22 and child.position.x-at.area.position.x<.7) or (eye.y>.22 and at.area.end.y-child.position.z<.7) or (eye.y<-.22 and child.position.z-at.area.position.y<.7))
		child.visible=here

## Everything at once, for checks and pictures.
func show_now(number: int,p: Vector3) -> void:
	var home: Dictionary=homes[number]
	follow(home,p)
	if home.next:furnish(home,10000)
