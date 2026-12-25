class_name FxShot
extends Node3D
## Magic projectile. Purely visual, like ArrowProjectile: the server decides
## the hit and the end point, then every peer replays the same flight.

signal arrived

const GROUP := &"fx_shots"

var start_point: Vector3 = Vector3.ZERO
var end_point: Vector3 = Vector3.ZERO
var seconds: float = 0.25
var delay: float = 0.0
## Sideways and upward bow of the path, so several missiles fan out.
var bend: Vector3 = Vector3.ZERO
var body: FxEffect = null

var _elapsed: float = 0.0
var _landed: bool = false


func _ready() -> void:
	add_to_group(GROUP)
	add_child(body)
	_place(0.0)
	visible = delay <= 0.0


func _process(delta: float) -> void:
	if _landed:
		return
	_elapsed += delta
	if _elapsed < delay:
		return
	visible = true
	var progress := minf(1.0, (_elapsed - delay) / maxf(0.01, seconds))
	_place(progress)
	if progress >= 1.0:
		_landed = true
		arrived.emit()
		body.tree_exited.connect(queue_free)
		body.finish()
		# The head is gone on impact; only loose sparks stay behind.
		body.hide_meshes()


func point_at(progress: float) -> Vector3:
	return start_point.lerp(end_point, progress) + bend * (4.0 * progress * (1.0 - progress))


func _place(progress: float) -> void:
	global_position = point_at(progress)
	var heading := end_point - start_point + bend * (4.0 * (1.0 - 2.0 * progress))
	if heading.length_squared() > 0.0001:
		global_basis = FxCatalog.facing(heading)
