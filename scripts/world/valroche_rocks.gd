extends Node3D
## Broken rock of the port cliff: crags, scree, sea stones, roots and trees from tools/castle/city_cliff.py.
## Stands along the face built by cliff() of valroche_map.gd, which leaves its foot, rim and ledges in shore and ledges.
var city: Node3D
var rng := RandomNumberGenerator.new()
## Part and stretch of the shore: transforms. A stretch is one drawing.
var stands := {}

func put(part: String,p: Vector3,out: Vector3,size: float=1.0,turn: float=0.0) -> void:
	var key := "%s|%d"%[part,floori(p.x/75)]
	if not stands.has(key):stands[key]=[]
	stands[key].append(Transform3D(Basis(Vector3.UP.cross(out),Vector3.UP,out).rotated(Vector3.UP,turn).scaled(Vector3.ONE*size),p))

## Not beside the lift, on the port stairs or on anything that already stands.
func clear(p: Vector3,r: float) -> bool:
	if p.z>140 and p.z<192:
		if absf(p.x)<5.5+r:return false
		if absf(absf(p.x)-99.7)<4.6+r:return false
		if absf(p.x)>72-r and absf(p.x)<100 and p.z>174-r:return false
	return city.vacant(p,r)

func foot() -> void:
	var next := 0.0
	var walked := 0.0
	var last: Vector3=city.shore[0][0]
	for spot: Array in city.shore:
		var p: Vector3=spot[0]
		var out: Vector3=spot[1]
		walked+=minf(6,last.distance_to(p))
		last=p
		if walked<next:continue
		var dry := p.y>1
		var pick := rng.randf()
		var size := rng.randf_range(.75,1.12) if dry else rng.randf_range(.95,1.4)
		if pick<.38 and clear(p,4.2*size):
			var part: String=["cliff_crag_a","cliff_crag_b","cliff_crag_b","cliff_crag_c"][rng.randi()%4]
			if part!="cliff_crag_b":size=minf(size,1.1)
			var q := p-out*1.2*size
			put(part,q-Vector3.UP*(.2 if dry else 2.0),out,size,rng.randf_range(-.35,.35))
			city.block(q-Vector3.UP,Vector3.UP.cross(out)*5*size,out*2.6*size,5)
			for side in [-1,0,1]:city.take(q+Vector3.UP.cross(out)*side*4*size+out*size,3.2*size)
			walked=0
			next=rng.randf_range(9,17)
		elif pick<.68 and clear(p+out*1.2,3.2*size):
			put("cliff_scree",p-Vector3.UP*(.05 if dry else 1.3),out,size,rng.randf_range(-.3,.3))
			city.block(p-Vector3.UP,Vector3.UP.cross(out)*3*size,out*1.5*size,2.1)
			city.take(p+out*size,3.6*size)
			walked=0
			next=rng.randf_range(5,12)
		elif clear(p+out*1.6,2.0*size):
			var part := "cliff_slabs" if pick>.86 else "cliff_boulders"
			var q := p+out*rng.randf_range(.8,2.6)
			put(part,q-Vector3.UP*(.1 if dry else .8),out,size*rng.randf_range(.6,1.1),rng.randf()*TAU)
			city.block(q-Vector3.UP,Vector3.RIGHT*size,Vector3.BACK*size,2.4)
			city.take(q,2.2*size)
			walked=0
			next=rng.randf_range(2,7)

## Reefs before the open shore and stones washed up against both ends of the quay.
func sea() -> void:
	var far: Array=city.shore.filter(func(s):return s[0].y<1 and absf(s[0].x)>216)
	for i in 46:
		var spot: Array=far[rng.randi()%far.size()]
		var p: Vector3=spot[0]+spot[1]*(2+16*pow(rng.randf(),1.6))+Vector3(rng.randf_range(-4,4),0,0)
		if absf(p.x)<217 or not city.vacant(p,3):continue
		city.take(p,4)
		put("cliff_reef",p-Vector3.UP*rng.randf_range(0,.7),spot[1],rng.randf_range(.6,1.5),rng.randf()*TAU)
	for i in 9:
		var spot: Array=far[int((i+rng.randf()*.7)*far.size()/9)]
		var p: Vector3=spot[0]+spot[1]*rng.randf_range(11,26)
		if absf(p.x)<226:continue
		put("cliff_stack",p-Vector3.UP*rng.randf_range(0,3),spot[1],rng.randf_range(.8,1.35),rng.randf()*TAU)
	for side in [-1,1]:
		var z := 188.0
		while z<272:
			var part: String=["cliff_reef","cliff_reef","cliff_boulders","cliff_scree"][rng.randi()%4]
			put(part,Vector3(side*(212.0+rng.randf_range(.3,3.5)),-.6,z),Vector3.RIGHT*side,rng.randf_range(.7,1.25),rng.randf_range(-.4,.4))
			z+=rng.randf_range(4,11)

func growth() -> void:
	# Ledges: grass is there already, now stunted trees, roots and shelves.
	var used: Array[Vector3]=[]
	for i in 900:
		if city.ledges.is_empty():break
		var spot: Array=city.ledges[rng.randi()%city.ledges.size()]
		var p: Vector3=spot[0]
		if absf(p.x)<7 or absf(absf(p.x)-99.7)<7 or used.any(func(o):return o.distance_to(p)<4.5):continue
		used.append(p)
		var pick := rng.randf()
		if pick<.13 and p.y>10 and p.y<19:put("cliff_snag",p,spot[1],rng.randf_range(.6,1.05),rng.randf_range(-.5,.5))
		elif pick<.30:put("fir",p,spot[1],rng.randf_range(.16,.36),rng.randf()*TAU)
		elif pick<.42:put("cliff_thorn",p,spot[1],rng.randf_range(.6,1.1),rng.randf()*TAU)
		elif pick<.62:put("cliff_ivy",p+spot[1]*.35,spot[1],rng.randf_range(.45,.8))
		elif pick<.80 and p.y>9:put("cliff_ledge",p,spot[1],rng.randf_range(.6,1.0),rng.randf_range(-.2,.2))
		else:put("cliff_boulders",p-spot[1]*.3,spot[1],rng.randf_range(.25,.5),rng.randf()*TAU)
	# Rim: torn turf, hanging vines and trees that will go next.
	var walked := 0.0
	var next := 0.0
	var last: Vector3=city.shore[0][2]
	for spot: Array in city.shore:
		var p: Vector3=spot[2]
		walked+=minf(6,last.distance_to(p))
		last=p
		if walked<next or absf(p.x)<6.5 or absf(absf(p.x)-99.7)<7:continue
		walked=0
		next=rng.randf_range(2.5,8.5)
		var pick := rng.randf()
		if pick<.42:put("cliff_roots",p+spot[1]*.18-Vector3.UP*.15,spot[1],rng.randf_range(.8,1.35))
		elif pick<.74:put("cliff_ivy",p+spot[1]*.35,spot[1],rng.randf_range(.75,1.3))
		else:
			var q: Vector3=p-spot[1]*rng.randf_range(1.0,2.2)
			if q.y<21 or not city.vacant(q,2.6):continue
			city.take(q,2)
			var tree: String=["cliff_thorn","fir","tree_b","cliff_thorn"][rng.randi()%4]
			put(tree,q-Vector3.UP*.3,spot[1],rng.randf_range(.45,.85)*(2.0 if tree=="cliff_thorn" else 1.0),rng.randf()*TAU)

func build() -> void:
	rng.seed=417
	foot()
	sea()
	growth()
	for key: String in stands:city.town_wall.scatter(key.get_slice("|",0),stands[key])
	if "valroche-rocks" in OS.get_cmdline_user_args():
		var count := {}
		for key: String in stands:count[key.get_slice("|",0)]=count.get(key.get_slice("|",0),0)+stands[key].size()
		print("VALROCHE rocks ",count)
