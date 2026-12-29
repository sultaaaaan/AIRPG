extends Node3D
## Trees, bushes and small gardens inside the walls, models from tools/castle/city_yard.py.
## Comes last: takes the ground that streets, rocks and yards have left.
const SECTOR := 60.0
## Radius of trunk room, of collision (0 for none), metres from which the part is not drawn, casts a shadow.
const KINDS := {"tree_oak":[2.6,.5,0.0,true],"tree_lime":[1.3,.3,0.0,true],"tree_poplar":[.9,.27,0.0,true],"tree_apple":[1.3,.2,320.0,true],
	"tree_willow":[2.0,.4,0.0,true],"tree_dying":[1.2,.32,0.0,true],"tree_a":[1.4,.3,0.0,true],"bush_a":[.75,0.0,130.0,false],"bush_b":[.8,0.0,130.0,false],
	"hedge":[1.2,0.0,150.0,false],"garden_bed":[1.75,0.0,150.0,false]}
## What grows along the streets of a district. Repeated names are planted more often.
const ALLEYS := {"Венец":["tree_lime","tree_lime","tree_poplar"],"Кузнечный край":["tree_dying","tree_lime","tree_a"],
	"Лесные дворы":["tree_a","tree_lime","tree_oak","tree_apple"],"Под сводами":["tree_apple","tree_dying","tree_lime","tree_willow"]}
var city: Node3D
var rng := RandomNumberGenerator.new()
var groups := {}
var planted := {}

func build() -> void:
	rng.seed=713
	landmarks()
	alleys()
	yards()
	thickets()
	for key: String in groups:
		var part := key.get_slice("|",0)
		city.town_wall.scatter(part,groups[key],KINDS[part][2],KINDS[part][3])
	if "valroche-green" in OS.get_cmdline_user_args():print("VALROCHE green ",planted)

func at_polar(r: float,a: float) -> Vector3:
	var p: Vector3=city.polar(r,a)
	return Vector3(p.x,city.ground(p.x,p.z),p.z)

## Puts a part where there is room. Turn NAN means any.
func plant(part: String,p: Vector3,turn: float=NAN,room: float=-1.0) -> bool:
	var r: float=KINDS[part][0]
	if p.z>146 or not city.vacant(p,r if room<0 else room):return false
	var low := part in ["garden_bed","hedge"]
	if low:
		if city.streets.among_graves(p):return false
		if maxf(absf(city.ground(p.x+1.5,p.z)-city.ground(p.x-1.5,p.z)),absf(city.ground(p.x,p.z+1.5)-city.ground(p.x,p.z-1.5)))>.75:return false
	city.take(p,r)
	p.y=city.ground(p.x,p.z)
	var size := rng.randf_range(.8,1.2) if part!="garden_bed" else 1.0
	var basis := Basis(Vector3.UP,rng.randf()*TAU if is_nan(turn) else turn).scaled(Vector3(size,size*rng.randf_range(.92,1.12),size))
	if low:
		# Beds and hedges lie as the ground falls.
		var a: Vector3=basis.x.normalized()
		var b: Vector3=basis.z.normalized()
		var rise: float=(city.ground(p.x+a.x*1.2,p.z+a.z*1.2)-city.ground(p.x-a.x*1.2,p.z-a.z*1.2))/2.4
		var tip: float=(city.ground(p.x+b.x*1.2,p.z+b.z*1.2)-city.ground(p.x-b.x*1.2,p.z-b.z*1.2))/2.4 if part=="garden_bed" else 0.0
		a=(a+Vector3.UP*rise).normalized()
		var n := (b+Vector3.UP*tip).cross(a).normalized()
		basis=Basis(a,n,a.cross(n))*Basis.from_scale(basis.get_scale())
	var key := "%s|%d|%d"%[part,floori(p.x/SECTOR),floori(p.z/SECTOR)]
	if not groups.has(key):groups[key]=[]
	groups[key].append(Transform3D(basis,p))
	planted[part]=planted.get(part,0)+1
	var solid: float=KINDS[part][1]
	if solid>0:city.block(p-Vector3.UP*.5,Vector3.RIGHT*solid*size,Vector3.BACK*solid*size,4.5)
	return true

func district(p: Vector3) -> String:
	var best := INF
	var name := "Под сводами"
	for b: Dictionary in city.data.buildings:
		var d := Vector2((b.x-750)*city.unit-p.x,(b.y-565)*city.unit-p.z).length_squared()
		if d<best and ALLEYS.has(b.area):
			best=d
			name=b.area
	return name

## Old trees people know a street by, on the widest free places.
func landmarks() -> void:
	var kept: Array[Vector3]=[]
	for i in 5000:
		var p := at_polar(rng.randf_range(130,480),rng.randf()*TAU)
		if kept.any(func(k: Vector3) -> bool: return k.distance_to(p)<46) or not city.vacant(p,3.6):continue
		if plant("tree_oak" if rng.randf()<.62 else "tree_willow",p,NAN,3.6):
			kept.append(p)
			for k in 3:plant(["bush_a","bush_b"][k%2],p+Vector3(2.6,0,0).rotated(Vector3.UP,rng.randf()*TAU))

## Rows along the streets with gaps, a trunk every nine to fifteen metres.
func alleys() -> void:
	for i in city.data.roads.size():
		if float(i) in city.data.stair_roads or float(i) in city.data.quay_roads:continue
		var road: Array=city.data.roads[i]
		var left := 4.0
		for k in range(1,road[0].size()):
			var a: Vector3=city.at(road[0][k-1])
			var b: Vector3=city.at(road[0][k])
			var along: Vector3=city.flat(b-a)
			var side := along.normalized().cross(Vector3.UP)
			left-=along.length()
			while left<0:
				var p := b+along.normalized()*left
				left+=rng.randf_range(4.5,8.0)
				var kinds: Array=ALLEYS[district(p)]
				var part: String=kinds[rng.randi()%kinds.size()]
				var away: float=road[1]*city.unit*.5+KINDS[part][0]+rng.randf_range(.2,1.3)
				plant(part,p+side*away*(1 if rng.randf()<.5 else -1))

## Behind and beside the houses: apples in small groups, beds with a hedge, bushes in the corners.
func yards() -> void:
	for b: Dictionary in city.data.buildings:
		if not b.floors or b.y>1000:continue
		var middle: Vector3=city.at([b.x,b.y])
		var out: Vector3=city.flat(city.at(b.entry)-middle).normalized()
		var side := out.cross(Vector3.UP)
		var deep: float=city.flat(city.at(b.entry)-middle).length()
		var garden: bool=b.people>0 and rng.randf()<.6
		var apples := rng.randi_range(1,3)
		for n in 26:
			var p := middle-out*(deep+rng.randf_range(1.6,9.0))+side*rng.randf_range(-11,11)
			if garden and plant("garden_bed",p,atan2(out.x,out.z)):
				garden=false
				plant("hedge",p-out*2.7,atan2(out.x,out.z))
				plant("hedge",p-out*2.7+side*2.5,atan2(out.x,out.z))
			elif apples and plant("tree_apple",p):apples-=1
			elif n%4==0:plant(["bush_a","bush_b"][n/4%2],p)

## What nobody planted: bushes under the walls, saplings and thorn on the slopes between the rings.
func thickets() -> void:
	for i in 520:
		var near_wall := i%3==0
		var p := at_polar(rng.randf_range(502,513) if near_wall else rng.randf_range(120,500),rng.randf()*TAU)
		if not city.vacant(p,1.0):continue
		if not near_wall and rng.randf()<.22:plant(["tree_a","tree_dying","tree_poplar"][rng.randi()%3],p)
		for k in rng.randi_range(1,4):
			plant("bush_a" if rng.randf()<.55 else "bush_b",p+Vector3(rng.randf_range(0,1.9),0,0).rotated(Vector3.UP,rng.randf()*TAU))
