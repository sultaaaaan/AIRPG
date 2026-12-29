extends RefCounted
## Places where people stand in the lower harbour: quays, piers and the fish market. The map keeps
## them free of cargo, valroche_people.gd sends people there.
const PLAN = preload("res://data/valroche.json")
## Piers by plan x. The deck runs from the quay to END.
const PIERS := [170.0,370.0,555.0,945.0,1130.0,1330.0]
const END := 1446.0
const LEVEL := 3.08
## Taverns and the inn: people stand about before these doors.
const DOORS := [115,122,126]
const NORTH := 0.0
const SOUTH := PI

static func scene(x: float,y: float) -> Vector3:
	return Vector3((x-750)*PLAN.data.scale,LEVEL,(y-565)*PLAN.data.scale)

## Middle of a quay (road 17 or 18) at plan x.
static func quay(road: int,x: float) -> float:
	var line: Array=PLAN.data.roads[road][0]
	for k in range(1,line.size()):
		if x<=line[k][0]:return lerpf(line[k-1][1],line[k][1],clampf((x-line[k-1][0])/(line[k][0]-line[k-1][0]),0,1))
	return line[-1][1]

## Everything that needs elbow room: canals, mouths of lanes, piers, doors, lamps.
static func clear(x: float,y: float,doors: bool=true) -> bool:
	for canal in [520.0,980.0]:
		if absf(x-canal)<40:return false
	for n in range(PLAN.data.roads.size()):
		if n in [17,18]:continue
		var line: Array=PLAN.data.roads[n][0]
		for p in [line[0],line[-1]]:
			if absf(p[0]-x)<16 and absf(p[1]-y)<24:return false
	if y>1373:
		for pier in PIERS:
			if absf(x-pier)<18:return false
	for p in PLAN.data.lights+PLAN.data.wells:
		if Vector2(p[0]-x,p[1]-y).length()<5.5:return false
	if doors:
		for b in PLAN.data.buildings:
			if absf(b.entry[0]-x)<9 and absf(b.entry[1]-y)<26:return false
	return true

## [{p, yaw, kind}]: "net" by the water, "talk" two facing each other on a quay, "door" the same before
## a tavern, "pier" on the decks, "sell" and "buy" in the fish market.
static func places() -> Array[Dictionary]:
	var out: Array[Dictionary]=[]
	var pair := func(road: int,x: float,side: float,kind: String) -> void:
		var y: float=quay(road,x)+side*6.6
		for k in [-1.0,1.0]:out.append({"p":scene(x+k*2.1,y),"yaw":k*PI/2,"kind":kind})
	for number in DOORS:
		for b in PLAN.data.buildings:
			if int(b.id)!=number:continue
			for k in [-15.0,15.0]:
				var x: float=b.entry[0]+k
				var side := signf(b.entry[1]-quay(17,x))
				if clear(x,quay(17,x)+side*6.6,false):pair.call(17,x,side,"door")
	var taverns := out.duplicate()
	for road in [17,18]:
		var side := -1.0
		var x := 160.0
		while x<1350:
			var y := quay(road,x)+side*6.6
			var free := clear(x,y)
			for other in taverns:free=free and other.p.distance_to(scene(x,y))>4
			if free:
				if road==18 and side>0:out.append({"p":scene(x,y),"yaw":SOUTH,"kind":"net"})
				else:pair.call(road,x,side,"talk")
				side=-side
				x+=22
			else:x+=6
	for x in PIERS:
		for row in 3:
			for k in [-1.0,1.0]:out.append({"p":scene(x+k*7.6,1408+row*15.2+k*2),"yaw":-k*PI/2,"kind":"pier"})
	# Two rows of fishwives, the buyers stand between them.
	for n in 6:
		var x := 712+n*22.7
		out.append({"p":scene(x,1322),"yaw":SOUTH,"kind":"sell"})
		out.append({"p":scene(x,1329.6),"yaw":NORTH,"kind":"buy"})
		out.append({"p":scene(x,1352.4),"yaw":NORTH,"kind":"sell"})
		out.append({"p":scene(x,1344.8),"yaw":SOUTH,"kind":"buy"})
	return out

## Points to keep clear, half a metre around each is enough.
static func harbour_spots() -> Array[Vector3]:
	var out: Array[Vector3]=[]
	for item in places():out.append(item.p)
	return out
