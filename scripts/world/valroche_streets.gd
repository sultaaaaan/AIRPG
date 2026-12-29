extends Node3D
## What people leave in the streets of Valroche: carts, stacks, fences, signs, graves, harbour gear and weeds.
## Models assets/castle/city/street_<name>.glb come from tools/castle/city_street.py: long side along X, face to +Z.
var city: Node3D
var rng := RandomNumberGenerator.new()
## Half length, half depth and height of the solid parts, metres from which they are not drawn.
const SOLID := {
	"barrels":[1.3,.5,1.0,150],"cask":[.7,.45,.95,150],"crates":[1.05,.5,1.3,150],"covered":[1.8,.95,1.1,190],"sacks":[.95,.45,.7,130],
	"firewood":[1.45,.42,1.4,190],"chopping":[.6,.5,.5,120],"timber":[1.8,.9,.9,190],"lean":[1.4,.45,2.2,150],"cart":[1.45,.75,1.0,170],
	"wagon":[2.3,1.1,1.6,230],"hayrick":[1.25,1.25,2.3,230],"dung":[1.2,1.0,.7,150],"rail":[1.6,.6,1.0,170],"washing":[2.0,.4,1.9,190],
	"bench":[1.0,.3,.5,130],"wattle":[1.3,.18,1.1,190],"palings":[1.3,.18,1.3,190],"drystone":[1.3,.3,1.0,190],"broken":[1.2,.4,.7,190],
	"sign":[.35,.35,3.0,190],"notices":[1.1,.35,2.5,170],"cross":[.85,.85,2.8,220],"grave_a":[.4,1.0,.8,140],"grave_b":[.4,.9,.8,140],"tomb":[1.1,.6,.9,160],
	"gibbet":[1.0,.6,4.0,250],"stocks":[1.2,.95,2.0,190],"gallows":[1.7,.9,3.8,250],"bollard":[.3,.3,1.1,150],"boat":[1.9,1.0,.9,210],
	"nets":[1.6,.5,2.1,190],"fishrack":[1.5,.45,2.1,190],"baskets":[.8,.5,.5,120],"ropes":[.95,.7,.4,130],"anchor":[1.2,.6,.7,150],
	"stall_a":[1.7,1.0,2.4,210],"stall_b":[1.7,1.0,2.4,210],"stall_c":[1.7,1.0,2.4,210],"shrine":[.85,.75,2.6,220],"brazier":[.8,.5,1.0,150],
	# The lower harbour. What stands on posts has its exact shape in valroche_harbour.gd.
	"net_poles":[3.2,1.2,5.0,260],"net_line":[2.75,.2,5.0,230],"wash_line":[2.7,.15,4.8,210],"crane":[1.15,1.75,3.0,330],"awning":[2.35,1.35,2.6,230],
	"fish_table":[1.7,.6,.95,150],"pots":[1.5,.6,1.25,150],"barrel_stack":[1.75,.55,1.8,190],"masts":[3.6,.75,.75,210],"cradle":[3.1,1.5,1.9,230],
	"sail_rack":[2.9,.75,3.5,230],"oar_rack":[1.35,.5,2.4,170],"lantern":[.35,.35,3.0,210],"drying":[2.4,1.0,3.2,210],"crabs":[.95,.7,.55,120],
	"mending":[1.75,1.05,1.5,150],"cargo":[1.75,.9,1.6,190],"watch":[1.35,1.35,5.5,300]}
## What lies flat or grows: metres to see it from.
const LOOSE := {"tufts":85,"weeds":105,"litter":80,"cobbles":85,"mud":150,"rowboat":240,"plank_walk":130,"landing":240,"piles":260,"gangplank":190,"smack":420,"cog":700}
const SECTOR := 48.0
## Things by the wall and things in the yard for the trades, found by a word in the name of the house.
const TRADES := [
	["стража|казарм|Караул|сторожка|Сторожка",["barrels","firewood","sacks"],["brazier","palings","cart"]],
	["возчик|обоз|Обоз|конюх|Конюш",["lean","sacks","barrels"],["wagon","hayrick","dung","rail","cart","wagon"]],
	["Кузниц|Литейн|замков|медник|пряжек|углежог|угольщ|кровельщ|рудокоп|руд",["firewood","barrels","crates","lean"],["cart","timber","covered","chopping"]],
	["Плотнич|бондар|пильщ|лесн|Смолян|Лесн|силков|ремес|подмастер",["firewood","lean","barrels","firewood"],["timber","chopping","timber","cart"]],
	["Камен|каменн",["lean","crates"],["broken","cart","timber"]],
	["семей|вдов|бедных|Жильё|Приют|богадел|Общеж|Дом швей|Прачеч|баня|золотошв",["firewood","cask","sacks","lean"],["washing","chopping","washing","dung","cart"]],
	["амбар|Склад|склад|Хранил|пакгауз|Весовая|весов",["crates","sacks","barrels","cask"],["covered","cart","covered","wagon"]],
	["Трактир|Таверна|Харчев|Пекар|пирож|Сырн|разносч|рынка|скупщ",["barrels","cask","crates","firewood"],["cart","covered","rail","chopping"]],
]
const BY_AREA := {
	"Венец":[["bench","firewood","cask"],["bench","cart"]],
	"Кузнечный край":[["barrels","firewood","crates","lean"],["cart","timber","covered","washing"]],
	"Лесные дворы":[["firewood","lean","cask","firewood"],["chopping","timber","washing","cart"]],
	"Под сводами":[["cask","sacks","firewood","crates"],["washing","cart","dung","chopping"]],
	"Нижняя гавань":[["ropes","crates","barrels","baskets","sacks","oar_rack","pots","crabs","cask","lean"],["nets","firewood","fishrack","covered","pots","barrel_stack","washing","mending","crabs"]]}
## Fences of the districts, the names repeat by their share.
const BORDERS := {"Венец":["drystone","drystone","broken"],"Кузнечный край":["palings","drystone","broken","wattle"],"Лесные дворы":["wattle","wattle","palings","broken"],"Под сводами":["wattle","palings","broken","drystone"]}

## What belongs together at the side of a street, the first one leads.
const SCENES := {
	"Венец":[["bench","cask"],["cart","crates"],["firewood","chopping"],["cross"],["covered"],["broken"]],
	"Кузнечный край":[["cart","barrels","crates"],["timber","chopping","lean"],["covered","barrels"],["rail","sacks","dung"],["firewood","chopping"],["barrels","cask","crates"],["wagon","sacks"],["broken","crates"]],
	"Лесные дворы":[["timber","chopping"],["firewood","chopping","cask"],["cart","firewood"],["washing","baskets","bench"],["covered","sacks"],["rail","hayrick"],["barrels","timber"]],
	"Под сводами":[["washing","baskets","cask"],["cart","sacks","baskets"],["bench","cask"],["dung","cart"],["firewood","chopping"],["crates","sacks","barrels"],["broken","washing"],["stall_c","crates"]]}

var groups := {}
## Squares of half a metre filled by the yards of the houses.
var yards := {}
## Middles of the graves: no carts, washing or firewood among them.
var buried: Array[Vector2] = []
const HOLY := 9.0
const BY_GRAVES := ["grave_a","grave_b","tomb","cross","shrine","broken","drystone","bench","wattle","palings","sign","lantern"]
## What stands upright, all else leans with the slope.
const UPRIGHT := ["firewood","lean","rail","washing","sign","notices","cross","tomb","gibbet","stocks","gallows","bollard","nets","fishrack","stall_a","stall_b","stall_c",
	"shrine","brazier","net_poles","net_line","wash_line","crane","awning","sail_rack","oar_rack","lantern","drying","watch","masts","cradle"]
## Middles of the streets in metres: [from, to, half width].
var lines := []

func build() -> void:
	rng.seed=1187
	if yards.is_empty():survey_yards()
	for i in city.data.roads.size():
		if float(i) in city.data.stair_roads:continue
		var road: Array=city.data.roads[i]
		for k in range(1,road[0].size()):lines.append([flat2(road[0][k-1]),flat2(road[0][k]),road[1]*city.unit*.5,float(i) in city.data.quay_roads or float(i) in [17.0,18.0,19.0,20.0]])
	squares()
	graves()
	crossings()
	for b in city.data.buildings:
		if b.floors:home(b)
	borders()
	wayside()
	outskirts()
	verges()
	for key: String in groups:
		var part := key.get_slice("|",0)
		city.town_wall.scatter("street_"+part,groups[key],float(SOLID[part][3] if SOLID.has(part) else LOOSE[part])+SECTOR*.5,not part in ["tufts","litter","cobbles","mud"])
	groups.clear()

func flat2(p) -> Vector2:
	return Vector2((p[0]-750)*city.unit,(p[1]-565)*city.unit)

func lift(q: Vector2) -> Vector3:
	return Vector3(q.x,city.ground(q.x,q.y),q.y)

func in_town(q: Vector2) -> bool:
	return Vector2(q.x/1.14,q.y).length()<485*city.unit

func survey_yards() -> void:
	for b in city.data.buildings:
		var node: Node3D=city.town_wall.get_node_or_null("House%03d"%int(b.id))
		if not node:continue
		var great := int(b.id) in [1,2,72,86,120]
		for mesh: MeshInstance3D in node.find_children("*" if great else "yard*","MeshInstance3D",true,false)+node.find_children("leaves*","MeshInstance3D",true,false):
			if mesh.name.begins_with("inside"):continue
			for surface in mesh.mesh.get_surface_count():
				var points: PackedVector3Array=mesh.mesh.surface_get_arrays(surface)[Mesh.ARRAY_VERTEX]
				for i in range(0,points.size(),3):
					if points[i].y>2.0:continue
					var p: Vector3=node.transform*(mesh.transform*points[i])
					yards[Vector2i(floori(p.x*2),floori(p.z*2))]=true

func clear(p: Vector3,r: float) -> bool:
	if not city.vacant(p,r):return false
	var reach := r+.3
	for x in range(floori((p.x-reach)*2),floori((p.x+reach)*2)+1):
		for z in range(floori((p.z-reach)*2),floori((p.z+reach)*2)+1):
			if yards.has(Vector2i(x,z)) and Vector2(x*.5+.25-p.x,z*.5+.25-p.z).length()<reach:return false
	return true

## Circles along a long thing.
func beads(half: Vector2,yaw: float) -> Array:
	var along := Basis(Vector3.UP,yaw)*(Vector3.RIGHT if half.x>half.y else Vector3.BACK)
	var small := minf(half.x,half.y)
	var room := absf(half.x-half.y)
	var many := ceili(room/small) if room>.05 else 0
	var out := []
	for i in range(-many,many+1):out.append(along*(room*i/maxf(1,many)))
	return out

func fits(part: String,p: Vector3,yaw: float,shift: Vector3=Vector3.ZERO,more: float=0.0) -> bool:
	var half := Vector2(SOLID[part][0],SOLID[part][1])
	if not part in BY_GRAVES and among_graves(p+shift):return false
	var lie := slope(part,p+shift,yaw)
	if lie.steep>(.45 if part in UPRIGHT else .3):return false
	for d: Vector3 in beads(half,yaw):
		if not clear(p+d+shift,minf(half.x,half.y)+more):return false
	return true

func among_graves(p: Vector3) -> bool:
	return buried.any(func(k: Vector2) -> bool: return k.distance_squared_to(Vector2(p.x,p.z))<HOLY*HOLY)

## The ground under a thing: {along, across: its rise per metre, low: the lowest corner, steep: metres between the corners
## of an upright thing, the steeper rise of one that leans}.
func slope(part: String,p: Vector3,yaw: float) -> Dictionary:
	var turned := Basis(Vector3.UP,yaw)
	var u: Vector3=turned.x*SOLID[part][0]
	var v: Vector3=turned.z*SOLID[part][1]
	var h := []
	for s in [-u-v,u-v,-u+v,u+v]:h.append(city.ground(p.x+s.x,p.z+s.z))
	var along: float=(h[1]+h[3]-h[0]-h[2])/(4*SOLID[part][0])
	var across: float=(h[2]+h[3]-h[0]-h[1])/(4*SOLID[part][1])
	return {"along":along,"across":across,"low":h.min(),"steep":h.max()-h.min() if part in UPRIGHT else maxf(absf(along),absf(across))}

## The heap of all copies, one per part and sector.
func note(part: String,where: Transform3D) -> void:
	var key := "%s|%d|%d"%[part,floori(where.origin.x/SECTOR),floori(where.origin.z/SECTOR)]
	if not groups.has(key):groups[key]=[]
	groups[key].append(where)

func put(part: String,p: Vector3,yaw: float,size: float=1.0) -> void:
	var item: Array=SOLID[part]
	var turned := Basis(Vector3.UP,yaw)
	var u: Vector3=turned.x
	var v: Vector3=turned.z
	p=lift(Vector2(p.x,p.z))
	# Upright things stand as deep as their lowest corner, the others lean with the ground.
	var lie := slope(part,p,yaw)
	var basis := turned*Basis.from_scale(Vector3.ONE*size)
	if part in UPRIGHT:p.y=minf(p.y,lie.low)
	else:
		var a := (u+Vector3.UP*clampf(lie.along,-.35,.35)).normalized()
		var n := (v+Vector3.UP*clampf(lie.across,-.35,.35)).cross(a).normalized()
		basis=Basis(a,n,a.cross(n))*Basis.from_scale(Vector3.ONE*size)
		p.y=minf(p.y,lie.low+absf(lie.along)*item[0]+absf(lie.across)*item[1])
	if part in ["shrine","brazier","lantern"]:burning(part,p,yaw)
	else:note(part,Transform3D(basis,p))
	city.block(p-Vector3.UP*.4,u*item[0]*.92*size,v*item[1]*.92*size,item[2]*size+.4)
	for d: Vector3 in beads(Vector2(item[0],item[1]),yaw):city.take(p+d,minf(item[0],item[1])*size+.12)
	# Buyers stand before a stall.
	if part.begins_with("stall"):
		for k in [-1.0,0.0,1.0]:city.take(p+v*1.9+u*k,.8)
	# Weeds gather where nobody sweeps.
	if p.y>5 and rng.randf()<.7:
		for i in rng.randi_range(1,3):
			var q: Vector3=p+u*rng.randf_range(-1.1,1.1)*item[0]-v*(item[1]+rng.randf_range(-.1,.25))*(1 if rng.randf()<.7 else -1)
			if off_path(q):loose("weeds" if rng.randf()<.35 else "tufts",q)

func burning(part: String,p: Vector3,yaw: float) -> void:
	var node: Node3D=city.town_wall.place("street_"+part,p,Basis(Vector3.UP,yaw).z)
	for mesh: MeshInstance3D in node.find_children("*","MeshInstance3D",true,false):mesh.visibility_range_end=SOLID[part][3]
	city.town_wall.fires.append_array(node.find_children("Flame*","MeshInstance3D",true,false))
	var light := OmniLight3D.new()
	light.light_color=Color(1.0,.62,.28)
	light.light_energy={"brazier":1.7,"lantern":1.4,"shrine":.9}[part]
	light.omni_range={"brazier":7.5,"lantern":8.0,"shrine":4.0}[part]
	light.position={"brazier":Vector3(0,1.5,0),"lantern":Vector3(.03,2.35,.7),"shrine":Vector3(0,.7,.95)}[part]
	light.distance_fade_enabled=true
	light.distance_fade_begin=60
	node.add_child(light)
	city.town_wall.fires.append(light)

## Small and flat things lie on the ground as it falls.
func loose(part: String,p: Vector3,over: float=0.0,yaw: float=INF,size: float=1.0) -> void:
	var g := func(x: float,z: float) -> float: return city.ground(p.x+x,p.z+z)
	p.y=g.call(0,0)
	var n := Vector3(g.call(-.8,0)-g.call(.8,0),1.6,g.call(0,-.8)-g.call(0,.8)).normalized()
	var turned := Basis(Vector3.UP,rng.randf()*TAU if yaw==INF else yaw)
	var x: Vector3=(turned.x-n*turned.x.dot(n)).normalized()
	note(part,Transform3D(Basis(x,n,x.cross(n))*Basis.from_scale(Vector3(size,1 if over else size,size)),p+Vector3.UP*over))

## Away from houses and doorsteps, the verge of a street is allowed.
func off_path(p: Vector3) -> bool:
	return clear(p,-.45)

## The nearest street: [distance to its edge, direction to it, direction along it].
func street(p: Vector3) -> Array:
	var q := Vector2(p.x,p.z)
	var best := [INF,Vector2.DOWN,Vector2.RIGHT]
	for line in lines:
		var c := Geometry2D.get_closest_point_to_segment(q,line[0],line[1])
		var d: float=c.distance_to(q)-line[2]
		if d<best[0]:best=[d,(c-q).normalized(),(line[1]-line[0]).normalized()]
	return best

func towards(d: Vector2) -> float:
	return atan2(d.x,d.y)

## The free place nearest to a point of the plan, looking to the street unless told otherwise.
func near(part: String,spot,reach: float=9.0,yaw: float=INF,more: float=0.0) -> bool:
	var q: Vector2=spot if spot is Vector2 else flat2(spot)
	var step := .8
	for ring in range(0,ceili(reach/step)+1):
		var many := maxi(1,ring*5)
		for k in many:
			var p := lift(q+Vector2.from_angle(TAU*k/many+ring)*ring*step)
			if p.y>5 and not in_town(Vector2(p.x,p.z)) and absf(p.z)>25:continue
			var turn := yaw if yaw!=INF else towards(street(p)[1])+rng.randf_range(-.12,.12)
			if fits(part,p,turn,Vector3.ZERO,more):
				put(part,p,turn)
				return true
	return false

func entry(number: int) -> Array:
	return city.data.buildings.filter(func(b):return int(b.id)==number)[0].entry

## Markets, boards, justice and faith: places chosen by hand.
func squares() -> void:
	# The street below the market hall is lined with stalls on both sides.
	for spot in [[688,887,"a"],[705,888,"b"],[722,888,"a"],[738,888,"c"],[768,888,"b"],[785,887,"a"],[803,886,"c"],[679,846,"b"],[664,841,"a"],[818,846,"b"],[640,832,"c"],[858,836,"a"],[874,828,"c"]]:
		near("stall_"+spot[2],spot.slice(0,2),6.0)
	for spot in [[696,896],[730,895],[777,896],[655,838],[812,850],[866,832]]:
		for part in ["crates","sacks","cask","baskets"]:
			if rng.randf()<.75:near(part,spot,6)
	near("cart",[755,893])
	near("wagon",[630,838],14)
	# A few stalls at the gates and in the squares of the districts.
	for spot in [[262,585,"c"],[275,585,"a"],[1200,585,"b"],[1185,586,"c"],[560,560,"b"],[985,590,"a"],[700,408,"b"],[812,274,"c"],[610,274,"a"]]:near("stall_"+spot[2],spot.slice(0,2),10)
	for number in [3,23,46,56,72,73,100]:near("notices",entry(number),13)
	near("stocks",[640,515],14)
	near("stocks",[610,836],14)
	near("gibbet",[190,592],12)
	near("gibbet",[1308,540],12)
	near("gallows",[300,596],20)
	for number in [1,86,88,2,43,97,120,60,26,33,74,55]:near("shrine",entry(number),16)
	for spot in [[640,590],[860,590],[486,712],[575,760],[1100,600],[395,300],[1010,850],[750,975]]:near("cross",spot,12)
	for number in [23,56,11,6,69,70,98,72,100,117,28]:near("brazier",entry(number),12)
	for spot in [[760,955],[740,985],[770,505],[735,488],[1150,770],[350,755],[350,360],[1150,360]]:near("bench",spot,12)

## Graves stand in rows around the holy places.
func graves() -> void:
	for yard in [[86,30,11.0],[1,16,17.0],[88,10,12.0],[85,8,10.0],[87,7,9.0]]:
		var b: Dictionary=city.data.buildings.filter(func(k):return int(k.id)==yard[0])[0]
		var out: Vector3=city.houses.spot(b).outside
		var side := out.cross(Vector3.UP)
		var middle := flat2([b.x,b.y])
		var placed := 0
		for row in range(-6,7):
			for k in range(-9,10):
				if placed>=yard[1]:break
				var d := out*(row*2.5+rng.randf_range(-.2,.2))+side*(k*1.7+rng.randf_range(-.25,.25))
				if d.length()>yard[2]+4 or rng.randf()<.22:continue
				var p := lift(middle+Vector2(d.x,d.z))
				var part: String=["grave_a","grave_a","grave_b","grave_b","grave_a","tomb"][rng.randi()%6]
				var yaw := atan2(out.x,out.z)+rng.randf_range(-.1,.1)
				if in_town(Vector2(p.x,p.z)) and street(p)[0]>1.5 and fits(part,p,yaw):
					put(part,p,yaw,rng.randf_range(.88,1.1))
					buried.append(Vector2(p.x,p.z))
					placed+=1

## Signposts where the streets out of the middle cross the rings.
func crossings() -> void:
	for i in range(3,9):
		var road: Array=city.data.roads[i][0]
		var a := Vector2((road[1][0]-750)/1.14,road[1][1]-565).angle()
		for r in [152,300,421]:
			var p: Vector3=city.polar(r,a)
			var out := Vector2(p.x,p.z).normalized()
			var corner := 1 if (i+r)%2 else -1
			near("sign",Vector2(p.x,p.z)+(out+out.orthogonal()*corner)*5.4,5.0,rng.randf()*TAU)
			if rng.randf()<.55:near(["bench","cask","cross","broken","rail"][rng.randi()%5],Vector2(p.x,p.z)+(out-out.orthogonal()*corner)*6.0,5.0)

## Stores along the walls of a house and work left in its yard.
func home(b: Dictionary) -> void:
	var sets: Array=BY_AREA[b.area]
	if b.area!="Нижняя гавань":
		for trade in TRADES:
			for word: String in trade[0].split("|"):
				if word in b.name:sets=[trade[1],trade[2]]
	var spot: Dictionary=city.houses.spot(b)
	var out: Vector3=spot.outside
	var side := out.cross(Vector3.UP)
	var poly: Array=b.polygon
	var wide: float=city.at(poly[0],0).distance_to(city.at(poly[1],0))*.5
	var deep: float=city.at(poly[1],0).distance_to(city.at(poly[2],0))*.5
	var centre: Vector3=spot.centre
	var rich: bool=b.area=="Венец"
	# Left, right and back wall: direction out of it, distance, half length.
	var walls := [[side,wide,deep],[-side,wide,deep],[-out,deep,wide],[out,deep,wide]]
	if not int(b.id) in [1,2,72,86,120]:
		for i in walls.size():
			var w: Array=walls[i]
			var n: Vector3=w[0]
			var along := n.cross(Vector3.UP)
			for k in (2 if rich else rng.randi_range(2,4)):
				var part: String=sets[0][rng.randi()%sets[0].size()]
				for attempt in 4:
					var p: Vector3=centre+n*(w[1]+SOLID[part][1]+.22)+along*rng.randf_range(-1,1)*maxf(0,w[2]-SOLID[part][0]-.3)
					var yaw := atan2(n.x,n.z)+rng.randf_range(-.05,.05)
					if fits(part,p,yaw,n*.45):
						put(part,p,yaw,rng.randf_range(.92,1.06))
						break
	for k in (1 if rich else rng.randi_range(2,3)):
		var part: String=sets[1][rng.randi()%sets[1].size()]
		var w: Array=walls[rng.randi()%3]
		var n: Vector3=w[0]
		var p: Vector3=centre+n*(w[1]+rng.randf_range(2.6,5.0))+n.cross(Vector3.UP)*rng.randf_range(-.9,.9)*w[2]
		near(part,Vector2(p.x,p.z),4.0,atan2(n.x,n.z)+rng.randf_range(-.5,.5)+(PI*.5 if rng.randf()<.3 else 0.0))
	# A fence runs from a back corner to the neighbour.
	if BORDERS.has(b.area) and rng.randf()<.6:
		var s := side*(1 if rng.randf()<.5 else -1)
		var kind: String=BORDERS[b.area][rng.randi()%BORDERS[b.area].size()]
		var from: Vector3=centre+s*(wide+1.9)-out*(deep-.8)
		for k in rng.randi_range(2,5):
			var p: Vector3=from+s*k*2.6
			if not in_town(Vector2(p.x,p.z)) or not fence(kind,p,atan2(out.x,out.z)):break

func fence(kind: String,p: Vector3,yaw: float) -> bool:
	var along := Basis(Vector3.UP,yaw).x
	for k in [-1.0,0.0,1.0]:
		if not clear(p+along*k,.22):return false
	var lie := slope(kind,p,yaw)
	if absf(lie.across)>.45 or absf(lie.along)>.5:return false
	var last := kind if rng.randf()<.88 or kind!="drystone" else "broken"
	var item: Array=SOLID[last]
	p=lift(Vector2(p.x,p.z))
	var rise: float=(city.ground(p.x+along.x*1.3,p.z+along.z*1.3)-city.ground(p.x-along.x*1.3,p.z-along.z*1.3))/2.6
	var v := along.cross(Vector3.UP)
	# On a bank it stands on the lower side.
	p.y-=absf(lie.across)*item[1]
	note(last,Transform3D(Basis(along+Vector3.UP*rise,Vector3.UP,v*(1 if rng.randf()<.5 or last=="palings" else 1)),p))
	city.block(p-Vector3.UP*.4,along*1.3,v*item[1],item[2]+.4)
	for k in [-.8,0.0,.8]:city.take(p+along*k,.3)
	if rng.randf()<.8:loose("tufts",p+along*rng.randf_range(-1,1)+v*rng.randf_range(-.4,.4))
	if rng.randf()<.25:loose("weeds",p+along*rng.randf_range(-1,1)+v*rng.randf_range(-.4,.4))
	return true

func district(q: Vector2) -> String:
	if Vector2(q.x/1.14,q.y).length()<205*city.unit:return "Венец"
	var a := rad_to_deg(Vector2(q.x/1.14,q.y).angle())
	if a>57 or a<-180+2:return "Под сводами"
	return "Кузнечный край" if a<-57 else "Лесные дворы"

## Fences and low walls along the streets, in runs with gaps between them.
func borders() -> void:
	for i in city.data.roads.size():
		if i>8 or float(i) in city.data.stair_roads:continue
		var line := walk(city.data.roads[i][0],2.6)
		for s in [-1,1]:
			var left := 0
			var open := rng.randi_range(0,5)
			var kind := ""
			for k in range(1,line.size()):
				var middle: Vector2=(line[k-1]+line[k])*.5
				var dir: Vector2=(line[k]-line[k-1]).normalized()
				var n: Vector2=dir.orthogonal()*s
				if left<=0:
					open-=1
					if open>0:continue
					left=rng.randi_range(3,7)
					open=rng.randi_range(4,9)
					var list: Array=BORDERS[district(middle)]
					kind=list[rng.randi()%list.size()]
				left-=1
				var q: Vector2=middle+n*(city.data.roads[i][1]*city.unit*.5+.75)
				if in_town(q):fence(kind,lift(q),atan2(-n.x,-n.y))

## Small scenes on the grass between the streets and the houses, trodden earth and tall grass around them.
func wayside() -> void:
	for i in city.data.roads.size():
		if i>8 or float(i) in city.data.stair_roads:continue
		var line := walk(city.data.roads[i][0],3.0)
		var half: float=city.data.roads[i][1]*city.unit*.5
		for k in range(1,line.size()):
			var n := (line[k]-line[k-1]).normalized().orthogonal()
			for s: float in [-1.0,1.0]:
				var q: Vector2=line[k]+n*s*(half+rng.randf_range(2.2,4.6))
				if not in_town(q):continue
				if rng.randf()<.17:
					var list: Array=SCENES[district(q)]
					var scene: Array=list[rng.randi()%list.size()]
					var yaw := towards(-n*s)+rng.randf_range(-.35,.35)
					if near(scene[0],q,1.7,yaw):
						for more: String in scene.slice(1):near(more,q+Vector2.from_angle(rng.randf()*TAU)*2.2,2.6,yaw+rng.randf_range(-.6,.6))
						if clear(lift(q),-.3) or rng.randf()<.5:loose("mud",lift(q),.03,yaw,rng.randf_range(.8,1.2))
				# Tall grass stands in patches, trodden places stay bare.
				for turn in 3:
					var g: Vector2=line[k]+n*s*(half+rng.randf_range(.8,7.0))+n.orthogonal()*rng.randf_range(-1.5,1.5)
					if sin(g.x*.19+2.0)*sin(g.y*.17)+rng.randf_range(-.4,.4)>.05 and off_path(lift(g)):
						loose("tufts" if rng.randf()<.86 else "weeds",lift(g),0,INF,rng.randf_range(.7,1.25))

## Even steps along a line of the plan, in metres.
func walk(path: Array,step: float) -> PackedVector2Array:
	var out := PackedVector2Array([flat2(path[0])])
	var rest := step
	for k in range(1,path.size()):
		var a := flat2(path[k-1])
		var b := flat2(path[k])
		var l := a.distance_to(b)
		var t := rest
		while t<=l:
			out.append(a.lerp(b,t/l))
			t+=step
		rest=t-l
	return out

## The last things before the gates.
func outskirts() -> void:
	near("gibbet",[28,592],16)
	near("gallows",[4,520],20)
	near("sign",[20,545],14)
	near("cross",[-30,590],14)
	near("wagon",[-55,545],14)
	near("sign",[1480,585],14)
	near("gibbet",[1500,545],14)
	near("timber",[1520,590],14)
	near("cart",[1475,540],14)

## Weeds and lost stones at the edges, leaves and straw on the paving.
func verges() -> void:
	for i in city.data.roads.size():
		if float(i) in city.data.stair_roads:continue
		var stone: bool=float(i) in city.data.quay_roads or i in [12,16,17,18,19,20]
		var half: float=city.data.roads[i][1]*city.unit*.5
		var over: float=.07+.003*i
		var line := walk(city.data.roads[i][0],1.25)
		for k in range(1,line.size()):
			var dir: Vector2=(line[k]-line[k-1]).normalized()
			var n := dir.orthogonal()
			var yaw := -dir.angle()
			for s in [-1,1]:
				var q: Vector2=line[k]+n*s*(half+rng.randf_range(-.25,.45))+dir*rng.randf_range(-.5,.5)
				var p := lift(q)
				# Growth comes in patches.
				var wild := .5+.5*sin(q.x*.13+s)*sin(q.y*.11+1.7)
				var dice := rng.randf()
				if not off_path(p):continue
				if stone:
					if dice<.06:loose("cobbles",p,.05,yaw,.7)
					elif dice<.09:loose("litter",p,over)
				elif dice<.2+.5*wild:
					loose("tufts",p,0,yaw+rng.randf_range(-.4,.4),rng.randf_range(.7,1.2))
					if rng.randf()<.2*wild:loose("weeds",lift(q+n*s*.5),0,INF,rng.randf_range(.7,1.1))
				elif dice<.84:loose("cobbles",p,.02,yaw+rng.randf_range(-.3,.3),rng.randf_range(.7,1.15))
				elif dice<.92:loose("litter",p,.05)
			var on: Vector2=line[k]+n*rng.randf_range(-.7,.7)*half
			var dice := rng.randf()
			if dice<.1:loose("litter",lift(on),over+.02)
