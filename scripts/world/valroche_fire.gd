extends Node3D
## Living fire of Valroche. The `Flame` mesh of a model is exchanged for a few quads that turn to the eye,
## assets/castle/fire.gdshader does the rest. No new nodes for them, one material, one mesh per model.
const SHADER := preload("res://assets/castle/fire.gdshader")
enum Kind {FIRE,CANDLE,HALO,SPARK}
## Fires of things that only glow, and a broader one for the hearths: foot, width and height of every flame.
const COALS := {
	"hearthfire":[[Vector3(.02,.1,-.08),.74,.88],[Vector3(-.26,.1,.02),.5,.6],[Vector3(.27,.1,.04),.5,.54],[Vector3(0,.09,.12),.5,.4]],
	"forge":[[Vector3(-.42,.83,.05),.42,.26],[Vector3(-.12,.84,-.14),.5,.38],[Vector3(.14,.83,.12),.44,.3],[Vector3(.42,.83,-.05),.4,.24]],
	"oven":[[Vector3(-.13,.88,.6),.3,.3],[Vector3(.11,.88,.62),.32,.36]],
	"cauldron":[[Vector3(-.2,.1,.12),.34,.42],[Vector3(.2,.1,.1),.34,.4],[Vector3(0,.1,-.22),.36,.45]]}
const SPARKS := 4
## This many lights around the eye tremble.
const TREMBLE := 8
const TREMBLE_FAR := 25.0
var city: Node3D
var air: Node3D
static var material: ShaderMaterial
## Mesh of a model or name of a thing -> its fire.
static var made := {}
var wait := 0.0
var clock := 0.0
var lamps: Array[OmniLight3D] = []
var moving: Array[OmniLight3D] = []

func build() -> void:
	material=ShaderMaterial.new()
	material.shader=SHADER
	material.set_shader_parameter("noise_map",CastleAtlas.noise())
	# Among the looks of the town it learns about the open storey and the window around the hero.
	city.town_wall.looks["fire"]=material
	for node in city.town_wall.fires:
		if node is MeshInstance3D:burn(node)
		elif node is OmniLight3D:lamps.append(node)

func tick(delta: float) -> void:
	clock+=delta
	wait-=delta
	if wait<=0:
		wait=.3
		for home: Dictionary in city.houses.homes.values():
			if home.things:kindle(home.things)
		choose()
	for lamp in moving:
		if not is_instance_valid(lamp):continue
		var t: float=clock+float(lamp.get_instance_id()%997)
		lamp.light_energy=lamp.get_meta(&"steady")*(1.0+.07*sin(t*7.3)+.05*sin(t*12.7+1.3)+.05*sin(t*3.1))

## Lights the things that came since the last time. The first child of the holder are the lamps.
static func kindle(holder: Node3D) -> void:
	var count := holder.get_child_count()
	for i in range(holder.get_meta(&"kindled",0),count):
		var thing := holder.get_child(i)
		var kind := str(thing.get_meta(&"kind",""))
		if COALS.has(kind):
			var fire := thing.find_child("Flame*",true,false) as MeshInstance3D
			if not fire:
				fire=MeshInstance3D.new()
				fire.name="Flame"
				thing.add_child(fire)
			if not made.has(kind):made[kind]=weave(COALS[kind].map(func(f: Array) -> Array: return [f[0],f[1],f[2],Kind.FIRE]))
			dress(fire,made[kind])
			continue
		for part in thing.get_children():
			if part is MeshInstance3D and part.name.begins_with("Flame"):burn(part)
	holder.set_meta(&"kindled",count)

## Exchanges the solid flame of a model.
static func burn(node: MeshInstance3D) -> void:
	if not node.mesh or node.has_meta(&"burns"):return
	if not made.has(node.mesh):made[node.mesh]=weave(flames(node.mesh))
	dress(node,made[node.mesh])

static func dress(node: MeshInstance3D,mesh: Mesh) -> void:
	for i in node.get_surface_override_material_count():node.set_surface_override_material(i,null)
	node.mesh=mesh
	node.material_override=material
	node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.set_meta(&"burns",true)

## Finds the separate flames of a mesh: [foot, width, height, kind].
static func flames(mesh: Mesh) -> Array:
	var ids := {}
	var root: Array[int]=[]
	var find := func(i: int) -> int:
		while root[i]!=i:
			root[i]=root[root[i]]
			i=root[i]
		return i
	var points: Array[Vector3]=[]
	for s in mesh.get_surface_count():
		var arrays := mesh.surface_get_arrays(s)
		var vertices: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
		var index := PackedInt32Array()
		if arrays[Mesh.ARRAY_INDEX]:index=arrays[Mesh.ARRAY_INDEX]
		else:index=PackedInt32Array(range(vertices.size()))
		for k in range(0,index.size(),3):
			var first := -1
			for j in 3:
				var p := vertices[index[k+j]]
				var key := (p*500.0).round()
				if not ids.has(key):
					ids[key]=root.size()
					root.append(root.size())
					points.append(p)
				var top: int=find.call(ids[key])
				if first<0:first=top
				else:root[top]=find.call(first)
	var boxes := {}
	for i in points.size():
		var r: int=find.call(i)
		boxes[r]=boxes[r].expand(points[i]) if boxes.has(r) else AABB(points[i],Vector3.ZERO)
	var parts: Array=boxes.values()
	parts.sort_custom(func(a: AABB,b: AABB) -> bool: return a.size.x*a.size.y>b.size.x*b.size.y)
	# Small tongues belong to the big flame they stand in.
	var whole := []
	for box: AABB in parts:
		var c := box.get_center()
		var mine := false
		for item in whole:
			var b: AABB=item[0]
			var d := c-b.get_center()
			if Vector2(d.x,d.z).length()<maxf(b.size.x,b.size.z)*.47 and box.position.y<b.end.y and box.end.y>b.position.y:
				item[1]+=1
				mine=true
				break
		if not mine:whole.append([box,1])
	var found := []
	for item in whole:
		var b: AABB=item[0]
		var foot := Vector3(b.get_center().x,b.position.y,b.get_center().z)
		var wide := maxf(b.size.x,b.size.z)
		if wide<.08:
			found.append([foot,maxf(.055,wide*1.3),maxf(.115,b.size.y*1.25),Kind.CANDLE])
			found.append([foot+Vector3.UP*b.size.y*.5,.42,.42,Kind.HALO])
		elif item[1]==1:
			# Behind the bars of a lantern: a small flame and the glow of the horn panes.
			found.append([foot+Vector3.UP*b.size.y*.12,wide*.6,minf(b.size.y*.8,wide*1.3),Kind.CANDLE])
			found.append([foot+Vector3.UP*b.size.y*.5,maxf(.7,wide*4.0),maxf(.8,wide*4.5),Kind.HALO])
		else:found.append([foot-Vector3.UP*b.size.y*.06,wide*1.75,b.size.y*1.45,Kind.FIRE])
	return found

## One mesh of quads for all flames of a model.
static func weave(list: Array) -> ArrayMesh:
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	var vertices := PackedVector3Array()
	var uv := PackedVector2Array()
	var sizes := PackedVector2Array()
	var colours := PackedColorArray()
	var index := PackedInt32Array()
	var bounds := AABB(list[0][0],Vector3.ZERO)
	var quads := list.duplicate()
	var largest: Array=list[0]
	for f: Array in list:
		if f[1]*f[2]>largest[1]*largest[2]:largest=f
	if largest[3]==Kind.FIRE:
		for i in SPARKS:quads.append([largest[0],largest[1],largest[2],Kind.SPARK])
	# Glow first, the flames over it.
	quads.sort_custom(func(a: Array,b: Array) -> bool: return a[3]==Kind.HALO and b[3]!=Kind.HALO)
	for i in quads.size():
		var f: Array=quads[i]
		var from := vertices.size()
		for corner: Vector2 in [Vector2(-1,0),Vector2(1,0),Vector2(1,1),Vector2(-1,1)]:
			vertices.append(f[0])
			uv.append(corner)
			sizes.append(Vector2(f[1],f[2]))
			colours.append(Color(f[3]/4.0,float(i%16)/16.0,0))
		index.append_array([from,from+1,from+2,from,from+2,from+3])
		bounds=bounds.merge(AABB(f[0],Vector3.ZERO).grow(maxf(f[1],f[2]*(1.9 if f[3]==Kind.SPARK else 1.0))))
	arrays[Mesh.ARRAY_VERTEX]=vertices
	arrays[Mesh.ARRAY_TEX_UV]=uv
	arrays[Mesh.ARRAY_TEX_UV2]=sizes
	arrays[Mesh.ARRAY_COLOR]=colours
	arrays[Mesh.ARRAY_INDEX]=index
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES,arrays)
	mesh.custom_aabb=bounds
	return mesh

## The nearest burning lights tremble, the others stand still at their own strength.
func choose() -> void:
	var near := []
	for lamp in lamps:
		if is_instance_valid(lamp):weigh(lamp,near)
	for home: Dictionary in city.houses.homes.values():
		if home.lights and home.lights.visible:
			for lamp in home.lights.get_children():weigh(lamp,near)
	near.sort_custom(func(a: Array,b: Array) -> bool: return a[0]<b[0])
	var next: Array[OmniLight3D]=[]
	for item in near.slice(0,TREMBLE):next.append(item[1])
	for lamp in moving:
		if is_instance_valid(lamp) and not lamp in next:lamp.light_energy=lamp.get_meta(&"steady")
	for lamp in next:
		if not lamp.has_meta(&"steady"):lamp.set_meta(&"steady",lamp.light_energy)
	moving=next

func weigh(lamp: OmniLight3D,near: Array) -> void:
	if not lamp.visible:return
	var d := lamp.global_position.distance_squared_to(air.eye)
	if d<TREMBLE_FAR*TREMBLE_FAR:near.append([d,lamp])
