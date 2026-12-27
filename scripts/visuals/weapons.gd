extends RefCounted
## Local space of AIRPG weapon GLBs: +Y up, -Z towards the shield face.
## Keep animation-compatible bases and change trim per instance, never the shared material.
const MODELS := {
	"animated_shield": "shield",
	"arrow_catching_shield": "shield",
	"battleaxe": "battleaxe",
	"berserker_axe": "greataxe",
	"blowgun": "quarterstaff",
	"club": "club",
	"dagger": "dagger",
	"dagger_of_venom": "dagger",
	"dagger_plus_1": "dagger",
	"dancing_sword": "sword",
	"dart": "javelin",
	"defender_longsword": "sword",
	"dragon_slayer_longsword": "sword",
	"dwarven_thrower": "battleaxe",
	"energy_bow": "longbow",
	"flail": "flail",
	"flame_tongue_longsword": "sword",
	"frost_brand_longsword": "sword",
	"giant_slayer_longsword": "sword",
	"glaive": "spear",
	"greataxe": "greataxe",
	"greatclub": "greatclub",
	"greatsword": "greatsword",
	"halberd": "halberd",
	"hammer_of_thunderbolts": "maul",
	"hand_crossbow": "hand_crossbow",
	"handaxe": "handaxe",
	"heavy_crossbow": "crossbow",
	"holy_avenger_longsword": "sword",
	"javelin": "javelin",
	"javelin_of_lightning": "javelin",
	"lance": "spear",
	"light_crossbow": "crossbow",
	"light_hammer": "hammer",
	"longbow": "longbow",
	"longsword": "sword",
	"longsword_plus_1": "sword",
	"longsword_plus_2": "sword",
	"longsword_plus_3": "sword",
	"luck_blade_longsword": "sword",
	"mace": "mace",
	"mace_of_disruption": "mace",
	"mace_of_smiting": "mace",
	"mace_of_terror": "mace",
	"maul": "maul",
	"morningstar": "mace",
	"nine_lives_stealer": "sword",
	"oathbow": "longbow",
	"pike": "spear",
	"quarterstaff": "quarterstaff",
	"quarterstaff_of_the_acrobat": "quarterstaff",
	"rapier": "rapier",
	"rod_of_lordly_might": "mace",
	"scimitar": "scimitar",
	"scimitar_of_speed": "scimitar",
	"sentinel_shield": "shield",
	"shield": "shield",
	"shield_of_missile_attraction": "shield",
	"shield_of_the_cavalier": "shield",
	"shield_plus_1": "shield",
	"shield_plus_2": "shield",
	"shield_plus_3": "shield",
	"shortbow": "shortbow",
	"shortsword": "shortsword",
	"sickle": "sickle",
	"sling": "club",
	"spear": "spear",
	"spellguard_shield": "shield",
	"staff_of_fire": "staff",
	"staff_of_frost": "staff",
	"staff_of_healing": "staff",
	"staff_of_power": "staff",
	"staff_of_striking": "staff",
	"staff_of_the_magi": "staff",
	"staff_of_the_woodlands": "staff",
	"staff_of_thunder_and_lightning": "staff",
	"staff_of_withering": "staff",
	"sun_blade_longsword": "sword",
	"sword_of_life_stealing": "sword",
	"sword_of_sharpness": "sword",
	"sword_of_wounding": "sword",
	"thunderous_greatclub": "greatclub",
	"trident": "trident",
	"trident_of_fish_command": "trident",
	"vicious_greatsword": "greatsword",
	"vorpal_sword": "sword",
	"wand_of_binding": "wand",
	"wand_of_enemy_detection": "wand",
	"wand_of_fear": "wand",
	"wand_of_fireballs": "wand",
	"wand_of_healing": "wand",
	"wand_of_lightning_bolts": "wand",
	"wand_of_magic_detection": "wand",
	"wand_of_magic_missiles": "wand",
	"wand_of_paralysis": "wand",
	"wand_of_polymorph": "wand",
	"wand_of_secrets": "wand",
	"wand_of_the_war_mage_plus_1": "wand",
	"wand_of_the_war_mage_plus_2": "wand",
	"wand_of_the_war_mage_plus_3": "wand",
	"wand_of_web": "wand",
	"wand_of_wonder": "wand",
	"war_pick": "hammer",
	"warhammer": "hammer",
	"weapon_of_warning_longsword": "sword",
	"whip": "flail",
}


static func model_for(id: String) -> String:
	return MODELS.get(id, "")


static func _mesh(parent: Node3D, shape: Mesh, center: Vector3, color: Color) -> MeshInstance3D:
	var part := MeshInstance3D.new()
	part.mesh = shape
	var mat := StandardMaterial3D.new()
	mat.albedo_color = color
	mat.metallic = 0.24
	mat.roughness = 0.67
	part.material_override = mat
	parent.add_child(part)
	part.position = center
	return part


static func _rod(parent: Node3D, a: Vector3, b: Vector3, r: float, c: Color, taper := 1.0) -> void:
	var shape := CylinderMesh.new()
	shape.radial_segments = 8
	shape.rings = 0
	shape.bottom_radius = r
	shape.top_radius = r * taper
	shape.height = a.distance_to(b)
	var part := _mesh(parent, shape, (a + b) / 2, c)
	part.quaternion = Quaternion(Vector3.UP, a.direction_to(b))


static func _gem(parent: Node3D, p: Vector3, size: Vector3, c: Color) -> void:
	var shape := SphereMesh.new()
	shape.radial_segments = 6
	shape.rings = 3
	shape.radius = 1.0
	shape.height = 2.0
	_mesh(parent, shape, p, c).scale = size


static func _hide_base(prop: Node3D) -> void:
	for mesh in prop.find_children("*", "MeshInstance3D", true, false):
		mesh.hide()


# Slightly convex kite shield with a separate rim, rear grip and painted face.
static func _shield(prop: Node3D, id: String) -> void:
	_hide_base(prop)
	var edge := PackedVector2Array([
		Vector2(0, .33), Vector2(.235, .25), Vector2(.215, .01),
		Vector2(.15, -.17), Vector2(0, -.34), Vector2(-.15, -.17),
		Vector2(-.215, .01), Vector2(-.235, .25)])
	var brass := Color("bf9558") if id not in ["shield_plus_1", "arrow_catching_shield"] else Color("aab5bd")
	var paint := SurfaceTool.new()
	paint.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in edge.size():
		var a := Vector3(edge[i].x, edge[i].y, -.08)
		var b := Vector3(edge[i - 1].x, edge[i - 1].y, -.08)
		_rod(prop, a, b, .017, brass)
		for p: Vector3 in [a, b, Vector3(0, 0, -.145)]:
			paint.set_uv(Vector2(.5 + p.x * 1.36, .5 - p.y * 1.22))
			paint.add_vertex(p)
	paint.generate_normals()
	var front := _mesh(prop, paint.commit(), Vector3.ZERO, Color.WHITE)
	var mat := front.material_override as StandardMaterial3D
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	var path := "res://assets/items/icons/" + id + ".png"
	if ResourceLoader.exists(path):
		mat.albedo_texture = load(path)
	else:
		mat.albedo_color = Color("4a5364")
	var back := front.duplicate() as MeshInstance3D
	prop.add_child(back)
	back.position.z = .022
	back.material_override = StandardMaterial3D.new()
	back.material_override.albedo_color = Color("593d2e")
	back.material_override.cull_mode = BaseMaterial3D.CULL_DISABLED
	_rod(prop, Vector3.DOWN*.102, Vector3.UP*.102, .019, Color("623726"))
	for s in [-1.0, 1.0]:
		_rod(prop, Vector3.UP*.102*s, Vector3.UP*.102*s + Vector3.FORWARD*.108, .016, brass)
	if id == "arrow_catching_shield":
		for i in 3:
			var anchor := Vector3(0, .14 - i*.115, -.115)
			_rod(prop, anchor, anchor + Vector3(.16, .045, -.24), .007, Color("865035"))


# Colour families sampled from the illustrated equipment, grouped by motif.
static func _accent(id: String) -> Color:
	for token in ["venom", "woodlands", "luck", "wand_of_healing", "fish_command"]:
		if id.contains(token): return Color("98c755")
	for token in ["flame", "fire", "wounding", "vicious", "vorpal", "enemy", "power", "dragon", "berserker", "acrobat", "life_stealing", "lordly"]:
		if id.contains(token): return Color("e23f27")
	for token in ["frost", "lightning", "speed", "dancing", "paralysis", "thunderous", "magic_detection", "defender"]:
		if id.contains(token): return Color("7fbbff")
	for token in ["terror", "energy", "fear", "insect", "nine_lives", "withering", "the_magi", "magic_missiles"]:
		if id.contains(token): return Color("b064d2")
	return Color("f8cb69")


static func _focus(prop: Node3D, id: String, wand: bool, c: Color) -> void:
	var crown := Node3D.new()
	prop.add_child(crown)
	crown.position.y = .272 if wand else .84
	crown.scale = Vector3.ONE * (.052 if wand else .105)
	var gold := Color("dca24e")
	if id.contains("frost") or id.contains("web") or id.contains("lightning"):
		gold = Color("b5cfda")
	var spikes := id.contains("striking") or id.contains("frost") or id.contains("war_mage") or id.contains("web")
	var count := 8 if spikes else 2
	if id.contains("war_mage"):
		count = 2 + int(id.right(1)) * 2
		if id.ends_with("_1"): gold = Color("c6b8b5")
		if id.ends_with("_3"): c = Color("759bef")
	for i in count:
		var axis := Vector3.RIGHT.rotated(Vector3.BACK, TAU*i/count)
		if spikes:
			_rod(crown, axis*.21, axis, .13, gold, 0.0)
		else:
			_rod(crown, Vector3.DOWN*.55, axis*.65, .106, gold)
			_rod(crown, axis*.65, axis*.43 + Vector3.UP*.75, .11, gold, 0.0)
	_gem(crown, Vector3.ZERO, Vector3(.47, .64, .43), c)
	if id.contains("enemy") or id.contains("secrets"):
		_gem(crown, Vector3.FORWARD*.41, Vector3(.09, .33, .09), Color("291529"))
	if id.contains("woodlands") or id.contains("withering"):
		for i in 5:
			var point := Vector3(.82, 0, 0).rotated(Vector3.BACK, TAU*i/5)
			_gem(crown, point, Vector3(.24, .43, .19), c)

	if id.ends_with("binding") or id.ends_with("paralysis") or id.ends_with("wonder"):
		var last := Vector3(0, -.76, .59)
		var rainbow := [Color("dc6043"), Color("f6c451"), Color("88c46e"), Color("6388cf"), Color("aa62bf")]
		for i in range(1, 25):
			var phase := float(i) / 24.0
			var pt := Vector3(.59*sin(phase*TAU*2), phase*1.52-.76, .59*cos(phase*TAU*2))
			var enamel: Color = rainbow[i%5] if id.ends_with("wonder") else c
			_rod(crown, last, pt, .095, enamel)
			last = pt
	elif id.ends_with("fire") or id.ends_with("fireballs"):
		for x in [-1, 0, 1]:
			_rod(crown, Vector3(x*.28,.25,0), Vector3(.19 + x*.35, 1.03 - absf(x)*.32,0), .21, c, .0)
	elif id.contains("lightning"):
		_rod(crown, Vector3(-.85,.35,0), Vector3(.17,.86,0), .16, c, .08)
		_rod(crown, Vector3(.05,.73,0), Vector3(-.16,.36,0), .12, c)
		_rod(crown, Vector3(-.16,.36,0), Vector3(.91,.91,0), .17, c, .0)
	elif id.contains("magic_missiles"):
		for x in [-1, 1]:
			_gem(crown, Vector3(.71*x,.70,0), Vector3(.2,.47,.2), c)
	elif id.contains("web"):
		for i in 8:
			var a := Vector3(.71,0,0).rotated(Vector3.BACK, TAU*i/8)
			var b := a.rotated(Vector3.BACK, TAU/8)
			_rod(crown, a, b, .053, gold)
	elif id.contains("the_magi"):
		for i in 6:
			var a := Vector3(.65,0,0).rotated(Vector3.BACK, TAU*i/6)
			_gem(crown, a, Vector3.ONE*.18, Color.from_hsv(i/6.0, .72, .88))


static func decorate(prop: Node3D, id: String, model: String) -> void:
	if id.is_empty() or model != model_for(id) or model.is_empty():
		return
	var c := _accent(id)
	var brass := Color("c69348")
	var hide := Color("703c25")
	var steel := Color("99959a")
	match model:
		"shield":
			_shield(prop, id)
		"staff", "wand":
			_focus(prop, id, model == "wand", c)
		"sword", "dagger", "greatsword", "shortsword", "scimitar":
			var y := .055
			if model == "dagger": y = .042
			if model == "greatsword": y = .075
			var r := .018 if model == "dagger" else .029
			_gem(prop, Vector3.UP*y, Vector3(r, r*1.32, r), brass)
			_gem(prop, Vector3.UP*y, Vector3(r*1.16, r, r*.70), c)
			if id.contains("_plus_"):
				for i in int(id.right(1)):
					_gem(prop, Vector3.UP*(y + .065 + i*.06), Vector3(.014, .023, .012), c)
			elif id not in ["dagger", "greatsword", "shortsword", "scimitar", "longsword"]:
				var length := .52 if model != "dagger" else .19
				if model == "scimitar": length = .22
				for side in [-1, 1]:
					var a := Vector3((.010 if model == "dagger" else .012)*side, y + .02, 0)
					_rod(prop, a, a + Vector3.UP*length, .007, c, .0)
		"longbow":
			if id != "longbow":
				for s in [-1, 1]:
					var a := Vector3(0, .29*s, .03)
					_gem(prop, a, Vector3(.032, .079, .042), c)
					_rod(prop, a, Vector3(0, .51*s, .025), .021, brass, .0)
		"crossbow":
			if id == "heavy_crossbow": prop.scale *= Vector3(1.28, 1.13, 1.15)
		"quarterstaff":
			if id == "blowgun":
				_hide_base(prop)
				_rod(prop, Vector3.DOWN*.16, Vector3.UP*.60, .018, hide)
				for y in [-.16, .04, .42, .59]:
					_rod(prop, Vector3.UP*y, Vector3.UP*(y+.03), .022, brass)
			elif id.contains("acrobat"):
				_rod(prop, Vector3.UP*.36, Vector3(.06,.19,.23), .032, c, .0)
		"club", "flail":
			if id in ["sling", "whip"]:
				_hide_base(prop)
				_rod(prop, Vector3.DOWN*.1, Vector3.UP*.14, .018, hide)
				var prev := Vector3.UP*.14
				for i in 24:
					var a := (i+1)*TAU/24
					var p := Vector3(0, .14+.21*sin(a), .14*(1-cos(a)))
					_rod(prop, prev, p, .009, hide)
					prev = p
				if id == "sling":
					_gem(prop, Vector3(0,.14,.28), Vector3(.043,.06,.044), steel)
				else:
					_rod(prop, prev, Vector3(0,-.44,.14), .009, hide, 0.0)
		"spear", "javelin":
			if id == "dart": prop.scale *= .38
			if id == "pike": prop.scale.y *= 1.32
			if id == "lance": _rod(prop, Vector3.UP*.23, Vector3.UP*1.51, .089, brass, .0)
			if id == "glaive": _gem(prop, Vector3.UP*1.04, Vector3(.022,.21,.071), steel)
			if id in ["javelin", "spear", "glaive", "javelin_of_lightning"]:
				var tip := .43 if model == "javelin" else .78
				_rod(prop, Vector3.UP*tip, Vector3(.05,tip-.23,.13), .025, Color("ab3121") if id != "javelin_of_lightning" else c, .0)
		"hammer", "maul", "mace", "battleaxe", "greataxe", "trident", "greatclub":
			var h := .5
			if model == "maul": h = .8
			if model == "greataxe": h = .84
			if model in ["greatclub","trident"]: h = .98
			if id == "war_pick":
				_rod(prop, Vector3.UP*h, Vector3(0,.43,.26), .04, steel, 0.0)
			if id in ["morningstar","mace_of_smiting","mace_of_disruption","mace_of_terror"]:
				for i in 8:
					_rod(prop, Vector3.UP*h, Vector3.UP*h + Vector3(.136,0,0).rotated(Vector3.UP,i*TAU/8), .03, steel if id == "morningstar" else c, .0)
			if id.contains("_") or id in ["warhammer","dwarven_thrower"]:
				_gem(prop, Vector3.UP*h, Vector3(.056,.039,.036), c)
