extends Node3D
## Townsfolk of Valroche. Where a person is follows from the hour alone, so nobody has to be
## simulated: only people near the player get a body. Jobs and looks: data/valroche_people.json,
## places to stand, work and sleep: "spots" in data/valroche_rooms.json.
const DATA = preload("res://data/valroche_people.json")
## First names, surnames, noble houses, lodgings of strangers and people known from the chronicle.
const NAMES = preload("res://data/valroche_names.json")
const Port := preload("res://scripts/world/valroche_port_spots.gd")
const Slot := VisualCatalog.Slot
const SPEED := 1.35
## Real seconds in one hour of the town. The day takes one hour of play.
const HOUR := 150.0
const SEE := 70.0
const INDOORS := 14.0
const MOST := 60
const SCAN := 60
## Places people like better than others.
const DRAW := {77:130.0,40:90.0,115:60.0,72:60.0}
const ROUTES_PER_FRAME := 5
var city: Node3D
var hour := 8.5
## The hero in the game. Without one people gather around the camera.
var viewer: Node3D
## Who is talking to the hero and stands still for it. Afterwards they catch up with their day.
var held := -1
var lag := {}
var folk: Array[Dictionary] = []
## Index in `folk` -> {host, visual, strike}
var shown := {}
var graph := AStar3D.new()
var gates := {}
var road_cache := {}
var venues := {}
## Spots of workers and visitors, the family keeps to the others.
var reserved := {}
var next := 0
var budget := 0
var reach := SEE
var rng := RandomNumberGenerator.new()

func build() -> void:
	rng.seed=1207
	lay_roads()
	settle()
	employ()
	leisure()
	harbour()
	budget=1000000000
	for one in folk:mend(one)
	untangle()
	christen()
	visitors()

# --- roads ----------------------------------------------------------------------------------
func lay_roads() -> void:
	var lines: Array[PackedVector3Array]=[]
	for i in city.data.roads.size():
		if not float(i) in city.data.stair_roads:lines.append(city.path_points(city.data.roads[i][0]))
	for plan in city.data.stairs:lines.append(city.stair_path(plan))
	var ends := []
	var owner_of := {}
	for n in lines.size():
		var line := lines[n]
		var last := -1
		for k in range(1,line.size()):
			var steps := maxi(1,ceili(line[k-1].distance_to(line[k])/3.0))
			for s in range(0 if k==1 else 1,steps+1):
				var p := line[k-1].lerp(line[k],float(s)/steps)
				if n<lines.size()-city.data.stairs.size():p.y=city.ground(p.x,p.z)
				var id := graph.get_available_point_id()
				graph.add_point(id,p+Vector3.UP*.08)
				owner_of[id]=n
				if last>=0:graph.connect_points(last,id)
				else:ends.append(id)
				last=id
		ends.append(last)
	# Roads meet where they cross or where one ends beside another.
	var cells := {}
	for id in graph.get_point_ids():
		var p := graph.get_point_position(id)
		var cell := Vector2i(int(floorf(p.x/8)),int(floorf(p.z/8)))
		if not cells.has(cell):cells[cell]=[]
		cells[cell].append(id)
	for id in graph.get_point_ids():
		var p := graph.get_point_position(id)
		var cell := Vector2i(int(floorf(p.x/8)),int(floorf(p.z/8)))
		var limit := 8.0 if id in ends else 2.4
		var best := {}
		for x in range(-1,2):
			for z in range(-1,2):
				for other in cells.get(cell+Vector2i(x,z),[]):
					if owner_of[other]==owner_of[id]:continue
					var d := p.distance_to(graph.get_point_position(other))
					if d<limit and (not best.has(owner_of[other]) or d<best[owner_of[other]][0]):best[owner_of[other]]=[d,other]
		for key in best:graph.connect_points(id,best[key][1])
	for b in city.data.buildings:gates[int(b.id)]=graph.get_closest_point(city.at(b.entry))

func road(from: int,to: int) -> PackedVector3Array:
	var key := Vector2i(from,to)
	if not road_cache.has(key):road_cache[key]=graph.get_point_path(from,to)
	return road_cache[key]

# --- who lives where ------------------------------------------------------------------------
func home_of(number: int) -> Dictionary:
	return city.houses.homes.get(number,{})

func spots(number: int,uses: Array) -> Array:
	var home := home_of(number)
	var out := []
	if home:
		for use in uses:
			for spot in home.plan.spots:
				if spot[0]==use:out.append(spot)
	return out

func settle() -> void:
	for b in city.data.buildings:
		var number := int(b.id)
		if not homes_known(number):continue
		var beds := spots(number,["bed"])
		for i in int(b.people):
			folk.append({"home":number,"bed":beds[i] if i<beds.size() else null,"nth":i,"role":"","job":0,"late":rng.randf_range(-.6,.6),
				"side":rng.randf_range(-1.6,1.6),"female":rng.randf()<.5,"stops":[],"routes":{}})
	rehouse()

## Nobody is left without a bed: whoever finds none at home moves in with the nearest neighbours.
func rehouse() -> void:
	var spare := {}
	for one in folk:
		if not spare.has(one.home):spare[one.home]=spots(one.home,["bed"]).slice(folk.reduce(func(sum,k): return sum+int(k.home==one.home),0))
	for one in folk:
		if one.bed!=null:continue
		var here: Vector3=city.at(building(one.home).entry)
		var best := -1
		var near := INF
		for number: int in spare:
			var d: float=here.distance_to(city.at(building(number).entry))
			if spare[number] and number!=one.home and not NAMES.data.lords.has(str(number)) and d<near:
				near=d
				best=number
		if best<0:return
		one.from=one.home
		one.home=best
		one.bed=spare[best].pop_front()
		one.nth=folk.reduce(func(sum,k): return sum+int(k.home==best),0)-1

func homes_known(number: int) -> bool:
	return city.houses.homes.has(number)

func employ() -> void:
	var taken := {}
	var free: Array=range(folk.size())
	for key: String in DATA.data.work:
		var number := int(key)
		var seats := spots(number,["counter","work","rest"])
		var here := city.at(building(number).entry) as Vector3
		var staff := 0
		for job in DATA.data.work[key]:staff+=int(job.count)
		seats=seats.slice(0,mini(seats.size(),maxi(staff*2,3)))
		for seat in seats:reserved[seat]=true
		var n := 0
		for job in DATA.data.work[key]:
			for i in int(job.count):
				# People of the house come first, then the nearest neighbours.
				var best := -1
				var near := INF
				for id in free:
					var d: float=0.0 if folk[id].home==number else 20.0+here.distance_to(city.at(building(folk[id].home).entry))
					if d<near:
						near=d
						best=id
				if best<0:return
				free.erase(best)
				var one := folk[best]
				one.role=job.role
				one.job=number
				var shift := []
				var hours := fposmod(float(job.to)-float(job.from),24.0)
				var parts := maxi(1,int(hours/3))
				for p in parts:
					shift.append([fposmod(float(job.from)+hours*p/parts+(0.0 if p else one.late*.5),24.0),place(number,seats[(n+p*staff)%seats.size()] if seats and n<seats.size() else null)])
				one.shift=shift
				one.off=fposmod(float(job.to)+one.late*.5,24.0)
				n+=1
		taken[number]=n
	guards(free)
	haulers(free)
	watchmen(free)

func building(number: int) -> Dictionary:
	if venues.is_empty():
		for b in city.data.buildings:venues[int(b.id)]=b
	return venues[number]

func hire(free: Array,near: Vector3,role: String) -> Dictionary:
	var best := -1
	var least := INF
	for id in free:
		var d: float=near.distance_to(city.at(building(folk[id].home).entry))
		if d<least:
			least=d
			best=id
	free.erase(best)
	folk[best].role=role
	return folk[best]

## Two at every gate by day and by night, six on the rings.
func guards(free: Array) -> void:
	for r in [city.data.scale*530.0,city.data.scale*198.0]:
		for side in [-1,1]:
			for k in [-1,1]:
				for night in 2:
					var p := Vector3(side*(r*1.14+(3.8 if r>100 else 3.0)),0,k*(4.1 if r>100 else 3.7))
					p.y=city.ground(p.x,p.z)
					var one := hire(free,p,"Стражник")
					one.shift=[[6.0 if night==0 else 18.0,{"out":p,"yaw":-side*PI/2}]]
					one.off=18.0 if night==0 else 6.0
	for i in 6:
		var ring: Array=city.data.roads[i%3][0]
		var points: PackedVector3Array=city.path_points(ring)
		points.remove_at(points.size()-1)
		var turn := PackedVector3Array()
		for k in points.size():
			var p := points[(k*(1 if i%2 else -1)+i*31+points.size()*4)%points.size()]
			p.y=city.ground(p.x,p.z)+.08
			turn.append(p)
		var one := hire(free,turn[0],"Стражник")
		one.shift=[[7.0 if i<3 else 19.0,{"beat":turn}]]
		one.off=19.0 if i<3 else 7.0

## The outer wall: two pairs walk every arc from stairs to stairs, one more stands in a tower.
func watchmen(free: Array) -> void:
	for walk: PackedVector3Array in city.town_wall.walks:
		var turn := walk.duplicate()
		var back := walk.duplicate()
		back.reverse()
		turn.append_array(back.slice(1,back.size()-1))
		for i in 4:
			var one := hire(free,walk[0],"Стражник")
			var from: float=(6.0 if i<2 else 18.0)+i%2*.9
			one.shift=[[from,{"beat":turn,"feet":[walk.size()-1,turn.size()]}]]
			one.off=fposmod(from+11.0,24.0)
			one.side=-.35 if i%2 else .35
			one.high=true
	for item: Dictionary in city.town_wall.rooms:
		for night in 2:
			var one := hire(free,item.way[0],"Стражник")
			var room: Node3D=item.room
			var via: PackedVector3Array=item.way.duplicate()
			via.append(room.to_global(Vector3(0,city.town_wall.HIGH,.05)))
			one.shift=[[18.0 if night else 6.0,{"out":room.to_global(Vector3(.55,city.town_wall.HIGH,.88)),"yaw":room.global_rotation.y,"via":via}]]
			one.off=6.0 if night else 18.0
			one.side=.3
			one.high=true

func haulers(free: Array) -> void:
	for pair in DATA.data.haul:
		var way := road(gates[int(pair[0])],gates[int(pair[1])])
		if way.size()<2:continue
		var turn := way.duplicate()
		var back := way.duplicate()
		back.reverse()
		turn.append_array(back)
		for i in 2:
			var one := hire(free,way[0],"Носильщик")
			one.shift=[[7.0+i*.7,{"beat":turn}]]
			one.off=18.0+i*.5

func place(number: int,spot) -> Dictionary:
	return {"b":number,"spot":spot}

## Free hours: every place takes one visitor at a time.
func leisure() -> void:
	var offers := []
	for item in [[72,["rest"],9.0,17.0,1.0],[77,["rest"],17.0,23.0,1.5],[40,["rest"],17.0,23.0,1.5],[115,["rest"],17.0,23.0,1.5],[1,["rest"],7.0,20.0,1.3],[86,["rest"],10.0,17.0,1.0],
			[2,["rest"],8.0,19.0,1.0],[91,["rest"],10.0,21.0,1.5],[59,["rest"],10.0,18.0,1.0],[74,["rest"],7.0,14.0,.6],[96,["rest"],7.0,16.0,.6],[46,["rest"],10.0,20.0,1.5],[9,["rest"],10.0,17.0,.7]]:
		var list := spots(item[0],item[1])
		list=list.filter(func(spot):return not reserved.has(spot))
		for spot in list:reserved[spot]=true
		var t: float=item[2]
		while t<item[3]:
			for spot in list:offers.append({"at":t,"long":item[4],"where":place(item[0],spot),"p":city.at(building(item[0]).entry),"used":false,"draw":DRAW.get(item[0],0.0)})
			t+=item[4]+.9
	for p in city.data.wells:
		var middle: Vector3=city.at(p)
		for t in range(7,20):
			for k in 2:
				var a := t*1.3+k*PI
				var q := middle+Vector3(sin(a),0,cos(a))*1.75
				q.y=city.ground(q.x,q.z)
				offers.append({"at":t+.1,"long":.45,"where":{"out":q,"yaw":a},"p":q,"used":false})
	var fountain: Vector3=city.at([building(44).x,building(44).y])
	for t in range(9,20):
		for k in 6:
			var a := k*TAU/6+t*.2
			var q := fountain+Vector3(sin(a),0,cos(a))*5.2
			q.y=city.ground(q.x,q.z)
			offers.append({"at":float(t),"long":.8,"where":{"out":q,"yaw":a},"p":q,"used":false})
	var order := range(folk.size())
	for i in range(order.size()-1,0,-1):
		var k := rng.randi_range(0,i)
		var keep: int=order[i]
		order[i]=order[k]
		order[k]=keep
	for id: int in order:
		var one := folk[id]
		var here: Vector3=city.at(building(one.home).entry)
		var rest := spots(one.home,["rest","work"]).filter(func(spot):return not reserved.has(spot))
		var own := place(one.home,rest[one.nth%rest.size()] if rest and one.nth<rest.size() else null)
		var bed := place(one.home,one.bed)
		var stops := []
		var busy_from := 24.0
		var busy_to := 0.0
		if one.has("shift"):
			stops.append_array(one.shift)
			busy_from=one.shift[0][0]
			busy_to=one.off
		var night_work: bool=one.has("shift") and busy_to<busy_from
		if night_work:
			stops.append([busy_to,bed])
			stops.append([fposmod(busy_to+8.0,24.0),own])
		else:
			if one.has("shift"):
				stops.append([maxf(4.0,busy_from-1.2),own])
				if busy_to<24.0:stops.append([busy_to,own])
			else:stops.append([7.0+one.late,own])
			stops.append([22.6+one.late,bed] if busy_to<22.0 else [0.4+one.late*.5,bed])
		# One outing after work, up to three for those who stay at home.
		var outings := 1 if one.has("shift") else 3
		var after := busy_to+.4 if one.has("shift") else 8.3+rng.randf()*2.0
		if night_work or after>21:outings=0
		for go in outings:
			var best := {}
			var least := INF
			for offer in offers:
				if offer.used or offer.at<after or offer.at>after+5.0:continue
				var d: float=here.distance_to(offer.p)
				if d>230:continue
				var cost: float=d*.6+(offer.at-after)*22.0+rng.randf()*70.0-offer.get("draw",0.0)
				if cost<least:
					least=cost
					best=offer
			if best.is_empty():break
			best.used=true
			stops.append([best.at,best.where])
			var done: float=best.at+best.long+here.distance_to(best.p)*1.3/SPEED/HOUR
			if done>22.4:break
			stops.append([done,own])
			after=done+1.0
		stops.sort_custom(func(a,b):return a[0]<b[0])
		one.stops=stops

## A guest who has no time to go home before bed keeps the seat. Whoever wanted it later stays where he was.
func untangle() -> void:
	var busy := {}
	for one in folk:
		var k := 0
		while k<one.stops.size():
			var where: Dictionary=one.stops[k][1]
			var guest: bool=where.get("spot",null) is Array and where.b!=one.home and where.b!=one.job
			var from: float=one.stops[k][0]
			var to: float=from+fposmod(one.stops[(k+1)%one.stops.size()][0]-from,24.0)
			if guest and one.stops.size()>1:
				if not busy.has(where.spot):busy[where.spot]=[]
				if busy[where.spot].any(func(other): return from<other[1] and to>other[0]):
					one.stops.remove_at(k)
					one.routes.clear()
					continue
				busy[where.spot].append([from,to])
			k+=1

## Nobody plans a trip he has no time for: such stops are left out.
func mend(one: Dictionary) -> void:
	var k := 0
	while k<one.stops.size() and one.stops.size()>1:
		var free: float=fposmod(one.stops[(k+1)%one.stops.size()][0]-one.stops[k][0],24.0)*HOUR*SPEED
		if route(one,k).long<=free:
			k+=1
			continue
		# Work and the bed stay, whatever lies before them goes.
		var where: Dictionary=one.stops[k][1]
		# Home too late for a seat by the fire: straight to bed.
		var next: int=(k+1)%one.stops.size()
		var then: Dictionary=one.stops[next][1]
		if where.get("b",0)==one.home and one.home==one.job and is_bed(one,then) and not is_bed(one,where) and not one.shift.any(func(part): return is_same(part[1],where)):
			one.stops[k][1]=then
			one.stops.remove_at(next)
			one.routes.clear()
			k=0
			continue
		var fixed: bool=not where.has("spot") or where.b==one.job and one.job!=0 or where.spot is Array and is_same(where.spot,one.bed)
		var drop: int=k if not fixed else (k+1)%one.stops.size()
		# A visit without the way home would never end, so both go.
		var before: int=posmod(drop-1,one.stops.size())
		var visit: Dictionary=one.stops[before][1]
		var both: bool=one.stops.size()>2 and visit.get("spot",0)!=null and not visit.has("beat") and (visit.get("b",0)!=one.home or reserved.has(visit.spot)) and (one.job==0 or visit.get("b",0)!=one.job) and not (one.has("shift") and is_same(visit,one.shift[0][1]))
		one.stops.remove_at(drop)
		if both:one.stops.remove_at(before-(1 if before>drop else 0))
		one.routes.clear()
		k=0

# --- the lower harbour ----------------------------------------------------------------------
## Its own dice, so that the harbour never reshuffles the rest of the town.
var tide := RandomNumberGenerator.new()
## Plan x of a pier -> graph point at its far end.
var pier_ends := {}
## [{where, kind, busy}], busy holds [from, to] with the hours after midnight counted on from 24.
var berths: Array[Dictionary] = []

## People who work on the quays and piers, then neighbours who come to look and to buy.
func harbour() -> void:
	tide.seed=1370
	for x: float in Port.PIERS:
		var from := Port.scene(x,Port.quay(18,x))
		var to := Port.scene(x,Port.END)
		var last := graph.get_closest_point(from)
		var steps := ceili(from.distance_to(to)/3.0)
		for s in range(1,steps+1):
			var id := graph.get_available_point_id()
			graph.add_point(id,from.lerp(to,float(s)/steps))
			graph.connect_points(last,id)
			last=id
		pier_ends[x]=last
	for item in Port.places():
		berths.append({"where":{"out":level(item.p),"yaw":item.yaw},"kind":item.kind,"busy":[]})
	var plan: Dictionary=DATA.data.port
	# [role, kind of place, from, to, people, "f"/"m"/""]
	for job: Array in plan.stand:
		var here := berths.filter(func(k): return k.kind==job[1] and is_free(k,job[2],job[3]))
		for i in mini(int(job[4]),here.size()):
			var berth: Dictionary=here[i*here.size()/mini(int(job[4]),here.size())]
			var one := enlist(berth.where.out,job[0],job[5])
			if one.is_empty():return
			var where: Dictionary=berth.where.duplicate()
			where.works=true
			berth.busy.append([job[2]-.6,evening(job[3])+.6])
			engage(one,[[fposmod(job[2]+one.late*.5,24.0),where]],fposmod(job[3]+one.late*.5,24.0))
	# [role, pier, building, from, to]: two carry from the ship to the store and back.
	for job: Array in plan.haul:
		var way := road(pier_ends[float(job[1])],gates[int(job[2])])
		var turn := way.duplicate()
		var back := way.duplicate()
		back.reverse()
		turn.append_array(back)
		for i in 2:
			var one := enlist(way[-1],job[0],"m")
			if one.is_empty():return
			engage(one,[[job[3]+i*.15,{"beat":turn}]],fposmod(job[4]+i*.2,24.0))
	# The watch goes round both quays, one pair at each end.
	var ring := PackedVector3Array()
	for x in range(135,1366,10):ring.append(level(Port.scene(x,Port.quay(17,x))))
	for x in range(1365,134,-10):ring.append(level(Port.scene(x,Port.quay(18,x))))
	for i in 4:
		var turn := PackedVector3Array()
		for k in ring.size():turn.append(ring[(k+(i/2)*ring.size()/2)%ring.size()])
		var one := enlist(turn[0],"Стражник","")
		if one.is_empty():return
		one.side=-.5 if i%2 else .5
		engage(one,[[18.5,{"beat":turn}]],6.0)
	strollers()

## A place of the harbour on the paving.
func level(p: Vector3) -> Vector3:
	return Vector3(p.x,city.ground(p.x,p.z)+.08,p.z)

func evening(t: float) -> float:
	return t+24.0 if t<4.5 else t

func is_free(berth: Dictionary,from: float,to: float) -> bool:
	return berth.busy.all(func(k): return evening(to)<=k[0] or evening(from)>=k[1])

## The nearest neighbour without work.
func enlist(near: Vector3,role: String,sex: String) -> Dictionary:
	var best := {}
	var least := INF
	for one in folk:
		if one.has("shift") or sex=="f" and not one.female or sex=="m" and one.female:continue
		var d: float=near.distance_to(city.at(building(one.home).entry))
		if d<least:
			least=d
			best=one
	if best:best.role=role
	return best

## Work, the evening at home and the bed for somebody whose free day was already planned.
func engage(one: Dictionary,shift: Array,off: float) -> void:
	var own := place(one.home,null)
	for stop in one.stops:
		if stop[1].get("b",0)==one.home and not is_bed(one,stop[1]) and not reserved.has(stop[1].spot):own=stop[1]
	var bed := place(one.home,one.bed)
	var from: float=shift[0][0]
	one.shift=shift
	one.off=off
	one.stops=shift.duplicate()
	if off<from:one.stops.append_array([[off,bed],[fposmod(minf(off+8.0,from-1.0),24.0),own]])
	else:one.stops.append_array([[fposmod(from-1.2,24.0),own],[off,own],[fposmod(maxf(off+1.0,22.6+one.late),24.0),bed]])
	one.stops.sort_custom(func(a,b):return a[0]<b[0])

func travel(from: Dictionary,to: Dictionary) -> float:
	var a: PackedVector3Array=way_out(from)
	a.append_array(road(node_of(from),node_of(to)))
	var b := way_out(to)
	b.reverse()
	a.append_array(b)
	var long := 0.0
	for i in range(1,a.size()):long+=a[i].distance_to(a[i-1])
	return long/SPEED/HOUR+.03

## A place to stand for a while, close by if there is one. Empty when all are taken.
func berth_for(kinds: Array,near: Vector3,from: float,to: float,last: Dictionary={},stroll: float=160.0) -> Dictionary:
	var best := {}
	var least := INF
	for berth in berths:
		if not berth.kind in kinds or is_same(berth.where,last) or not is_free(berth,from,to):continue
		var p: Vector3=berth.where.out if berth.where.has("out") else city.at(building(berth.where.b).entry)
		var cost := near.distance_to(p)+tide.randf()*stroll
		if cost<least:
			least=cost
			best=berth
	return best

## People of the harbour without work go down to the fish market or stop on the quay for a word.
func strollers() -> void:
	for one in folk:
		if one.has("shift"):continue
		var here: Vector3=city.at(building(one.home).entry)
		if here.z<187:continue
		for k in one.stops.size():
			var from: float=one.stops[k][0]
			var to: float=one.stops[(k+1)%one.stops.size()][0]
			var own: Dictionary=one.stops[k][1]
			if own.get("b",0)!=one.home or is_bed(one,own) or to-from<3.0:continue
			var at := tide.randf_range(from+.8,to-2.0)
			var berth := berth_for(["buy"] if at<17 and tide.randf()<.6 else ["talk"],here,at,at+.9)
			if berth.is_empty() or at+.9+2*travel(own,berth.where)>to:break
			berth.busy.append([at,at+.9])
			one.stops.append_array([[at,berth.where],[at+.9,own]])
			one.stops.sort_custom(func(a,b):return a[0]<b[0])
			break

## Strangers from the ships. They sleep in spare beds of the inns or on board: then they walk out to
## the end of a pier and are not seen till morning. They are nobody's family.
func visitors() -> void:
	var seen := {}
	for one in folk:
		seen[full_name(one)]=true
		seen[one.bed]=true
		for stop in one.stops:
			if stop[1].get("spot",null)!=null:seen[stop[1].spot]=true
	var beds := []
	for number in [126,122,115]:
		for spot in spots(number,["bed"]):
			if not seen.has(spot):beds.append(place(number,spot))
		if number==115:continue
		var seats := spots(number,["rest"]).filter(func(spot): return not seen.has(spot) and not reserved.has(spot))
		for spot in seats.slice(0,8):
			reserved[spot]=true
			berths.append({"where":place(number,spot),"kind":"seat","busy":[]})
	var decks := {}
	for kind: String in NAMES.data.guests:
		var deck: Array=NAMES.data.guests[kind].duplicate()
		for i in range(deck.size()-1,0,-1):
			var k := tide.randi_range(0,i)
			var keep=deck[i]
			deck[i]=deck[k]
			deck[k]=keep
		decks[kind]=deck
	var nth := 0
	# [role, people, ashore from, on board by]
	for crew: Array in DATA.data.port.guests:
		for i in int(crew[1]):
			var one := {"home":0,"bed":null,"nth":100+nth,"role":crew[0],"job":0,"late":tide.randf_range(-.6,.6),"side":tide.randf_range(-1.6,1.6),
				"female":tide.randf()<(.1 if crew[0]=="Моряк" else .4),"stops":[],"routes":{},"guest":true}
			one.surname=decks.surnames[nth%decks.surnames.size()]
			var names: Array=decks.female if one.female else decks.male
			for k in names.size():
				one.name=names[(nth+k)%names.size()]
				if not seen.has(full_name(one)):break
			seen[full_name(one)]=true
			var pier: float=Port.PIERS[nth%Port.PIERS.size()]
			var rest: Dictionary={"out":Port.scene(pier+(nth/6%5-2)*2.0,Port.END),"yaw":Port.SOUTH,"node":pier_ends[pier],"gone":true}
			if beds and i%3==0:
				rest=beds.pop_front()
				one.home=rest.b
				one.bed=rest.spot
			nth+=1
			var at: float=crew[2]+one.late
			var till: float=evening(crew[3])+one.late
			var before := rest
			while at<till-.5:
				var long := tide.randf_range(.7,1.7)
				var kinds: Array=["pier","talk","talk","buy"] if at<16 else ["talk","door","seat","pier"] if at<20.5 else ["door","seat"]
				var here: Vector3=before.out if before.has("out") else city.at(building(before.b).entry)
				var berth := berth_for(kinds,here,at,minf(at+long+2.0,30.0),before,350.0)
				if berth.is_empty():break
				var done: float=at+travel(before,berth.where)+long
				if done>evening(at)+long+2.0:break
				berth.busy.append([at,done])
				one.stops.append([fposmod(at,24.0),berth.where])
				before=berth.where
				at=done
			one.stops.append([fposmod(at,24.0),rest])
			one.stops.sort_custom(func(a,b):return a[0]<b[0])
			folk.append(one)

func is_bed(one: Dictionary,where: Dictionary) -> bool:
	return where.has("spot") and where.b==one.home and is_same(where.spot,one.bed)

# --- names ----------------------------------------------------------------------------------
## Everybody gets a name that never changes. A family shares its surname, lodgers bring their own.
func christen() -> void:
	var dice := RandomNumberGenerator.new()
	dice.seed=4711
	var decks := {}
	var draw := func(kind: String) -> String:
		if not decks.has(kind) or decks[kind].is_empty():
			var deck: Array=NAMES.data[kind].duplicate()
			for i in range(deck.size()-1,0,-1):
				var k := dice.randi_range(0,i)
				var keep=deck[i]
				deck[i]=deck[k]
				deck[k]=keep
			decks[kind]=deck
		return decks[kind].pop_back()
	var known := {}
	for item: Dictionary in NAMES.data.known:known[int(item.home)]=item
	var used := {}
	for item: Dictionary in NAMES.data.known:used[item.name+" "+item.surname]=true
	var house := -1
	var surname := ""
	var left := 0
	for one in folk.filter(func(k): return not k.has("from")):
		var lodgers := float(one.home) in NAMES.data.shared
		if one.home!=house or left<=0 or lodgers:
			var lord: String=NAMES.data.lords.get(str(one.home),"") if one.home!=house else ""
			surname=lord if lord else draw.call("surnames")
			left=dice.randi_range(5,7) if lord else dice.randi_range(3,5)
			house=one.home
		left-=1
		var style: Dictionary=DATA.data.looks.get(one.role,{})
		one.female=(one.female or style.has("female")) and not style.has("male")
		one.surname=surname
	# Newcomers become part of the family that took them in, in shared houses they keep to themselves.
	for one in folk.filter(func(k): return k.has("from")):
		var hosts := folk.filter(func(k): return k.home==one.home and k.has("surname"))
		var style: Dictionary=DATA.data.looks.get(one.role,{})
		one.female=(one.female or style.has("female")) and not style.has("male")
		one.surname=draw.call("surnames") if hosts.is_empty() or float(one.home) in NAMES.data.shared else hosts[-1].surname
	for item: Dictionary in NAMES.data.known:
		# The head of the house, for a shop its trader.
		var here := folk.filter(func(k): return k.home==int(item.home))
		var fits := here.filter(func(k): return k.role=="Скупщик") if int(item.home)==90 else here
		var one: Dictionary=fits[0] if fits else here[0]
		one.female=item.female
		one.surname=item.surname
		one.name=item.name
	for one in folk:
		if one.has("name"):continue
		for attempt in 200:
			one.name=draw.call("female" if one.female else "male")
			if not used.has(one.name+" "+one.surname):break
		used[one.name+" "+one.surname]=true

func full_name(one: Dictionary) -> String:
	return one.name+" "+one.surname

## "Готье Морель, кузнец"
func caption(one: Dictionary) -> String:
	return full_name(one)+(", "+one.role.to_lower() if one.role else "")

func family(one: Dictionary) -> Array:
	if one.has("guest"):return []
	return folk.filter(func(k): return not k.has("guest") and k.home==one.home and k.surname==one.surname and not is_same(k,one))

# --- where somebody is ----------------------------------------------------------------------
func outside(where: Dictionary) -> bool:
	return not where.has("b")

func node_of(where: Dictionary) -> int:
	if where.has("node"):return where.node
	where.node=gates[where.b] if where.has("b") else graph.get_closest_point(where.via[0] if where.has("via") else where.out if where.has("out") else where.beat[0])
	return where.node

## From a spot out to the street, in scene coordinates.
func way_out(where: Dictionary) -> PackedVector3Array:
	var out := PackedVector3Array()
	if where.has("b"):
		var home := home_of(where.b)
		var node: Node3D=home.node
		var spot = where.spot
		if spot:
			for k in range(spot[6].size()-1,-1,-1):out.append(node.to_global(Vector3(spot[6][k][0],spot[2] if spot[0]!="bed" else spot[2]-.55,spot[6][k][1])))
		var first: int=spot[5] if spot else 2
		for k in range(mini(first,home.plan.walk.size())-1,-1,-1):
			var p: Array=home.plan.walk[k]
			out.append(node.to_global(Vector3(p[0],p[1],p[2])))
	elif where.has("out"):
		out.append(where.out)
		if where.has("via"):
			var via: PackedVector3Array=where.via.duplicate()
			via.reverse()
			out.append_array(via)
	return out

func route(one: Dictionary,k: int) -> Dictionary:
	if one.routes.has(k):return one.routes[k]
	if budget<=0:return {}
	budget-=1
	var from: Dictionary=one.stops[k-1][1]
	var to: Dictionary=one.stops[k][1]
	var points := PackedVector3Array()
	var out_a := 0
	var out_b := 0
	if from.has("b") and to.has("b") and from.b==to.b:
		# Staying in the house: along the common way between the two floors.
		if from.spot and to.spot and from.spot!=to.spot:
			var a := way_out(from)
			var b := way_out(to)
			var same := 0
			while same<mini(a.size(),b.size()) and a[a.size()-1-same].is_equal_approx(b[b.size()-1-same]):same+=1
			points=a.slice(0,a.size()-same+1)
			b.reverse()
			points.append_array(b.slice(same))
	else:
		points=way_out(from)
		if from.has("beat"):
			var hours := fposmod(one.stops[k][0]-one.stops[k-1][0],24.0)
			var before := route(one,posmod(k-1,one.stops.size()))
			if before.is_empty():return {}
			var stand := on_beat(from,maxf(0,hours*HOUR*SPEED-before.long))
			points.append(stand[0])
			if from.has("feet"):
				# Nobody leaves the wall but by the stairs ahead.
				var s := fposmod(maxf(0,hours*HOUR*SPEED-before.long),from.marks[-1])
				var i := clampi(from.marks.bsearch(s),1,from.marks.size()-1)
				var foot: int=from.feet[0] if i<=from.feet[0] else from.feet[1]
				for n in range(i,foot+1):points.append(from.beat[n%from.beat.size()])
			out_a=points.size()
			points.append_array(road(graph.get_closest_point(points[-1]),node_of(to)))
		else:
			out_a=points.size()
			points.append_array(road(node_of(from),node_of(to)))
		out_b=points.size()-1
		if to.has("beat"):points.append(to.beat[0])
		else:
			var b := way_out(to)
			b.reverse()
			points.append_array(b)
	var marks := PackedFloat32Array()
	var long := 0.0
	for i in points.size():
		if i:long+=points[i].distance_to(points[i-1])
		marks.append(long)
	one.routes[k]={"points":points,"marks":marks,"long":long,"a":marks[out_a] if out_b else 0.0,"b":marks[out_b] if out_b else 0.0}
	return one.routes[k]

func on_beat(where: Dictionary,s: float) -> Array:
	if not where.has("marks"):
		var marks := PackedFloat32Array([0.0])
		for i in range(1,where.beat.size()+1):marks.append(marks[-1]+where.beat[i%where.beat.size()].distance_to(where.beat[i-1]))
		where.marks=marks
	return along(where.beat,where.marks,fposmod(s,where.marks[-1]))

func along(points: PackedVector3Array,marks: PackedFloat32Array,s: float) -> Array:
	var i := clampi(marks.bsearch(s),1,marks.size()-1)
	var a := points[i-1]
	var b := points[i%points.size()]
	return [a.lerp(b,clampf((s-marks[i-1])/maxf(.001,marks[i]-marks[i-1]),0,1)),b-a]

## {p, yaw, walks, lies, b (house) or 0}; empty while the way is not known yet or nobody is seen.
func state(one: Dictionary) -> Dictionary:
	var stops: Array=one.stops
	var k := stops.size()-1
	for i in stops.size():
		if stops[i][0]<=hour:k=i
		else:break
	if hour<stops[0][0]:k=stops.size()-1
	var where: Dictionary=stops[k][1]
	var gone: float=fposmod(hour-stops[k][0],24.0)*HOUR*SPEED
	var way := route(one,k)
	if way.is_empty():return {}
	if gone<way.long:
		var at := along(way.points,way.marks,gone)
		var step: Vector3=at[1]
		var p: Vector3=at[0]
		var edge: float=minf(gone-way.a,way.b-gone)
		# The lanes of the port are narrow.
		var side: float=clampf(one.side,-.8,.8) if p.z>190 else one.side
		if edge>0:p=on_ground(one,p+step.cross(Vector3.UP).normalized()*side*minf(1,edge/5.0))
		elif (where if gone>way.b else stops[k-1][1]).has("out"):p=on_ground(one,p)
		elif edge>-3.5 and p.z<150 and not one.has("high"):
			# On the threshold the way runs straight from the floor to the street, the ground between them bends.
			var land: float=city.ground(p.x,p.z)
			p.y=clampf(p.y,land,land+.55)
		return {"p":p,"yaw":atan2(-step.x,-step.z),"walks":true,"lies":false,"b":0 if edge>-3.5 and way.b>0 else (where.b if where.has("b") and (gone>way.b or way.b==0) else stops[k-1][1].get("b",0))}
	if where.has("beat"):
		var at := on_beat(where,gone-way.long)
		var step: Vector3=at[1]
		return {"p":on_ground(one,at[0]+step.cross(Vector3.UP).normalized()*one.side),"yaw":atan2(-step.x,-step.z),"walks":true,"lies":false,"b":0}
	if where.has("gone"):return {}
	if where.has("out"):return {"p":where.out,"yaw":where.yaw,"walks":false,"lies":false,"b":0,"works":where.get("works",false)}
	if not where.spot:return {}
	var node: Node3D=home_of(where.b).node
	var spot: Array=where.spot
	return {"p":node.to_global(Vector3(spot[1],spot[2],spot[3])),"yaw":node.global_rotation.y+deg_to_rad(spot[4]),"walks":false,"lies":spot[0]=="bed","b":where.b,"works":spot[0]!="rest" and where.b==one.job}

## Feet on the slope. The walls, the port stairs and the piers have floors of their own.
func on_ground(one: Dictionary,p: Vector3) -> Vector3:
	if one.has("high") or p.z>274 or p.z>150 and p.z<193.6 and absf(p.x)>city.STAIR_END-2 and absf(p.x)<city.STAIR+3:return p
	p.y=city.ground(p.x,p.z)+.08
	return p

# --- bodies ---------------------------------------------------------------------------------
func wanted(at: Dictionary,eye: Vector3) -> bool:
	if at.is_empty():return false
	var d: float=at.p.distance_to(eye)
	if at.b==0:return d<reach
	var home := home_of(at.b)
	return home.things!=null and home.next==0 and city.houses.gap(home,eye)<INDOORS

func look_of(one: Dictionary) -> Dictionary:
	var dice := RandomNumberGenerator.new()
	dice.seed=one.home*977+one.nth*31+7
	var style: Dictionary=DATA.data.looks.get(one.role,DATA.data.looks["Горожанин"])
	if style.has("model"):
		var ready := {"model":style.model}
		for hand in ["right","left","shield"]:
			if style.has(hand):ready[hand]=style[hand]
		return ready
	var female: bool=(one.female or style.has("female")) and not style.has("male")
	one.female=female
	var pick := func(list: Array): return list[dice.randi()%list.size()]
	var old: bool=style.has("old") or dice.randf()<.18
	var tall := dice.randf_range(.94,1.04)*(.86 if style.has("small") else 1.0)
	var wide := tall*dice.randf_range(.95,1.06)*(1.09 if style.has("big") else 1.0)
	var parts: Array=["Body","Hair"]
	if style.has("any"):
		var worn: String=pick.call(style.wear+["",""])
		if worn:parts.append(worn)
	else:parts.append_array(style.wear)
	if not female and not style.has("small"):
		var beard: String=pick.call(["","Beard","Beard","BeardLong" if old else ""])
		if beard:parts.append(beard)
	var colors := {Slot.CLOTH:Color(pick.call(style.shirt)),Slot.CLOTH2:Color(pick.call(style.second)),Slot.ACCENT:Color("4a3a2c"),
		Slot.SKIN:Color(pick.call(["b39178","a3826a","c0a088","8f7059","9d8470"])),Slot.HAIR:Color("9a948a") if old else Color(pick.call(["33251d","241b18","4c3328","5e4630","6e5236"]))}
	var look := {"model":"heroine" if female else "hero","scale":Vector3(wide,tall,wide),"show":parts,"colors":colors}
	for hand in ["right","left"]:
		if style.has(hand):look[hand]=style[hand]
	return look

func appear(id: int) -> void:
	var one := folk[id]
	if not one.has("look"):one.look=look_of(one)
	var host := Node3D.new()
	host.name="Townsman%d"%id
	host.set_meta(&"look",one.look)
	add_child(host)
	var visual := CreatureVisual.new()
	visual.name=CreatureVisual.NODE_NAME
	host.add_child(visual)
	# Standing people cannot be walked through, passers-by give way.
	var body := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius=.28
	capsule.height=1.7
	shape.shape=capsule
	shape.position.y=.85
	shape.disabled=true
	body.add_child(shape)
	host.add_child(body)
	shown[id]={"host":host,"visual":visual,"shape":shape,"strike":randf()*3,"fresh":true}

func _process(delta: float) -> void:
	hour=fposmod(hour+delta/HOUR,24.0)
	tick(delta)

func tick(delta: float,all: bool=false) -> void:
	var eye: Node3D=viewer if is_instance_valid(viewer) else get_viewport().get_camera_3d()
	if not eye or folk.is_empty():return
	var p := eye.global_position+(Vector3.UP*1.6 if eye==viewer else Vector3.ZERO)
	budget=ROUTES_PER_FRAME if not all else 1000000
	for i in SCAN if not all else folk.size():
		next=(next+1)%folk.size()
		if shown.has(next) or shown.size()>=MOST:continue
		if wanted(state(folk[next]),p):appear(next)
	reach=clampf(reach+(delta*8 if shown.size()<MOST-8 else -delta*20),25,SEE)
	for id: int in shown.keys():
		var at := state(folk[id])
		if at and id==held:
			var host: Node3D=shown[id].host
			lag[id]=host.position-at.p
			if not at.lies:host.basis=Basis(Vector3.UP,lerp_angle(host.basis.get_euler().y,atan2(host.position.x-p.x,host.position.z-p.z),minf(1,delta*6)))
			continue
		if at and lag.has(id):
			lag[id]=lag[id].move_toward(Vector3.ZERO,delta*3.5)
			at.p+=lag[id]
			if lag[id]==Vector3.ZERO:lag.erase(id)
		if at.is_empty() or not (wanted(at,p) or (at.b==0 and at.p.distance_to(p)<reach+8)):
			shown[id].host.queue_free()
			shown.erase(id)
			lag.erase(id)
			continue
		move(folk[id],shown[id],at,p,delta)

func move(one: Dictionary,body: Dictionary,at: Dictionary,eye: Vector3,delta: float) -> void:
	var host: Node3D=body.host
	var jump: bool=body.fresh or host.position.distance_to(at.p)>3.0
	body.fresh=false
	host.position=at.p
	body.shape.disabled=at.walks or at.lies
	if at.lies:
		# On the back, head on the pillow.
		var bed := Basis(Vector3.UP,at.yaw)
		host.basis=bed*Basis(Vector3.LEFT,Vector3.FORWARD,Vector3.DOWN)
		host.position+=bed.z*.86
		return
	var yaw: float=at.yaw
	var to := eye-at.p as Vector3
	if not at.walks and not at.get("works",false) and Vector2(to.x,to.z).length()<2.6 and absf(to.y)<2.5:yaw=atan2(-to.x,-to.z)
	host.basis=Basis(Vector3.UP,yaw if jump else lerp_angle(host.basis.get_euler().y,yaw,minf(1,delta*6)))
	body.strike-=delta
	if at.get("works",false) and body.strike<0 and DATA.data.looks.get(one.role,{}).has("strike"):
		body.strike=randf_range(1.6,3.4)
		body.visual.play_action(&"slam",Vector3.INF)

## Who can be spoken to: the closest one awake, -1 when nobody is near.
func neighbour(p: Vector3,limit: float=2.6) -> int:
	var best := -1
	for id: int in shown:
		var d: float=shown[id].host.position.distance_to(p)
		if d<limit and shown[id].host.visible and not state(folk[id]).get("lies",false):
			limit=d
			best=id
	return best

## Who stands closest, for the caption on the screen.
func nearest(p: Vector3,limit: float=3.0) -> String:
	var best := ""
	for id: int in shown:
		var d: float=shown[id].host.position.distance_to(p)
		if d<limit:
			limit=d
			var one := folk[id]
			best=caption(one)
	return best

## A whole day, half an hour at a time: is everybody somewhere sensible? Returns the number of faults.
func check() -> int:
	var faults := 0
	budget=1000000000
	var longest := 0.0
	for one in folk:
		for k in one.stops.size():
			var way := route(one,k)
			var free: float=fposmod(one.stops[(k+1)%one.stops.size()][0]-one.stops[k][0],24.0)*HOUR*SPEED
			longest=maxf(longest,way.long)
			if way.long>free and one.stops.size()>1:
				faults+=1
				if faults<9:print("late: ",one.role," of ",one.home," stop ",one.stops[k][0]," way ",way.long," time ",free)
	var names := {}
	for one in folk:
		if names.has(full_name(one)):
			faults+=1
			print("name twice: ",full_name(one))
		names[full_name(one)]=true
		# Those who sleep on board have the end of a pier instead of a bed.
		if one.has("guest") and one.stops.any(func(stop): return stop[1].has("gone")):continue
		if one.bed==null or not one.stops.any(func(stop): return is_bed(one,stop[1])):
			faults+=1
			print("never sleeps: ",full_name(one),", ",one.role," of ",one.home)
	for step in 48:
		hour=step*.5
		var walks := 0
		var works := 0
		var rests := 0
		var sleeps := 0
		var unseen := 0
		var cells := {}
		var port: Array[Vector3]=[]
		for one in folk:
			var at := state(one)
			if at.is_empty():
				unseen+=1
				continue
			if at.walks:walks+=1
			elif at.lies:sleeps+=1
			elif at.get("works",false):works+=1
			else:rests+=1
			if not at.p.is_finite():faults+=1
			if at.b==0 and at.p.z>187:port.append(at.p)
			var ground: float=city.ground(at.p.x,at.p.z) if at.p.z<150 or at.p.z>198 else at.p.y
			if at.b==0 and absf(at.p.y-ground)>.7 and not one.has("high"):
				faults+=1
				if faults<14:print("height: ",one.role," of ",one.home," at ",at.p," ground ",ground," hour ",hour)
			if not at.walks:
				var cell := Vector3i((at.p*4).round())
				if cells.has(cell):
					faults+=1
					if faults<30:print("together: ",one.role," of ",one.home," and ",cells[cell]," at ",hour," ",at.p," indoors ",at.b)
				cells[cell]="%s of %d"%[one.role,one.home]
		var crowd := 0
		for p in port:crowd=maxi(crowd,port.reduce(func(sum,q): return sum+int(p.distance_to(q)<SEE),0))
		if step%2==0:print("VALROCHE %02d:00  walk %d  work %d  rest %d  sleep %d  out of sight %d  port %d, at once %d"%[step/2,walks,works,rests,sleeps,unseen,port.size(),crowd])
		if port.size()<{11.0:35,20.0:25,2.0:8}.get(hour,1):
			faults+=1
			print("empty harbour at ",hour,": ",port.size())
	for number in [4,28,90]:print("VALROCHE house %d: "%number,", ".join(folk.filter(func(k): return k.home==number).map(caption)))
	print("VALROCHE people ",folk.size()," longest way %.0f m"%longest)
	return faults
