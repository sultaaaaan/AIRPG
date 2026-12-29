extends Node3D
## Broken rock of the port cliff: crags, scree, sea stones, roots and trees from tools/castle/city_cliff.py.
## Stands along the face built by cliff() of valroche_map.gd, which leaves its foot, rim and ledges in shore and ledges.
## In the port people have settled on the rock: sheds and caves at its foot, galleries on its face, courts of shanties before it.
var city: Node3D
var rng := RandomNumberGenerator.new()
## Part and stretch of the shore: transforms. A stretch is one drawing.
var stands := {}
## The face as it is seen, to find where the stone begins.
var rock := TriangleMesh.new()
## Places on the face taken by galleries and the like: [middle, radius]. Stones and trees keep away.
var hung := []
## Boxes that stop the hero, for each model: [x, z, half width, half depth, height].
const SOLID := {
	"shed":[[-2.5,-.2,.15,3.0,3],[2.5,-.8,.15,2.3,3],[-1.6,.9,.75,1.1,1.1],[1.55,.6,.75,.55,1.5],[.2,2.75,.14,.14,2.4],[2.5,2.75,.14,.14,2.4],[0,-1.4,2.5,1.4,3]],
	"hut":[[0,0,2.4,3.0,4],[1.2,3.4,.85,.2,.5],[2.75,2.4,.36,.36,1]],
	"cave":[[-2.0,-.9,.65,1.9,4],[2.0,-.9,.65,1.9,4],[0,-1.2,1.5,1.4,4],[-.5,.5,.85,.4,1.2],[.85,.5,.35,.35,.7],[2.05,1.9,.6,.55,2.5],[-2.1,1.65,.36,.36,1]],
	"crypt":[[0,-1,3.6,2.1,5],[0,1.55,2.2,.45,.4]],
	"arch":[[-3.3,-.3,.87,2.85,8],[1.5,-.3,.87,2.85,7],[4.0,1.5,1.3,1.2,.5]],
	"gutter":[[.4,3.6,1.1,.55,.7],[-.6,1.6,.7,.9,2]],
	"hulk":[[0,.5,2.3,3.2,3],[0,-3.2,1.5,.7,2.5],[-1.4,4.15,.5,.2,.5]],
	"shanty":[[0,0,2.3,2.0,6],[2.85,-.2,.4,1.4,2],[-2.65,1.2,.33,.33,.9]],
	"ribs":[[0,0,5.4,1.3,3],[0,0,4.4,2.3,1.2],[-2.1,3.0,1.5,.35,.3],[2.7,2.7,.35,.35,.7],[.8,2.9,.35,.3,2]],
	"netpoles":[[0,0,4.3,.3,3],[1.2,.8,.75,.5,.4],[2.6,.7,.35,.35,.5],[-2.4,.6,.3,.3,.4],[-4.2,0,.15,1.2,1],[0,0,.15,1.2,1],[4.2,0,.15,1.2,1]]}
## What stands about in the courts, from city_street.py: half width, half depth, height, how far it is seen.
const GEAR := {"barrels":[1.3,.5,1.0,190],"crates":[1.05,.5,1.3,190],"covered":[1.8,.95,1.1,230],"sacks":[.95,.45,.7,170],"firewood":[1.45,.42,1.4,230],
	"chopping":[.6,.5,.5,150],"timber":[1.8,.9,.9,230],"cart":[1.45,.75,1.0,210],"washing":[2.0,.4,1.9,230],"boat":[1.9,1.0,.9,240],"nets":[1.6,.5,2.1,230],
	"fishrack":[1.5,.45,2.1,230],"baskets":[.8,.5,.5,150],"ropes":[.95,.7,.4,150],"anchor":[1.2,.6,.7,190],"dung":[1.2,1.0,.7,170],"bench":[1.0,.3,.5,150],
	"wattle":[1.3,.18,1.1,230],"palings":[1.3,.18,1.3,230],"puddle":[0,0,0,150],"mud":[0,0,0,190],"litter":[0,0,0,110],"weeds":[0,0,0,130]}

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

# --- people on the rock ------------------------------------------------------------

func read_face() -> void:
	var arrays: Array=city.surface.commit_to_arrays()
	var points: PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var kinds: PackedVector2Array=arrays[Mesh.ARRAY_TEX_UV2]
	var stone: int=city.kinds["rock"]
	var near := PackedVector3Array()
	for i in range(0,points.size(),3):
		var p := points[i]
		if p.z>140 and p.z<205 and absf(p.x)<225 and int(kinds[i].x)==stone:near.append_array(PackedVector3Array([p,points[i+1],points[i+2]]))
	rock.create_from_faces(near)

## Outward direction of the cliff at x.
func outward(x: float) -> Vector3:
	var best: Array=city.shore[0]
	for spot: Array in city.shore:
		if absf(spot[0].x-x)<absf(best[0].x-x):best=spot
	return best[1]

## Lays a model of this width against the stone between two heights. Looks around x for the evenest place.
## Returns [point, outward, unevenness in metres], or nothing when the stone is too broken for BACK of the models.
func lean(x: float,wide: float,low: float,high: float,play: float,most: float=4.6) -> Array:
	var best := []
	for i in int(play*2)+1:
		var middle := x+(i-int(play))*1.0
		var out := outward(middle)
		var u := Vector3.UP.cross(out)
		var origin := Vector3(middle,0,215)
		var deep := PackedFloat32Array()
		for a in 7:
			for b in 5:
				var from := origin+u*wide*(a/3.0-1)+Vector3.UP*lerpf(low,high,b/4.0)
				var hit := rock.intersect_ray(from,-out)
				deep.append(from.distance_to(hit.position) if hit else 99.0)
		deep.sort()
		# A few narrow clefts do no harm, the timber spans them.
		var uneven := deep[30]-deep[0]
		if best.is_empty() or uneven<best[2]:best=[origin-out*deep[0],out,uneven]
	if best.is_empty() or best[2]>most:return []
	return best

func solid(part: String,p: Vector3,out: Vector3) -> void:
	var u := Vector3.UP.cross(out)
	for box: Array in SOLID.get(part,[]):city.block(p+u*box[0]+out*box[1]-Vector3.UP*.4,u*box[2],out*box[3],box[4]+.4)

func light(p: Vector3,out: Vector3,power: float=1.2,reach: float=8.0) -> void:
	var node: Node3D=city.town_wall.place("cliff_lantern",p,out)
	for mesh: MeshInstance3D in node.find_children("*","MeshInstance3D",true,false):mesh.visibility_range_end=170
	city.town_wall.fires.append_array(node.find_children("Flame*","MeshInstance3D",true,false))
	glow(node,Vector3(0,-.35,.6),power,reach)

func glow(node: Node3D,at: Vector3,power: float,reach: float) -> void:
	var lamp := OmniLight3D.new()
	lamp.light_color=Color(1.0,.62,.28)
	lamp.light_energy=power
	lamp.omni_range=reach
	lamp.position=at
	lamp.distance_fade_enabled=true
	lamp.distance_fade_begin=70
	lamp.distance_fade_length=25
	node.add_child(lamp)
	city.town_wall.fires.append(lamp)

## At the foot of the rock, back to the stone.
func against(part: String,x: float,wide: float,high: float,lit: bool=false) -> void:
	var spot := lean(x,wide,3.3,3+high,3.0)
	if spot.is_empty() or not clear(spot[0]+spot[1]*1.5,wide*.8):return
	var out: Vector3=spot[1]
	var u := Vector3.UP.cross(out)
	var p: Vector3=spot[0]-out*.12
	p.y=3
	if part=="crypt":
		var node: Node3D=city.town_wall.place("cliff_crypt",p,out)
		city.town_wall.fires.append_array(node.find_children("Flame*","MeshInstance3D",true,false))
		glow(node,Vector3(0,1.1,2.3),1.3,7)
	else:put("cliff_"+part,p,out)
	solid(part,p,out)
	for i in range(-2,3):
		for k in [-1.5,.8,2.9]:city.take(p+u*i*wide*.45+out*k,wide*.3+.5)
	hung.append([p+Vector3.UP*high*.6,wide+1.5])
	if lit:light(p+{"cave":Vector3.UP*2.5+u*-1.32+out*1.5,"hut":Vector3.UP*2.1+u*.35+out*3.15,"shed":Vector3.UP*2.1+u*.2+out*3.0}[part],out)

## On the face, y is the floor of a gallery or the beam of a hoist.
func upon(part: String,x: float,y: float,wide: float,low: float,high: float,play: float=2.0,lit: bool=false) -> Array:
	var spot := lean(x,wide,y+low,y+high,play)
	if spot.is_empty():return []
	var p: Vector3=spot[0]+Vector3.UP*y
	var out: Vector3=spot[1]
	if hung.any(func(h): return h[0].distance_to(p)<h[1]*.6+wide*.6):return []
	put("cliff_"+part,p,out)
	hung.append([p,wide+2.0])
	if lit:light(p+Vector3.UP.cross(out)*(-1.1 if part=="cabin" else -3.5)+Vector3.UP*2.05+out*(1.42 if part=="cabin" else 1.95),out,1.0,7)
	return [p,out]

## Rope bridge from the right end of one gallery to the left end of the next.
func across(a: Array,b: Array) -> void:
	if a.is_empty() or b.is_empty():return
	var from: Vector3=a[0]+Vector3.UP.cross(a[1])*a[2]+a[1]*1.2
	var to: Vector3=b[0]-Vector3.UP.cross(b[1])*b[2]+b[1]*1.2
	var way := to-from
	if way.length()>17 or way.length()<5 or absf(way.y)>2.5:return
	for i in range(1,8):
		var p := from+way*i/8.0-Vector3.UP
		var hit := rock.intersect_ray(p+a[1]*20,-a[1])
		if hit and hit.position.distance_to(p+a[1]*20)<20.6:return
	var side := way.cross(Vector3.UP).normalized()
	var key := "cliff_bridge|%d"%floori(from.x/75)
	if not stands.has(key):stands[key]=[]
	stands[key].append(Transform3D(Basis(way*.1,Vector3.UP,side),(from+to)*.5))
	hung.append([(from+to)*.5,way.length()*.5+1])

func gear(part: String,p: Vector3,yaw: float) -> bool:
	var size: Array=GEAR[part]
	var flat: bool=size[2]==0
	if not flat and not clear(p,maxf(size[0]*.75,size[1])):return false
	var out := Basis(Vector3.UP,yaw).z
	put("street_"+part,Vector3(p.x,3.02 if flat else 3.0,p.z),out)
	if flat:return true
	var u := Vector3.UP.cross(out)
	city.block(Vector3(p.x,2.6,p.z),u*size[0]*.92,out*size[1]*.92,size[2]+.4)
	for i in [-1,0,1]:city.take(p+u*i*size[0]*.66,maxf(size[0]*.36,size[1])+.1)
	return true

## A dwelling or a big thing in the open.
func stand(part: String,p: Vector3,face: Vector3,wide: float,deep: float) -> bool:
	p.y=3
	var out := Vector3(face.x,0,face.z).normalized().rotated(Vector3.UP,rng.randf_range(-.22,.22))
	var u := Vector3.UP.cross(out)
	var circles := []
	var r := minf(wide,deep)
	for i in 3:circles.append(p+(u*(wide-r) if wide>deep else out*(deep-r))*(i-1))
	for q in circles:
		if not clear(q,r) or not rock_free(q,r):return false
	put("cliff_"+part,p,out)
	solid(part,p,out)
	for q in circles:city.take(q,r+.3)
	if part in ["hulk","shanty"] and rng.randf()<.5:light(p+(Vector3.UP*2.05+u*.0+out*3.85 if part=="hulk" else Vector3.UP*2.2+u*.35+out*2.12),out,1.0,7)
	return true

## Does the stone stay behind this circle?
func rock_free(p: Vector3,r: float) -> bool:
	for a in [-1,0,1]:
		for y in [3.6,6.0]:
			var from := Vector3(p.x+a*r,y,215)
			var hit := rock.intersect_ray(from,Vector3.FORWARD)
			if hit and hit.position.z>p.z-r:return false
	return true

## Dwellings round a common yard with a fire in it, doors to the fire.
func court(x: float,z: float,homes: Array,things: Array,turn: float) -> void:
	var middle := Vector3(x,3,z)
	for i in homes.size():
		var part: String=homes[i]
		var size: Vector2={"shanty":Vector2(3.0,2.8),"hulk":Vector2(2.6,4.4),"ribs":Vector2(5.8,3.1),"netpoles":Vector2(4.6,1.4)}[part]
		for attempt in 24:
			var a := turn+TAU*i/homes.size()+rng.randf_range(-.3,.3)*(1+attempt*.12)
			var p := middle+Vector3(sin(a)*1.25,0,cos(a)*.95)*(4.6+size.y+rng.randf_range(0,1.5)+attempt*.12)
			if stand(part,p,middle-p,size.x,size.y):break
	if clear(middle,1):
		var node: Node3D=city.town_wall.place("street_brazier",middle,Vector3.BACK.rotated(Vector3.UP,rng.randf()*TAU))
		city.town_wall.fires.append_array(node.find_children("Flame*","MeshInstance3D",true,false))
		glow(node,Vector3(0,1.5,0),1.7,9)
		city.block(middle-Vector3.UP*.4,Vector3.RIGHT*.45,Vector3.BACK*.45,1.5)
		city.take(middle,1.1)
	for part: String in things:
		for attempt in 14:
			var a := rng.randf()*TAU
			if gear(part,middle+Vector3(sin(a)*1.3,0,cos(a))*rng.randf_range(2.6,13),a+PI*.5*(rng.randi()%2)+rng.randf_range(-.3,.3)):break
	for i in 5:gear(["mud","puddle","litter","litter","weeds"][i],middle+Vector3(rng.randf_range(-8,8),0,rng.randf_range(-6,6)),rng.randf()*TAU)

func settle() -> void:
	read_face()
	# The face first: galleries in pairs with a rope bridge, then what hangs alone.
	for pair in [["gallery",-196,10.5,"cabin",-181,11],["cabin",-137,12.5,"gallery",-122,12],["gallery",-52,10,"cabin",-37,11],["cabin",22,12.5,"gallery",38,11.5],["gallery",117,9.5,"cabin",133,10.5],["cabin",168,12.5,"gallery",184,11.5]]:
		var ends := []
		for k in [0,3]:
			var half := 3.8 if pair[k]=="gallery" else 3.1
			var spot := upon(pair[k],pair[k+1],pair[k+2],half,-.4,2.4,4.0,pair[k]=="cabin")
			ends.append(spot+[half] if spot else [])
		across(ends[0],ends[1])
	for item in [["gallery",-160,8.5],["cabin",-62,13.5],["gallery",54,14.5],["gallery",152,8],["cabin",201,9]]:upon(item[0],item[1],item[2],3.4,-.4,2.2,5.0,item[0]=="cabin")
	for item in [[-188,19.5],[-151,18],[-115,19],[-27,19],[31,20],[62,17],[126,18.5],[160,19.5],[193,19]]:upon("hoist",item[0],item[1],.8,-.3,.6,4.0)
	for item in [[-205,9],[-170,10],[-144,8],[-128,7.5],[-45,16.5],[-17,10.5],[14,9],[46,8],[110,12],[142,9.5],[160,8.5],[176,8],[206,14]]:upon("hung",item[0],item[1],4.5,-.3,.3,4.0)
	for item in [[-175,15.5],[-166,16.5],[-110,13],[-30,15],[29,16.5],[60,10.5],[146,15.5],[190,16.5]]:upon("cage",item[0],item[1],.5,-.3,.3,4.0)
	# The foot: clusters with bare rock and scree between them.
	for item in [["shed",-203,1],["hut",-196,0],["cave",-187,1],["arch",-172,0],["crypt",-160,0],["shed",-149,0],["cave",-141,1],["gutter",-134,0],["hut",-121,1],["shed",-113,0],
		["shed",-65,0],["cave",-56,1],["arch",-43,0],["hut",-33,1],["gutter",-26,0],["shed",-18,0],
		["cave",13,1],["shed",21,0],["crypt",34,0],["hut",47,1],["cave",56,0],["gutter",63,0],
		["cave",112,1],["arch",122,0],["shed",133,0],["hut",140,1],["gutter",148,0],["cave",158,0],["shed",165,1],["crypt",178,0],["hut",190,0],["cave",198,1],["shed",205,0]]:
		var size: Vector2={"shed":Vector2(2.8,3.5),"hut":Vector2(2.6,3.4),"cave":Vector2(2.6,3.2),"crypt":Vector2(3.6,4.2),"arch":Vector2(4.2,6),"gutter":Vector2(1.2,3)}[item[0]]
		against(item[0],item[1],size.x,size.y,item[2]==1)
	# The ground before it: courts at both ends of the port, work places in the middle.
	court(-190,182,["shanty","hulk","netpoles","shanty","hulk"],["boat","barrels","washing","firewood","covered","baskets","crates","bench","ropes"],.4)
	court(-164,181,["shanty","ribs","shanty"],["timber","timber","chopping","crates","barrels","anchor","cart","ropes"],1.0)
	court(-136,182,["hulk","shanty","netpoles","shanty","hulk"],["fishrack","baskets","boat","nets","washing","barrels","sacks","bench"],2.2)
	court(-114,181,["shanty","netpoles"],["cart","firewood","covered","crates","barrels","dung"],-.6)
	court(117,182,["hulk","shanty","shanty"],["washing","firewood","barrels","cart","chopping","sacks","bench"],.9)
	court(141,181,["shanty","netpoles","hulk","shanty"],["fishrack","boat","baskets","nets","crates","ropes","covered"],2.7)
	court(168,182,["ribs","shanty","hulk"],["timber","chopping","timber","barrels","anchor","crates","cart","firewood"],3.1)
	court(194,181,["shanty","hulk","netpoles","shanty"],["boat","washing","barrels","fishrack","covered","dung","baskets","sacks"],.2)
	for item in [["netpoles",-48,193,4.6,1.4],["shanty",-29,192,3.0,2.8],["shanty",27,192,3.0,2.8],["netpoles",45,192,4.6,1.4],["hulk",-64,189,2.6,4.4]]:
		for attempt in 12:
			if stand(item[0],Vector3(item[1]+rng.randf_range(-.6,.6)*attempt,3,item[2]+rng.randf_range(-.2,.2)*attempt),Vector3.BACK,item[3],item[4]):break
	# Late comers build where there is still room.
	for i in 260:
		var x := rng.randf_range(110,207)*(1 if i%2 else -1)
		var part: String=["shanty","shanty","hulk","netpoles"][rng.randi()%4]
		var size: Vector2={"shanty":Vector2(3.4,3.2),"hulk":Vector2(3.0,4.8),"netpoles":Vector2(5,2)}[part]
		stand(part,Vector3(x,3,rng.randf_range(168,193)),Vector3.BACK.rotated(Vector3.UP,rng.randi_range(-1,1)*PI*.5),size.x,size.y)
	for i in 46:
		var p := Vector3(rng.randf_range(108,208)*(1 if i%2 else -1),3,rng.randf_range(170,196))
		var yaw := rng.randi()%2*PI*.5+rng.randf_range(-.25,.25)
		var part: String="wattle" if rng.randf()<.6 else "palings"
		for k in rng.randi_range(2,5):
			if not rock_free(p,1.4) or not clear(p,.75):break
			var size: Array=GEAR[part]
			var u := Basis(Vector3.UP,yaw).x
			put("street_"+part,p,Basis(Vector3.UP,yaw).z)
			city.block(p-Vector3.UP*.4,u*size[0],u.cross(Vector3.UP)*size[1],size[2]+.4)
			yaw+=rng.randf_range(-.2,.2)
			p+=(u+Basis(Vector3.UP,yaw).x)*1.3
	# Gear along the lane and in the corners.
	var kinds := ["barrels","crates","covered","sacks","firewood","timber","boat","nets","fishrack","baskets","ropes","anchor","cart","washing","baskets","barrels","boat"]
	for i in 700:
		var x := rng.randf_range(9,209)*(1 if i%2 else -1)
		var p := Vector3(x,3,rng.randf_range(166,197.5))
		if absf(absf(x)-88)<20 or not rock_free(p,1.2) or rng.randf()<.4+.4*sin(x*.21+2):continue
		gear(kinds[rng.randi()%kinds.size()],p,(0.0 if rng.randf()<.6 else PI*.5)+rng.randf_range(-.4,.4))
	for i in 90:
		var p := Vector3(rng.randf_range(9,209)*(1 if i%2 else -1),3,rng.randf_range(166,198))
		if absf(absf(p.x)-88)>20 and rock_free(p,1) and clear(p,.6):gear(["litter","mud","weeds","puddle","weeds"][i%5],p,rng.randf()*TAU)

## Is this on the face beside a gallery, or under one?
func near_hung(p: Vector3,r: float) -> bool:
	for h in hung:
		if absf(h[0].x-p.x)<h[1]+(r if p.y<5 else 0.0) and (p.y<5 or h[0].distance_to(p)<h[1]+r):return true
	return false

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
		if pick<.38 and clear(p,4.2*size) and not near_hung(p,6):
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
		if absf(p.x)<7 or absf(absf(p.x)-99.7)<7 or near_hung(p,.5) or used.any(func(o):return o.distance_to(p)<4.5):continue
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
		if walked<next or absf(p.x)<6.5 or absf(absf(p.x)-99.7)<7 or near_hung(p-Vector3.UP*2,1):continue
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
	settle()
	rng.seed=417
	foot()
	sea()
	growth()
	for key: String in stands:
		var part := key.get_slice("|",0)
		var seen: Array=GEAR.get(part.trim_prefix("street_"),[0,0,1,0])
		city.town_wall.scatter(part,stands[key],seen[3]+(38.0 if seen[3] else 0.0),seen[2]>0)
	if "valroche-rocks" in OS.get_cmdline_user_args():
		var count := {}
		for key: String in stands:count[key.get_slice("|",0)]=count.get(key.get_slice("|",0),0)+stands[key].size()
		print("VALROCHE rocks ",count)
