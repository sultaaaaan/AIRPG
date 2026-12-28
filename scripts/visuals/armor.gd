extends RefCounted
## Hero wearables, built in the rest frame of tools/blender/biped.py.
## Each icon supplies a body colour, a trim and a cut. Meshes are shared,
## while bone attachments belong exclusively to the wearing creature.
## Colours pass CastleAtlas.grim(), surfaces are looks of the common atlas.
const PATTERNS := {
	"belt_of_giant_strength_hill": ["belt", 0x663d24, 0xe8af50, 0],
	"leather_armor": ["armor", 0x864429, 0xc18440, 0],
	"studded_leather_armor": ["armor", 0x693923, 0xb8ad9b, 1],
	"chain_shirt": ["armor", 0x56555a, 0xc0af94, 2],
	"chain_mail": ["armor", 0x49474b, 0x9a948d, 2],
	"padded_armor": ["armor", 0xc3a078, 0x734427, 3],
	"hide_armor": ["armor", 0x724327, 0xdab179, 4],
	"breastplate": ["armor", 0x71727c, 0xbcb4ab, 5],
	"half_plate": ["armor", 0x6b6a70, 0xa88b67, 6],
	"ring_mail": ["armor", 0x36343a, 0xa59989, 2],
	"splint_armor": ["armor", 0x704635, 0xb0a699, 7],
	"plate_armor": ["armor", 0x656775, 0xc3b4a0, 8],
	"leather_armor_plus_1": ["armor", 0x814322, 0xe9ab4a, 0],
	"leather_armor_plus_2": ["armor", 0x713517, 0xedb94e, 9],
	"plate_armor_plus_1": ["armor", 0x606273, 0xefb852, 10],
	"adamantine_chain_mail": ["armor", 0x222935, 0x778295, 2],
	"mithral_chain_mail": ["armor", 0x758cad, 0xc6e6ff, 2],
	"elven_chain": ["armor", 0x303a36, 0xbca971, 9],
	"glamoured_studded_leather": ["armor", 0x482638, 0xd59847, 1],
	"dragon_scale_mail": ["armor", 0x772234, 0xe05a33, 11],
	"dwarven_plate": ["armor", 0x54535a, 0xd69a44, 12],
	"armor_of_invulnerability": ["armor", 0xbd995f, 0xffd474, 10],
	"plate_armor_of_etherealness": ["armor", 0x727f9b, 0xdbe9ff, 8],
	"demon_armor": ["armor", 0x351e26, 0xd24830, 13],
	"armor_of_resistance": ["armor", 0x585764, 0xb5ad9f, 14],
	"armor_of_vulnerability": ["armor", 0x462839, 0xf04085, 15],
	"travelers_clothes": ["clothing", 0x795436, 0x52542f, 0],
	"fine_clothes": ["clothing", 0x762c26, 0xe7b966, 9],
	"robe": ["clothing", 0x353657, 0xc99852, 0],
	"costume": ["clothing", 0x84282a, 0xe7b458, 16],
	"leather_cap": ["head", 0x84522f, 0xd39a50, 0],
	"chain_helm": ["head", 0x4a4850, 0xaaa49b, 0],
	"helm": ["head", 0x6e737f, 0xd6a25a, 0],
	"travelers_cloak": ["cloak", 0x51542e, 0xa57446, 0],
	"cloak": ["cloak", 0x812332, 0xf1b954, 0],
	"leather_gloves": ["gloves", 0x683a24, 0xc18543, 0],
	"gloves": ["gloves", 0x938477, 0xd5a342, 0],
	"leather_boots": ["boots", 0x63351f, 0xb78042, 0],
	"boots": ["boots", 0x535564, 0xb09977, 0],
	"cloak_of_protection": ["cloak", 0x273552, 0xe8a54a, 0],
	"bracers_of_defense": ["gloves", 0x564851, 0xda9946, 0],
	"headband_of_intellect": ["head", 0xad7846, 0x4c9dfb, 0],
	"gauntlets_of_ogre_power": ["gloves", 0x785443, 0xeab656, 0],
	"cloak_of_displacement": ["cloak", 0x575639, 0x9294b4, 0],
	"boots_of_elvenkind": ["boots", 0x444b31, 0xc39c56, 0],
	"boots_of_speed": ["boots", 0x743619, 0xefaf59, 0],
	"boots_of_striding_and_springing": ["boots", 0x613820, 0xb27b42, 0],
	"boots_of_the_winterlands": ["boots", 0x424967, 0xe7d3b6, 0],
	"boots_of_levitation": ["boots", 0x513359, 0xc99461, 0],
	"slippers_of_spider_climbing": ["boots", 0x2e252d, 0xb29b8f, 0],
	"gloves_of_swimming_and_climbing": ["gloves", 0x683e2c, 0x5581ad, 0],
	"gloves_of_thievery": ["gloves", 0x342931, 0xa97d56, 0],
	"goggles_of_night": ["head", 0x734428, 0x743dc0, 0],
	"eyes_of_the_eagle": ["head", 0xd99a41, 0xf0cb7c, 0],
	"helm_of_comprehending_languages": ["head", 0x76615b, 0xe2b467, 0],
	"hat_of_disguise": ["head", 0x67412c, 0xbd5737, 0],
	"winged_boots": ["boots", 0x97806a, 0xe5b66b, 0],
	"wings_of_flying": ["cloak", 0xc5a37d, 0xf5e5c8, 0],
	"circlet_of_blasting": ["head", 0xbd762e, 0xff4e20, 0],
	"cloak_of_invisibility": ["cloak", 0x606f95, 0xbbcbed, 0],
	"robe_of_the_archmagi": ["clothing", 0x322652, 0xe5ab3f, 0],
}
static var _cache := {}


static func build(id: String, rig: Skeleton3D) -> Array[Node3D]:
	var nodes: Array[Node3D] = []
	if not PATTERNS.has(id) or rig == null:
		return nodes
	if not _cache.has(id):
		_cache[id] = Tailor.new().sew(id, PATTERNS[id])
	var chest := rig.find_bone("Chest")
	var neck := rig.find_bone("Neck")
	var fit := 1.0
	if chest >= 0 and neck >= 0:
		var length := rig.get_bone_global_rest(neck).origin.distance_to(rig.get_bone_global_rest(chest).origin)
		fit = clampf(length/(0.23*1.8/1.81), 0.94, 1.08)
	for key: String in _cache[id]:
		var bone := key.get_slice(":",0)
		var index := rig.find_bone(bone)
		if index < 0:
			index = rig.find_bone(bone.replace(".", "_"))
		if index < 0:
			continue
		var anchor := BoneAttachment3D.new()
		rig.add_child(anchor)
		anchor.bone_idx = index
		var model := MeshInstance3D.new()
		model.name = id
		model.mesh = _cache[id][key]
		if key.contains(":"):
			anchor.set_meta("grip_mesh", key.get_slice(":",1))
			anchor.set_meta("side", bone.right(1))
		# Undo the exporter's bone roll; all offsets are relative to the joint.
		model.basis = rig.get_bone_global_rest(index).basis.inverse().scaled(Vector3.ONE * fit)
		anchor.add_child(model)
		nodes.append(anchor)
	update_grip(nodes, rig)
	return nodes


static func update_grip(nodes: Array[Node3D], rig: Skeleton3D) -> void:
	if not rig or not rig.get_parent():
		return
	for anchor in nodes:
		if not is_instance_valid(anchor) or not anchor.has_meta("grip_mesh"):
			continue
		var grip := rig.get_parent().find_child("Grip"+str(anchor.get_meta("side")), true, false) as Node3D
		var closed := grip == null or grip.visible
		anchor.visible = closed == (anchor.get_meta("grip_mesh") == "Grip")


class Tailor:
	const GOLD := 0xe7af58
	const DARK := 0x281b21
	const BELT := 0x512d1d
	const SCALE := 0.0018 / 1.81
	var cloth: int
	var trim: int
	var cut: int
	var item: String
	var pieces := {}
	var surface: SurfaceTool
	var cloth_look := "leather"
	var trim_look := "brass"

	func sew(id: String, recipe: Array) -> Dictionary:
		item = id
		cloth = recipe[1]
		trim = recipe[2]
		cut = recipe[3]
		choose_looks(recipe[0])
		match recipe[0]:
			"armor", "clothing": torso(recipe[0] == "clothing")
			"head": head()
			"belt":
				joint("Spine")
				band(-49,82,198,202,0.86,cloth)
				for y in [-46,26]:
					band(y,9,202,204,0.86,0x976037)
				for x in [-1,1]:
					for i in 3:
						gem(Vector3(x*(81+i*38),-8,-164+i*26),11,11,trim)
				band(-63,107,83,83,0.37,trim,-161)
				band(-54,89,71,71,0.37,DARK,-169)
				for x in [-1,1]:
					tube(Vector3(x*48,-33,-192),Vector3(0,19,-197),11,9,trim)
			"cloak": cape()
			"boots", "gloves":
				for sign_x: int in [-1, 1]:
					var side := ".R" if sign_x > 0 else ".L"
					if recipe[0] == "boots":
						boot(side, sign_x)
					else:
						glove(side, sign_x)
		var mat := CastleAtlas.body_material()
		var meshes := {}
		for key: String in pieces:
			var st: SurfaceTool = pieces[key]
			st.set_material(mat)
			st.generate_normals()
			st.index()
			meshes[key] = st.commit()
		return meshes

	func choose_looks(kind: String) -> void:
		match kind:
			"armor":
				match cut:
					2: cloth_look = "mail"
					3: cloth_look = "weave"
					4: cloth_look = "fur"
					5, 6, 8, 10, 12, 13, 14, 15: cloth_look = "steel"
					11: cloth_look = "scales"
			"clothing", "cloak":
				cloth_look = "weave"
			"head":
				if item in ["chain_helm"]:
					cloth_look = "mail"
				elif item.contains("helm") or item.contains("circlet"):
					cloth_look = "steel"
		if item in ["gauntlets_of_ogre_power", "bracers_of_defense"]:
			cloth_look = "steel"
		if kind == "clothing" or item == "travelers_cloak":
			trim_look = "weave"
		elif cut in [1, 2, 5, 7]:
			trim_look = "steel"
		elif cut == 4:
			trim_look = "leather"

	func look_of(color: int) -> String:
		if color == cloth:
			return cloth_look
		if color == trim:
			return trim_look
		return {GOLD: "brass", DARK: "leather", BELT: "leather"}.get(color, "weave")

	func joint(key: String) -> void:
		if not pieces.has(key):
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			st.set_smooth_group(-1)
			pieces[key] = st
		surface = pieces[key]

	# Tapered elliptical sections. Dimensions below are in rig millimetres.
	func tube(a: Vector3, b: Vector3, r: float, t: float, color: int, depth := 1.0, n := 14) -> void:
		var axis := (b-a).normalized()
		var u := axis.cross(Vector3.BACK)
		if u.length_squared() < 0.01:
			u = axis.cross(Vector3.UP)
		u = u.normalized()
		var v := axis.cross(u) * depth
		surface.set_color(CastleAtlas.grim(Color.hex((color << 8) | 255), 0.34, 0.38).srgb_to_linear())
		surface.set_uv(CastleAtlas.body_uv(look_of(color), 0.85))
		# Round parts are smooth, gems and plates keep their facets.
		surface.set_smooth_group(0 if n >= 10 else -1)
		var from := a.dot(axis)*SCALE
		var to := b.dot(axis)*SCALE
		var girth := (r+t)*0.5*(1.0+depth)*0.5*SCALE*TAU/n
		var prev := u
		for k in range(1, n+1):
			var angle := k*TAU/n
			var curr := u*cos(angle) + v*sin(angle)
			var p := a+prev*r
			var q := b+prev*t
			var h := a+curr*r
			var j := b+curr*t
			var spots := [p,q,h,h,q,j,a,p,h,b,j,q]
			for i in spots.size():
				var last: Vector3 = spots[i]
				surface.set_uv2(Vector2(to if i in [1,4,5,9,10,11] else from, girth*(k if i in [2,3,5,8,10] else k-1)))
				surface.add_vertex(last*SCALE)
			prev = curr

	func gem(p: Vector3, r: float, h: float, color: int, n := 5) -> void:
		tube(p-Vector3.UP*h,p,0.5,r,color,0.68,n)
		tube(p,p+Vector3.UP*h,r,0.5,color,0.68,n)

	func band(y: float, h: float, r: float, t: float, depth: float, color: int, z := 0.0) -> void:
		tube(Vector3(0,y,z),Vector3(0,y+h,z),r,t,color,depth,28)

	func star(p: Vector3, size: float, color: int) -> void:
		for i in 8:
			var d := Vector3(sin(i*PI/4),cos(i*PI/4),0)
			tube(p,p+d*size*(1.0 if i%2 == 0 else 0.65),size*0.18,1,color,0.6,4)
		gem(p+Vector3.FORWARD*6,size*0.33,size*0.35,color,8)

	func torso(under: bool) -> void:
		var inset := 11 if under else 0
		var z := -173 + inset
		var robe := item.begins_with("robe")
		joint("Chest")
		band(-50,134,177-inset,224-inset,0.75,cloth,-6)
		band(84,108,224-inset,214-inset,0.75,cloth,-6)
		band(192,54,214-inset,113-inset,0.735,cloth,-6)
		band(221,42,112-inset,110-inset,0.92,cloth)
		band(258,10,111-inset,112-inset,0.94,trim)
		var center := Vector3(0,85,z-8)
		for x in [-1,1]:
			var edge := Vector3(x*102,208,z+50)
			tube(edge,center,7,6,trim)
			if cut in [8,13,15]:
				tube(Vector3(0,4,z+6),Vector3(x*141,110,z+32),8,5,trim)
			if cut == 9:
				for i in 3:
					var p := Vector3(x*18,i*45+28,z-3)
					tube(p,p+Vector3(x*55,37,10),4,8,trim)
					gem(p+Vector3(x*58,41,11),10,17,trim)
			if cut == 12:
				for i in 2:
					tube(Vector3(-65,77+i*45,z-6),Vector3(65,77+i*45+x*108,z-6),11,11,trim,1,4)
			if cut in [0,3,6,7,9] or robe:
				tube(Vector3(x*5,-32,z+15),Vector3(x*4,110,z-4),8,6,trim)
		if cut in [1,3,7,11,16]:
			var spacing := 52
			for col in range(-3,4):
				var dx: int = col*spacing
				var dz := z + dx*dx*0.0021
				if cut == 7:
					tube(Vector3(dx,-49,dz+17),Vector3(dx,182,dz+12),25,25,trim,0.51,6)
					continue
				for row in 4:
					var p := Vector3(dx,20+row*spacing+(absi(col)%2)*14,dz)
					p.z += absf(p.y-94)*0.13
					match cut:
						1: gem(p,10,11,trim)
						3,11,16:
							gem(p,27,36,trim if (row+col)%2 == 0 else (0x354366 if cut == 16 else cloth),4)
		match cut:
			10: star(center,90,trim)
			13,15: gem(center,44,62,trim,4)
			14:
				for i in 4:
					var p := center+Vector3(sin(i*PI/2)*69,cos(i*PI/2)*62,0)
					gem(p,30,38,trim,4)
					gem(p+Vector3.FORWARD*7,22,30,[0xb92822,0x298457,0x8d39a4,0x2f98d1][i],4)
			4:
				for i in range(-3,4):
					gem(Vector3(i*42,197,z+15+i*i*6),42,70,0x85532d)
				for x in [-1,1]:
					gem(Vector3(x*47,147,z-20),17,42,trim)
		if item == "glamoured_studded_leather":
			gem(center,39,53,GOLD,4)
			gem(center+Vector3.FORWARD*8,31,44,0xae35cd,4)
		if item == "robe_of_the_archmagi":
			star(center,81,GOLD)
		if item == "travelers_clothes":
			tube(Vector3(-118,192,-110),Vector3(110,-25,-123),27,27,BELT)
		if cut in [0,3]:
			for i in 3:
				tube(Vector3(-30,i*48,z-5),Vector3(30,i*48,z-5),7,7,BELT)
		joint("Spine")
		band(-59,201,173-inset,191-inset,0.8,cloth,-3)
		band(-26,48,181-inset,185-inset,0.81,BELT if cut < 8 else trim)
		gem(Vector3(0,-3,-152+inset),37,33,GOLD,4)
		joint("Hips")
		var hem := -380 if robe else (-154 if cut == 2 else -75)
		band(hem,119-hem,236 if robe else 199-inset,174-inset,0.78,cloth)
		band(hem,17,238 if robe else 201-inset,236 if robe else 199-inset,0.79,trim)
		if cut in [6,8,10,12,13,14,15]:
			for i in 3:
				band(-60-i*42,58,214+i*9,196+i*9,0.80,cloth)
		for x: int in [-1,1]:
			joint("UpperArm.R" if x > 0 else "UpperArm.L")
			var rad := 112-inset
			var sleeve := 0xe2bf95 if item == "fine_clothes" else cloth
			band(-101,125,rad,rad-8,0.97,sleeve)
			band(24,58,rad-8,43,0.97,sleeve)
			band(-108,16,rad+1,rad,1,trim)
			# Lames over the shoulder: plate is worn in layers, one side heavier.
			if cut in [6,8,10,12,13,14,15]:
				for i in (4 if x > 0 else 3):
					var top := Vector3(x*(12+i*5),46-i*40,0)
					tube(top,top+Vector3(x*10,-50,0),rad-14+i*3,rad+13+i*2,cloth,1.02,20)
					tube(top+Vector3(x*10,-50,0),top+Vector3(x*11,-57,0),rad+14+i*2,rad+12+i*2,trim if i == 0 else cloth,1.02,20)
			if cut in [5,6,7,8,10,11,12,13,14,15] or under:
				tube(Vector3(29*x,-186,0),Vector3(0,-46,0),88-inset*0.45,94, sleeve)
				tube(Vector3(29*x,-196,0),Vector3(28*x,-180,0),91-inset*0.45,88-inset*0.45,trim)
			if cut == 13:
				tube(Vector3(67*x,3,0),Vector3(100*x,150,0),44,1,trim)

	func head() -> void:
		joint("Head")
		if item in ["goggles_of_night","eyes_of_the_eagle"]:
			band(141,24,105,109,1.09,cloth,11)
			for x: int in [-1,1]:
				var p := Vector3(x*44,146,-113)
				tube(p,p+Vector3.FORWARD*24,48,45,cloth,1,12)
				tube(p+Vector3.FORWARD*24,p+Vector3.FORWARD*31,36,28,trim,1,12)
				if item == "eyes_of_the_eagle":
					for i in 3:
						tube(p+Vector3.FORWARD*23,p+Vector3(x*(99-i*14),i*31+13,0),17,1,trim)
					gem(Vector3(0,129,-142),22,45,cloth)
			return
		if item in ["circlet_of_blasting","headband_of_intellect"]:
			band(184,26,113,112,1.22,cloth)
			if item == "circlet_of_blasting":
				star(Vector3(0,197,-138),62,cloth)
			gem(Vector3(0,197,-147),26,40,trim,4)
			return
		band(169,68,122,116,1.15,cloth)
		band(237,57,116,55,1.15,cloth)
		band(294,16,55,2,1.15,trim)
		band(164,14,125,123,1.16,trim)
		if item in ["hat_of_disguise","leather_cap"]:
			if item == "hat_of_disguise":
				band(163,20,213,194,1.04,cloth)
			else:
				band(162,13,105,98,0.69,cloth,-106)
			for i in (3 if item == "hat_of_disguise" else 1):
				var a := Vector3(95,187,-85)
				var b := Vector3(209,367-i*50,20)
				tube(a,a.lerp(b,0.62),5,34,[0xab3823,0x63324b,0x394365][i])
				tube(a.lerp(b,0.62),b,34,1,[0xab3823,0x63324b,0x394365][i])
			gem(Vector3(95,191,-99),26,26,GOLD)
			return
		band(24,155,99,111,0.77,cloth,54)
		for x: int in [-1,1]:
			tube(Vector3(x*109,6,7),Vector3(x*91,183,7),42,39,cloth,2.4)
			tube(Vector3(0,172,-147),Vector3(x*96,187,-88),12,8,trim)
			if item == "chain_helm":
				for i in 6:
					gem(Vector3(x*99,i*30,-84),19,19,trim)
		if item == "helm":
			band(3,110,93,117,1.1,cloth,-40)
			band(110,9,119,121,1.11,trim,-40)
			for i in range(-3,4):
				var p := Vector3(i*24,45,-163+i*i*3)
				tube(p,p+Vector3.UP*44,5,5,DARK)
		if item == "helm_of_comprehending_languages":
			gem(Vector3(0,221,-134),41,41,trim,9)

	func cape() -> void:
		joint("Chest")
		if item == "wings_of_flying":
			for x: int in [-1,1]:
				for i in 8:
					var a := Vector3(x*(64+33*i),128+35*i,196)
					var b := Vector3(x*(231+46*i),-696+89*i,364)
					tube(a,b,78,3,cloth,0.53)
					tube(a,a.lerp(b,0.62)+Vector3.BACK*48,76,2,trim,0.56)
			return
		band(199,61,223,142,0.83,0xc7a580 if item == "cloak" else cloth)
		gem(Vector3(0,201,-190),37,47,GOLD,6)
		gem(Vector3(0,201,-204),26,32,0xae1825 if item == "cloak" else trim)
		if item == "travelers_cloak":
			tube(Vector3(-235,117,206),Vector3(235,117,206),87,87,trim)
		for i in range(-4,5):
			var z := 216 - 6*i*i + 18*(i%2)
			var a := Vector3(i*43,229,z-46)
			var b := Vector3(i*57,-313,z+59)
			var c := Vector3(i*74,-899-21*(i%2),z+148)
			var shade := trim if absi(i)==4 else cloth
			tube(a,b,32,42,shade,0.58,6)
			tube(b,c,42,52,shade,0.58,6)
			tube(c,c+Vector3.DOWN*20,53,54,trim,0.58,6)
			if item == "cloak_of_displacement":
				tube(a+Vector3.BACK*39,c+Vector3(55,60,44),19,43,0x343858,0.6)

	func boot(side: String, x: int) -> void:
		joint("Foot"+side)
		band(-85,20,68,69,2.18,DARK,-62)
		band(-65,29,69,68,2.18,cloth,-62)
		band(-36,20,68,67,2.18,cloth,-62)
		band(-16,26,67,63,1.96,cloth,-45)
		band(10,32,60,58,1.42,cloth,-31)
		band(42,16,58,54,1.27,cloth,-19)
		band(-24,8,70,70,2.18,trim,-62)
		if item == "slippers_of_spider_climbing":
			star(Vector3(0,-8,-149),34,trim)
			return
		joint("Shin"+side)
		band(-419,301,70,84,1.06,cloth,6)
		# Cover the flared cuff built into the hero mesh.
		tube(Vector3(x*2,-244,12), Vector3(x*2,-127,12), 95,95,cloth,1.12,16)
		tube(Vector3(x*2,-160,12), Vector3(x*2,-149,12), 96,96,trim,1.13,16)
		band(-146,55,87,91,1.02,cloth)
		band(-109,19,92,92,1.02,trim)
		band(-329,26,82,83,1,trim)
		gem(Vector3(0,-316,-84),22,22,GOLD,4)
		match item:
			"boots_of_the_winterlands":
				star(Vector3(0,-211,-91),42,trim)
				for i in 12:
					gem(Vector3(74*sin(i*PI/6),-106,83*cos(i*PI/6)),20,42,trim)
			"winged_boots","boots_of_speed":
				for i in 5:
					tube(Vector3(x*76,-329,0),Vector3(x*130,-303+i*36,174-i*17),25,1,0xe6d5ca if item=="winged_boots" else trim)
			"boots_of_striding_and_springing":
				for i in 4:
					band(-387+i*17,12,79,79,1.1,0x888088)
			"boots_of_levitation":
				for i in 2:
					band(-311+i*45,8,91,92,1.2,0xb8a2ff)
			"boots_of_elvenkind":
				for i in 3:
					tube(Vector3(0,-306+i*44,-79),Vector3(x*62,-239+i*44,-52),16,3,trim)

	func glove(side: String, x: int) -> void:
		joint("LowerArm"+side)
		var a := Vector3(x*5,-37,-3)
		var b := Vector3(x*25,-249,-15)
		tube(a,b,81,68,cloth)
		for f: float in [0.0,0.78,0.94]:
			var r := 84-13*f
			tube(a.lerp(b,f),a.lerp(b,f+0.065),r,r,trim)
		if item == "bracers_of_defense":
			gem(Vector3(x*89,-132,-9),35,64,trim,4)
			return
		for pose: String in ["Open","Grip"]:
			joint("Hand"+side+":"+pose)
			var closed := pose == "Grip"
			var palm := Vector3(x*(31 if closed else 5),-80,-5)
			tube(Vector3(0,7,0),palm,33,28,cloth,1.76)
			tube(Vector3(0,-23,-31),Vector3(-x*24,-72,-56),21,17,cloth)
			tube(Vector3(-x*24,-72,-56),Vector3(-x*31,-104,-50),17,13,cloth)
			for i in 4:
				var p := palm+Vector3(0,2,i*23-34)
				var q := p+Vector3(-x*7,-21 if closed else -43,-2)
				var r := q+Vector3(-x*32,3 if closed else -32,0)
				tube(p,q,15,15,cloth)
				tube(q,r,15,13,cloth)
				if closed:
					tube(r,r+Vector3(-x*13,31,0),13,12,cloth)
				if item == "gauntlets_of_ogre_power":
					gem(p+Vector3(x*25,-1,0),14,18,trim)
			if item == "gloves_of_thievery":
				for i in 3:
					tube(Vector3(x*32,-33,i*17-20),palm+Vector3(x*30,0,i*22-25),4,2,trim)
