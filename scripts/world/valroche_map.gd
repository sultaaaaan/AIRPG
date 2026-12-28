extends Node3D
## One metre per Godot unit. Plan south is +Z. All surfaces share the castle atlas.
const PLAN = preload("res://data/valroche.json")
## Radius of the wall around the upper town on the plan.
const CROWN := 198.0
var data: Dictionary = PLAN.data
var atlas: ShaderMaterial
var surface := SurfaceTool.new()
## Grass and fallen leaves, in the ground material of the castle maps.
var soil := SurfaceTool.new()
var faces := PackedVector3Array()
var kinds := {}
var town_wall := preload("res://scripts/world/valroche_wall.gd").new()
var rocks := preload("res://scripts/world/valroche_rocks.gd").new()
var streets := preload("res://scripts/world/valroche_streets.gd").new()
var green := preload("res://scripts/world/valroche_green.gd").new()
var houses := preload("res://scripts/world/valroche_houses.gd").new()
var unit: float = data.scale
var rng := RandomNumberGenerator.new()
var stone := Color(.51,.49,.46)
var timber := Color(.38,.31,.24)

## Level places under the houses: number, centre, half sizes and height, found by squares of 20 m.
var pads := {}
const PAD_FLAT := 2.2
const PAD_EDGE := 5.4

## The hill with a level place under every house.
func height(x: float,z: float) -> float:
	var slope := natural(x,z)
	if z>=1132 or pads.is_empty():return slope
	var p := Vector2((x-750)*unit,(z-565)*unit)
	var total := 0.0
	var level := 0.0
	var strongest := 0.0
	for pad in pads.get(Vector2i((p/20).floor()),[]):
		var d: Vector2=p-pad.centre
		var out := Vector2(maxf(0,absf(d.dot(pad.u))-pad.half.x),maxf(0,absf(d.dot(pad.v))-pad.half.y)).length()
		if out>=PAD_EDGE:continue
		var w := 1.0-smoothstep(PAD_FLAT,PAD_EDGE,out)
		# Where two places meet, each keeps its own floor.
		var pull := w/(.02+out)
		total+=pull
		level+=pull*pad.level
		strongest=maxf(strongest,w)
	return lerpf(slope,level/total,strongest) if total>0 else slope

func level_ground() -> void:
	for b in data.buildings:
		if not b.floors:continue
		var spot: Dictionary=houses.spot(b)
		var out: Vector3=spot.outside
		var poly: Array=b.polygon
		var v := Vector2(out.x,out.z)
		var wide: float=at(poly[0],0).distance_to(at(poly[1],0))
		var deep: float=at(poly[1],0).distance_to(at(poly[2],0))
		var pad := {"centre":Vector2(spot.centre.x,spot.centre.z),"u":Vector2(-v.y,v.x),"v":v,"half":Vector2(wide,deep)*.5,"level":spot.level}
		var reach: float=pad.half.length()+PAD_EDGE
		var a := Vector2i(((pad.centre-Vector2.ONE*reach)/20).floor())
		var c := Vector2i(((pad.centre+Vector2.ONE*reach)/20).floor())
		for i in range(a.x,c.x+1):
			for k in range(a.y,c.y+1):
				if not pads.has(Vector2i(i,k)):pads[Vector2i(i,k)]=[]
				pads[Vector2i(i,k)].append(pad)

func natural(x: float,z: float) -> float:
	if z>=1132: return 3.0
	var r := Vector2((x-750)/1.14,z-565).length()
	var level := 38.0-14.0*clampf((r-100.0)/430.0,0,1)
	if z>1065:
		level=lerpf(level,24.0,smoothstep(1065,1082,z)*(1.0-smoothstep(10,24,absf(x-750))))
	return level

func at(p, h: float = -99.0) -> Vector3:
	return Vector3((p[0]-750)*unit, height(p[0],p[1]) if h==-99 else h,(p[1]-565)*unit)

func polar(r: float,a: float) -> Vector3:
	return at([750+1.14*r*cos(a),565+r*sin(a)])

func tri(a: Vector3,b: Vector3,c: Vector3,kind: String,col: Color,solid: bool=false) -> void:
	var n := (c-a).cross(b-a).normalized()
	if n.length_squared()<.1: return
	for v in [a,b,c]:
		var uv := Vector2(v.x,v.z)
		if absf(n.y)<.65:
			uv = Vector2(v.z,-v.y) if absf(n.x)>.7 else Vector2(v.x,-v.y)
		surface.set_color(col)
		surface.set_uv(uv)
		surface.set_uv2(Vector2(kinds[kind],0))
		surface.set_normal(n)
		surface.add_vertex(v)
		if solid: faces.append(v)

func turf(a: Vector3,b: Vector3,c: Vector3,d: Vector3) -> void:
	for v in [a,b,c,a,c,d]:
		var worn := sin(v.x*.031+2.0)*sin(v.z*.027)
		# Red is grass, green is litter. Bare and leafy patches drift over the fields.
		soil.set_color(Color(.72+.2*worn,.42-.16*worn,.5))
		soil.set_uv(Vector2(v.x,v.z))
		soil.set_normal(Vector3.UP)
		soil.add_vertex(v)
		faces.append(v)

func quad(a: Vector3,b: Vector3,c: Vector3,d: Vector3,kind: String,col: Color,solid: bool=false) -> void:
	tri(a,b,c,kind,col,solid)
	tri(a,c,d,kind,col,solid)

func slab(p: Vector3,u: Vector3,v: Vector3,h: float,kind: String,col: Color,solid: bool=false) -> void:
	var up := Vector3.UP*h
	var corners := [p-u-v,p+u-v,p+u+v,p-u+v]
	quad(corners[0]+up,corners[1]+up,corners[2]+up,corners[3]+up,kind,col,solid)
	for i in 4:
		var a: Vector3 = corners[i]
		var b: Vector3 = corners[(i+1)%4]
		quad(a,b,b+up,a+up,kind,col,solid)

## Collision without a picture, for the parts made in Blender.
func block(p: Vector3,u: Vector3,v: Vector3,h: float) -> void:
	var up := Vector3.UP*h
	var c := [p-u-v,p+u-v,p+u+v,p-u+v]
	faces.append_array(PackedVector3Array([c[0]+up,c[1]+up,c[2]+up,c[0]+up,c[2]+up,c[3]+up]))
	for i in 4:
		var a: Vector3 = c[i]
		var b: Vector3 = c[(i+1)%4]
		faces.append_array(PackedVector3Array([a,b,b+up,a,b+up,a+up]))

func box(p: Vector3,w: float,d: float,h: float,kind: String,col: Color,solid: bool=false) -> void:
	slab(p,Vector3.RIGHT*w*.5,Vector3.BACK*d*.5,h,kind,col,solid)

const CELL := 1.5
var cells := []

## Height of the drawn ground in metres of the scene, for paving that lies on it.
func ground(x: float,z: float) -> float:
	if cells.is_empty() or Vector2(x/1.14,z).length()>500*unit:return height(x/unit+750,z/unit+565)
	var u: float=x/CELL+(cells[0].size()-1)*.5
	var v: float=z/CELL+(cells.size()-1)*.5
	var i := int(u)
	var k := int(v)
	var a: float=cells[k][i].y
	var b: float=cells[k][i+1].y
	var c: float=cells[k+1][i+1].y
	var d: float=cells[k+1][i].y
	u-=i
	v-=k
	return a+(b-a)*u+(c-b)*v if u>v else a+(d-a)*v+(c-d)*u

## Ground inside the wall, fine enough to lie level under the houses.
func town_ground() -> void:
	var wide := ceili(504*1.14*unit/CELL)
	var deep := ceili(504*unit/CELL)
	var rows := cells
	for k in range(-deep,deep+1):
		var row := PackedVector3Array()
		for i in range(-wide,wide+1):
			var p := Vector2(i*CELL,k*CELL)
			row.append(Vector3(p.x,height(p.x/unit+750,p.y/unit+565),p.y))
		rows.append(row)
	var inside := func(v: Vector3) -> bool: return Vector2(v.x/1.14,v.z).length()<502*unit
	for k in rows.size()-1:
		for i in wide*2:
			var a: Vector3=rows[k][i]
			var b: Vector3=rows[k][i+1]
			var c: Vector3=rows[k+1][i+1]
			var d: Vector3=rows[k+1][i]
			if inside.call(a) or inside.call(b) or inside.call(c) or inside.call(d):turf(a,b,c,d)

func landscape() -> void:
	level_ground()
	town_ground()
	# Northern fields, upper plateau and southern rock face. The cliff follows
	# the ellipse between the two stairheads, then continues east and west.
	var steps := 180
	for k in steps:
		var a := TAU*k/steps
		var b := TAU*(k+1)/steps
		for r in [500,517]:
			var end := 517 if r==500 else mini(530,r+100)
			turf(polar(r,a),polar(end,a),polar(end,b),polar(r,b))
		var e := polar(530,a)
		var f := polar(530,b)
		if k<30 or k>=60:
			var u := Vector3(cos(a)*435,24,minf(435*sin(a),530*sin(PI/3)*unit))
			var v := Vector3(cos(b)*435,24,minf(435*sin(b),530*sin(PI/3)*unit))
			turf(e,u,v,f)
			if k==60:cliff(e,u)
			if k==29:cliff(f,v)
			e = u
			f = v
		cliff(e,f)
	# Low shelf at +3 extends beneath the stairs. Two canal basins stay open.
	box(at([750,1071],-2),1280*unit,180*unit,5,"flags",stone*.55,true)
	for span in [[110,490],[550,950],[1010,1390]]:
		box(at([(span[0]+span[1])*.5,1279],-2),(span[1]-span[0])*unit,236*unit,5,"flags",stone*.55,true)
	for x in [520,980]:
		for z in [1250,1368]:
			box(at([x,z],2.25),61*unit,7.92,.75,"wood",timber,true)
			for sign_z in [-1,1]:
				box(at([x,z+sign_z*11.5],3),60*unit,.23,.87,"wood",timber,true)
	for x in [170,370,555,945,1130,1330]:
		box(at([x,1423],2.18),7.92,53*unit,.82,"wood",timber,true)
	var water := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(1500,1500)
	water.mesh = plane
	var water_mat := CastleAtlas.shared("water").duplicate() as ShaderMaterial
	water_mat.set_shader_parameter("deep",Color("#142f39"))
	water_mat.set_shader_parameter("shallow",Color("#265363"))
	water.material_override=water_mat
	box(Vector3(0,-7,0),1500,1500,1,"dark",stone)
	add_child(water)

## Broken rock face. Ledges push out over the harbour, except beside the stairs and the lift.
func cliff(a: Vector3,b: Vector3) -> void:
	var down := Vector3.DOWN*27
	faces.append_array(PackedVector3Array([a,a+down,b+down,a,b+down,b]))
	var wide := maxi(1,ceili(a.distance_to(b)/2.6))
	var rows := []
	for i in 10:
		var row := PackedVector3Array()
		for k in wide+1:
			var p := a.lerp(b,float(k)/wide)
			var calm := 1.0
			for x in [-81.5,0.0,81.5]:calm=minf(calm,smoothstep(15.0,24.0,absf(p.x-x)) if p.z>100 else 1.0)
			var bulge := .5+.5*sin(p.x*.41+i*1.9)*sin(p.z*.37+i*2.7)+.5*sin(p.x*1.13+p.z*.9+i*4.1)
			# Beds of stone: every other one stands forward.
			bulge=(maxf(0,bulge)*1.5+(1.1 if i%3==1 else 0.0))*calm*(1.0 if i else 0.0)
			var y := -3.0*i+(sin(p.x*.7+p.z*.5+i*3.0)*.8*calm if i and i<9 else 0.0)
			row.append(p+flat(p).normalized()*bulge+Vector3.UP*y)
		rows.append(row)
	for i in 9:
		for k in wide:
			var tone := stone*(.78+.34*absf(sin(rows[i][k].x*3.1+i*7.7+rows[i][k].z)))
			tone.a=1
			quad(rows[i][k],rows[i+1][k],rows[i+1][k+1],rows[i][k+1],"rock",tone)

## What stands where, in cells of ten metres: [polygon or segment, half width].
var plots := {}
var taken := {}

func survey() -> void:
	var note := func(shape: PackedVector2Array,half: float) -> void:
		var low := shape[0]
		var high := shape[0]
		for p in shape:
			low=low.min(p)
			high=high.max(p)
		for x in range(floori((low.x-half-4)/10),floori((high.x+half+4)/10)+1):
			for z in range(floori((low.y-half-4)/10),floori((high.y+half+4)/10)+1):
				var cell := Vector2i(x,z)
				if not plots.has(cell):plots[cell]=[]
				plots[cell].append([shape,half])
	var spot := func(p) -> Vector2: return Vector2((p[0]-750)*unit,(p[1]-565)*unit)
	for i in data.roads.size():
		var line: Array=data.roads[i][0]
		for k in range(1,line.size()):note.call(PackedVector2Array([spot.call(line[k-1]),spot.call(line[k])]),data.roads[i][1]*unit*.5)
	for w in data.walls:
		for k in range(1,w[0].size()):note.call(PackedVector2Array([spot.call(w[0][k-1]),spot.call(w[0][k])]),3.8)
	for b in data.buildings:
		var poly := PackedVector2Array()
		for p in b.polygon:poly.append(spot.call(p))
		note.call(poly,.6)
	for way in ways:note.call(way,1.2)
	for p in data.lights+data.wells:take(at(p),.9)

## Ways from the doors to the streets, filled by doorstep().
var ways: Array[PackedVector2Array] = []

## Is a circle clear of streets, houses, walls, doorsteps and of everything placed so far?
func vacant(p: Vector3,r: float) -> bool:
	var q := Vector2(p.x,p.z)
	for item in plots.get(Vector2i((q/10).floor()),[]):
		var shape: PackedVector2Array=item[0]
		if shape.size()>2 and Geometry2D.is_point_in_polygon(q,shape):return false
		for k in shape.size() if shape.size()>2 else 1:
			if Geometry2D.get_closest_point_to_segment(q,shape[k],shape[(k+1)%shape.size()]).distance_to(q)<r+item[1]:return false
	var cell := Vector2i((q/10).floor())
	for x in range(-1,2):
		for z in range(-1,2):
			for other: Vector3 in taken.get(cell+Vector2i(x,z),[]):
				if Vector2(other.x,other.y).distance_to(q)<r+other.z:return false
	return true

## Marks a circle as occupied, r up to 5 m.
func take(p: Vector3,r: float) -> void:
	var cell := Vector2i((Vector2(p.x,p.z)/10).floor())
	if not taken.has(cell):taken[cell]=[]
	taken[cell].append(Vector3(p.x,p.z,r))

func path_points(path: Array) -> PackedVector3Array:
	var points := PackedVector3Array()
	for p in path: points.append(at(p))
	return points

# Individual stone treads share a smooth collision plane so the camera stays level.
func flight(a: Vector3,b: Vector3,width: float) -> void:
	var along := flat(b-a)
	var side := along.normalized().cross(Vector3.UP)
	var w := side*width*.5
	faces.append_array(PackedVector3Array([a-w,b-w,b+w,a-w,b+w,a+w]))
	var steps := 60
	for i in steps:
		var start := a.lerp(b,float(i)/steps)
		var end := a.lerp(b,float(i+1)/steps)
		var top := Vector3(end.x,start.y,end.z)
		quad(start-w,top-w,top+w,start+w,"flags",Color(.65,.61,.53))
		quad(top-w,end-w,end+w,top+w,"trim",stone*.62)
		var lip := top-along.normalized()*.055+Vector3.UP*.006
		quad(lip-w,top-w,top+w,lip+w,"trim",stone*1.55)
	for sign_side in [-1,1]:
		var outer: Vector3 = w*sign_side
		var inner: Vector3 = outer-side*sign_side*.42
		var up := Vector3.UP
		var low_a := Vector3(a.x,2.9,a.z)
		var low_b := Vector3(b.x,2.9,b.z)
		quad(low_a+outer,low_b+outer,b+outer+up,a+outer+up,"ashlar",stone,true)
		quad(a+inner,b+inner,b+inner+up,a+inner+up,"ashlar",stone,true)
		quad(a+outer+up,b+outer+up,b+inner+up,a+inner+up,"trim",stone*1.22,true)
		for point in [a,b]:
			var post: Vector3 = point+(outer+inner)*.5
			box(post-up*.3,.64,.64,1.56,"ashlar",stone,true)
			box(post+up*1.26,.8,.8,.16,"trim",stone*1.2)
	quad(a-w,a+w,Vector3(a.x,2.9,a.z)+w,Vector3(a.x,2.9,a.z)-w,"ashlar",stone,true)

func flat(v: Vector3) -> Vector3:
	return Vector3(v.x,0,v.z)

func port_stairs(plan: Dictionary) -> void:
	var x: float = plan.x
	var centre := at([x,1106],13.5)
	var width := 24*unit
	# Level threshold overlaps the curved cliff edge.
	box(at([x,1024],2.9),width,20*unit,21.1,"ashlar",stone,true)
	flight(at([x,1034],24),at([x,1094],13.5),width)
	box(centre-Vector3.UP*10.6,width,width,10.6,"ashlar",stone,true)
	box(centre-Vector3.UP*.2,width,width,.2,"flags",stone)
	box(centre+Vector3.BACK*(width*.5-.2),width,.4,1,"trim",stone,true)
	var side: int = plan.side
	box(centre-Vector3.RIGHT*side*(width*.5-.2),.4,width,1,"trim",stone,true)
	flight(at([x+side*12,1106],13.5),at([x+side*72,1106],3),16*unit)
	for k in [-1,1]:
		box(at([x+side*11.4,1106+k*10],13.5),.4,4*unit,1,"trim",stone,true)

func stair_path(plan: Dictionary) -> PackedVector3Array:
	var x: float = plan.x
	var side: int = plan.side
	var end := x+side*80
	return PackedVector3Array([at([x,plan.y],24),at([x,1034],24),at([x,1094],13.5),
		at([x,1106],13.5),at([x+side*12,1106],13.5),at([x+side*72,1106],3),at([end,1106],3),
		at([end,1149],3),at([plan.dock,1149],3),at([plan.dock,1250],3)])

## Paving draped over the slope: the plan gives long straight lines, the ground bends under them.
func strip(path: Array,width: float,number: int,quay: bool=false) -> void:
	var line := PackedVector2Array()
	for k in path.size():
		var p := Vector2((path[k][0]-750)*unit,(path[k][1]-565)*unit)
		if k:
			var from := line[-1]
			var steps := maxi(1,ceili(from.distance_to(p)/1.0))
			for s in range(1,steps+1):line.append(from.lerp(p,float(s)/steps))
		else:line.append(p)
	var closed := line[0].distance_to(line[-1])<.01
	# Crossing roads lie a hair apart, so they do not flicker.
	var lift := .07+.003*number
	var last := PackedVector3Array()
	for i in line.size():
		var before := line[i-1] if i else (line[-2] if closed else line[0])
		var after := line[i+1] if i+1<line.size() else (line[1] if closed else line[-1])
		var tangent := ((line[i]-before).normalized()+(after-line[i]).normalized()).normalized()
		var side := Vector2(-tangent.y,tangent.x)*width*.5
		var row := PackedVector3Array()
		for k in 9:
			var across := (k-4)*.25
			# Stones are missing here and there along the verge.
			if absf(across)==1.0 and not quay and i and i<line.size()-1:across*=1.0-.03*absf(sin(i*2.3+k)+sin(i*.9))
			var q := line[i]+side*across
			row.append(Vector3(q.x,(3.0 if quay else ground(q.x,q.y))+lift,q.y))
		if i:
			for k in 8:quad(last[k],last[k+1],row[k+1],row[k],"flags",stone)
		last=row

## Paved way from a door to the nearest street.
func doorstep(b: Dictionary) -> void:
	var entry := Vector2(b.entry[0],b.entry[1])
	var best := entry
	# The two holy places stand far back from the ring of the upper town.
	var near := (45.0 if int(b.id)<3 else 17.0)/unit
	for i in data.roads.size():
		if float(i) in data.stair_roads:continue
		var road: Array=data.roads[i][0]
		for k in range(1,road.size()):
			var q := Geometry2D.get_closest_point_to_segment(entry,Vector2(road[k-1][0],road[k-1][1]),Vector2(road[k][0],road[k][1]))
			if q.distance_to(entry)<near:
				near=q.distance_to(entry)
				best=q
	if best!=entry:ways.append(PackedVector2Array([(entry-Vector2(750,565))*unit,(best-Vector2(750,565))*unit]))
	if best!=entry:strip([[entry.x,entry.y],[best.x,best.y]],1.9,-3,entry.y>1132)

func building(b: Dictionary) -> void:
	var poly: Array=b.polygon
	var center := at([b.x,b.y])
	var u := flat(at(poly[1])-at(poly[0]))*.5
	var v := flat(at(poly[2])-at(poly[1]))*.5
	var roof_color := [Color(.26,.24,.23),Color(.32,.24,.20),Color(.27,.26,.25),Color(.36,.27,.23)][int(b.id)%4] as Color
	var h := float(b.floors)*3.2
	if b.id==1:h=15
	if b.id==72:h=7
	var eave := center+Vector3.UP*h
	var ridge := eave+Vector3.UP*minf(6,v.length()*.78)
	slab(center-Vector3.UP*1.8,u,v,h+1.8,"ashlar" if b.id<15 or b.id==72 else "plaster",stone*rng.randf_range(.52,.86),true)
	for s in [-1,1]:
		var side := v*float(s)
		if s==1:
			quad(eave+side+u,eave+side-u,ridge-u,ridge+u,"grain",roof_color*.16)
		else:
			quad(eave+side-u,eave+side+u,ridge+u,ridge-u,"grain",roof_color*.16)
		if b.id!=1 and b.id!=72:
			for edge in [-1,1]:
				var pillar: Vector3=center+u*.96*edge+side
				slab(pillar-Vector3.UP*.8,u.normalized()*.15,side.normalized()*.19,h+.8,"wood",timber)
		tri(eave+u*s-v,eave+u*s+v,ridge+u*s,"plaster",stone)
		slab(eave+side,u,side.normalized()*.17,.29,"wood",timber)
		for j in int(b.floors):
			for k in [-.68,-.35,.35,.68]:
				var pt: Vector3 = center+side+u*k+Vector3.UP*(j*3.2+1.16)
				slab(pt,u.normalized()*.41,side.normalized()*.12,1.25,"lamp" if rng.randf()<.19 else "dark",stone)
	for j in int(b.floors):
		slab(center+Vector3.UP*(j*3.2+3.08),u*1.02,v*1.02,.18,"wood",timber)
	if b.id!=1 and b.id!=72:
		box(eave+u*.56+Vector3.UP*.3,1.15,1.1,ridge.y-eave.y+1.35,"ashlar",stone)
	var door := at(b.entry)
	slab(door-Vector3.UP*.18,u.normalized()*.88,v.normalized()*.19,2.72,"wood",timber)
	if b.id==1:
		for s in [-1,1]:
			var tower: Vector3 = center+u*.72*s
			var top := 30 if s<0 else 20
			box(tower,7,8,top,"ashlar",stone)
			box(tower+Vector3.UP*top,7.5,8.5,.7,"trim",stone)
			for k in [-1,1]:
				box(tower+Vector3(k*1.6,top-6,4),1,.25,4.8,"dark",stone)
		for i in range(-4,5):
			for s in [-1,1]:
				box(center+Vector3(i*3,0,s*9.25),1.35,2.45,14,"trim",stone,true)
	if b.id==72:
		for k in range(-4,5):
			var c := center+v+u*k*.21
			slab(c,u.normalized()*.85,v.normalized()*.25,4.6,"dark",stone)
			slab(c+Vector3.UP*4.56,u.normalized()*.65,v.normalized()*.25,.56,"dark",stone)
			slab(c+Vector3.UP*5.06,u.normalized()*.35,v.normalized()*.25,.45,"dark",stone)
			slab(c+Vector3.UP*3.4+v.normalized()*.65,u.normalized()*.98,v.normalized()*.92,.2,"cloth",Color(.22,.07,.04))
			slab(c+v.normalized(),u.normalized()*.88,v.normalized()*.41,1,"wood",timber)
	if b.id in [3,11,120]:
		box(center,4.8,4.8,h+6,"ashlar",stone)

## Forest outside the wall and on the open ground inside, drawn in eight sectors.
func woods() -> void:
	var stands := {}
	for i in 1300:
		var p := Vector3(rng.randf_range(-330,330),24,rng.randf_range(-320,143))
		var r := Vector2(p.x/1.14,p.z).length()
		if p.x<40 and i>620:continue
		var range_ground := p.x>200 and p.x<242 and p.z>-122 and p.z<-40
		if r<187 or absf(p.z)<14 or range_ground or (p.x<0 and i%3):continue
		# The Black Forest stands thick to the east and north, the fields keep single trees.
		var part := "fir" if p.x>40 and rng.randf()<.78 else ["tree_a","tree_b","tree_b","tree_bare"][rng.randi()%4] as String
		var size := rng.randf_range(.75,1.45)
		var key := "%s|%d"%[part,int((atan2(p.z,p.x)+PI)/TAU*7.99)]
		if not stands.has(key):stands[key]=[]
		stands[key].append(Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3(size,size*rng.randf_range(.9,1.15),size)),p))
		block(p-Vector3.UP*.5,Vector3.RIGHT*.3,Vector3.BACK*.3,4)
	for key: String in stands:town_wall.scatter(key.get_slice("|",0),stands[key])

func sites() -> void:
	woods()
	for x in [520,980]:
		for z in [1250,1368]:
			for side in [-1,1]:
				for side_z in [-1,1]:
					box(at([x+28*side,z+11*side_z],3),.6,.6,1.6,"wood",timber)
	for p in data.wells:town_wall.place("well",at(p),flat(at(p)).normalized())
	for p in data.lights:
		var point := at(p)
		if p[1]==1118:point.y=13.5
		town_wall.lamp(point)
	for item in [[43,"park"],[44,"fountain"],[75,"arena"],[121,"range"]]:
		var b: Dictionary=data.buildings.filter(func(k):return int(k.id)==item[0])[0]
		town_wall.fires.append_array(town_wall.place(item[1],at([b.x,b.y]),Vector3.BACK).find_children("Flame*","MeshInstance3D",true,false))

func build() -> void:
	rng.seed=28
	for item in CastleAtlas.looks():
		kinds[item.name]=kinds.size()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	soil.begin(Mesh.PRIMITIVE_TRIANGLES)
	houses.city=self
	landscape()
	town_wall.city=self
	add_child(town_wall)
	add_child(houses)
	for w in data.walls:
		if w[1]>14:town_wall.arc(w[0])
		else:town_wall.crown(w[0])
	for side in [-1,1]:
		town_wall.gate(polar(530,PI if side<0 else 0.0),Vector3.RIGHT*side,"gate" if side<0 else "forest_gate")
		town_wall.gate(polar(CROWN,PI if side<0 else 0.0),Vector3.RIGHT*side,"crown_gate")
	for i in data.roads.size():
		if float(i) in data.stair_roads:continue
		var road: Array = data.roads[i]
		strip(road[0],road[1]*unit,i,float(i) in data.quay_roads)
	for plan in data.stairs:port_stairs(plan)
	for b in data.buildings:
		if not b.floors:continue
		doorstep(b)
		if houses.has(int(b.id)):houses.build(b)
		else:building(b)
	sites()
	survey()
	# The order matters: rocks, then what people put in the streets, then what grows between.
	for part: Node3D in [rocks,streets,green]:
		part.city=self
		add_child(part)
		part.build()
	surface.generate_tangents()
	var visual := MeshInstance3D.new()
	visual.mesh=surface.commit()
	# The castle cloud map covers one courtyard. Avoid stretched border pixels on the coast.
	atlas = CastleAtlas.shared("castle_atlas").duplicate() as ShaderMaterial
	atlas.set_shader_parameter("light_map",null)
	visual.material_override=atlas
	add_child(visual)
	soil.generate_tangents()
	var land := MeshInstance3D.new()
	land.mesh=soil.commit()
	land.material_override=town_wall.look("ground")
	land.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(land)
	var body := StaticBody3D.new()
	var col := CollisionShape3D.new()
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision=true
	shape.set_faces(faces)
	col.shape=shape
	body.add_child(col)
	add_child(body)

