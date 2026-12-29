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
	if z>=1132 or slope<4 or pads.is_empty():return slope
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

## Edge of the upper plateau over the port in metres: z for every x. The rock stands close behind the last lane,
## draws back around the lift and keeps straight behind the stairs.
func rim_line(x: float) -> float:
	var a := absf(x)
	var z := 182.0+1.4*sin(x*.047+1)+.9*sin(x*.11)
	z=lerpf(z,183.2,smoothstep(38,48,a)*(1.0-smoothstep(106,116,a)))
	z=lerpf(174.9,z,smoothstep(7.5,15,a))
	return lerpf(z,151.5,smoothstep(214,262,a))

func natural(x: float,z: float) -> float:
	if z>=1132: return 3.0
	if z>1090 and absf(x-750)*unit<212 and (z-565)*unit>rim_line((x-750)*unit)+.5:return 3.0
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
	var steps := 720
	var brink := func(a: float) -> Vector3: return Vector3(cos(a)*435,24,minf(435*sin(a),rim_line(cos(a)*435)))
	for k in steps:
		var a := TAU*k/steps
		var b := TAU*(k+1)/steps
		for r in [500,517]:
			var end := 517 if r==500 else 530
			turf(polar(r,a),polar(end,a),polar(end,b),polar(r,b))
		turf(polar(530,a),brink.call(a),brink.call(b),polar(530,b))
	# One line around the plateau, from the far north so that its ends stay out of sight.
	var edge := PackedVector3Array()
	for i in steps+1:edge.append(brink.call(TAU*((540+i)%steps)/steps))
	cliff(edge)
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

## The rock face for whoever puts stones and plants on it. Each entry: point at the foot, outward direction,
## point on the rim. Ledges wide enough to grow on: point and outward direction.
var shore := []
var ledges := []
const STAIR := 99.7
## Where the lower end of the port stairs is.
const STAIR_END := 52.5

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

## A narrow flight along the rock: down from the edge towards the lift, one landing half way.
func port_stairs(plan: Dictionary) -> void:
	var x: float = plan.x
	var side: int = plan.side
	var width := 14*unit
	var half := width*.5
	var outer := Vector3.BACK*(half-.2)
	# The platform reaches back into the edge of the meadow.
	box(at([x,1125],2.9),width,24*unit+.1,21.1,"ashlar",stone,true)
	box(at([x,1125],23.95),width,24*unit+.1,.1,"flags",stone)
	box(at([x,1130],24)+outer,width,.4,1,"trim",stone,true)
	box(at([x,1130],24)-Vector3.RIGHT*side*(half-.2),.4,width,1,"trim",stone,true)
	flight(at([x+side*7,1130],24),at([x+side*67,1130],13.5),width)
	var landing := at([x+side*73.5,1130],13.5)
	box(landing-Vector3.UP*10.6,13*unit,width,10.6,"ashlar",stone,true)
	box(landing-Vector3.UP*.02,13*unit,width-.8,.04,"flags",stone)
	box(landing+outer,13*unit,.4,1,"trim",stone,true)
	flight(at([x+side*80,1130],13.5),at([x+side*140,1130],3),width)
	# Buttresses of several builders hold the long wall.
	var dice := RandomNumberGenerator.new()
	dice.seed=int(x)
	var along := 1.0
	while along<40:
		var top := stair_height(STAIR-along)-dice.randf_range(.9,2.6)
		if top>4.2:
			var p := at([x,1130],2.9)+Vector3.RIGHT*side*along+Vector3.BACK*half
			var wide := dice.randf_range(.8,1.5)
			var tone := stone*dice.randf_range(.72,1.05)
			var low := (top-3)*dice.randf_range(.45,.7)
			box(p,wide,1.7,low+.1,"ashlar",tone,true)
			box(p+Vector3.UP*(low+.1),wide+.15,1.8,.18,"trim",tone*1.1)
			box(p+Vector3.UP*(low+.28),wide*.85,.9,top-3-low,"ashlar",tone,true)
			box(p+Vector3.UP*(top-2.9+.18),wide,1.0,.16,"trim",tone*1.1)
		along+=dice.randf_range(3.6,7.5)

## Height of the steps at this distance from the middle of the port.
func stair_height(a: float) -> float:
	var s := (STAIR-a)/unit
	return 24-10.5*(clampf((s-7)/60,0,1)+clampf((s-80)/60,0,1))

func stair_path(plan: Dictionary) -> PackedVector3Array:
	var x: float = plan.x
	var side: int = plan.side
	var end := x+side*152
	return PackedVector3Array([at([x,plan.y],24),at([x,1119],24),at([x,1130],24),at([x+side*7,1130],24),at([x+side*67,1130],13.5),
		at([x+side*80,1130],13.5),at([x+side*140,1130],3),at([end,1130],3),at([end,1151],3),at([plan.dock,1151],3),at([plan.dock,1250],3)])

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
	# The meadow between the town and the edge over the port.
	var dice := RandomNumberGenerator.new()
	dice.seed=90
	for i in 520:
		var x := dice.randf_range(-300,300)
		var p := Vector3(x,24,dice.randf_range(100,rim_line(x)-3))
		if Vector2(p.x/1.14,p.z).length()<181 or absf(absf(x)-STAIR)<5 or absf(x)<11:continue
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
		if p[1]==1134:point.y=13.5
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
	for part: Node3D in [rocks,harbour,streets,green]:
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

