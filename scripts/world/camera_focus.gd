class_name CameraFocus
extends RefCounted
## Ground point the follow camera looks at. It is locked to the hero, except
## while the player looks around with the middle mouse button.

const RETURN_SPEED: float = 6.0
## How far from the hero the player can look.
const LOOK_LIMIT: float = 16.0

var position := Vector3.ZERO
var looking: bool = false
## Where the player looked, relative to the hero.
var _away := Vector3.ZERO


func update(hero: Vector3, delta: float) -> Vector3:
	hero.y = 0.0
	# Polled: the release event is lost while the game is paused or unfocused.
	looking = looking and Input.is_mouse_button_pressed(MOUSE_BUTTON_MIDDLE)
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
	position += Vector3(motion.x, 0.0, motion.y / sin(-camera.rotation.x)) * units
