extends Node3D
## One metre per Godot unit. Plan south is +Z. All surfaces share the castle atlas.
const PLAN = preload("res://data/valroche.json")
const PORT := preload("res://scripts/world/valroche_port_spots.gd")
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
var harbour := preload("res://scripts/world/valroche_harbour.gd").new()
var green := preload("res://scripts/world/valroche_green.gd").new()
var houses := preload("res://scripts/world/valroche_houses.gd").new()
var detail := preload("res://scripts/world/valroche_detail.gd").new()
var unit: float = data.scale
var rng := RandomNumberGenerator.new()
var stone := Color(.51,.49,.46)
var timber := Color(.38,.31,.24)

## Level places under the houses: number, centre, half sizes and height, found by squares of 20 m.
var pads := {}
const PAD_FLAT := 2.2
const PAD_EDGE := 5.4
## Metres beside a street in which its level goes over into the hill.
const BANK := 4.5

## The hill with a level place under every house. Streets keep their own slope between the houses.
func height(x: float,z: float) -> float:
	var slope := natural(x,z)
	if pads.is_empty():return slope
	var p := Vector2((x-750)*unit,(z-565)*unit)
	if z<1090:slope=bed(p,slope)
	var total := 0.0
	var level := 0.0
	var strongest := 0.0
	var floors := INF
	var gap := INF
	for pad in pads.get(Vector2i((p/20).floor()),[]):
		var d: Vector2=p-pad.centre
		var out := Vector2(maxf(0,absf(d.dot(pad.u))-pad.half.x),maxf(0,absf(d.dot(pad.v))-pad.half.y)).length()
		if pad.round:out=maxf(0,d.length()-pad.half.x)
		if out>=PAD_EDGE:continue
		# Beside a wall the ground never rises above the floor behind it.
		if gap==INF:gap=road_gap(p)
		if out<(1.6 if gap>0 else .8):floors=minf(floors,pad.level)
		var w := (1.0-smoothstep(PAD_FLAT,PAD_EDGE,out))*(smoothstep(-.2,2.2,gap) if z<1090 else smoothstep(-1.5,1.2,gap))
		# Where two places meet, each keeps its own floor.
		var pull := w/(.02+out)
		total+=pull
		level+=pull*pad.level
		strongest=maxf(strongest,w)
	if total>0:slope=lerpf(slope,level/total,strongest)
	if floors<INF:return minf(slope,floors) if gap<=0 and z<1090 else floors
	return slope

## Streets lie level from side to side and climb only along their way, the banks beside them take up the rest.
func bed(p: Vector2,slope: float) -> float:
	var total := 0.0
	var level := 0.0
	var strongest := 0.0
	for item in tracks.get(Vector2i((p/10).floor()),[]):
		var c := Geometry2D.get_closest_point_to_segment(p,item[0],item[1])
		var out := maxf(0,c.distance_to(p)-item[2]-.3)
		if out>=BANK:continue
		var w := 1.0-smoothstep(0,BANK,out)
		var pull := w/(.3+out)
		total+=pull
		level+=pull*natural(c.x/unit+750,c.y/unit+565)
		strongest=maxf(strongest,w)
	return lerpf(slope,level/total,strongest) if total>0 else slope

## Axes of the streets in cells of ten metres: [from, to, half width].
var tracks := {}

func survey_roads() -> void:
	for i in data.roads.size():
		if float(i) in data.stair_roads:continue
		var line: Array=data.roads[i][0]
		var half: float=data.roads[i][1]*unit*.5
		for k in range(1,line.size()):
			var a := Vector2(line[k-1][0]-750,line[k-1][1]-565)*unit
			var b := Vector2(line[k][0]-750,line[k][1]-565)*unit
			for x in range(floori((minf(a.x,b.x)-30)/10),floori((maxf(a.x,b.x)+30)/10)+1):
				for z in range(floori((minf(a.y,b.y)-30)/10),floori((maxf(a.y,b.y)+30)/10)+1):
					var cell := Vector2i(x,z)
					if Geometry2D.get_closest_point_to_segment(Vector2(x*10+5,z*10+5),a,b).distance_to(Vector2(x*10+5,z*10+5))>38:continue
					if not tracks.has(cell):tracks[cell]=[]
					tracks[cell].append([a,b,half])

## Metres to the verge of the nearest street, negative on the paving, at most 30.
func road_gap(p: Vector2) -> float:
	var best := 30.0
	for item in tracks.get(Vector2i((p/10).floor()),[]):
		best=minf(best,Geometry2D.get_closest_point_to_segment(p,item[0],item[1]).distance_to(p)-item[2])
	return best

func level_ground() -> void:
	survey_roads()
	for b in data.buildings:
		if not b.floors and not int(b.id) in [44,75,121]:continue
		var spot: Dictionary=houses.spot(b)
		if not b.floors:spot.level=natural(b.x,b.y)
		var out: Vector3=spot.outside
		var poly: Array=b.polygon
		var v := Vector2(out.x,out.z)
		var wide: float=at(poly[0],0).distance_to(at(poly[1],0))
		var deep: float=at(poly[1],0).distance_to(at(poly[2],0))
		var pad := {"centre":Vector2(spot.centre.x,spot.centre.z),"u":Vector2(-v.y,v.x),"v":v,"half":Vector2(wide,deep)*.5,"level":spot.level,"round":int(b.id) in [44,75]}
		if pad.round:
			# Round places: the corners of the plan are points of a circle.
			pad.centre=Vector2(b.x-750,b.y-565)*unit
			pad.half=Vector2.ONE*(4.0 if int(b.id)==44 else 12.8)
		if int(b.id)==72:
			pad.centre+=v*2.3
			pad.half.y+=2.3
		var reach: float=pad.half.length()+PAD_EDGE
		var a := Vector2i(((pad.centre-Vector2.ONE*reach)/20).floor())
		var c := Vector2i(((pad.centre+Vector2.ONE*reach)/20).floor())
		for i in range(a.x,c.x+1):
			for k in range(a.y,c.y+1):
				if not pads.has(Vector2i(i,k)):pads[Vector2i(i,k)]=[]
				pads[Vector2i(i,k)].append(pad)

## Edge of the upper plateau over the port in metres: z for every x. The rock stands close behind the last lane,
## draws back around the lift and keeps straight behind the stairs.
func rim_line(x: float) -> float:
	var a := absf(x)
	var z := 182.0+1.4*sin(x*.047+1)+.9*sin(x*.11)
	z=lerpf(z,183.2,smoothstep(38,48,a)*(1.0-smoothstep(106,116,a)))
	z=lerpf(174.9,z,smoothstep(7.5,15,a))
	return lerpf(z,151.5,smoothstep(214,262,a))

## Height of the town hill by the distance from the cathedral on the plan: a steep crown, then two broad
## steps that carry the ring streets. The walls stand level.
const HILL := [[0,46.4],[120,46.0],[160,44.4],[190,42.2],[206,42.0],[286,35.7],[314,35.2],[407,29.5],[435,28.8],[492,24.0],[9999,24.0]]
## Hollows and humps.
var waves := FastNoiseLite.new()

func natural(x: float,z: float) -> float:
	var p := Vector2((x-750)*unit,(z-565)*unit)
	if z>=1132 or z>1090 and absf(p.x)<212 and p.y>rim_line(p.x)+.5:return port_level(p.x,p.y)
	var r := Vector2((x-750)/1.14,z-565).length()
	var level := 24.0
	if r<500:
		var i := 1
		while HILL[i][0]<r:i+=1
		level=lerpf(HILL[i-1][1],HILL[i][1],(r-HILL[i-1][0])/(HILL[i][0]-HILL[i-1][0]))
		# The street from the market to the upper dock stays easy for carts, so do both gates.
		var calm := smoothstep(6,34,absf(r-198))*(1.0-smoothstep(455,492,r))*(.45 if r<198 else 1.0)
		level+=calm*(waves.get_noise_2d(p.x,p.y)*5.2+waves.get_noise_2d(p.x*2.3+400,p.y*2.3)*1.1)
	elif r>540:
		var free := minf(435-p.length(),rim_line(p.x)-p.y if absf(p.x)<262 else 60.0)
		var hill := smoothstep(540,640,r)*smoothstep(3,30,free)*smoothstep(52,75,p.distance_to(Vector2(222,-82)))
		if hill>0:
			hill*=smoothstep(3,24,road_gap(p))
			level+=hill*(3.0+waves.get_noise_2d(p.x*.8-300,p.y*.8)*15.0)
	return level

## The harbour climbs in two steps from the quay to the rock, west and east of the hollow under the lift.
func port_level(x: float,z: float) -> float:
	var a := smoothstep(12,40,absf(x-6))*(1.0-smoothstep(194,209,absf(x)))
	if a<=0 or z>=259:return 3.0
	var rise := 1.5*(1.0-smoothstep(231,257,z))+2.1*(1.0-smoothstep(202,223,z))
	rise+=(.45*sin(x*.071+.6)+.3*sin(x*.13+z*.06))*(1.0-smoothstep(236,257,z))
	return 3.0+a*maxf(0,rise)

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

## The same for the harbour, from under the rock to the edge of the quay.
var quays := []
const QUAY_X := 211.5
const QUAY_Z := 171.0

func between(grid: Array,u: float,v: float) -> float:
	var k := clampi(int(v),0,grid.size()-2)
	var i := clampi(int(u),0,grid[0].size()-2)
	u=clampf(u-i,0,1)
	v=clampf(v-k,0,1)
	var a: float=grid[k][i].y
	var b: float=grid[k][i+1].y
	var c: float=grid[k+1][i+1].y
	var d: float=grid[k+1][i].y
	return a+(b-a)*u+(c-b)*v if u>v else a+(d-a)*v+(c-d)*u

func port_ground(x: float,z: float) -> float:
	return between(quays,(x+QUAY_X)/CELL,(z-QUAY_Z)/CELL)

## Height of the drawn ground in metres of the scene, for paving that lies on it.
func ground(x: float,z: float) -> float:
	if quays and absf(x)<QUAY_X and z>rim_line(x)+.5 and z>QUAY_Z:return port_ground(x,z) if z<274.5 else 3.0
	if cells.is_empty() or Vector2(x/1.14,z).length()>500*unit:return height(x/unit+750,z/unit+565)
	return between(cells,x/CELL+(cells[0].size()-1)*.5,z/CELL+(cells.size()-1)*.5)

## The canals are cut out, their walls reach up to the paving.
func harbour_ground() -> void:
	var wide := int(QUAY_X/CELL)*2
	var deep := 69
	for k in deep+1:
		var row := PackedVector3Array()
		for i in wide+1:
			var p := Vector2(i*CELL-QUAY_X,minf(QUAY_Z+k*CELL,274.56))
			for side in [-1,1]:
				for edge in [66.0,85.8]:
					if absf(p.x-side*edge)<.5:p.x=side*edge
			if absf(p.y-196.68)<.8:p.y=196.68
			# The quay continues under the irregular cliff. Sampling the town
			# here would put its paving and collision on top of the turf at +24.
			var y := port_level(p.x,p.y) if p.y<=rim_line(p.x)+.5 else height(p.x/unit+750,p.y/unit+565)
			row.append(Vector3(p.x,y,p.y))
		quays.append(row)
	var land := func(k: int,i: int) -> bool:
		if k<0 or i<0 or k>=deep or i>=wide:return false
		var q: Vector3=(quays[k][i]+quays[k+1][i+1])*.5
		return q.z<196.6 or absf(q.x)<66 or absf(q.x)>85.8
	for k in deep:
		for i in wide:
			if not land.call(k,i):continue
			var a: Vector3=quays[k][i]
			var b: Vector3=quays[k][i+1]
			var c: Vector3=quays[k+1][i+1]
			var d: Vector3=quays[k+1][i]
			quad(a,b,c,d,"flags",stone*.55,true)
			for side in [[k-1,i,b,a],[k+1,i,d,c],[k,i-1,a,d],[k,i+1,c,b]]:
				if land.call(side[0],side[1]) or side[0]<0:continue
				var u: Vector3=side[2]
				var v: Vector3=side[3]
				quad(Vector3(u.x,2.8,u.z),Vector3(v.x,2.8,v.z),v,u,"ashlar",stone*.62,true)

## A bridge bends with the quay it belongs to.
func canal_bridge(x: float,z: float) -> void:
	var parts := 8
	for i in parts:
		var a := x+lerpf(-10.2,10.2,float(i)/parts)
		var b := x+lerpf(-10.2,10.2,float(i+1)/parts)
		var p := Vector3(a,port_level(a,z)-.01,z)
		var q := Vector3(b,port_level(b,z)-.01,z)
		beam(p-Vector3.UP*.75,q-Vector3.UP*.75,3.96,.75)
		for side in [-1,1]:
			var off: Vector3=Vector3.BACK*side*3.8
			beam(p+off+Vector3.UP*.8,q+off+Vector3.UP*.8,.12,.14)
			beam(p+off+Vector3.UP*.4,q+off+Vector3.UP*.4,.06,.1)
			box(p+off,.22,.24,.92,"wood",timber,true)
			block((p+q)*.5+off,Vector3.RIGHT*(b-a)*.5,Vector3.BACK*.12,.94)

## A sloping timber from a to b, half as wide as `half` says, `thick` high.
func beam(a: Vector3,b: Vector3,half: float,thick: float) -> void:
	var w := flat(b-a).normalized().cross(Vector3.UP)*half
	var up := Vector3.UP*thick
	quad(a-w+up,b-w+up,b+w+up,a+w+up,"wood",timber,true)
	quad(a+w,b+w,b+w+up,a+w+up,"wood",timber,true)
	quad(b-w,a-w,a-w+up,b-w+up,"wood",timber,true)
	quad(a-w,b-w,b+w,a+w,"wood",timber*.7)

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
	waves.seed=23
	waves.frequency=.0105
	level_ground()
	town_ground()
	harbour_ground()
	# Northern fields, upper plateau and southern rock face. The cliff follows
	# the ellipse between the two stairheads, then continues east and west.
	var steps := 720
	var brink := func(a: float) -> Vector3: return Vector3(cos(a)*435,24,minf(435*sin(a),rim_line(cos(a)*435)))
	var rows := 34
	var last := []
	for j in rows+1:
		var row := PackedVector3Array()
		for k in 361:
			var a := TAU*(k%360)/360
			var q: Vector3=polar(530,a).lerp(brink.call(a),float(j)/rows)
			q.y=natural(q.x/unit+750,q.z/unit+565) if j<rows else 24.0
			row.append(q)
		if j and j<rows:
			for k in 360:turf(last[k],row[k],row[k+1],last[k+1])
		elif j:
			# The edge itself is twice as fine.
			for k in 360:
				var middle: Vector3=brink.call(TAU*(k+.5)/360)
				var inner: Vector3=(last[k]+last[k+1])*.5
				turf(last[k],row[k],middle,inner)
				turf(inner,middle,row[k+1],last[k+1])
		last=row
	for k in steps:
		var a := TAU*k/steps
		var b := TAU*(k+1)/steps
		for r in [500,517]:
			var end := 517 if r==500 else 530
			turf(polar(r,a),polar(end,a),polar(end,b),polar(r,b))
	# One line around the plateau, from the far north so that its ends stay out of sight.
	var edge := PackedVector3Array()
	for i in steps+1:edge.append(brink.call(TAU*((540+i)%steps)/steps))
	cliff(edge)
	# Low shelf at +3 extends beneath the stairs. Two canal basins stay open.
	box(at([750,1071],-2),1280*unit,180*unit,4.9,"flags",stone*.55,true)
	for span in [[110,490],[550,950],[1010,1390]]:
		box(at([(span[0]+span[1])*.5,1279],-2),(span[1]-span[0])*unit,236*unit,4.9,"flags",stone*.55,true)
	for x in [520,980]:
		for z in [1250,1368]:
			canal_bridge((x-750)*unit,(z-565)*unit)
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

## The rock face for whoever puts stones and plants on it. Each entry: point at the foot, outward direction,
## point on the rim. Ledges wide enough to grow on: point and outward direction.
var shore := []
var ledges := []
const STAIR := 99.7
## Where the lower end of the port stairs is.
const STAIR_END := 71.5

## Broken sea cliff along the edge of the plateau, west to east through the port.
## Beds of uneven stone lie on each other, joints split them into blocks, buttresses stand before the face.
func cliff(line: PackedVector3Array) -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed=1187
	var drift := FastNoiseLite.new()
	drift.seed=41
	drift.frequency=1.0
	var chance := func(i: int,k: int) -> float: return absf(fposmod(sin(i*127.1+k*311.7)*43758.5453,1.0))
	var along := PackedFloat32Array([0])
	for i in range(1,line.size()):along.append(along[-1]+line[i].distance_to(line[i-1]))
	var total: float=along[-1]
	var on := func(s: float) -> Vector3:
		s=clampf(s,0,total)
		var i := clampi(along.bsearch(s),1,line.size()-1)
		return line[i-1].lerp(line[i],(s-along[i-1])/maxf(.001,along[i]-along[i-1]))
	# Beds from the turf down to the sea floor: height of the top, how far the bed stands out, tone, width of blocks.
	var beds := []
	var level := 24.0
	while level>-2.0:
		var hard := dice.randf()
		var thick := dice.randf_range(.55,1.2) if beds.size()%3==1 else dice.randf_range(1.5,4.0)
		if beds.is_empty():thick=1.1
		var hue := Color(.42,.51,.61).lerp(Color(.55,.55,.53),dice.randf())
		beds.append({"y":level,"out":lerpf(-.7,.9,hard),"tone":hue*dice.randf_range(.72,1.18),"wide":dice.randf_range(2.4,7.5) if thick>1.3 else dice.randf_range(1.6,3.5)})
		level-=thick
	beds.append({"y":-3.5})
	# Buttresses of uneven width with a gully on either side: end, how far out, height of its head.
	var ribs := []
	var s := 0.0
	while s<total:
		s+=dice.randf_range(4.0,9.0) if dice.randf()<.4 else dice.randf_range(9.0,21.0)
		ribs.append([s,dice.randf_range(0,1)**1.4,dice.randf_range(8,30),dice.randf_range(.4,1.0)])
	var rows := []
	var columns := []
	s=0.0
	var rib := 0
	while s<total:
		var p: Vector3=on.call(s)
		var t: Vector3=(on.call(s+5)-on.call(s-5)).normalized()
		var n := Vector3(-t.z,0,t.x)
		if n.dot(p)<0:n=-n
		var port := p.z>140 and absf(p.x)<215
		while ribs[rib][0]<s:rib+=1
		# Room left beside the stairs and the lift.
		var free := 1.0
		if p.z>140:free=minf(smoothstep(4.6,11.0,absf(p.x)),smoothstep(.5,6.0,maxf(STAIR_END-absf(p.x),absf(p.x)-STAIR-3.4)))
		# The shore itself wanders: little in the port, capes and coves beyond it.
		var cape := smoothstep(205,238,absf(p.x)) if p.z>140 else 1.0
		var slow := .5+.5*clampf(drift.get_noise_2d(p.x*.021,p.z*.021)*1.9,-1,1)
		var quick := .5+.5*clampf(drift.get_noise_2d(p.x*.09+70,p.z*.09)*1.9,-1,1)
		var rim := lerpf(.6+3.2*quick+(slow*7.0 if absf(p.x)>STAIR else slow*1.6),4.0+slow*30.0+quick*5.0,cape)
		# Gullies wind down the face, some are a mere crack.
		var clefts := func(u: float) -> Array:
			var i := rib
			while i and ribs[i-1][0]>u:i-=1
			while i<ribs.size()-1 and ribs[i][0]<u:i+=1
			var start: float=ribs[i-1][0] if i else 0.0
			var left: float=chance.call(i-1,7)
			var right: float=chance.call(i,7)
			var near: float=minf((u-start)/(.5+left*3.0),(ribs[i][0]-u)/(.5+right*3.0))
			return [i,(1.0-smoothstep(.1,1.0,near))*(left if u-start<ribs[i][0]-u else right),minf(u-start,ribs[i][0]-u)]
		var gully: float=clefts.call(s)[1]
		rim=maxf(.25,rim-gully*2.6)*free+.12
		var slump: float=(gully*1.6+maxf(0,quick-.35)*1.6+.5*chance.call(int(s/2.3),5)+pow(slow if absf(p.x)>STAIR else quick,2.0)*smoothstep(2.0,9.0,rim)*5.0)*smoothstep(.8,3.0,rim)
		var fault: float=(chance.call(int((s+drift.get_noise_1d(s*.05)*9)/31),9)-.5)*3.0
		var column := []
		var worst := 0.0
		for j in beds.size()-1:
			var bed: Dictionary=beds[j]
			var deep: float=bed.y-beds[j+1].y
			var warp := func(y: float) -> float:
				return y+(fault+drift.get_noise_2d(s*.028,y*.02)*3.4)*smoothstep(24.0,20.0,y)*smoothstep(-3.5,0.0,y)
			var top: float=minf(warp.call(bed.y),24.0-slump-j*.08)
			var low: float=minf(warp.call(beds[j+1].y),24.0-slump-(j+1)*.08)
			var middle: float=bed.y-deep*.5
			var cell := int((s+drift.get_noise_2d(s*.19,j*9.0)*3.0)/bed.wide+j*17.31)
			var knock: float=chance.call(cell,j)
			var lump: float=knock*1.25-.55-(1.5 if knock<.13 else 0.0)
			var out: float=rim+bed.out*(.45+.55*quick)+lump
			var cleft: Array=clefts.call(clampf(s+drift.get_noise_2d(s*.02,middle*.09)*9.0*smoothstep(24.0,17.0,middle),0,total))
			var here: Array=ribs[cleft[0]]
			var edge: float=cleft[2]
			gully=cleft[1]
			var head: float=here[2]+chance.call(cell,3)*2.0
			if middle<head:out+=here[1]*5.2*(.4+.6*smoothstep(0,5,edge))*here[3]
			out-=gully*3.4
			out+=pow(clampf((24.0-middle)/24.0,0,1),3.0)*(2.2+1.6*slow)
			if j==0:out=rim
			var tight: float=.08-chance.call(cell,j+40)*.5-maxf(0,-bed.out)*.6-(.8 if knock<.2 else 0.0)
			out=lerpf(tight,maxf(-1.0,out),free)
			var lean: float=(chance.call(cell,j+80)-.45)*.5*minf(1,deep/2)
			var bump: float=drift.get_noise_2d(s*.55,middle*.6)*.55
			var shade: float=(.80+.40*chance.call(cell,j+21))*lerpf(1.0,.55,gully)*(1.0-.12*clampf(rim-out,0,2.5))
			column.append([top-.28*chance.call(cell,j+60)*free,out-lean*.5+bump*.5,shade])
			if deep>1.3:column.append([lerpf(top,low,.35+.3*chance.call(int(s/1.7),j)),out+bump*free,shade])
			column.append([low,out+lean*.5,shade])
			worst=out if middle>1.0 else worst
		var made := PackedVector3Array()
		for c in column:
			var v: Vector3=p+n*c[1]
			if p.z>140 and absf(p.x)<180:
				if absf(v.x)<4.2 and absf(p.x)>4.2:v.x=4.2*signf(p.x)
			v.y=c[0]
			made.append(v)
		columns.append([p,n,s,made,column,worst,port])
		if p.z>100:shore.append([Vector3((p+n*worst).x,3.0 if port and absf(p.x)<211 else 0.0,(p+n*worst).z),n,made[0]])
		s+=dice.randf_range(.6,1.35) if port else dice.randf_range(1.3,2.6) if p.z>140 else dice.randf_range(6,10)
	# Which bed each row belongs to. Rows between two beds are ledges.
	var belongs := []
	for j in beds.size()-1:
		for i in 3 if beds[j].y-beds[j+1].y>1.3 else 2:belongs.append(j)
	for k in columns.size()-1:
		var a: Array=columns[k]
		var b: Array=columns[k+1]
		var rim_a: Vector3=a[3][0]
		var rim_b: Vector3=b[3][0]
		var parts := maxi(1,ceili(a[0].distance_to(rim_a)/7))
		for i in parts:
			var u := float(i)/parts
			var w := float(i+1)/parts
			turf(a[0].lerp(rim_a,u),a[0].lerp(rim_a,w),b[0].lerp(rim_b,w),b[0].lerp(rim_b,u))
		# Turf hangs over the edge in rags.
		var hang := func(q: Array) -> Vector3: return q[3][0]+q[1]*(.12+.3*chance.call(int(q[2]*1.3),2))+Vector3.DOWN*(.15+.95*chance.call(int(q[2]*1.9),4))
		green_quad(rim_a+Vector3.UP*.03,hang.call(a),hang.call(b),rim_b+Vector3.UP*.03)
		if k%3==0:
			var c: Array=columns[mini(k+3,columns.size()-1)]
			var foot := func(q: Array) -> Vector3: return Vector3(q[0].x,-3,q[0].z)+q[1]*q[5]
			faces.append_array(PackedVector3Array([rim_a,foot.call(a),foot.call(c),rim_a,foot.call(c),c[3][0]]))
		for i in belongs.size()-1:
			var q := [a[3][i],a[3][i+1],b[3][i+1],b[3][i]]
			var ledge: bool=belongs[i]!=belongs[i+1]
			var bed: Dictionary=beds[belongs[i]]
			var mid: Vector3=(q[0]+q[2])*.5
			if ledge:
				var width: float=minf(a[4][i+1][1]-a[4][i][1],b[4][i+1][1]-b[4][i][1])
				if width>.55 and mid.y>7:
					green_quad(q[0],q[1],q[2],q[3])
					if width>.8 and a[6]:ledges.append([mid,a[1]])
					continue
			var shade: float=(a[4][i][2]+a[4][i+1][2])*.5
			var col: Color=bed.tone*shade
			if belongs[i]==0:col=Color(.95,.80,.62)*shade
			elif ledge:col*=1.12
			# Rain stains under the turf, wet weed at the waterline.
			var sea := 3.0 if a[6] and absf(mid.x)<211 else 0.0
			var wet := 1.0-smoothstep(sea+.8,sea+4.0+2.0*sin(a[2]*.31)+sin(a[2]*.83),mid.y)
			col=col.lerp(Color(col.r*.42,col.g*.50,col.b*.38),wet)
			col.a=1
			rock_quad(q,[a[2],a[2],b[2],b[2]],[a[4][i][1],a[4][i+1][1],b[4][i+1][1],b[4][i][1]],"clod" if belongs[i]==0 else "rock",col)

func green_quad(a: Vector3,b: Vector3,c: Vector3,d: Vector3) -> void:
	for v in [a,b,c,a,c,d]:
		soil.set_color(Color(.78+.12*sin(v.x*.9+v.y),.3+.14*sin(v.z*.7+v.y*2),.5))
		soil.set_uv(Vector2(v.x,v.z-v.y))
		soil.set_normal(Vector3.UP)
		soil.add_vertex(v)

## The grain of the stone runs along the beds, also around the corner of a block.
func rock_quad(q: Array,s: Array,out: Array,kind: String,col: Color) -> void:
	for three in [[0,1,2],[0,2,3]]:
		var a: Vector3=q[three[0]]
		var n: Vector3=(q[three[2]]-a).cross(q[three[1]]-a).normalized()
		if n.length_squared()<.1:continue
		var turned: bool=absf(out[three[0]]-out[three[2]])>absf(s[three[0]]-s[three[2]])*1.3
		for i in three:
			surface.set_color(col)
			surface.set_uv(Vector2((0.0 if turned else out[i])-q[i].y*.85,(out[i] if turned else s[i])*1.45))
			surface.set_uv2(Vector2(kinds[kind],0))
			surface.set_normal(n)
			surface.add_vertex(q[i])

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
	for p in PORT.harbour_spots():take(p,.5)
	# The trader of the game map stands here.
	take(at([775,845]),1.6)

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

## Two narrow flights along the rock with a turn on the landing: the upper one runs beside the face,
## the lower one comes back in front of it.
const TURN := 4.5
func port_stairs(plan: Dictionary) -> void:
	var x: float = plan.x
	var side: int = plan.side
	var width := 4.2
	var half := width*.5
	var foot := stair_foot(plan)
	var middle := (24+foot)*.5
	var turn := Vector3.BACK*TURN
	var outer := Vector3.BACK*(half-.2)
	# The platform reaches back into the edge of the meadow.
	box(at([x,1125],2.9),14*unit,24*unit+.1,21.1,"ashlar",stone,true)
	box(at([x,1125],23.95),14*unit,24*unit+.1,.1,"flags",stone)
	box(at([x,1130],24)+outer,14*unit,.4,1,"trim",stone,true)
	box(at([x,1130],24)-Vector3.RIGHT*side*(7*unit-.2),.4,width,1,"trim",stone,true)
	flight(at([x+side*7,1130],24),at([x+side*67,1130],middle),width)
	var landing := at([x+side*74,1130],middle)+turn*.5
	var long := 14*unit
	box(landing-Vector3.UP*(middle-2.9),long,width+TURN,middle-2.9,"ashlar",stone,true)
	box(landing-Vector3.UP*.02,long,width+TURN-.8,.04,"flags",stone)
	box(landing+turn*.5+outer,long,.4,1,"trim",stone,true)
	box(landing+Vector3.RIGHT*side*(long*.5-.2),.4,width+TURN,1,"trim",stone,true)
	flight(at([x+side*67,1130],middle)+turn,at([x+side*7,1130],foot)+turn,width)
	# Buttresses of several builders hold both long walls.
	var dice := RandomNumberGenerator.new()
	dice.seed=int(x)
	for wall in 2:
		var along := 3.6
		while along<27:
			var top := (stair_height(STAIR-along) if wall==0 else foot+(middle-foot)*clampf((along-2.3)/19.8,0,1))-dice.randf_range(.7,1.6)
			var p := at([x,1130],2.9)+Vector3.RIGHT*side*along+Vector3.BACK*half+turn*wall
			var low := ground(p.x,p.z) if wall else foot+(middle-foot)*clampf((along-2.3)/19.8,0,1)
			if top>low+1.0 and (wall or along<20):
				var wide := dice.randf_range(.7,1.3)
				var tone := stone*dice.randf_range(.72,1.05)
				var deep := .8 if wall else .5
				p.y=low-.5
				box(p,wide,deep,top-p.y,"ashlar",tone,true)
				box(p+Vector3.UP*(top-p.y),wide+.12,deep+.1,.17,"trim",tone*1.1)
			along+=dice.randf_range(3.0,5.4)

## Paving before the lowest step.
func stair_foot(plan: Dictionary) -> float:
	var p := at([plan.x+plan.side*4,1130],0)
	return ground(p.x,p.z+TURN)+.07

## Height of the upper flight at this distance from the middle of the port.
func stair_height(a: float) -> float:
	return 24-8.7*clampf(((STAIR-a)/unit-7)/60,0,1)

func stair_path(plan: Dictionary) -> PackedVector3Array:
	var x: float = plan.x
	var side: int = plan.side
	var foot := stair_foot(plan)
	var middle := (24+foot)*.5
	var low: float=1130+TURN/unit
	var path := PackedVector3Array([at([x,plan.y],24),at([x,1119],24),at([x,1130],24),at([x+side*7,1130],24),at([x+side*67,1130],middle),
		at([x+side*74,1130],middle),at([x+side*74,low],middle),at([x+side*67,low],middle),at([x+side*7,low],foot),at([x+side*2,low],foot)])
	for p in [[x+side*2,1157],[plan.dock,1157],[plan.dock,1204],[plan.dock,1250]]:
		var q := at(p,0)
		q.y=ground(q.x,q.z)
		path.append(q)
	return path

## Paving draped over the slope: the plan gives long straight lines, the ground bends under them.
func strip(path: Array,width: float,number: int,quay: bool=false) -> void:
	var line := PackedVector2Array()
	for k in path.size():
		var p := Vector2((path[k][0]-750)*unit,(path[k][1]-565)*unit)
		if k:
			var from := line[-1]
			var steps := maxi(1,ceili(from.distance_to(p)/(.5 if number<0 and not quay else 1.0)))
			for s in range(1,steps+1):line.append(from.lerp(p,float(s)/steps))
		else:line.append(p)
	var closed := line[0].distance_to(line[-1])<.01
	# Crossing roads lie a hair apart, so they do not flicker.
	# A narrow way to a door is cut finer and lies higher, the grass would show through it on a slope.
	var fine := number<0 and not quay
	var lift := .1 if fine else .07+.003*number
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
			row.append(Vector3(q.x,ground(q.x,q.y)+lift,q.y))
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

## Dry stone walls where the ground beside a house was cut into the hill or filled up.
func terraces() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed=733
	var done := {}
	var kept := []
	var count := 0
	for list: Array in pads.values():
		for pad: Dictionary in list:
			if done.has(pad.centre) or pad.round:continue
			done[pad.centre]=true
			var port: bool=pad.centre.y>187
			for side in 4:
				var out: Vector2=[pad.u,pad.v,-pad.u,-pad.v][side]
				var along := Vector2(-out.y,out.x)
				var reach: float=pad.half.x if side%2==0 else pad.half.y
				var wide: float=(pad.half.y if side%2==0 else pad.half.x)+2.2
				var parts := maxi(1,roundi(wide*2/1.7))
				var step := wide*2/parts
				for i in parts:
					var foot: Vector2=pad.centre+out*reach+along*(-wide+step*(i+.5))
					var far := foot+out*4.4
					var beyond := ground(far.x,far.y)
					var rise: float=beyond-pad.level
					if absf(rise)<.65 or absf(rise)>5:continue
					var line := foot+out*(2.5 if rise>0 else 3.9)
					var p := Vector3(line.x,0,line.y)
					if not vacant(p,step*.5+.2) or not vacant(Vector3(far.x,0,far.y),.4):continue
					var u := Vector3(along.x,0,along.y)*step*.5
					var v := Vector3(out.x,0,out.y)
					var top: float=maxf(beyond,pad.level)
					var low: float=minf(beyond,pad.level)
					# The foot reaches the lowest ground under it.
					for corner in [Vector2(-1,-1),Vector2(1,-1),Vector2(-1,1),Vector2(1,1)]:
						var q: Vector2=line+along*step*.5*corner.x+out*.8*corner.y
						low=minf(low,ground(q.x,q.y))
					low-=.6
					var tone := stone*dice.randf_range(.72,1.0)
					p.y=low
					slab(p,u,v*.24,top-low+.22,"ashlar",tone,true)
					slab(p+Vector3.UP*(top-low+.22),u,v*.31,.13,"trim",tone*1.1)
					# Earth behind the wall.
					var from := foot+out*(2.6 if rise>0 else 1.9)
					var to := foot+out*(4.6 if rise>0 else 3.8)
					var a := Vector3(from.x,top+.02,from.y)
					var b := Vector3(to.x,maxf(ground(to.x,to.y),top-.1)+.02 if rise>0 else top+.02,to.y)
					if port:quad(a-u,b-u,b+u,a+u,"flags",stone*.55,true)
					else:turf(a-u,b-u,b+u,a+u)
					kept.append([p,step*.5])
					kept.append([Vector3(far.x,0,far.y),.5])
					count+=1
	for spot in kept:take(spot[0],spot[1])
	if "valroche-ground" in OS.get_cmdline_user_args():write_ground()
	if "valroche-terraces" in OS.get_cmdline_user_args():print("VALROCHE retaining walls ",count)

## Heights under the open places for tools/castle/city_yard.py, which builds them to the lie of the land.
func write_ground() -> void:
	var out := {}
	for item in [["park",860,310,1070,500],["arena",770,850,900,980],["range",1325,165,1565,470]]:
		var rows := []
		for y in range(item[2],item[4]+1,3):
			var row := []
			for x in range(item[1],item[3]+1,3):row.append(snappedf(ground((x-750)*unit,(y-565)*unit),.01))
			rows.append(row)
		out[item[0]]={"x":item[1],"y":item[2],"step":3,"rows":rows}
	FileAccess.open("res://data/valroche_ground.json",FileAccess.WRITE).store_string(JSON.stringify(out))

## Forest outside the wall and on the open ground inside, drawn in eight sectors.
func woods() -> void:
	var stands := {}
	for i in 1300:
		var p := Vector3(rng.randf_range(-330,330),24,rng.randf_range(-320,143))
		var r := Vector2(p.x/1.14,p.z).length()
		if p.x<40 and i>620:continue
		var range_ground := p.x>200 and p.x<242 and p.z>-122 and p.z<-40
		if r<187 or absf(p.z)<14 or range_ground or (p.x<0 and i%3):continue
		p.y=height(p.x/unit+750,p.z/unit+565)-.25
		# The Black Forest stands thick to the east and north, the fields keep single trees.
		var part := "fir" if p.x>40 and rng.randf()<.78 else ["tree_a","tree_b","tree_b","tree_bare"][rng.randi()%4] as String
		var size := rng.randf_range(.75,1.45)
		var key := "%s|%d"%[part,int((atan2(p.z,p.x)+PI)/TAU*7.99)]
		if not stands.has(key):stands[key]=[]
		stands[key].append(Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3(size,size*rng.randf_range(.9,1.15),size)),p))
		block(p-Vector3.UP*.5,Vector3.RIGHT*.3,Vector3.BACK*.3,4)
	# The meadow between the town and the edge over the port.
	var dice := RandomNumberGenerator.new()
	dice.seed=90
	for i in 520:
		var x := dice.randf_range(-300,300)
		var p := Vector3(x,24,dice.randf_range(100,rim_line(x)-3))
		if Vector2(p.x/1.14,p.z).length()<181 or absf(absf(x)-STAIR)<5 or absf(x)<11:continue
		p.y=height(p.x/unit+750,p.z/unit+565)-.15
		var part: String=["fir","tree_a","tree_b","tree_bare","cliff_thorn","cliff_thorn"][dice.randi()%6]
		var size := dice.randf_range(.6,1.15)*(1.8 if part=="cliff_thorn" else 1.0)
		var key := "%s|%d"%[part,10+int((x+300)/75)]
		if not stands.has(key):stands[key]=[]
		if stands[key].any(func(t): return t.origin.distance_to(p)<5):continue
		stands[key].append(Transform3D(Basis(Vector3.UP,dice.randf()*TAU).scaled(Vector3.ONE*size),p-Vector3.UP*.1))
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
		if p[1]==1134:point.y=(24+stair_foot(data.stairs[0 if p[0]<750 else 1]))*.5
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
	terraces()
	# The order matters: rocks, then what people put in the streets, then what grows between.
	for part: Node3D in [rocks,harbour,streets,green]:
		part.city=self
		add_child(part)
		part.build()
	atlas=town_wall.look("castle_atlas")
	detail.city=self
	add_child(detail)
	surface.generate_tangents()
	detail.pieces(surface,town_wall.plain("castle_atlas"),true)
	soil.generate_tangents()
	detail.pieces(soil,town_wall.look("ground"),false)
	detail.survey()
	var body := StaticBody3D.new()
	var col := CollisionShape3D.new()
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision=true
	shape.set_faces(faces)
	col.shape=shape
	body.add_child(col)
	add_child(body)

