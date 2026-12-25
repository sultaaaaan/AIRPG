class_name ArrowProjectile
extends Node3D
## Visible arrow, bolt or thrown weapon. Purely visual: the server decides the
## hit and the end point, then every peer replays the same flight.
##
## The node looks along its velocity (-Z) and follows a shallow parabola.

signal arrived

const GROUP := &"projectiles"
## 1 unit is 5 ft. Fast enough to feel like a shot, slow enough to follow.
const SPEED: float = 28.0
const MIN_SECONDS: float = 0.22
const MAX_SECONDS: float = 1.6
## The weapon is held a little above the point the shooter looks from.
const MUZZLE_RISE: float = 0.35
const STUCK_SECONDS: float = 4.0
const TRAIL_LENGTH: float = 1.8
const MODEL_SCENES := {
	&"arrow": "res://scenes/visuals/Arrow.tscn",
	&"bolt": "res://scenes/visuals/Bolt.tscn",
}
## Item or monster action id -> shape. Anything else flies as a plain spike.
const KINDS := {
	"arrow": &"arrow",
	"crossbow_bolts": &"bolt",
	"sling_bullet": &"stone",
	"rock": &"stone",
	"web": &"web",
	"blowgun_needle": &"spike",
	"dart": &"spike",
	"dagger": &"blade",
	"dagger_of_venom": &"blade",
	"dagger_plus_1": &"blade",
	"handaxe": &"blade",
	"light_hammer": &"blade",
	"dwarven_thrower": &"blade",
	"javelin": &"spear",
	"javelin_of_lightning": &"spear",
	"spear": &"spear",
	"trident": &"spear",
	"trident_of_fish_command": &"spear",
	"quarterstaff_of_the_acrobat": &"spear",
}

var start_point: Vector3 = Vector3.ZERO
var end_point: Vector3 = Vector3.ZERO
var seconds: float = MIN_SECONDS
var arc_height: float = 0.0
var kind: StringName = &"arrow"
var stick: bool = false
var has_arrived: bool = false

var _elapsed: float = 0.0
var _model: Node3D = null
var _trail: MeshInstance3D = null


# --- server: planning -------------------------------------------------------

static func kind_for(ammunition_id: String, weapon_id: String) -> StringName:
	if KINDS.has(ammunition_id):
		return KINDS[ammunition_id]
	return KINDS.get(weapon_id, &"spike")


## Sight point raised for big creatures; follows a swimmer's head.
static func chest_of(creature: Creature) -> Vector3:
	return creature.sight_point() + Vector3.UP * (creature.scale.y - 1.0)


static func flight_seconds(distance: float) -> float:
	return clampf(distance / SPEED, MIN_SECONDS, MAX_SECONDS)


## Where the shot starts and ends. `impact` is the time to reach the target;
## a miss flies past it, so its whole flight (`seconds`) is longer.
static func plan(shooter: Creature, target: Creature, hit: bool) -> Dictionary:
	var chest := chest_of(target)
	var from := chest_of(shooter) + Vector3.UP * MUZZLE_RISE
	var flat := Vector3(chest.x - from.x, 0.0, chest.z - from.z)
	var forward := flat.normalized() if flat.length_squared() > 0.0001 \
		else -shooter.global_transform.basis.z
	from += forward * minf(0.5, flat.length() * 0.4)
	var impact := flight_seconds(from.distance_to(chest))
	if hit:
		return {"from": from, "to": chest, "impact": impact, "seconds": impact}

	var side := forward.cross(Vector3.UP) * (0.8 * target.scale.x)
	var passing := chest + (side if randf() < 0.5 else -side)
	var heading := passing - from
	heading.y = 0.0
	heading = heading.normalized()
	var beyond := passing + (heading * 5.0 + Vector3.DOWN * 1.6).normalized() * 16.0
	var query := PhysicsRayQueryParameters3D.create(passing, beyond, 1)
	var blocked := shooter.get_world_3d().direct_space_state.intersect_ray(query)
	var end: Vector3 = blocked.get("position", passing + heading * 6.0)
	var ratio := from.distance_to(end) / maxf(0.1, from.distance_to(passing))
	return {"from": from, "to": end, "impact": impact, "seconds": impact * maxf(1.0, ratio)}


# --- every peer: flight -----------------------------------------------------

static func launch(
	parent: Node, from: Vector3, to: Vector3, flight: float, shot_kind: StringName, stuck: bool
) -> ArrowProjectile:
	var projectile := ArrowProjectile.new()
	projectile.start_point = from
	projectile.end_point = to
	projectile.seconds = maxf(0.01, flight)
	projectile.arc_height = clampf(from.distance_to(to) * 0.05, 0.05, 2.5)
	projectile.kind = shot_kind
	projectile.stick = stuck
	parent.add_child(projectile)
	if shot_kind == &"arrow" or shot_kind == &"bolt":
		FxSound.play(parent, "shoot", from)
	return projectile


func _ready() -> void:
	add_to_group(GROUP)
	_model = _build_model()
	add_child(_model)
	_trail = _build_trail()
	add_child(_trail)
	_place(0.0)


func _process(delta: float) -> void:
	if has_arrived:
		return
	_elapsed += delta
	var progress := minf(1.0, _elapsed / seconds)
	_place(progress)
	if kind == &"blade":
		_model.rotate_object_local(Vector3.RIGHT, -16.0 * delta)
	if progress >= 1.0:
		_arrive()


func point_at(progress: float) -> Vector3:
	return start_point.lerp(end_point, progress) \
		+ Vector3.UP * (4.0 * arc_height * progress * (1.0 - progress))


func velocity_at(progress: float) -> Vector3:
	return ((end_point - start_point)
		+ Vector3.UP * (4.0 * arc_height * (1.0 - 2.0 * progress))) / seconds


func _place(progress: float) -> void:
	global_position = point_at(progress)
	var heading := velocity_at(progress)
	if heading.length_squared() > 0.0001:
		var up := Vector3.UP if absf(heading.normalized().y) < 0.99 else Vector3.RIGHT
		look_at(global_position + heading, up)
	# The trail never reaches back behind the bow.
	var flown := start_point.distance_to(global_position)
	_trail.visible = flown > 0.5
	_trail.scale.z = clampf((flown - 0.4) / TRAIL_LENGTH, 0.01, 1.0)
	_trail.position.z = 0.4 + TRAIL_LENGTH * 0.5 * _trail.scale.z


func _arrive() -> void:
	has_arrived = true
	_trail.visible = false
	arrived.emit()
	if stick and kind != &"web":
		FxSound.play(get_parent(), "stick", global_position)
	var linger := STUCK_SECONDS if stick and kind != &"web" else 0.12
	get_tree().create_timer(linger).timeout.connect(queue_free)


# --- models -----------------------------------------------------------------

func _build_model() -> Node3D:
	var path := str(MODEL_SCENES.get(kind, ""))
	if not path.is_empty() and ResourceLoader.exists(path):
		var scene := load(path) as PackedScene
		if scene != null:
			return scene.instantiate() as Node3D
	var root := Node3D.new()
	var wood := _material(Color(0.62, 0.43, 0.24))
	var steel := _material(Color(0.8, 0.84, 0.9))
	match kind:
		&"arrow":
			_add_shaft(root, 0.95, 0.022, wood)
			_add_head(root, 0.95, 0.06, 0.17, steel)
			_add_fletching(root, 0.95, 0.2, 0.17, _material(Color(0.95, 0.93, 0.86)))
		&"bolt":
			_add_shaft(root, 0.6, 0.032, wood)
			_add_head(root, 0.6, 0.065, 0.14, steel)
			_add_fletching(root, 0.6, 0.16, 0.14, _material(Color(0.8, 0.25, 0.2)))
		&"spear":
			_add_shaft(root, 1.5, 0.032, wood)
			_add_head(root, 1.5, 0.08, 0.28, steel)
		&"spike":
			_add_shaft(root, 0.4, 0.02, steel)
			_add_head(root, 0.4, 0.04, 0.16, steel)
		&"blade":
			_add_box(root, Vector3(0.05, 0.05, 0.26), Vector3(0.0, 0.0, 0.16), wood)
			_add_box(root, Vector3(0.03, 0.14, 0.32), Vector3(0.0, 0.0, -0.13), steel)
		_:
			var ball := SphereMesh.new()
			ball.radius = 0.14 if kind == &"stone" else 0.22
			ball.height = ball.radius * 2.0
			var tint := Color(0.5, 0.48, 0.45) if kind == &"stone" else Color(0.92, 0.92, 0.95)
			_add_mesh(root, ball, _material(tint))
	return root


func _build_trail() -> MeshInstance3D:
	var mesh := BoxMesh.new()
	mesh.size = Vector3(0.03, 0.03, TRAIL_LENGTH)
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.albedo_color = Color(1.0, 0.97, 0.85, 0.35)
	var trail := MeshInstance3D.new()
	trail.mesh = mesh
	trail.material_override = material
	trail.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return trail


func _material(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 0.7
	# A little glow keeps thin meshes readable at night.
	material.emission_enabled = true
	material.emission = color
	material.emission_energy_multiplier = 0.35
	return material


func _add_mesh(root: Node3D, mesh: Mesh, material: Material) -> MeshInstance3D:
	var instance := MeshInstance3D.new()
	instance.mesh = mesh
	instance.material_override = material
	root.add_child(instance)
	return instance


func _add_box(root: Node3D, size: Vector3, at: Vector3, material: Material) -> void:
	var box := BoxMesh.new()
	box.size = size
	_add_mesh(root, box, material).position = at


func _add_shaft(root: Node3D, length: float, radius: float, material: Material) -> void:
	var shaft := CylinderMesh.new()
	shaft.top_radius = radius
	shaft.bottom_radius = radius
	shaft.height = length
	shaft.radial_segments = 8
	_add_mesh(root, shaft, material).rotation.x = -PI * 0.5


func _add_head(
	root: Node3D, length: float, radius: float, height: float, material: Material
) -> void:
	var head := CylinderMesh.new()
	head.top_radius = 0.0
	head.bottom_radius = radius
	head.height = height
	head.radial_segments = 8
	var instance := _add_mesh(root, head, material)
	instance.rotation.x = -PI * 0.5
	instance.position.z = -(length + height) * 0.5


func _add_fletching(
	root: Node3D, length: float, fin_length: float, width: float, material: Material
) -> void:
	for size in [Vector3(width, 0.012, fin_length), Vector3(0.012, width, fin_length)]:
		_add_box(root, size, Vector3(0.0, 0.0, (length - fin_length) * 0.5), material)
