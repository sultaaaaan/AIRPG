class_name CameraFocus
extends RefCounted
## Ground point the follow camera looks at. It is locked to the hero, except
## while the player looks around with the middle mouse button. The held right
## button turns the view around that point.

const RETURN_SPEED: float = 6.0
## How far from the hero the player can look.
const LOOK_LIMIT: float = 16.0
## Degrees of turn per pixel of mouse movement.
const TURN_SPEED := Vector2(0.3, 0.2)
const PITCH_MIN: float = -80.0
const PITCH_MAX: float = -35.0
## A right click whose mouse moved less than this many pixels is still a click.
const TURN_THRESHOLD: float = 6.0

var position := Vector3.ZERO
var looking: bool = false
## Radians around the vertical axis, 0 looks north (-Z).
var yaw: float = 0.0
## Degrees, negative looks down.
var pitch: float = -56.0
var _turn_held: bool = false
var _turn_path: float = 0.0
## Where the player looked, relative to the hero.
var _away := Vector3.ZERO


func update(hero: Vector3, delta: float) -> Vector3:
	hero.y = 0.0
	# Polled: the release event is lost while the game is paused or unfocused.
	looking = looking and Input.is_mouse_button_pressed(MOUSE_BUTTON_MIDDLE)
	_turn_held = _turn_held and Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT)
	if looking:
		_away = (position - hero).limit_length(LOOK_LIMIT)
	else:
		_away *= exp(-RETURN_SPEED * delta)
	position = hero + _away
	return position


## Moves the view with the mouse, about as fast as the ground under the cursor.
func look(motion: Vector2, camera: Camera3D, distance: float) -> void:
	var view_height := camera.get_viewport().get_visible_rect().size.y
	var units := 2.0 * distance * tan(deg_to_rad(camera.fov) * 0.5) / view_height
	position += Vector3(motion.x, 0.0, motion.y / sin(-camera.rotation.x)).rotated(Vector3.UP, yaw) * units


func press_turn() -> void:
	_turn_held = true
	_turn_path = 0.0


## Ends turning. True when it was a plain click, without a turn.
func release_turn() -> bool:
	var clicked := _turn_held and _turn_path < TURN_THRESHOLD
	_turn_held = false
	return clicked


func turn(motion: Vector2) -> void:
	if not _turn_held:
		return
	_turn_path += motion.length()
	if _turn_path < TURN_THRESHOLD:
		return
	yaw = wrapf(yaw - deg_to_rad(motion.x * TURN_SPEED.x), -PI, PI)
	pitch = clampf(pitch - motion.y * TURN_SPEED.y, PITCH_MIN, PITCH_MAX)


## Orientation of the camera.
func view_basis() -> Basis:
	return Basis.from_euler(Vector3(deg_to_rad(pitch), yaw, 0.0))
