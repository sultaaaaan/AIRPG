extends "res://tools/castle_smoke.gd"
## Launch via CastleHouse with -- house-check (physics) or house-shot=<folder> (pictures,
## with house-close also near and from other sides, with house-walk in play).


func run(root: Node) -> void:
	game = root
	await wait_ticks(20)
	hero = game._local_player
	for flag: String in game.flags:
		if flag == "house-check":
			await physics()
		elif flag.begins_with("house-shot="):
			await pictures(flag.get_slice("=", 1))
	print("HOUSE failures=", fail)
	get_tree().quit(1 if fail else 0)


## House metres to the map, the same as L() in tools/castle/house.py.
func place(x: float, y: float, z: float) -> Vector3:
	var out := Vector3(-0.5, 0.0, 0.866).normalized()
	return Vector3.UP.cross(out) * x + Vector3.UP * y + out * (z - 2.6)


## Walks in house metres, true when the hero came to the last point.
func stroll(points: Array[Vector2], seconds := 8.0) -> bool:
	hero.position = place(points[0].x, 0.5, points[0].y)
	hero.velocity = Vector3.ZERO
	await wait_ticks(20)
	var goal := 1
	for i in int(seconds * 60.0):
		var way := place(points[goal].x, 0.0, points[goal].y) - hero.position
		way.y = 0.0
		if way.length() < 0.35:
			goal += 1
			if goal == points.size():
				break
			continue
		way = way.normalized()
		var values := {&"move_left": -way.x, &"move_right": way.x, &"move_forward": -way.z, &"move_back": way.z}
		for axis: StringName in values:
			if values[axis] > 0.0:
				Input.action_press(axis, values[axis])
			else:
				Input.action_release(axis)
		await get_tree().physics_frame
	for axis in [&"move_left", &"move_right", &"move_forward", &"move_back"]:
		Input.action_release(axis)
	await wait_ticks(15)
	print("HOUSE at ", hero.position, " point ", goal, "/", points.size())
	return goal == points.size() and hero.is_on_floor() and absf(hero.position.y) < 1.5


func physics() -> void:
	check("hero", is_instance_valid(hero))
	check("gate to door", await stroll([Vector2(-0.8, 11.0), Vector2(-0.3, 8.3), Vector2(-0.8, 5.5), Vector2(-0.8, 3.3)]))
	check("around the house", await stroll([Vector2(-0.8, 4.5), Vector2(4.6, 4.4), Vector2(7.4, 3.2), Vector2(7.4, -4.0), Vector2(-5.8, -4.0), Vector2(-5.6, 3.0), Vector2(-0.8, 3.6)], 20.0))
	check("walls stop", not await stroll([Vector2(1.0, 4.5), Vector2(1.0, 0.0)], 3.0))
	check("edge stops", not await stroll([Vector2(-0.8, 14.0), Vector2(-0.8, 27.0)], 6.0))


func pictures(folder: String) -> void:
	DirAccess.make_dir_recursive_absolute(folder)
	game.get_node("HUD").visible = false
	if "house-walk" in game.flags:
		game.picture = false
		game.get_node("HUD").visible = true
		for spot: Array in [["start", game.start], ["edge", place(19.0, 0.5, 18.0)]]:
			hero.position = spot[1]
			hero.velocity = Vector3.ZERO
			await wait_ticks(40)
			await shot("%s/walk-%s.png" % [folder, spot[0]])
		game.get_node("HUD").visible = false
	hero.position = place(-0.75, 0.3, 6.4)
	hero.velocity = Vector3.ZERO
	await wait_ticks(20)
	game.picture = true
	await shot(folder + "/house.png")
	if "house-close" in game.flags:
		game.picture_height = 9.5
		await shot(folder + "/house-close.png")
		game.picture = false
		for turn: Array in [["back", 180.0], ["left", -75.0], ["right", 80.0]]:
			game._camera_focus.yaw = deg_to_rad(turn[1])
			await wait_ticks(5)
			await shot("%s/house-%s.png" % [folder, turn[0]])
