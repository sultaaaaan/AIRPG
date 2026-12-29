extends Node3D
## Timber, nets, cargo and awnings that fill the quays, piers and lanes of the lower harbour, and the ships before it.
## Works before valroche_streets.gd and shares its heaps: everything noted there is drawn when the streets are built.
var city: Node3D
var streets: Node3D
var rng := RandomNumberGenerator.new()

const PIERS := [170,370,555,945,1130,1330]
const LAND := [[110,490],[550,950],[1010,1390]]
## What stands on posts, in metres of the model: [x, z, half length, half depth, height, foot]. One can walk between them.
const SHAPES := {
	"net_poles":[[-3.1,-1.05,.13,.13,5],[-3.1,1.05,.13,.13,5],[0,-1.05,.13,.13,5],[0,1.05,.13,.13,5],[3.1,-1.05,.13,.13,5],[3.1,1.05,.13,.13,5]],
	"net_line":[[-2.6,0,.13,.13,5],[2.6,0,.13,.13,5]],
	"wash_line":[[-2.6,0,.12,.12,4.8],[2.6,0,.12,.12,4.8]],
	"awning":[[-2.1,1.15,.1,.1,2.4],[0,1.15,.1,.1,2.4],[2.1,1.15,.1,.1,2.4],[-2.1,-1.1,.1,.1,3],[2.1,-1.1,.1,.1,3],[-1.1,-.6,.75,.4,1],[1.6,-.5,.4,.4,1],[.8,.38,.9,.18,.5]],
	"mending":[[0,-.25,1.6,.32,1.5],[-.85,1.15,.2,.17,.45],[.95,1.1,.2,.17,.45]],
	"cradle":[[-.4,-.2,2.5,1.0,1.9],[2.75,.55,.4,.4,1.2]],
	"watch":[[-1.1,-1.1,.14,.14,5.5],[1.1,-1.1,.14,.14,5.5],[-1.1,1.1,.14,.14,5.5],[1.1,1.1,.14,.14,5.5],[.47,1.45,.27,.25,2.8],[0,0,1.2,1.2,.12,3.14]],
	"crane":[[0,-.25,1.1,1.5,3]],
	"landing":[[0,1.05,3,1.05,.2,.38],[-2.7,1.95,.13,.13,2,0],[0,1.95,.13,.13,2,0],[2.7,1.95,.13,.13,2,0]],
	"piles":[[0,0,.45,.45,6,-2.5]],
	"smack":[[0,0,3.2,1.15,1.3,-.7],[.65,0,.12,.12,6,0]],
	"cog":[[0,0,6.4,2.25,2.95,-1.5],[0,2.55,5.2,.12,1.2,1.45],[0,-2.55,5.2,.12,1.2,1.45],[-5.6,0,1.7,2.1,.15,3.95],[5.9,0,1.2,1.5,.15,4.15],[2.8,0,.9,.75,.4,1.45],[.4,0,.26,.26,9,1.45]]}
## Light work under which one passes: only its posts need room.
const OVER := ["net_poles","net_line","wash_line"]
## Small things that gather around a big one.
const WITH := {
	"net_poles":["baskets","crabs","ropes","cask"],"mending":["baskets","ropes"],"cargo":["sacks","cask","crates","barrels"],"crane":["crates","ropes","sacks"],
	"cradle":["chopping","cask","ropes","firewood"],"fish_table":["crabs","baskets","cask"],"drying":["baskets","sacks","cask"],"boat":["crabs","ropes"],
	"barrel_stack":["cask","barrels"],"masts":["chopping","ropes"],"sail_rack":["ropes","bench"],"pots":["crabs","baskets"],"awning":["bench","baskets"],
	"stall_a":["baskets","crates"],"stall_b":["cask","crabs"],"stall_c":["sacks","baskets"],"covered":["sacks","crates"]}

## Scenes by hand: [part, x and y of the plan, turn in degrees]. 0 looks south to the sea, 90 east.
const CLIFF_FOOT := [
	# Salters' and driers' end in the west.
	["drying",126,1152,80],["drying",158,1150,4],["barrel_stack",184,1158,178],["drying",206,1150,-3],["watch",124,1180,90],
	# Net menders.
	["net_poles",236,1150,3],["mending",236,1159,184],["net_poles",272,1152,-4],["mending",272,1158,176],["pots",296,1158,178],["nets",310,1150,20],
	# Boat yard under the western stairs.
	["cradle",340,1158,183],["cradle",380,1149,172],["masts",364,1160,2],["timber",404,1156,8],["oar_rack",415,1140,0],["firewood",422,1160,180],
	# Spars, ropes and barrels for the lift.
	["masts",582,1159,1],["covered",612,1156,175],["cargo",630,1158,184],["barrel_stack",650,1158,178],["sail_rack",676,1149,4],["cargo",700,1157,176],["wagon",718,1140,75],
	["cargo",814,1157,183],["barrel_stack",812,1143,90],["net_poles",872,1151,2],["sail_rack",845,1156,-5],["mending",872,1159,181],["pots",890,1158,175],["boat",908,1152,14],["awning",930,1150,0],
	# Salt and stockfish in the east.
	["drying",1086,1150,2],["barrel_stack",1106,1159,181],["drying",1124,1148,-4],["cargo",1146,1158,178],["firewood",1162,1159,180],["sail_rack",1182,1149,3],
	# The second boat yard.
	["masts",1222,1159,-1],["cradle",1250,1157,184],["timber",1268,1156,-6],["cradle",1288,1148,175],["net_poles",1318,1156,-3],["pots",1334,1160,150],["watch",1374,1160,-90]]
const WATERSIDE := [
	["boat",121,1387,15],["pots",134,1391,176],["crane",151,1391,0],["cargo",137,1384,182],
	["cargo",186,1389,176],["barrel_stack",200,1387,184],["net_poles",224,1389,2],["fish_table",242,1387,172],["fish_table",255,1390,186],["awning",272,1387,180],["pots",288,1391,181],["boat",303,1387,-12],["anchor",315,1390,30],["net_poles",332,1389,-2],["cargo",352,1388,180],
	["crane",389,1391,0],["barrel_stack",404,1387,175],["sail_rack",421,1389,4],["net_poles",444,1389,-3],["mending",445,1385,185],["crabs",459,1391,160],["boat",473,1387,20],
	["crane",575,1391,0],["cargo",590,1387,178],["cradle",609,1388,184],["masts",632,1390,-2],["boat",650,1387,-14],["pots",664,1391,184],["awning",680,1387,180],["net_poles",702,1389,3],["fish_table",702,1387,180],["fish_table",722,1388,174],["fish_table",735,1390,188],["barrel_stack",749,1387,180],["covered",762,1389,170],["drying",780,1389,-3],["cargo",797,1387,184],["net_poles",818,1389,-2],["sail_rack",842,1389,5],["boat",860,1387,12],["anchor",872,1390,-20],["pots",884,1391,178],["barrel_stack",897,1387,183],["crane",922,1391,0],["cargo",908,1388,176],
	["boat",1022,1387,16],["net_poles",1042,1389,3],["mending",1041,1385,177],["cradle",1066,1388,182],["pots",1084,1391,180],["cargo",1097,1387,176],["crane",1112,1391,0],
	["barrel_stack",1146,1387,182],["cargo",1160,1389,178],["fish_table",1174,1387,184],["fish_table",1187,1390,174],["awning",1204,1387,180],["drying",1224,1389,4],["net_poles",1247,1389,-3],["crabs",1247,1388,20],["boat",1267,1387,-15],["masts",1289,1390,2],["covered",1306,1387,186],["crane",1350,1391,0],["barrel_stack",1364,1387,176],["sail_rack",1379,1388,60]]
const MARKET := [
	["stall_a",716,1313,2],["stall_c",730,1312,-3],["stall_b",744,1314,1],["stall_a",771,1311,-2],["stall_c",786,1312,3],["stall_b",802,1320,-4],
	["stall_b",720,1350,183],["fish_table",735,1352,178],["awning",752,1350,180],["fish_table",769,1351,184],["stall_c",785,1351,177],["stall_a",800,1352,182],["awning",823,1348,188],
	["fish_table",724,1332,4],["fish_table",738,1333,-8],["brazier",757,1334,0],["drying",776,1331,2],["barrel_stack",798,1334,94],["cargo",815,1332,100],["cart",831,1330,60],["pots",834,1318,185],["notices",706,1343,90],["oar_rack",707,1326,90]]
const EDGES := [
	# Down the west and east ends.
	["pots",118,1200,88],["drying",119,1220,90],["boat",119,1262,85],["sail_rack",119,1290,90],["net_poles",119,1318,90],["mending",119,1318,90],["masts",119,1348,91],["masts",143,1333,90],["timber",145,1290,92],["barrel_stack",146,1215,96],["firewood",157,1180,170],
	["drying",1380,1196,92],["pots",1381,1216,-90],["cargo",1380,1233,-88],["sail_rack",1380,1272,90],["net_poles",1379,1300,90],["boat",1379,1300,84],["masts",1380,1334,90],["covered",1380,1356,-85],
	["net_poles",1343,1288,88],["mending",1342,1288,88],["awning",1340,1316,-90],["firewood",1326,1288,90],["cargo",1343,1340,180],["barrel_stack",1352,1262,180],["drying",1345,1210,92],
	# Along both canals.
	["pots",482,1186,90],["covered",480,1203,88],["net_poles",479,1224,90],["boat",472,1165,-8],["crabs",486,1312,90],["ropes",486,1290,90],
	["net_poles",562,1190,90],["mending",564,1190,90],["drying",558,1217,90],["barrel_stack",578,1184,185],["cargo",577,1236,178],["pots",575,1206,95],["ropes",553,1300,-90],
	["pots",943,1282,-90],["crabs",944,1300,-90],["ropes",945,1325,-90],["oar_rack",946,1345,-90],
	["drying",1019,1176,90],["sail_rack",1019,1204,92],["cargo",1021,1226,90],["cask",1014,1290,90],["pots",1056,1184,175],
	# Goods for the lift wait along the cargo road.
	["cargo",808,1184,-88],["barrel_stack",807,1200,-94],["wagon",807,1222,86],["covered",776,1182,180],["pots",802,1240,184],
	# In the gaps between the houses.
	["washing",420,1307,0],["barrel_stack",455,1307,3],["washing",240,1309,0],["firewood",290,1310,180],["pots",645,1308,180],["washing",660,1309,0],["drying",875,1312,60],["washing",915,1308,0],["washing",1100,1308,0],["firewood",1118,1310,180],["washing",1170,1311,0],["mending",1220,1310,180],["barrel_stack",1240,1310,180],["masts",1200,1300,90]]
## Along the walls of the streets: work and stores of the houses, doors stay free.
const FRONTS := [
	# The inner quay, both sides.
	["pots",150,1237,2],["stall_b",238,1237,-3],["cargo",305,1237,-2],["barrel_stack",378,1237,-4],["fish_table",431,1237,-2],["barrel_stack",600,1237,2],["awning",648,1237,-4],["crates",716,1237,4],["covered",762,1237,2],["stall_c",829,1237,3],["cargo",880,1237,0],["barrel_stack",1072,1237,3],["cargo",1122,1237,2],["pots",1184,1237,4],["cargo",1262,1237,1],["fish_table",1282,1237,-3],["stall_a",1322,1237,-2],
	["oar_rack",152,1259,178],["barrel_stack",205,1259,180],["pots",257,1259,184],["mending",300,1259,179],["cargo",336,1259,179],["fish_table",385,1259,180],["barrel_stack",441,1259,176],["crabs",480,1259,179],["stall_b",572,1259,184],["pots",612,1259,176],["covered",668,1259,181],["fish_table",706,1259,177],["cargo",755,1259,178],["crabs",800,1259,178],["barrel_stack",818,1259,178],["pots",862,1259,180],["fish_table",890,1259,178],["cargo",930,1259,179],["pots",1030,1259,177],["barrel_stack",1082,1259,181],["crabs",1129,1259,177],["cargo",1161,1259,176],["pots",1200,1259,179],["covered",1252,1259,183],["awning",1280,1276,181],["barrel_stack",1310,1282,184],
	# Backs of the houses at the cliff-foot lane.
	["firewood",178,1182,180],["cargo",214,1182,180],["pots",250,1182,180],["barrel_stack",280,1182,183],["covered",345,1182,179],["fish_table",367,1182,180],["timber",400,1182,177],["barrel_stack",426,1182,179],["masts",612,1182,176],["cargo",640,1182,183],["pots",672,1182,182],["crabs",700,1182,180],["barrel_stack",728,1182,178],["firewood",838,1182,183],["sail_rack",860,1182,184],["barrel_stack",900,1182,176],["cargo",926,1182,178],["cargo",1080,1182,176],["firewood",1108,1182,183],["pots",1146,1182,179],["barrel_stack",1172,1182,181],["covered",1230,1182,182],["firewood",1256,1182,184],["pots",1288,1182,183],["cargo",1316,1182,181],
	# Doors to the sea.
	["pots",200,1364,1],["crabs",224,1364,-2],["barrel_stack",262,1364,3],["fish_table",300,1364,-1],["pots",343,1364,3],["cargo",381,1364,-1],["crabs",427,1364,-3],["oar_rack",443,1364,1],["oar_rack",572,1364,4],["barrel_stack",607,1364,-3],["cargo",666,1364,-4],["fish_table",855,1364,-4],["pots",893,1364,1],["barrel_stack",938,1364,1],["oar_rack",1066,1364,-3],["pots",1084,1364,-3],["cargo",1118,1364,1],["barrel_stack",1186,1364,0],["fish_table",1217,1364,1],["cargo",1251,1364,-4],["pots",1274,1364,4],["sail_rack",1312,1364,0]]
## Nets and rags over the lanes: [part, x, y, turn, stretch].
const OVERHEAD := [
	["net_line",320,1190,0,1.0],["wash_line",321,1213,4,1.0],["net_line",314,1262,0,1.0],["wash_line",313,1290,-3,1.0],["net_line",318,1312,5,1.0],["net_line",321,1344,-3,1.0],
	["net_line",689,1268,3,1.0],["wash_line",686,1290,0,1.0],["net_line",692,1314,-5,1.0],["net_line",695,1340,3,1.0],
	["net_line",1142,1272,-3,1.0],["wash_line",1143,1292,0,1.0],["net_line",1139,1314,4,1.0],["net_line",1137,1342,0,1.0],
	["net_line",1203,1188,3,1.0],["wash_line",1200,1208,0,1.0],["net_line",1203,1228,-4,1.0],
	["net_line",148,1186,60,1.0],["net_line",1355,1186,-60,1.0],["net_line",222,1250,88,1.36],["net_line",392,1249,92,1.36],["wash_line",436,1249,90,1.36],["net_line",648,1253,87,1.36],["net_line",800,1251,92,1.36],["wash_line",885,1253,90,1.36],["net_line",1075,1248,88,1.36],["net_line",1262,1247,92,1.36],["wash_line",1320,1248,90,1.36],
	["net_line",205,1171,90,1.0],["net_line",430,1171,90,1.0],["net_line",660,1174,90,1.0],["net_line",850,1171,90,1.0],["net_line",1105,1170,90,1.0],["net_line",1290,1170,90,1.0]]
## Boards over the worst mud: [x, y, turn].
const BOARDS := [[320,1203,88],[317,1238,97],[316,1280,83],[320,1322,95],[320,1355,82],[688,1262,84],[688,1302,80],[695,1330,92],[692,1358,82],[1141,1262,84],[1141,1303,100],[1136,1328,95],[1139,1360,84],[1204,1182,92],[1202,1218,84],
	[190,1171,0],[262,1172,-3],[340,1173,3],[385,1170,4],[610,1173,-3],[700,1172,4],[830,1171,3],[905,1172,-4],[1080,1171,1],[1160,1172,-4],[1250,1172,3],[1330,1173,-6],
	[728,1324,2],[742,1324,-3],[790,1325,3],[775,1342,-2],[812,1343,5],[566,1206,90],[1030,1240,0],[130,1376,-4],[240,1383,2],[500,1368,0],[540,1368,0],[620,1382,-2],[760,1381,2],[960,1368,0],[1000,1368,0],[1205,1380,1],[1275,1377,-2],[500,1250,0],[540,1250,0],[960,1250,0],[1000,1250,0]]
## The piers, from the quay to the end: [part, side, y, turn]. Every pier has a trade of its own.
const DECKS := {
	170:[["cargo",1,1408,90],["barrel_stack",-1,1411,88],["cargo",1,1424,-92],["crates",-1,1440,-90],["sacks",1,1436,90],["cask",1,1445,90]],
	370:[["pots",-1,1406,90],["fish_table",1,1409,-90],["crabs",-1,1417,90],["nets",1,1423,90],["baskets",-1,1427,90],["pots",1,1437,-92],["boat",-1,1440,87]],
	555:[["barrel_stack",1,1407,-90],["cargo",-1,1409,90],["covered",-1,1424,88],["ropes",1,1420,90],["crates",1,1445,90],["sacks",-1,1438,90]],
	945:[["cargo",1,1407,-90],["covered",-1,1408,92],["barrel_stack",1,1422,-88],["cask",-1,1440,90],["cargo",1,1438,-90]],
	1130:[["crabs",1,1405,-90],["pots",-1,1407,88],["fish_table",-1,1420,90],["nets",1,1418,90],["pots",1,1432,-90],["ropes",-1,1433,90],["baskets",1,1443,90]],
	1330:[["cargo",-1,1408,90],["barrels",1,1407,-90],["covered",-1,1424,91],["cargo",1,1420,-88],["ropes",-1,1438,90]]}
## Cogs at the piers: pier, side. Fishing boats: x, y, turn.
const COGS := [[170,-1],[555,1],[945,-1],[1330,1]]
const SMACKS := [[188,1424,87],[354,1430,92],[387,1427,-88],[538,1431,88],[1113,1428,-91],[1147,1432,90],[1312,1426,88],[236,1403,2],[300,1403,181],[428,1403,-2],[652,1403,179],[716,1403,2],[736,1413,176],[812,1403,-1],[866,1403,182],[1046,1403,1],[1196,1403,178],[1252,1403,-2],
	[262,1482,25],[452,1500,150],[690,1478,-20],[806,1512,40],[1040,1486,165],[1236,1500,10]]
const LANDINGS := [[268,1397,0],[458,1397,0],[684,1397,0],[782,1397,0],[1078,1397,0],[1224,1397,0],[490,1296,90],[550,1336,-90],[950,1302,90],[1010,1330,-90]]
const LANTERNS := [[310,1244,0],[309,1366,0],[683,1363,0],[757,1322,180],[1128,1364,0],[130,1300,90],[1374,1250,-90],[850,1160,180],[260,1163,180],[1230,1163,180],[560,1240,90],[1016,1245,90]]

func build() -> void:
	streets=city.streets
	streets.city=city
	streets.survey_yards()
	rng.seed=410
	# The way on and off every pier stays open, also the ground around the lift.
	for x in PIERS:
		for y in [1382,1390,1397]:city.take(city.at([x,y]),1.5)
	for x in [736,750,764,778,794]:
		for y in [1140,1152]:city.take(city.at([x,y]),2.4)
	cogs()
	for item in OVERHEAD:
		stand(item[0],item[1],item[2],item[3],1.4,item[4])
	for list: Array in [MARKET,WATERSIDE,EDGES,CLIFF_FOOT,FRONTS]:
		for item in list:
			stand(item[0],item[1],item[2],item[3])
	for x: int in DECKS:
		for item in DECKS[x]:
			stand(item[0],x+item[1]*(11.6-streets.SOLID[item[0]][1]/city.unit),item[2],item[3],.9)
	for item in LANTERNS:
		stand("lantern",item[0],item[1],item[2],3.0)
	for x in PIERS:
		stand("net_line",x,1430 if x in [370,1130] else 1417,0,.6)
		stand("lantern",x+(9 if x!=1330 else -9),1447,180,.9)
	for item in BOARDS:boards(item)
	# Small things last: they settle between the big ones, never in a lane.
	for list: Array in [WATERSIDE,EDGES,CLIFF_FOOT,MARKET,FRONTS]:
		for item in list:
			if not WITH.has(item[0]):continue
			for k in rng.randi_range(1,3):
				var a := rng.randf()*TAU
				var away: float=(streets.SOLID[item[0]][0]+.9)/city.unit
				stand(WITH[item[0]][rng.randi()%WITH[item[0]].size()],item[1]+cos(a)*away,item[2]+sin(a)*away*.7,item[3]+rng.randf_range(-25,25),1.8)
	bollards()
	afloat()

## Paving, quays and piers above the water.
func ashore(p: Vector3,r: float) -> bool:
	var x: float=p.x/city.unit+750
	var y: float=p.z/city.unit+565
	r/=city.unit
	if y<1397-r:
		for span in LAND:
			if x>span[0]+r and x<span[1]-r:return true
		return x>110+r and x<1390-r and y<1161-r
	for pier in PIERS:
		if absf(x-pier)<12-r and y<1449.5-r and y>1390:return true
	return false

## Like vacant() of the map, but goods may stand on the sides of a street: a lane stays open in the middle of it.
func open(p: Vector3,r: float,lanes: bool=true) -> bool:
	if not ashore(p,r):return false
	var q := Vector2(p.x,p.z)
	if p.z>274.6 and lanes:
		for x in PIERS:
			if absf((x-750)*city.unit-q.x)<1.25+r:return false
	for item in city.plots.get(Vector2i((q/10).floor()),[]):
		var shape: PackedVector2Array=item[0]
		var room: float=item[1]
		if shape.size()>2:
			if Geometry2D.is_point_in_polygon(q,shape):return false
			room=.1
		elif not lanes:continue
		else:room=1.7 if room>2.9 else .95 if room>1.3 else 1.0
		for k in shape.size() if shape.size()>2 else 1:
			if Geometry2D.get_closest_point_to_segment(q,shape[k],shape[(k+1)%shape.size()]).distance_to(q)<r+room:return false
	var cell := Vector2i((q/10).floor())
	for x in range(-1,2):
		for z in range(-1,2):
			for other: Vector3 in city.taken.get(cell+Vector2i(x,z),[]):
				if Vector2(other.x,other.y).distance_to(q)<r+other.z:return false
	var reach := r+.15
	for x in range(floori((p.x-reach)*2),floori((p.x+reach)*2)+1):
		for z in range(floori((p.z-reach)*2),floori((p.z+reach)*2)+1):
			if streets.yards.has(Vector2i(x,z)) and Vector2(x*.5+.25-p.x,z*.5+.25-p.z).length()<reach:return false
	return true

## Circles that a thing needs for itself: [offset, radius].
func room_of(part: String,turned: Basis,wide: float) -> Array:
	var out := []
	if part in OVER:
		for post in SHAPES[part]:out.append([turned*Vector3(post[0]*wide,0,post[1]),.22])
		return out
	var item: Array=streets.SOLID[part]
	for d: Vector3 in streets.beads(Vector2(item[0],item[1]),0):out.append([turned*d,minf(item[0],item[1])])
	return out

## The free place nearest to a point of the plan, within reach metres. wide stretches what spans a street.
func stand(part: String,x: float,y: float,turn: float,reach: float=2.2,wide: float=1.0) -> bool:
	var q := Vector2((x-750)*city.unit,(y-565)*city.unit)
	var yaw := deg_to_rad(turn)
	var turned := Basis(Vector3.UP,yaw)
	var room := room_of(part,turned,wide)
	for ring in range(0,ceili(reach/.4)+1):
		for k in maxi(1,ring*6):
			var p := Vector3(q.x,3.0,q.y)+Vector3.RIGHT.rotated(Vector3.UP,TAU*k/maxi(1,ring*6)+ring)*ring*.4
			var good := true
			for spot in room:
				if not open(p+spot[0],spot[1]):
					good=false
					break
			if not good:continue
			set_down(part,p,yaw,wide)
			for spot in room:city.take(p+spot[0],spot[1]+.08)
			if part.begins_with("stall"):
				for side in [-1.0,0.0,1.0]:city.take(p+turned*Vector3(side,0,1.75),.7)
			return true
	return false

func set_down(part: String,p: Vector3,yaw: float,wide: float=1.0) -> void:
	var dry: bool=p.y>=3
	var turned := Basis(Vector3.UP,yaw)
	if dry:
		p.y=paving(p)
		if not part in OVER and part!="lantern" and p.z<262:turned=tilt(p)*turned
	if part in ["brazier","lantern"]:streets.burning(part,p,yaw)
	else:streets.note(part,Transform3D(turned*Basis.from_scale(Vector3(wide,1,1)),p))
	var shapes: Array=SHAPES.get(part,[])
	if part=="lantern":shapes=[[0,0,.14,.14,3]]
	elif shapes.is_empty() and streets.SOLID.has(part):
		var item: Array=streets.SOLID[part]
		shapes=[[0,0,item[0]*.92,item[1]*.92,item[2]]]
	for s in shapes:
		var foot: float=s[5] if s.size()>5 else -.2
		city.block(p+turned*Vector3(s[0]*wide,foot,s[1]),turned.x*s[2],turned.z*s[3],s[4]+(.2 if s.size()<6 else 0.0))

## Things lean with the slope they stand on.
func tilt(p: Vector3) -> Basis:
	var dx: float=clampf(city.ground(p.x+.8,p.z)-city.ground(p.x-.8,p.z),-.4,.4)/1.6
	var dz: float=clampf(city.ground(p.x,p.z+.8)-city.ground(p.x,p.z-.8),-.4,.4)/1.6
	var up := Vector3(-dx,1,-dz).normalized()
	var axis := Vector3.UP.cross(up)
	return Basis(axis.normalized(),Vector3.UP.angle_to(up)) if axis.length()>.001 else Basis()

## Top of the paving: the strips of the streets lie a little above the ground.
func paving(p: Vector3) -> float:
	var low: float=city.ground(p.x,p.z)
	var top := low
	var q := Vector2(p.x,p.z)
	for i in city.data.roads.size():
		if float(i) in city.data.stair_roads:continue
		var road: Array=city.data.roads[i]
		if road[0][0][1]<1100 and i!=22:continue
		for k in range(1,road[0].size()):
			var a: Vector2=Vector2(road[0][k-1][0]-750,road[0][k-1][1]-565)*city.unit
			var b: Vector2=Vector2(road[0][k][0]-750,road[0][k][1]-565)*city.unit
			if Geometry2D.get_closest_point_to_segment(q,a,b).distance_to(q)<road[1]*city.unit*.5:top=maxf(top,low+.07+.003*i)
	return top

func boards(item: Array) -> void:
	var turned := Basis(Vector3.UP,deg_to_rad(item[2]))
	var p: Vector3=city.at([item[0],item[1]],3.0)
	for k in [-1.4,0.0,1.4]:
		if not open(p+turned.x*k,.6,false):return
		p.y=maxf(p.y,paving(p+turned.x*k))
	streets.note("plank_walk",Transform3D(tilt(p)*turned,Vector3(p.x,paving(p)+.005,p.z)))

func bollards() -> void:
	var post := func(x: float,y: float,yaw: float) -> void:
		var p: Vector3=city.at([x,y],3.0)
		if not open(p,.3):return
		set_down("bollard",p,yaw)
		city.take(p,.4)
	for span in LAND:
		var x: float=span[0]+6
		while x<span[1]-4:
			post.call(x,1395.2,PI)
			x+=rng.randf_range(15,25)
		for y in range(1186,1390,24):
			if span[0]>200:post.call(span[0]+1.8,y,PI/2)
			if span[1]<1300:post.call(span[1]-1.8,y,-PI/2)
	for x in PIERS:
		for side in [-1,1]:
			for y in [1404,1430,1447]:post.call(x+side*10.4,y,-side*PI/2)

func rock(p: Vector3,yaw: float) -> Transform3D:
	return Transform3D(Basis(Vector3.UP,yaw)*Basis(Vector3.RIGHT,rng.randf_range(-.04,.04))*Basis(Vector3.BACK,rng.randf_range(-.02,.02)),p)

## Merchant ships at the piers, y = 0 is the sea.
func cogs() -> void:
	for item in COGS:
		var side: int=item[1]
		var yaw := PI/2 if side<0 else -PI/2
		var edge: float=(item[0]+side*12-750)*city.unit
		var p := Vector3(edge+side*3.2,0,(1430-565)*city.unit)
		set_down("cog",p,yaw)
		# The way aboard and down to the deck.
		var a := Vector3(edge,3.0,(p+Basis(Vector3.UP,yaw)*Vector3(1.4,0,0)).z)
		streets.note("gangplank",Transform3D(Basis(Vector3.UP,0.0 if side>0 else PI),a))
		city.block(a+Vector3(side*.5,-.12,0),Vector3.RIGHT*1.6,Vector3.BACK*.42,.17)
		var from := a+Vector3(side*2.05,.0,0)
		var to := a+Vector3(side*4.1,-1.55,0)
		var w: Vector3=city.flat(to-from).normalized().cross(Vector3.UP)*.42
		city.faces.append_array(PackedVector3Array([from-w,to-w,to+w,from-w,to+w,from+w]))
		city.take(a-Vector3(side*.6,0,0),.75)

## Boats, stages and piles in the water.
func afloat() -> void:
	for item in SMACKS:
		var p: Vector3=city.at([item[0],item[1]],0)
		var turned := rock(p,deg_to_rad(item[2]+rng.randf_range(-3,3)))
		streets.note("smack",turned)
		for s in SHAPES.smack:city.block(p+turned.basis*Vector3(s[0],0,s[1])+Vector3.UP*s[5],turned.basis.x*s[2],turned.basis.z*s[3],s[4])
	for item in LANDINGS:set_down("landing",city.at([item[0],item[1]],0),deg_to_rad(item[2]))
	for x in PIERS:
		for side in [-1,1]:set_down("piles",city.at([x+side*14.2,1451],0),rng.randf()*TAU)
	for spot in [[494,1402],[546,1402],[954,1402],[1006,1402],[494,1240],[546,1262],[954,1240],[1006,1262],[108,1400],[1392,1400],[330,1401],[612,1401],[1172,1401]]:set_down("piles",city.at(spot,0),rng.randf()*TAU)
	# Rowing boats lie at the stages and along the walls.
	for item in [[270,1406,0],[262,1412,20],[460,1406,0],[686,1406,4],[784,1406,-3],[1080,1406,0],[1226,1406,2],[140,1402,0],[205,1402,3],[408,1402,-4],[602,1412,60],[850,1412,0],[1168,1412,30],[1290,1402,0],[1378,1402,5],
		[499,1296,90],[541,1336,90],[959,1302,88],[1001,1330,92],[495,1200,88],[495,1226,92],[545,1290,90],[545,1312,86],[495,1335,91],[545,1385,90],[955,1190,90],[955,1220,87],[1005,1285,92],[1005,1320,90],[955,1345,90],[1004,1388,88],[520,1172,30],[980,1176,-20],[330,1470,70],[1150,1480,-30]]:
		streets.note("rowboat",rock(city.at([item[0],item[1]],0),deg_to_rad(item[2]+rng.randf_range(-6,6)+(180 if rng.randf()<.5 else 0))))
