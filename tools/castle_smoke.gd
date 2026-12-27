extends Node
## Launch via Castle with -- castle-check (physics) or castle-shot=<folder> (pictures).

var game
var hero: PlayerCharacter
var fail := 0


func check(label: String, ok: bool) -> void:
	print("CASTLE ", label, ": ", ok)
	if not ok:
		fail += 1


func wait_ticks(count: int) -> void:
	for i in count:
		await get_tree().physics_frame


func run(root: Node) -> void:
	game = root
	await wait_ticks(20)
	hero = game._local_player
	for flag: String in game.flags:
		if flag == "castle-check":
			await physics()
		elif flag.begins_with("castle-shot="):
			await pictures(flag.get_slice("=", 1))
	print("CASTLE failures=", fail)
	get_tree().quit(1 if fail else 0)


## Walks along reference pixels, true when the hero got to the last one.
func walk(points: Array, seconds := 14.0) -> bool:
	hero.position = CastleMap.spot(points[0].x, points[0].y, points[0].z) + Vector3.UP * 0.4
	hero.velocity = Vector3.ZERO
	await wait_ticks(20)
	var goal := 1
	for i in int(seconds * 60.0):
		var way: Vector3 = CastleMap.spot(points[goal].x, points[goal].y, points[goal].z) - hero.position
		way.y = 0.0
		if way.length() < 0.5:
			goal += 1
			if goal == points.size():
				break
			continue
		way = way.normalized()
		var values := [-way.x, way.x, -way.z, way.z]
		var axes := [&"move_left", &"move_right", &"move_forward", &"move_back"]
		for k in 4:
			if values[k] > 0.0:
				Input.action_press(axes[k], values[k])
			else:
				Input.action_release(axes[k])
		await get_tree().physics_frame
	for axis in [&"move_left", &"move_right", &"move_forward", &"move_back"]:
		Input.action_release(axis)
	await wait_ticks(15)
	var end: Vector3 = points[-1]
	print("CASTLE at ", hero.position, " point ", goal, "/", points.size(), " height wanted ", end.z)
	return goal == points.size() and absf(hero.position.y - end.z) < 0.6 and hero.is_on_floor()


func physics() -> void:
	check("hero", is_instance_valid(hero))
	check("yard", await walk([Vector3(900, 660, 0), Vector3(1060, 700, 0)]))
	check("lower stair", await walk([Vector3(1130, 770, 0), Vector3(1160, 740, 0), Vector3(1246, 656, 2.4), Vector3(1285, 620, 2.4)]))
	check("upper stair", await walk([Vector3(1290, 630, 2.4), Vector3(1334, 606, 2.4), Vector3(1396, 532, 5), Vector3(1430, 495, 5)]))
	check("bastion stair", await walk([Vector3(1080, 935, 5), Vector3(1067, 922, 5), Vector3(1002, 857, 7), Vector3(960, 820, 7)]))
	check("south wall", await walk([Vector3(1130, 965, 5), Vector3(1250, 995, 5), Vector3(1400, 995, 5), Vector3(1560, 965, 5), Vector3(1700, 895, 5), Vector3(1790, 850, 5)], 20.0))
	check("bridge", await walk([Vector3(690, 730, 7), Vector3(768, 772, 7), Vector3(815, 822, 7), Vector3(900, 815, 7)]))
	check("west wall", await walk([Vector3(690, 715, 7), Vector3(610, 700, 7), Vector3(500, 640, 7), Vector3(400, 570, 7), Vector3(388, 440, 7), Vector3(480, 325, 7), Vector3(640, 245, 7)], 30.0))
	check("hall door", await walk([Vector3(1010, 340, 7), Vector3(975, 290, 7), Vector3(1010, 262, 7)]))
	check("high terrace", await walk([Vector3(1700, 560, 16.5), Vector3(1560, 480, 16.5)]))


func pictures(folder: String) -> void:
	DirAccess.make_dir_recursive_absolute(folder)
	game.get_node("HUD").visible = false
	game.picture = true
	await shot(folder + "/picture.png")
	game.picture = false
	if "castle-close" in game.flags:
		for place: Array in [["yard", 985, 665, 0.0], ["garden", 1440, 740, 5.0], ["wall", 400, 560, 7.0], ["terrace", 1700, 560, 16.5], ["behind", 930, 765, 0.0], ["hall", 970, 300, 7.0]]:
			hero.position = CastleMap.spot(place[1], place[2], place[3]) + Vector3.UP * 0.2
			hero.velocity = Vector3.ZERO
			await wait_ticks(60)
			await shot("%s/%s.png" % [folder, place[0]])


func shot(path: String) -> void:
	for i in 12:
		await get_tree().process_frame
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png(path)
	print("CASTLE saved ", path, " fps ", Engine.get_frames_per_second(), " draws ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME), " tris ", RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME))
