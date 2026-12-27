extends Node
## Checks and pictures of the later quarter houses.
##   scenes/WeaversQuarter.tscn -- house-check          all of them
##   scenes/WeaversQuarter.tscn -- house-check=8        one house, neighbours are not loaded
## Add house-raw to read the GLB without importing it, house-frames to save pictures to %TEMP%.
var failures := 0

func ticks(n: int) -> void:
	for i in n:
		await get_tree().physics_frame

func check(label: String, ok: bool) -> void:
	print("HOUSE ",label," ",ok)
	if not ok:
		failures += 1

func stop() -> void:
	for action in ["move_left","move_right","move_forward","move_back"]:
		Input.action_release(action)

## Walks in a straight line with the real controls. Returns the missing distance.
func walk(root: Node3D, hero: Node3D, target: Vector3, limit := 900) -> float:
	var goal := root.to_global(target)
	var still := 0
	var before := hero.position
	for i in limit:
		var way := goal-hero.position
		way.y = 0
		if way.length()<.3 or still>40:
			break
		way = way.normalized()
		stop()
		for pair in [["move_left",-way.x],["move_right",way.x],["move_forward",-way.z],["move_back",way.z]]:
			if pair[1]>.02:
				Input.action_press(pair[0],pair[1])
		await get_tree().physics_frame
		still = still+1 if hero.position.distance_to(before)<.004 else 0
		before = hero.position
	stop()
	await ticks(10)
	var left := goal-hero.position
	left.y = 0
	return left.length()

func run(game: Node) -> void:
	await ticks(12)
	var map = game.city
	var hero: PlayerCharacter = game._local_player
	var render: bool = "house-frames" in game.flags
	if render:
		game.status.hide()
		game.get_node("HUD").hide()
	check("scripts loaded",not map.later.is_empty())
	for id in map.later:
		var spec = map.later[id]
		var h: Dictionary = map.houses[id]
		var root: Node3D = h.root
		var top: int = h.levels.size()
		var door := Vector3(0,.12,h.d+2.16)
		check("%d sections"%id,h.roof.has_node("Roof") and h.shells[0].has_node("Exterior0") and h.shells[0].has_node("Exterior0Glass") and h.levels[0].has_node("Room0") and h.shells[top-1].has_node("Exterior%d"%(top-1)) and h.levels[top-1].has_node("Room%d"%(top-1)))
		game.jump_to(root.to_global(door))
		await ticks(15)
		if render:
			game.selected = id
			game.angle = -.46
			game.elevation = .43
			game.zoom = 1.0
			game.focus()
			await shot("%d-day"%id)
			game.angle = .46
			game.focus()
			await shot("%d-day2"%id)
			game.angle = 2.7
			game.focus()
			await shot("%d-rear"%id)
			game.angle = .19
			game.elevation = .1
			game.zoom = .56
			game.focus()
			await shot("%d-entry"%id)
			game.angle = -.46
			game.elevation = .43
			game.zoom = 1.0
			game.get_node("DayNight").set_hour(23)
			game.focus()
			await shot("%d-night"%id)
			game.get_node("DayNight").set_hour(10)
			game.arena_camera.current = true
			await shot("%d-game"%id)
		check("%d outside"%id,hero.is_on_floor() and map.current_house==0)
		var left := await walk(root,hero,Vector3(0,0,h.d-2.2))
		check("%d enter, %.2f m short"%[id,left],left<.5 and map.current_house==id and not h.roof.visible)
		left = await walk(root,hero,Vector3(0,0,h.d+2.2))
		check("%d leave, %.2f m short"%[id,left],left<.5 and map.current_house==0)
		for j in top:
			if render:
				game.jump_to(root.to_global(Vector3(0,j*3.2+.13,0)))
				await shot("%d-floor%d"%[id,j])
			if j==top-1:
				continue
			var sx: float = -h.w+1.33
			game.jump_to(root.to_global(Vector3(sx,j*3.2+.12,3.17)))
			await ticks(10)
			left = await walk(root,hero,Vector3(sx,0,-3.15))
			check("%d up to %d, %.2f m short"%[id,j+1,left],left<.5 and map.current_floor==j+1 and hero.is_on_floor())
			left = await walk(root,hero,Vector3(sx,0,3.17))
			check("%d down to %d, %.2f m short"%[id,j,left],left<.5 and map.current_floor==j and hero.is_on_floor())
		for route in spec.routes:
			game.jump_to(root.to_global(route[0]))
			await ticks(10)
			left = await walk(root,hero,route[1])
			check("%d route %s, %.2f m short"%[id,route[2],left],left<.5 and hero.is_on_floor())
		if render:
			for picture in spec.shots:
				game.jump_to(root.to_global(picture[0]))
				await shot("%d-%s"%[id,picture[1]])
	if render and map.later.size()==map.LATER.size():
		game.jump_to(game.places[0])
		game.selected = 19
		game.focus()
		var middle := Vector3.ZERO
		for id in map.houses:
			middle += map.houses[id].root.global_position/map.houses.size()
		for hour in [10,23]:
			game.get_node("DayNight").set_hour(hour)
			game.view.position = middle+Vector3(15,82,112)
			game.view.look_at(middle+Vector3(0,0,8))
			await shot("quarter-%d"%hour)
	print("HOUSE failures=",failures)
	get_tree().quit(1 if failures else 0)

func shot(label: String) -> void:
	await ticks(12)
	await RenderingServer.frame_post_draw
	var file := OS.get_environment("TEMP")+"/house-"+label+".png"
	check(file,get_viewport().get_texture().get_image().save_png(file)==OK)
