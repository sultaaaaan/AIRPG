class_name RangedAim
extends Node3D
## Local aiming aid for bows, crossbows and thrown weapons.
##
## While «АТАКА» is selected with a ranged weapon the camera rises, pans
## to the nearest reachable enemy and scrolls when the cursor touches a screen
## edge. Rings show the normal and long range; a label by the cursor tells the
## distance, disadvantage, or why the shot is impossible. After a shot the
## camera stays on the target until the projectile has landed.

const GROUP := &"ranged_aim"
const AIM_ZOOM: float = 1.83
## Daggers and axes fly only a dozen units; the camera rises less for them.
const THROW_ZOOM: float = 1.4
const THROW_RANGE: float = 13.0
const EDGE_PIXELS: float = 28.0
const SCROLL_SPEED: float = 24.0
const PICK_PIXELS: float = 34.0
## Part of the ground the unzoomed camera shows comfortably around its hero.
const VIEW_SIDE: float = 5.7
const VIEW_AHEAD: float = 5.7
const VIEW_BEHIND: float = 0.8
const FOLLOW_LINGER: float = 0.9
const MAX_RING_RADIUS: float = 80.0
const COLOR_GOOD := Color(0.55, 0.95, 0.55)
const COLOR_LONG := Color(1.0, 0.8, 0.35)
const COLOR_BAD := Color(1.0, 0.5, 0.45)

var _game: Node = null
var _hero: PlayerCharacter = null
var _aiming: bool = false
## Edge scrolling starts only after the mouse moved during this aim.
var _mouse_moved: bool = false
var _pan: Vector3 = Vector3.ZERO
## Which way the camera looks, radians around the vertical axis.
var _yaw: float = 0.0
## How much the aiming view adds to the zoom chosen by the player.
var extra_zoom: float = 0.0
var _follow_left: float = 0.0
var _label: Label = null
var _normal_ring: MeshInstance3D = null
var _long_ring: MeshInstance3D = null


func _ready() -> void:
	add_to_group(GROUP)
	_game = get_parent()
	_normal_ring = _make_ring(COLOR_GOOD)
	_long_ring = _make_ring(COLOR_LONG)
	var layer := CanvasLayer.new()
	add_child(layer)
	_label = Label.new()
	_label.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_label.add_theme_constant_override("outline_size", 6)
	_label.add_theme_color_override("font_outline_color", Color(0.0, 0.0, 0.0, 0.9))
	_label.visible = false
	layer.add_child(_label)


func _input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		_mouse_moved = true


func is_aiming() -> bool:
	return _aiming


## Called once per frame by the game camera; returns the camera pan and
## updates extra_zoom.
func update_camera(hero: PlayerCharacter, yaw: float, user_zoom: float, delta: float) -> Vector3:
	_hero = hero
	_yaw = yaw
	extra_zoom = 0.0
	var aiming := _wants_aim()
	if aiming and not _aiming:
		_mouse_moved = false
		_pan = Vector3.ZERO
		var enemy := _nearest_enemy()
		if enemy != null:
			_pan = _pan_to_show(enemy.global_position)
	_aiming = aiming
	_follow_left = maxf(0.0, _follow_left - delta)
	if _aiming:
		_scroll_at_edges(delta)
	elif _follow_left <= 0.0:
		_pan = Vector3.ZERO
	_refresh_aid()
	if not _aiming and _follow_left <= 0.0:
		return Vector3.ZERO
	# A player who already zoomed out farther than the aiming view keeps that view.
	extra_zoom = maxf(_zoom(), user_zoom) - user_zoom
	return _pan


## Keeps the local hero's shot on screen until it lands.
func follow_shot(shooter: Creature, target_point: Vector3, flight: float) -> void:
	if shooter == null or shooter != _hero:
		return
	_pan = _pan_to_show(target_point)
	_follow_left = flight + FOLLOW_LINGER


## Forgiving pick: far creatures are only a few pixels wide.
func pick_near(screen_position: Vector2) -> Creature:
	var camera := get_viewport().get_camera_3d()
	if camera == null:
		return null
	var best: Creature = null
	var best_distance := PICK_PIXELS
	for node in get_tree().get_nodes_in_group("creatures"):
		var creature := node as Creature
		if creature == null or creature == _hero or not creature.is_alive \
				or not creature.visible or not creature.combat_target:
			continue
		var chest := ArrowProjectile.chest_of(creature)
		if camera.is_position_behind(chest):
			continue
		var distance := camera.unproject_position(chest).distance_to(screen_position)
		if distance < best_distance:
			best = creature
			best_distance = distance
	return best


func _wants_aim() -> bool:
	return _hero != null and is_instance_valid(_hero) and _hero.is_alive \
		and _hero.selected_action == &"attack" and _hero.has_ranged_attack() \
		and not _hero.inventory_open \
		and (not _hero.in_combat or _hero.is_current_turn)


func _nearest_enemy() -> Creature:
	var best: Creature = null
	var best_distance := INF
	for creature in _hero.find_hostiles_in_range(_hero.max_attack_range_units()):
		var distance := _hero._flat_distance_to(creature.global_position)
		if creature.visible and distance < best_distance:
			best = creature
			best_distance = distance
	return best


## Smallest pan that brings a point into the comfortable part of the view.
func _pan_to_show(point: Vector3) -> Vector3:
	var away := (point - _hero.global_position).rotated(Vector3.UP, -_yaw)
	var zoom := _zoom()
	return Vector3(
		away.x - clampf(away.x, -VIEW_SIDE * zoom, VIEW_SIDE * zoom),
		0.0,
		away.z - clampf(away.z, -VIEW_AHEAD * zoom, VIEW_BEHIND * zoom)
	).rotated(Vector3.UP, _yaw)


func _zoom() -> float:
	return THROW_ZOOM if _hero._attack_reach_units() <= THROW_RANGE else AIM_ZOOM


func _scroll_at_edges(delta: float) -> void:
	var viewport := get_viewport()
	var size := viewport.get_visible_rect().size
	var mouse := viewport.get_mouse_position()
	if not _mouse_moved or not Rect2(Vector2.ZERO, size).has_point(mouse) \
			or viewport.gui_get_hovered_control() != null \
			or Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT):
		return
	var direction := Vector3.ZERO
	if mouse.x < EDGE_PIXELS:
		direction.x = -1.0
	elif mouse.x > size.x - EDGE_PIXELS:
		direction.x = 1.0
	if mouse.y < EDGE_PIXELS:
		direction.z = -1.0
	elif mouse.y > size.y - EDGE_PIXELS:
		direction.z = 1.0
	_pan = (_pan + direction.rotated(Vector3.UP, _yaw) * SCROLL_SPEED * delta).limit_length(
		_hero.max_attack_range_units()
	)


func _refresh_aid() -> void:
	_label.visible = _aiming
	_normal_ring.visible = _aiming
	_long_ring.visible = _aiming
	if not _aiming:
		return
	var normal := float(_hero.weapon.get("range_normal", 0.0))
	var long := float(_hero.weapon.get("range_long", normal))
	_place_ring(_normal_ring, normal)
	_place_ring(_long_ring, long)
	_long_ring.visible = _long_ring.visible and long > normal

	var mouse := get_viewport().get_mouse_position()
	var target: Creature = _game._pick_creature_at(mouse)
	if target == null or target == _hero:
		target = pick_near(mouse)
	if target == null:
		_label.text = _hero.ranged_weapon_text()
		_label.modulate = Color.WHITE
	else:
		var feet := Creature.units_to_feet(_hero.shot_distance_to(target))
		var problem := _hero.attack_problem(target)
		var mode := _hero.attack_mode_for(target)
		if not problem.is_empty():
			_label.text = "%s · %d фт\n%s" % [target.get_display_name(), feet, problem]
			_label.modulate = COLOR_BAD
		elif mode == &"long":
			_label.text = "%s · %d фт\nдальняя дистанция: помеха" % [
				target.get_display_name(), feet,
			]
			_label.modulate = COLOR_LONG
		else:
			_label.text = "%s · %d фт" % [target.get_display_name(), feet]
			_label.modulate = COLOR_GOOD
	var limit := get_viewport().get_visible_rect().size - _label.get_minimum_size()
	_label.position = (mouse + Vector2(18.0, 18.0)).clamp(Vector2.ZERO, limit.max(Vector2.ZERO))


func _make_ring(color: Color) -> MeshInstance3D:
	var ring := MeshInstance3D.new()
	var mesh := TorusMesh.new()
	mesh.rings = 128
	mesh.ring_segments = 4
	ring.mesh = mesh
	var material := StandardMaterial3D.new()
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	material.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	material.albedo_color = Color(color, 0.6)
	ring.material_override = material
	ring.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	ring.visible = false
	add_child(ring)
	return ring


func _place_ring(ring: MeshInstance3D, radius: float) -> void:
	ring.visible = radius > 0.5 and radius <= MAX_RING_RADIUS
	if not ring.visible:
		return
	ring.global_position = _hero.global_position + Vector3.UP * 0.06
	var mesh := ring.mesh as TorusMesh
	if not is_equal_approx(mesh.outer_radius, radius + 0.05):
		mesh.outer_radius = radius + 0.05
		mesh.inner_radius = radius - 0.05
