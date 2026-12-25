class_name CameraFocus
extends RefCounted
## Ground point the follow camera looks at. It trails the hero loosely, so the
## hero drifts off the screen centre, and it is let go while the player looks
## around with the middle mouse button.

## The hero may stray this far from the focus before the camera moves at all.
const SLACK: float = 1.3
const FOLLOW_SPEED: float = 4.0
## How far from the hero the player can look.
const LOOK_LIMIT: float = 16.0
## Farther than this the hero was teleported, so the camera jumps after them.
const SNAP_DISTANCE: float = 30.0

var position := Vector3.ZERO
var looking: bool = false
var _placed: bool = false


## `centred` keeps the hero in the middle, which the ranged aiming view needs.
## Zoomed in, the camera trails less, so the hero does not end up under the HUD.
func update(hero: Vector3, centred: bool, zoom: float, delta: float) -> Vector3:
	hero.y = 0.0
	# Polled: the release event is lost while the game is paused or unfocused.
	looking = looking and Input.is_mouse_button_pressed(MOUSE_BUTTON_MIDDLE)
	var away := position - hero
	if looking:
		away = away.limit_length(LOOK_LIMIT)
	elif not _placed or away.length() > SNAP_DISTANCE:
		_placed = true
		away = Vector3.ZERO
	else:
		var closeness := minf(zoom, 1.0)
		var rest := Vector3.ZERO if centred else away.limit_length(SLACK * closeness)
		away = rest + (away - rest) * exp(-FOLLOW_SPEED / closeness * delta)
	position = hero + away
	return position


## Moves the view with the mouse, about as fast as the ground under the cursor.
func look(motion: Vector2, camera: Camera3D, distance: float) -> void:
	var view_height := camera.get_viewport().get_visible_rect().size.y
	var units := 2.0 * distance * tan(deg_to_rad(camera.fov) * 0.5) / view_height
	position += Vector3(motion.x, 0.0, motion.y / sin(-camera.rotation.x)) * units
