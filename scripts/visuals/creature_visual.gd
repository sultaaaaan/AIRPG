class_name CreatureVisual
extends Node3D
## Animated model of the node it is a child of. Purely visual.
##
## It only observes its host: position changes drive idle/walk/run (so remote
## copies work), `is_alive`, `health_changed` and `acted` drive the rest. The
## host's old `Body` node stays as an invisible stand-in: scripts keep setting
## its visibility, scale and material, and this node copies them to the model.
##
## Models and weapons are chosen in VisualCatalog.

const OPAQUE := preload("res://assets/materials/creature.gdshader")
const FADED := preload("res://assets/materials/creature_fade.gdshader")
const SPEEDS_FILE := "res://assets/models/creatures/gait_speeds.json"
const NODE_NAME := "Visual"

const LOOK_REFRESH: float = 0.2
const TELEPORT_SPEED: float = 30.0
const HIT_DELAY: float = 0.22
const FLASH_SECONDS: float = 0.22
const CORPSE_SECONDS: float = 6.0
const CORPSE_FADE: float = 1.0
## Distance at which a merchant or villager turns to a hero.
const RESIDENT_NOTICE: float = 6.0
const MAX_QUEUE: int = 3
const LOOPS := ["idle", "walk", "run", "swim", "climb", "fly", "fall"]

## Tried in order when a model lacks the clip; then any clip whose name
## contains the first word.
const CLIP_FALLBACKS := {
	&"combat_idle_2h": [&"combat_idle"], &"combat_idle_claw": [&"combat_idle"],
	&"combat_idle_bow": [&"combat_idle"], &"combat_idle_crossbow": [&"combat_idle"],
	&"combat_idle": [&"idle"], &"fly_idle": [&"idle"], &"swim_idle": [&"swim", &"idle"],
	&"run": [&"walk"], &"walk": [&"run"], &"fly": [&"run", &"walk"], &"swim": [&"walk"],
	&"climb": [&"walk"], &"jump": [&"fall", &"idle"], &"fall": [&"jump", &"idle"],
	&"attack": [&"attack_claw", &"attack_slash"], &"attack_slash2": [&"attack_slash", &"attack"],
	&"attack_slash": [&"attack"], &"attack_heavy": [&"attack_slash", &"attack"],
	&"attack_stab": [&"attack"], &"attack_claw": [&"attack"], &"attack_punch": [&"attack"],
	&"fly_attack": [&"attack"], &"shoot_bow": [&"cast", &"attack"],
	&"shoot_crossbow": [&"cast", &"attack"], &"throw": [&"attack"], &"cast": [&"attack"],
	&"death": [&"die"], &"hit": [&"hurt"],
}
## Shots leave at once, so ranged clips start shortly before the release:
## clip -> [start position, playback speed].
const QUICK_START := {&"shoot_bow": [0.16, 1.4], &"shoot_crossbow": [0.22, 1.2], &"throw": [0.14, 1.3]}
## Clip -> size of the arc left by the swing; it starts just before the hit.
const SWING_CLIPS := {
	&"attack_slash": 1.0, &"attack_slash2": 1.0, &"attack_heavy": 1.25, &"attack_claw": 0.7,
}
const SWING_DELAY: float = 0.1
## Clips without an arc still cut the air. Default sound is "swing".
const SWING_SOUNDS := {
	&"attack_heavy": "swing_heavy", &"attack_claw": "swing_quick", &"attack_punch": "swing_quick",
	&"attack": "swing_quick", &"fly_attack": "swing_quick", &"throw": "swing_quick",
	&"attack_slash": "swing", &"attack_slash2": "swing", &"attack_stab": "swing",
}
## Model -> sound of its death. Everyone else bleeds.
const DEATH_SOUNDS := {
	"skeleton": "bones", "ghost": "vanish", "specter": "vanish", "wraith": "vanish",
	"djinni": "vanish", "shambling_mound": "fall", "weapon:sword": "stick",
	"res://assets/models/world/dummy.glb": "fall",
}
## The killing blow sounds first, the death right behind it.
const DEATH_SOUND_DELAY: float = 0.05
const BOW_DRAW_START: float = 0.10
const BOW_DRAWN: float = 0.29
const BOW_RELEASE: float = 0.35
const THROW_RELEASE: float = 0.31

static var _scenes: Dictionary = {}
static var _gait_speeds: Dictionary = {}

var look: Dictionary = {}
var model: Node3D = null
var player: AnimationPlayer = null
## Clip that plays now, for tests and tools.
var current_clip: StringName = &""

var _host: Node3D = null
var _creature: Creature = null
var _proxy: MeshInstance3D = null
var _skeleton: Skeleton3D = null
var _material: ShaderMaterial = null
var _weapon_material: ShaderMaterial = null
var _attachments: Dictionary = {}
var _held: Dictionary = {}
var _nocked: Node3D = null
var _clips: Dictionary = {}
var _gait: Dictionary = {}

var _refresh_timer: float = 0.0
var _last_position: Vector3 = Vector3.ZERO
var _speed: float = 0.0
var _rise: float = 0.0
var _airborne: float = 0.0
var _last_hp: int = 0
var _hit_timer: float = -1.0
var _flash: float = 0.0
var _queue: Array[Dictionary] = []
var _action: Dictionary = {}
var _action_time: float = 0.0
var _action_length: float = 0.0
var _swing_flip: bool = false
var _yaw: float = 0.0
var _dead: bool = false
var _dead_time: float = 0.0
var _pose_tween: Tween = null
var _orphan: bool = false
var _clock: float = 0.0
const Armor := preload("res://scripts/visuals/armor.gd")
const Jewelry := preload("res://scripts/visuals/jewelry.gd")
const Weapons := preload("res://scripts/visuals/weapons.gd")
var _worn: Dictionary = {}
var _held_ids: Dictionary = {}
var _gear_alpha := -1.0
var _moves: MoveSound = null


func _ready() -> void:
	_host = get_parent() as Node3D
	_creature = _host as Creature
	_proxy = _host.get_node_or_null("Body") as MeshInstance3D
	_material = _new_material()
	_weapon_material = _new_material()
	_last_position = _host.global_position
	_clock = randf() * 10.0
	if _host is PlayerCharacter:
		(_host as PlayerCharacter).equipment_changed.connect(_refresh_gear)
	_apply_look(VisualCatalog.look_for(_host))
	if _creature != null:
		_last_hp = _creature.current_hp
		_moves = MoveSound.new(self, _host)
		_creature.acted.connect(play_action)
		_creature.health_changed.connect(_on_health_changed)
		_creature.died.connect(_on_died)
		if not _creature.is_alive:
			_dead = true
			_dead_time = CORPSE_SECONDS + CORPSE_FADE
	_update_locomotion(0.0)
	_update_facing(1.0)
	_copy_proxy()


func _process(delta: float) -> void:
	_clock += delta
	# Creatures set their hit points after this node is ready, without a signal.
	if _creature != null and is_instance_valid(_creature):
		_last_hp = _creature.current_hp
	if _orphan:
		_dead_time += delta
		_fade_corpse()
		if _dead_time > CORPSE_SECONDS + CORPSE_FADE:
			queue_free()
		return
	_refresh_timer -= delta
	if _refresh_timer <= 0.0:
		_refresh_timer = LOOK_REFRESH
		if _host is PlayerCharacter:
			var wanted := VisualCatalog.look_for(_host)
			if wanted != look:
				_apply_look(wanted)
	_measure(delta)
	_update_life(delta)
	if not _dead:
		_update_hit(delta)
		_update_action(delta)
		_update_locomotion(delta)
		if _moves != null:
			_moves.update(delta, _speed, _rise)
	_update_bow()
	_update_hands()
	_update_facing(delta)
	_copy_proxy()


# --- model ------------------------------------------------------------------

func _apply_look(wanted: Dictionary) -> void:
	var same_model: bool = model != null and look.get("model") == wanted.get("model")
	look = wanted
	if not same_model:
		_load_model(str(wanted.get("model", "hero")))
	_paint(_material, wanted.get("colors", {}))
	var weapon_colors := {}
	if wanted.has("weapon_color"):
		weapon_colors[VisualCatalog.Slot.METAL] = wanted["weapon_color"]
	_paint(_weapon_material, weapon_colors)
	if wanted.has("show"):
		for mesh: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			if not _is_prop(mesh):
				mesh.visible = (wanted["show"] as Array).has(String(mesh.name))
	_gear_alpha = -1.0
	_sync_worn(wanted.get("wear", {}))
	_restore_hands()


func _refresh_gear() -> void:
	if not _orphan and is_instance_valid(_host):
		var wanted := VisualCatalog.look_for(_host)
		if look != wanted:
			_apply_look(wanted)


func _sync_worn(wear: Dictionary) -> void:
	for slot: String in _worn.keys():
		if _worn[slot].id != wear.get(slot, &""):
			for anchor: Node3D in _worn[slot].nodes:
				anchor.free()
			_worn.erase(slot)
	for slot: String in wear:
		var id := str(wear[slot])
		if id.is_empty() or _worn.has(slot):
			continue
		var nodes: Array[Node3D]
		if slot in ["neck", "ring1", "ring2"]:
			nodes = Jewelry.build(id, _skeleton, slot == "ring2")
		else:
			nodes = Armor.build(id, _skeleton)
		if not nodes.is_empty():
			_worn[slot] = {"id": wear[slot], "nodes": nodes}


func _restore_hands() -> void:
	var wanted := look
	_hold("Prop.R", str(wanted.get("right", "")))
	_hold("Prop.L", str(wanted.get("left", "")))
	_hold("Shield.L", str(wanted.get("shield", "")))


func _load_model(name_or_path: String) -> void:
	if model != null:
		model.queue_free()
		remove_child(model)
	_worn.clear()
	_held_ids.clear()
	_attachments.clear()
	_held.clear()
	_nocked = null
	_clips.clear()
	_action = {}
	_queue.clear()
	current_clip = &""
	model = _instantiate(VisualCatalog.model_path(name_or_path))
	add_child(model)
	_skeleton = model.find_child("Skeleton3D", true, false) as Skeleton3D
	player = model.find_child("AnimationPlayer", true, false) as AnimationPlayer
	_use_material(model, _material)
	if player != null:
		player.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_IDLE
		for clip in player.get_animation_list():
			var short := String(clip).get_slice("|", String(clip).get_slice_count("|") - 1).to_lower()
			_clips[StringName(short)] = clip
			if _is_loop(short):
				player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	_gait = _speeds().get(name_or_path, {"walk": 1.3, "run": 4.2})


func _instantiate(path: String) -> Node3D:
	if not _scenes.has(path):
		_scenes[path] = load(path) if ResourceLoader.exists(path) else null
	var scene := _scenes[path] as PackedScene
	if scene == null:
		push_error("CreatureVisual: no model at %s" % path)
		return Node3D.new()
	return scene.instantiate() as Node3D


static func _speeds() -> Dictionary:
	if _gait_speeds.is_empty():
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(SPEEDS_FILE))
		_gait_speeds = parsed if parsed is Dictionary else {"none": {}}
	return _gait_speeds


func _is_loop(clip: String) -> bool:
	if clip.contains("attack"):
		return false
	for word: String in LOOPS:
		if clip.contains(word):
			return true
	return false


func _new_material() -> ShaderMaterial:
	var material := ShaderMaterial.new()
	material.shader = OPAQUE
	CastleAtlas.dress(material)
	_paint(material, {})
	return material


func _paint(material: ShaderMaterial, colors: Dictionary) -> void:
	var slots := PackedColorArray()
	slots.resize(16)
	slots.fill(Color(0, 0, 0, 0))
	for slot: int in colors:
		slots[slot] = (colors[slot] as Color).srgb_to_linear()
	material.set_shader_parameter("recolor", slots)


## Only the generated models carry colour slots; a foreign model keeps its own
## materials.
func _use_material(root: Node, material: ShaderMaterial) -> void:
	for mesh: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var own := mesh.mesh.surface_get_material(0) if mesh.mesh.get_surface_count() > 0 else null
		if own != null and own.resource_name == "Creature":
			mesh.material_override = material


# --- weapons ----------------------------------------------------------------

func _is_prop(mesh: Node) -> bool:
	var parent := mesh.get_parent()
	while parent != null and parent != model:
		if parent is BoneAttachment3D:
			return true
		parent = parent.get_parent()
	return false


func _hold(bone: String, weapon: String) -> void:
	# Also runs for temporary weapon changes during an action.
	if bone.begins_with("Prop.") and look.get("model") in ["hero", "heroine"]:
		var side := bone.right(1)
		var open := model.find_child("Open" + side, true, false) as MeshInstance3D
		var grip := model.find_child("Grip" + side, true, false) as MeshInstance3D
		if open != null and grip != null:
			open.visible = weapon.is_empty()
			grip.visible = not weapon.is_empty()
		var slot := "ring1" if side == "R" else "ring2"
		if _worn.has(slot):
			Jewelry.update_grip(_worn[slot].nodes, _skeleton, side == "L")
		if _worn.has("gloves"):
			Armor.update_grip(_worn.gloves.nodes, _skeleton)
	var id := str(look.get("props", {}).get(bone, ""))
	if weapon.is_empty() or Weapons.model_for(id) != weapon:
		id = ""
	if str(_held.get(bone, "")) == weapon and _held_ids.get(bone, "") == id:
		return
	_held_ids[bone] = id
	_held[bone] = weapon
	var attachment := _attachment(bone)
	if attachment == null:
		return
	for child in attachment.get_children():
		attachment.remove_child(child)
		child.queue_free()
	if bone == "Prop.L":
		_nocked = null
	if weapon.is_empty():
		return
	var prop := _instantiate(VisualCatalog.model_path("weapon:" + weapon))
	_use_material(prop, _weapon_material)
	if not id.is_empty():
		Weapons.decorate(prop, id, weapon)
		_gear_alpha = -1.0
	attachment.add_child(prop)
	if VisualCatalog.LEFT_HAND.has(weapon):
		_nocked = _instantiate(VisualCatalog.model_path("weapon:arrow"))
		_use_material(_nocked, _weapon_material)
		_nocked.visible = false
		attachment.add_child(_nocked)


## Position of a hand at the start of its pull in the crawl animation.
func stroke_position(right: bool) -> Vector3:
	if _skeleton != null:
		var bone := _skeleton.find_bone("Hand.R" if right else "Hand.L")
		if bone >= 0:
			return _skeleton.to_global(_skeleton.get_bone_global_pose(bone).origin)
	return _host.global_position + global_basis * Vector3(0.3 if right else -0.3, 1.35, -0.5)


func _attachment(bone: String) -> Node3D:
	if _attachments.has(bone):
		return _attachments[bone]
	if _skeleton == null:
		return null
	var index := _skeleton.find_bone(bone)
	if index < 0:
		index = _skeleton.find_bone(bone.replace(".", "_"))
	if index < 0:
		return null
	var attachment := BoneAttachment3D.new()
	_skeleton.add_child(attachment)
	attachment.bone_idx = index
	_attachments[bone] = attachment
	return attachment


## Bends the bow and pulls the nocked arrow together with the hand.
func _update_bow() -> void:
	if _nocked == null:
		return
	var draw := 0.0
	var visible_arrow := false
	if current_clip == &"shoot_bow" and player.is_playing():
		var at := player.current_animation_position
		visible_arrow = at > 0.05 and at < BOW_RELEASE
		draw = smoothstep(BOW_DRAW_START, BOW_DRAWN, at) if at < BOW_RELEASE else 0.0
	_nocked.visible = visible_arrow
	var size := 1.0 if _held.get("Prop.L", "") == "longbow" else 0.78
	_nocked.position.z = lerpf(0.16, 0.5, draw) * size - 0.39
	var bow := _nocked.get_parent().get_child(0)
	for mesh: MeshInstance3D in bow.find_children("*", "MeshInstance3D", true, false):
		if mesh.get_blend_shape_count() > 0:
			mesh.set_blend_shape_value(0, draw)


## Both hands are busy in the water and on a wall, and a thrown weapon is gone
## until the hand comes back.
func _update_hands() -> void:
	var free := current_clip in [&"swim", &"swim_idle", &"climb"]
	var thrown := current_clip == &"throw" and player.current_animation_position > THROW_RELEASE
	for bone: String in _attachments:
		_attachments[bone].visible = not free and not (thrown and bone == "Prop.R")


# --- observing the host -----------------------------------------------------

func _measure(delta: float) -> void:
	if delta <= 0.0:
		return
	var hero := _host as PlayerCharacter
	var place := hero.view_position() if hero != null else _host.global_position
	var step := (place - _last_position) / delta
	_last_position = place
	if step.length() > TELEPORT_SPEED:
		step = Vector3.ZERO
	var weight := minf(1.0, delta * 14.0)
	_speed = lerpf(_speed, Vector2(step.x, step.z).length(), weight)
	_rise = lerpf(_rise, step.y, weight)


func _flag(method: StringName) -> bool:
	return _host.has_method(method) and bool(_host.call(method))


func _is_down() -> bool:
	return _creature != null and (not _creature.is_alive
		or _creature.get("dying") == true or _creature.get("stable") == true)


func _update_life(delta: float) -> void:
	var down := _is_down()
	if down and not _dead:
		# Let the blow land before the body falls.
		if _hit_timer > 0.0:
			_update_hit(delta)
			return
		_dead = true
		_dead_time = 0.0
		_queue.clear()
		_action = {}
		_fall_down()
	elif not down and _dead:
		_dead = false
		_stand_up()
	if _dead:
		_dead_time += delta
		_flash = move_toward(_flash, 0.0, delta / FLASH_SECONDS)


func _fall_down() -> void:
	if _creature != null and is_visible_in_tree():
		FxSound.play(get_tree().current_scene, death_sound(), _host.global_position, DEATH_SOUND_DELAY)
	if not _play(&"death", 0.12):
		_tilt(-1.45, 0.45)


func death_sound() -> String:
	return DEATH_SOUNDS.get(str(look.get("model", "")), "blood")


func _stand_up() -> void:
	current_clip = &""
	if player == null:
		_tilt(0.0, 0.3)


## Models without clips (the straw dummy) rock and topple as a whole.
func _tilt(angle: float, seconds: float, back: bool = false) -> void:
	if _pose_tween != null:
		_pose_tween.kill()
	_pose_tween = create_tween()
	_pose_tween.tween_property(model, "rotation:x", angle, seconds).set_ease(Tween.EASE_OUT)
	if back:
		_pose_tween.tween_property(model, "rotation:x", 0.0, 0.5) \
			.set_trans(Tween.TRANS_ELASTIC).set_ease(Tween.EASE_OUT)


func _on_health_changed(current: int, _maximum: int) -> void:
	var lost := current < _last_hp
	_last_hp = current
	if lost:
		_hit_timer = 0.001 if _shot_just_landed() else HIT_DELAY


## Arrows already carry the delay in their flight; melee swings do not.
func _shot_just_landed() -> bool:
	for node in get_tree().get_nodes_in_group(ArrowProjectile.GROUP):
		var shot := node as ArrowProjectile
		if shot != null and shot.end_point.distance_to(_host.global_position) < 3.0:
			return true
	for node in get_tree().get_nodes_in_group(FxShot.GROUP):
		var shot := node as FxShot
		if shot != null and shot.end_point.distance_to(_host.global_position) < 3.0:
			return true
	return false


func _update_hit(delta: float) -> void:
	_flash = move_toward(_flash, 0.0, delta / FLASH_SECONDS)
	if _hit_timer <= 0.0:
		return
	_hit_timer -= delta
	if _hit_timer > 0.0:
		return
	_flash = 1.0
	if _creature != null and is_visible_in_tree():
		FxCatalog.hit_mark(
			get_tree().current_scene, ArrowProjectile.chest_of(_creature), _bulk()
		)
		FxSound.play_blow(get_tree().current_scene, ArrowProjectile.chest_of(_creature))
	if player == null:
		_tilt(-0.22, 0.07, true)
	elif _action.is_empty() and _speed < 1.0 and not _is_down():
		_start({"clip": &"hit", "aim": null, "weapon": ""})


## A summon is freed the moment it dies, so its body stays behind on its own.
func _on_died(_who: Creature) -> void:
	if not _host is SummonedCreature or _orphan or not is_inside_tree():
		return
	var scene := get_tree().current_scene
	if scene == null or not scene.is_ancestor_of(_host) and scene != _host.get_parent():
		return
	var place := global_transform
	_orphan = true
	_dead = true
	_dead_time = 0.0
	_flash = 0.0
	_copy_effects(1.0)
	_host.remove_child(self)
	scene.add_child(self)
	global_transform = place
	_fall_down()


func _fade_corpse() -> void:
	var left := 1.0 - clampf((_dead_time - CORPSE_SECONDS) / CORPSE_FADE, 0.0, 1.0)
	visible = left > 0.0
	if visible:
		_copy_effects(left * float(look.get("alpha", 1.0)))


## Mirrors what the game scripts set on the invisible stand-in body.
func _copy_proxy() -> void:
	var alpha := float(look.get("alpha", 1.0))
	var size: Variant = look.get("scale", 1.0)
	var own: Vector3 = size if size is Vector3 else Vector3.ONE * float(size)
	scale = own * (_proxy.scale if _proxy != null else Vector3.ONE)
	position = (_host as PlayerCharacter).view_shift() if _host is PlayerCharacter else Vector3.ZERO
	position.y += float(look.get("lift", 0.0)) * (0.1 if _dead else 1.0)
	if look.has("lift") and not _dead:
		position.y += sin(_clock * 2.4) * 0.08
	if _dead and _creature != null and not _creature.is_alive:
		if _host is PlayerCharacter or _host is TrainingDummy:
			visible = true
		else:
			_fade_corpse()
			return
	else:
		# The stand-in is hidden at once, but the killing blow is still on its way.
		visible = _dead or _is_down() or _proxy == null or _proxy.visible
	var material := _proxy.material_override as StandardMaterial3D if _proxy != null else null
	var tint := Color(1, 1, 1, 0)
	if material != null:
		if material.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
			alpha *= material.albedo_color.a
		# Only status materials glow; the plain ones are the old capsule colours.
		if material.emission_enabled:
			tint = Color(material.albedo_color, 0.5)
	_copy_effects(alpha, tint)


func _copy_effects(alpha: float, tint: Color = Color(1, 1, 1, 0)) -> void:
	# Standard materials on added parts do not use the body's fade shader.
	if look.has("wear") and not is_equal_approx(_gear_alpha, alpha):
		_gear_alpha = alpha
		for part: MeshInstance3D in model.find_children("*", "MeshInstance3D", true, false):
			if _is_prop(part) and part.material_override != _weapon_material:
				part.transparency = clampf(1.0 - alpha, 0.0, 1.0)
	for material: ShaderMaterial in [_material, _weapon_material]:
		var shader := OPAQUE if alpha > 0.995 else FADED
		if material.shader != shader:
			material.shader = shader
		material.set_shader_parameter("alpha", alpha)
		material.set_shader_parameter("tint", tint)
		material.set_shader_parameter("flash", _flash)


# --- animation --------------------------------------------------------------

func has_clip(clip: StringName) -> bool:
	return not _resolve(clip).is_empty()


## Without the fallbacks: does the model itself have this clip?
func has_own_clip(clip: StringName) -> bool:
	return _clips.has(clip)


func _resolve(clip: StringName) -> StringName:
	if _clips.has(clip):
		return clip
	for other: StringName in CLIP_FALLBACKS.get(clip, []):
		if _clips.has(other):
			return other
	var word := String(clip).get_slice("_", 0)
	for known: StringName in _clips:
		if String(known).contains(word):
			return known
	return &""


func _play(clip: StringName, blend: float = 0.18, rate: float = 1.0) -> bool:
	if player == null:
		return false
	var found := _resolve(clip)
	if found.is_empty():
		return false
	if current_clip != found or not player.is_playing() and _is_loop(String(found)):
		player.play(_clips[found], blend)
		current_clip = found
	player.speed_scale = rate
	return true


## Slot of Creature.acted: swing, shoot, throw, cast or a monster action id.
func play_action(action_id: StringName, aim: Vector3) -> void:
	if _dead:
		return
	var action := VisualCatalog.action_for(look, action_id)
	action["aim"] = aim if aim.is_finite() else null
	# One spell may report both its missiles and the ability itself.
	if action["clip"] == &"cast" and _action.get("clip") == &"cast":
		if _action.get("aim") == null:
			_action["aim"] = action["aim"]
		return
	if _action.is_empty() or _action.get("clip") == &"hit":
		_start(action)
	elif _queue.size() < MAX_QUEUE:
		_queue.append(action)


func _start(action: Dictionary) -> void:
	var weapon := str(action.get("weapon", ""))
	if not weapon.is_empty():
		_switch_weapon(weapon)
	var clip: StringName = action["clip"]
	if clip == &"attack_slash":
		_swing_flip = not _swing_flip
		clip = &"attack_slash" if _swing_flip else &"attack_slash2"
	if _flies() and _clips.has(&"fly_attack") and String(clip).begins_with("attack"):
		clip = &"fly_attack"
	if SWING_CLIPS.has(clip) and _creature != null and is_visible_in_tree():
		get_tree().create_timer(SWING_DELAY).timeout.connect(_show_swing.bind(action.get("aim"), clip))
	if SWING_SOUNDS.has(clip) and _creature != null and is_visible_in_tree():
		FxSound.play(
			get_tree().current_scene, SWING_SOUNDS[clip], _host.global_position,
			0.0 if clip == &"throw" else SWING_DELAY
		)
		if _moves != null:
			_moves.attack()
	_action = action
	_action_time = 0.0
	_action_length = 0.5
	if player == null:
		_tilt(-0.9, 0.16, true)
		return
	current_clip = &""
	var quick: Array = QUICK_START.get(clip, [0.0, 1.0])
	var rate := float(quick[1]) * (1.25 if not _queue.is_empty() else 1.0)
	player.stop(true)
	if not _play(clip, 0.08, rate):
		_action = {}
		if look.has("props"):
			_restore_hands()
		return
	if float(quick[0]) > 0.0 and current_clip == clip:
		player.seek(float(quick[0]), true)
	_action_length = (player.current_animation_length - player.current_animation_position) / rate


## The arc a blade or claw leaves in the air, opening toward the target.
func _show_swing(aim: Variant, clip: StringName) -> void:
	if _dead or _creature == null or not is_inside_tree():
		return
	var forward := -_host.global_basis.z
	if aim is Vector3:
		forward = (aim as Vector3) - _host.global_position
	forward.y = 0.0
	if forward.length_squared() < 0.0001:
		return
	var tint: Color = look.get("weapon_color", FxCatalog.PALETTES[&"steel"][1])
	FxCatalog.swing(
		get_tree().current_scene,
		ArrowProjectile.chest_of(_creature) + Vector3.DOWN * 0.3,
		atan2(-forward.x, -forward.z), _bulk() * float(SWING_CLIPS[clip]), tint
	)


## Size of effects on this creature: big bodies get bigger marks.
func _bulk() -> float:
	return clampf(_host.scale.x, 0.7, 2.0)


func _switch_weapon(weapon: String) -> void:
	if VisualCatalog.LEFT_HAND.has(weapon):
		_hold("Prop.L", weapon)
		_hold("Prop.R", "")
	elif _held.get("Prop.L", "") != weapon:
		if VisualCatalog.LEFT_HAND.has(_held.get("Prop.L", "")):
			_hold("Prop.L", "")
		_hold("Prop.R", weapon)


func _update_action(delta: float) -> void:
	if _action.is_empty():
		return
	_action_time += delta
	var share := _action_time / maxf(0.01, _action_length)
	# Walking away cuts the follow-through short, never the strike itself.
	if share >= 1.0 or (share > 0.6 and (_speed > 1.0 or not _queue.is_empty())):
		_action = {}
		if not _queue.is_empty():
			_start(_queue.pop_front())
		elif look.has("props"):
			_restore_hands()


func _flies() -> bool:
	return _creature != null and _creature.has_flight() and _clips.has(&"fly")


func _update_locomotion(delta: float) -> void:
	if player == null or not _action.is_empty():
		return
	var size := maxf(0.05, global_transform.basis.get_scale().y)
	if _flag(&"is_climbing"):
		var pace := Vector2(_speed, _rise).length()
		_play(&"climb", 0.2, clampf(pace / 0.9, 0.0, 2.2) if pace > 0.08 else 0.0)
	elif _flag(&"is_swimming"):
		_play(&"swim" if _speed > 0.5 else &"swim_idle", 0.3, clampf(_speed / 1.6, 0.8, 1.8) if _speed > 0.5 else 1.0)
	elif _flies():
		_play(&"fly" if _speed > 0.6 else &"fly_idle", 0.3)
	elif _host is PlayerCharacter and _in_air(delta):
		_play(&"jump" if _rise > 0.6 else &"fall", 0.15)
	elif _speed > 0.25:
		var walk := float(_gait.get("walk", 1.3)) * size
		var run := float(_gait.get("run", 4.2)) * size
		if _speed > walk * 1.9:
			_play(&"run", 0.2, clampf(_speed / run, 0.6, 2.0))
		else:
			_play(&"walk", 0.2, clampf(_speed / walk, 0.6, 2.0))
	else:
		_play(_stance(), 0.25)


func _in_air(delta: float) -> bool:
	if _creature.is_flying():
		return true
	if absf(_rise) > 2.2:
		_airborne = 0.2
	else:
		_airborne = maxf(0.0, _airborne - delta)
	return _airborne > 0.0


func _stance() -> StringName:
	if _creature == null or not _creature.in_combat:
		return &"idle"
	var left := str(_held.get("Prop.L", ""))
	var right := str(_held.get("Prop.R", ""))
	if VisualCatalog.LEFT_HAND.has(left):
		return &"combat_idle_bow"
	if right.contains("crossbow"):
		return &"combat_idle_crossbow"
	if VisualCatalog.TWO_HANDED.has(right):
		return &"combat_idle_2h"
	if right.is_empty() and left.is_empty() and not _host is PlayerCharacter:
		return &"combat_idle_claw"
	return &"combat_idle"


## Turns the model, not the host, toward the target of the running action.
func _update_facing(delta: float) -> void:
	var wanted := 0.0
	if not _action.is_empty() and _action.get("aim") != null:
		var toward: Vector3 = _action["aim"] - _host.global_position
		if Vector2(toward.x, toward.z).length_squared() > 0.01:
			wanted = wrapf(atan2(-toward.x, -toward.z) - _host.global_rotation.y, -PI, PI)
	var rate := 18.0
	if _host is Merchant or _host is DialogueNpc or _host is TrainingDummy:
		wanted = _resident_yaw()
		rate = 5.0
	_yaw = lerp_angle(_yaw, wanted, minf(1.0, delta * rate))
	rotation.y = _yaw


## Residents never walk: they watch a hero who comes close and otherwise look
## toward the camera (+Z).
func _resident_yaw() -> float:
	var heading := Vector3.BACK
	var nearest := RESIDENT_NOTICE
	if not _host is TrainingDummy:
		for node in get_tree().get_nodes_in_group("players"):
			var toward: Vector3 = (node as Node3D).global_position - _host.global_position
			if toward.length() < nearest and toward.length() > 0.1:
				nearest = toward.length()
				heading = toward
	return atan2(-heading.x, -heading.z) - _host.global_rotation.y
