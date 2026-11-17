class_name AnnihilationSphere
extends Node3D
## D10b: the two-foot Sphere of Annihilation.
##
## The sphere is a server-owned world object. It damages every creature whose
## space it enters (8d10 force, no save) and is moved by Game through the item
## effect path. It is not saved and does not destroy terrain yet.

const DIAMETER_UNITS: float = 0.6
const TOUCH_RADIUS_UNITS: float = 0.9
const DAMAGE_DICE: int = 8
const DAMAGE_FACES: int = 10
const DAMAGE_INTERVAL: float = 0.5

var _damage_timer: float = 0.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_build_visual()


func _physics_process(delta: float) -> void:
	if not multiplayer.is_server():
		return
	_damage_timer -= delta
	if _damage_timer > 0.0:
		return
	_damage_timer = DAMAGE_INTERVAL
	_damage_touching_creatures()


## Server-only. Moving by a raw displacement keeps walls irrelevant: the SRD
## sphere annihilates matter, so it is not stopped by level geometry.
func move_by(direction: Vector3, distance_units: float) -> void:
	var horizontal := Vector3(direction.x, 0.0, direction.z)
	if horizontal.length_squared() < 0.0001 or distance_units <= 0.0:
		return
	global_position += horizontal.normalized() * distance_units
	_damage_timer = 0.0


func _damage_touching_creatures() -> void:
	var tree := get_tree()
	if tree == null:
		return
	for node in tree.get_nodes_in_group("creatures"):
		var creature := node as Creature
		if creature == null or not creature.is_alive:
			continue
		var distance := Vector2(
			creature.global_position.x - global_position.x,
			creature.global_position.z - global_position.z
		).length()
		if distance > TOUCH_RADIUS_UNITS:
			continue
		var amount := 0
		for _index in DAMAGE_DICE:
			amount += _rng.randi_range(1, DAMAGE_FACES)
		amount = creature.modify_incoming_damage(amount, &"force")
		creature.note_damage_type(&"force")
		if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
			creature.receive_damage.rpc(amount)
		else:
			creature.receive_damage(amount)


func _build_visual() -> void:
	var mesh_instance := MeshInstance3D.new()
	mesh_instance.name = "Mesh"
	var mesh := SphereMesh.new()
	mesh.radius = DIAMETER_UNITS * 0.5
	mesh.height = DIAMETER_UNITS
	mesh_instance.mesh = mesh
	var material := StandardMaterial3D.new()
	material.albedo_color = Color(0.02, 0.01, 0.05)
	material.roughness = 0.25
	material.emission_enabled = true
	material.emission = Color(0.22, 0.05, 0.42)
	material.emission_energy_multiplier = 0.8
	mesh_instance.material_override = material
	add_child(mesh_instance)
