class_name FxCatalog
extends RefCounted
## Which effects belong to a spell, ability, item or hit, and how to play them.
##
## A recipe may have:
##   shot    [effect, size]: projectile that flies from the caster to the target
##   stream  [effect, size]: cone pointed from the caster at the target
##   fan     how many streams fill the cone
##   line    [effect, size]: streak as long as the whole path
##   hits    [[effect, size, hold seconds, place], ...] at the end point
##   colors  palette id; without it the damage type picks the palette
## Places: "ground" under the end point, "body" at the end point itself.
## Server-side callers use shot_seconds() to delay damage until the arrival.

const SPEED: float = 20.0
const MIN_SECONDS: float = 0.25
const MAX_SECONDS: float = 1.4
## Pause between missiles or rays of one spell.
const VOLLEY_GAP: float = 0.12
const BODY_DEPTH: float = 0.9
const GROUND_PROBE: float = 6.0

const PALETTES := {
	&"fire": [Color("ffd98a"), Color("ff7a26"), Color("d42a00")],
	&"cold": [Color("e6fbff"), Color("58c4ff"), Color("1f5fd6")],
	&"lightning": [Color("ffffff"), Color("8fd0ff"), Color("5a6bff")],
	&"thunder": [Color("f2f6ff"), Color("9fb4e8"), Color("5566b0")],
	&"acid": [Color("eaff8a"), Color("93d82a"), Color("3f8a10")],
	&"poison": [Color("d5ff9a"), Color("5ec23a"), Color("1f6e2a")],
	&"necrotic": [Color("cfa6ff"), Color("7a35c4"), Color("33105e")],
	&"radiant": [Color("fffbe0"), Color("ffd55e"), Color("e08a1a")],
	&"force": [Color("f3d9ff"), Color("b060ff"), Color("5a2bd6")],
	&"psychic": [Color("ffd6f2"), Color("ff5fb8"), Color("a01f7a")],
	&"heal": [Color("eaffd0"), Color("6fe07a"), Color("1f9a4a")],
	&"arcane": [Color("dbe8ff"), Color("5f8dff"), Color("2a3fd0")],
	&"nature": [Color("f0ffc0"), Color("8fcf3a"), Color("3f7f1a")],
	&"rage": [Color("ffb08a"), Color("ff3a1a"), Color("8a0a00")],
	&"air": [Color("ffffff"), Color("bfe6f2"), Color("6fa6c0")],
	&"steel": [Color("ffffff"), Color("ffe2b0"), Color("c08a50")],
}

const RECIPES := {
	# --- spells: attacks
	&"fire_bolt": {"shot": [&"flameball", 0.4], "hits": [[&"explosion", 0.5, 0.0, "body"]]},
	&"scorching_ray": {"shot": [&"projectile", 0.6], "hits": [[&"blast", 0.5, 0.0, "body"]]},
	&"chromatic_orb": {
		"shot": [&"mega_projectile", 0.6],
		"hits": [[&"blast", 1.0, 0.0, "body"], [&"hit_bits", 1.0, 0.0, "body"]],
	},
	&"ray_of_frost": {
		"shot": [&"projectile", 0.7],
		"hits": [[&"blast", 0.7, 0.0, "body"], [&"hit_bits", 0.8, 0.0, "body"]],
	},
	&"eldritch_blast": {"shot": [&"mega_projectile", 0.5], "hits": [[&"blast", 0.8, 0.0, "body"]]},
	&"magic_missile": {"shot": [&"projectile", 0.45], "hits": [[&"hit_bits", 0.7, 0.0, "body"]]},
	&"guiding_bolt": {
		"shot": [&"mega_projectile", 0.6],
		"hits": [[&"blast", 1.0, 0.0, "body"], [&"runespawn", 0.7, 0.8, "body"]],
	},
	&"chill_touch": {"shot": [&"projectile", 0.6], "hits": [[&"runespawn", 0.8, 0.6, "body"]]},
	&"acid_arrow": {
		"shot": [&"projectile", 0.7],
		"hits": [[&"blast", 0.8, 0.0, "body"], [&"hit_bits", 1.2, 0.0, "body"]],
	},
	&"inflict_wounds": {
		"hits": [[&"blast", 1.0, 0.0, "body"], [&"mega_fire", 0.5, 0.5, "ground"]],
	},
	# --- spells: saving throws and areas
	&"sacred_flame": {
		"hits": [[&"pillar", 0.9, 0.9, "ground"], [&"fire", 0.7, 0.8, "ground"]],
	},
	&"toll_the_dead": {"hits": [[&"rune", 0.7, 1.0, "ground"]]},
	&"poison_spray": {"stream": [&"flamethrower", 0.6], "hits": [[&"hit_bits", 0.8, 0.0, "body"]]},
	&"burning_hands": {"stream": [&"flamethrower", 0.75], "fan": 3},
	&"cone_of_cold": {"stream": [&"flamethrower", 1.4], "hits": [[&"blast", 1.2, 0.0, "body"]]},
	&"thunderwave": {
		"hits": [[&"ground_blast", 1.1, 0.0, "ground"], [&"blast", 1.0, 0.0, "body"]],
	},
	&"shatter": {
		"hits": [[&"ground_blast", 1.3, 0.0, "ground"], [&"blast", 1.6, 0.0, "body"]],
	},
	&"fireball": {
		"shot": [&"flameball", 0.7],
		"hits": [[&"ground_explosion", 2.6, 0.0, "ground"], [&"ground_blast", 2.4, 0.0, "ground"]],
		"embers": 5,
	},
	&"lightning_bolt": {"line": [&"mega_projectile", 0.7], "flash": [&"muzzle_flash", 0.8]},
	# --- spells: healing, control, utility
	&"cure_wounds": {"colors": &"heal", "hits": [[&"rune_area", 0.7, 1.0, "ground"]]},
	&"healing_word": {"colors": &"heal", "hits": [[&"runespawn", 0.9, 1.0, "body"]]},
	&"heal": {
		"colors": &"heal",
		"hits": [[&"rune_area", 0.8, 1.2, "ground"], [&"pillar", 0.8, 1.0, "ground"]],
	},
	&"hold_person": {"colors": &"psychic", "hits": [[&"rune_area", 0.7, 2.2, "ground"]]},
	&"charm": {"colors": &"psychic", "hits": [[&"runespawn", 0.9, 1.2, "body"]]},
	&"guidance": {"colors": &"radiant", "hits": [[&"runespawn", 0.8, 1.0, "body"]]},
	&"invisibility": {"colors": &"air", "hits": [[&"blast", 1.0, 0.0, "body"]]},
	&"fly": {
		"colors": &"air",
		"hits": [[&"ground_blast", 0.8, 0.0, "ground"], [&"pillar", 0.7, 0.8, "ground"]],
	},
	# --- class abilities
	&"second_wind": {"colors": &"heal", "hits": [[&"pillar", 0.7, 0.8, "ground"]]},
	&"action_surge": {"colors": &"radiant", "hits": [[&"ground_blast", 0.7, 0.0, "ground"]]},
	&"bardic_inspiration": {"colors": &"psychic", "hits": [[&"runespawn", 1.0, 1.2, "body"]]},
	&"cunning_action": {"colors": &"air", "hits": [[&"ground_blast", 0.5, 0.0, "ground"]]},
	&"flurry_of_blows": {"colors": &"air", "hits": [[&"blast", 0.7, 0.0, "body"]]},
	&"patient_defense": {"colors": &"arcane", "hits": [[&"rune_area", 0.6, 1.0, "ground"]]},
	&"hunters_mark": {"colors": &"nature", "hits": [[&"rune", 0.6, 1.2, "ground"]]},
	&"rage": {
		"colors": &"rage",
		"hits": [[&"ground_blast", 0.8, 0.0, "ground"], [&"mega_fire", 0.6, 0.9, "ground"]],
	},
	&"paladins_smite": {"colors": &"radiant", "hits": [[&"rune", 0.6, 1.0, "ground"]]},
	&"divine_spark": {
		"colors": &"radiant", "shot": [&"projectile", 0.7],
		"hits": [[&"blast", 1.0, 0.0, "body"]],
	},
	&"turn_undead": {
		"colors": &"radiant",
		"hits": [[&"ground_blast", 2.6, 0.0, "ground"], [&"pillar", 1.0, 1.0, "ground"]],
	},
	&"abjure_foes": {
		"colors": &"radiant",
		"hits": [[&"ground_blast", 2.6, 0.0, "ground"], [&"rune_area", 0.9, 1.0, "ground"]],
	},
	&"wild_shape": {
		"colors": &"nature",
		"hits": [[&"blast", 1.2, 0.0, "body"], [&"pillar", 0.9, 0.7, "ground"]],
	},
	&"summon": {"colors": &"arcane", "hits": [[&"rune", 0.9, 1.2, "ground"]]},
	# --- weapons and items
	&"smite_hit": {
		"colors": &"radiant",
		"hits": [[&"explosion", 0.7, 0.0, "body"], [&"pillar", 0.6, 0.3, "ground"]],
	},
	&"sip": {"hits": []},  # Audio only, separate from the potion’s magical effect.
	&"critical": {"colors": &"steel", "hits": [[&"blast", 0.7, 0.0, "body"], [&"hit_bits", 0.9, 0.0, "body"]]},
	&"magic_hit": {"hits": [[&"blast", 0.6, 0.0, "body"]]},
	&"flask": {
		"shot": [&"flameball", 0.25],
		"hits": [[&"explosion", 0.5, 0.0, "body"], [&"fire", 0.6, 1.2, "ground"]],
	},
	&"bolt": {"shot": [&"projectile", 0.6], "hits": [[&"blast", 0.8, 0.0, "body"]]},
}
## Spells known only to items share a recipe with a close relative.
const ALIASES := {
	&"potion": &"cure_wounds",
	&"hold_monster": &"hold_person", &"web": &"hold_person",
	&"fear": &"toll_the_dead", &"charm_person": &"charm", &"charm_monster": &"charm",
	&"animal_friendship": &"charm", &"mass_cure_wounds": &"heal",
	&"polymorph": &"wild_shape",
	&"wand_of_magic_missiles": &"magic_missile", &"wand_of_fireballs": &"fireball",
	&"wand_of_lightning_bolts": &"lightning_bolt", &"javelin_of_lightning": &"lightning_bolt",
	&"staff_of_thunder_and_lightning": &"lightning_bolt", &"staff_of_fire": &"fireball",
	&"staff_of_frost": &"cone_of_cold", &"circlet_of_blasting": &"scorching_ray",
	&"staff_of_withering": &"inflict_wounds",
}


static func recipe_id(id: StringName) -> StringName:
	var known: StringName = ALIASES.get(id, id)
	return known if RECIPES.has(known) else &""


static func has_shot(id: StringName) -> bool:
	return (RECIPES.get(recipe_id(id), {}) as Dictionary).has("shot")


## Time until the projectile lands; zero for effects that need no flight.
static func shot_seconds(id: StringName, distance: float) -> float:
	return clampf(distance / SPEED, MIN_SECONDS, MAX_SECONDS) if has_shot(id) else 0.0


static func is_drink(item_id: StringName) -> bool:
	return String(item_id).begins_with("potion_") or String(item_id).begins_with("elixir_")


## Recipe and palette of a used item: {"id": ..., "type": ...}, or empty.
static func for_item(item_id: StringName, effects: Array) -> Dictionary:
	var named := recipe_id(StringName(String(item_id).trim_prefix("spell_scroll_")))
	var out := {}
	for raw in effects:
		if not raw is Dictionary:
			continue
		var effect := raw as Dictionary
		match str(effect.get("type", "")):
			"damage":
				var type := StringName(str(effect.get("damage_type", "")))
				var thrown := item_id in [&"alchemists_fire", &"acid", &"holy_water"]
				var fallback: StringName = &"flask" if thrown else &"bolt"
				return {"id": named if named != &"" else fallback, "type": type}
			"heal":
				var drunk := is_drink(item_id)
				var healing: StringName = &"potion" if drunk else &"cure_wounds"
				out = {"id": named if named != &"" else healing, "type": &"heal"}
			_:
				var spell := recipe_id(StringName(str(effect.get("spell", ""))))
				if out.is_empty() and spell != &"":
					out = {"id": spell, "type": &""}
	if out.is_empty() and named != &"":
		out = {"id": named, "type": &""}
	return out


## Basis whose X axis looks along the heading; effects point that way.
static func facing(heading: Vector3) -> Basis:
	var x := heading.normalized()
	var side := x.cross(Vector3.UP)
	side = side.normalized() if side.length_squared() > 0.0001 else Vector3.BACK
	return Basis(x, side.cross(x), side)


# --- every peer: playing ----------------------------------------------------

## `seconds` is the flight time of a shot, `count` the missiles in a volley.
static func play(
	parent: Node, id: StringName, damage_type: StringName, from: Vector3, to: Vector3,
	seconds: float = 0.0, missed: bool = false, count: int = 1, delay: float = 0.0,
	follow: Node3D = null
) -> void:
	if id == &"sip":
		FxSound.play(parent, "drink", to)
		return
	var recipe: Dictionary = RECIPES.get(recipe_id(id), {})
	if recipe.is_empty() or parent == null:
		return
	var palette: Array = PALETTES.get(recipe.get("colors", damage_type), PALETTES[&"arcane"])
	var voice: StringName = recipe.get("colors", damage_type)
	var cast := FxSound.cast_of(id, voice)
	var impact := FxSound.impact_of(id, voice)
	if recipe.has("shot") and seconds > 0.0:
		for index in maxi(1, count):
			var shot := _shot(recipe, palette, from, to, seconds, index, count)
			shot.delay = delay + VOLLEY_GAP * index
			FxSound.play(parent, cast, from, shot.delay)
			if missed:
				shot.arrived.connect(_place.bind(parent, [&"hit_bits", 0.5, 0.0, "body"], palette, to, null))
				shot.arrived.connect(_sound.bind(parent, "fizzle", to))
			else:
				shot.arrived.connect(_land.bind(parent, recipe, palette, to, null))
				shot.arrived.connect(_sound.bind(parent, impact, to))
			parent.add_child(shot)
		return
	if missed:
		_place(parent, [&"hit_bits", 0.5, 0.0, "body"], palette, to, follow)
		FxSound.play(parent, "fizzle", to)
		return
	var path := to - from
	if recipe.has("stream") or recipe.has("line"):
		FxSound.play(parent, cast, from)
	FxSound.play_impact(parent, impact, to)
	if recipe.has("stream"):
		var fan := int(recipe.get("fan", 1))
		for index in fan:
			var turn := (float(index) - float(fan - 1) * 0.5) * SpellArea.CONE_HALF_ANGLE * 0.75
			_aimed(parent, recipe["stream"], palette, from, path.rotated(Vector3.UP, turn), 0.7)
	if recipe.has("flash"):
		_aimed(parent, recipe["flash"], palette, from, path, 0.0)
	if recipe.has("line"):
		_line(parent, recipe["line"], palette, from, path)
	_land(parent, recipe, palette, to, follow)


static func _sound(parent: Node, sound: String, at: Vector3) -> void:
	if is_instance_valid(parent):
		FxSound.play_impact(parent, sound, at)


static func swing(parent: Node, at: Vector3, yaw: float, size: float, tint: Color) -> void:
	var colors := [Color.WHITE, tint, tint.darkened(0.45)]
	var arc := FxEffect.create(&"swing", colors, size)
	parent.add_child(arc)
	arc.global_position = at
	arc.rotation = Vector3(0.0, yaw + PI, 0.0)


static func hit_mark(parent: Node, at: Vector3, size: float) -> void:
	_place(parent, [&"hit_mark", size, 0.0, "body"], PALETTES[&"steel"], at, null)


static func _shot(
	recipe: Dictionary, palette: Array, from: Vector3, to: Vector3,
	seconds: float, index: int, count: int
) -> FxShot:
	var shot := FxShot.new()
	shot.start_point = from
	shot.end_point = to
	shot.seconds = seconds
	shot.body = FxEffect.create(recipe["shot"][0], palette, recipe["shot"][1], -1.0)
	if count > 1:
		var spread := from.distance_to(to) * 0.18
		var turn := (float(index) / float(count - 1) - 0.5) * 2.0
		shot.bend = facing(to - from).z * turn * spread + Vector3.UP * spread * 0.4
	return shot


static func _land(
	parent: Node, recipe: Dictionary, palette: Array, to: Vector3, follow: Node3D
) -> void:
	for hit: Array in recipe.get("hits", []):
		_place(parent, hit, palette, to, follow)
	for index in int(recipe.get("embers", 0)):
		var angle := TAU * index / float(recipe["embers"]) + randf_range(-0.4, 0.4)
		var spot := to + Vector3(cos(angle), 0.0, sin(angle)) * randf_range(1.0, 3.2)
		_place(parent, [&"fire", randf_range(0.5, 0.9), randf_range(1.2, 2.2), "ground"], palette, spot, null)


static func _place(
	parent: Node, hit: Array, palette: Array, to: Vector3, follow: Node3D
) -> void:
	if not is_instance_valid(parent) or not parent.is_inside_tree():
		return
	var node := FxEffect.create(hit[0], palette, hit[1], hit[2])
	var place := ground_below(parent, to) if hit[3] == "ground" else _before_body(parent, to)
	if follow != null:
		# The effect sits at the feet of its creature and walks with it.
		node.follow = follow
		var offset := place - follow.global_position
		if hit[3] == "ground":
			offset = Vector3(0.0, offset.y, 0.0)
		parent.add_child(node)
		node.global_position = follow.global_position
		node.lift(offset)
		return
	parent.add_child(node)
	node.global_position = place


## A burst inside a body is hidden by it, so it moves a little to the camera.
static func _before_body(parent: Node, point: Vector3) -> Vector3:
	var camera := parent.get_viewport().get_camera_3d()
	if camera == null:
		return point
	return point.move_toward(camera.global_position, BODY_DEPTH)


static func _aimed(
	parent: Node, part: Array, palette: Array, from: Vector3, path: Vector3, hold: float
) -> void:
	var node := FxEffect.create(part[0], palette, part[1], hold)
	parent.add_child(node)
	node.global_position = from
	if path.length_squared() > 0.0001:
		node.global_basis = facing(path)


static func _line(
	parent: Node, part: Array, palette: Array, from: Vector3, path: Vector3
) -> void:
	var length := path.length()
	if length < 0.1:
		return
	# A streak fades toward its tail, so a second one covers the caster's end.
	for heading: Vector3 in [path, -path]:
		var node := FxEffect.create(part[0], palette, part[1], 0.25)
		# The mega projectile is 3 units long at size 1.
		node.stretch = length / (3.0 * float(part[1]))
		parent.add_child(node)
		node.global_position = from + path * 0.5
		node.global_basis = facing(heading)
	for step in 6:
		_place(parent, [&"hit_bits", 0.8, 0.0, "body"], palette, from + path * ((step + 0.5) / 6.0), null)


static func ground_below(node: Node, point: Vector3) -> Vector3:
	var query := PhysicsRayQueryParameters3D.create(
		point + Vector3.UP * 0.3, point + Vector3.DOWN * GROUND_PROBE, 1
	)
	var found := node.get_viewport().find_world_3d().direct_space_state.intersect_ray(query)
	return found.get("position", point + Vector3.DOWN) + Vector3.UP * 0.03
