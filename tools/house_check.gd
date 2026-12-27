extends Node
## Checks and pictures of the later quarter houses.
##   scenes/WeaversQuarter.tscn -- house-check          all of them
##   scenes/WeaversQuarter.tscn -- house-check=8        one house, neighbours are not loaded
##   scenes/WeaversQuarter.tscn -- house-check=yards    shared courts and lanes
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
	library(map)
	for id in ([] if "house-check=yards" in game.flags else map.later.keys()):
		var spec = map.later[id]
		var h: Dictionary = map.houses[id]
		var root: Node3D = h.root
		var top: int = h.levels.size()
		var door := Vector3(0,.12,h.d+2.16)
		check("%d sections"%id,h.roof.has_node("Roof") and h.shells[0].has_node("Exterior0") and glazed(h.shells[0],"Exterior0Glass") and h.levels[0].has_node("Room0") and h.shells[top-1].has_node("Exterior%d"%(top-1)) and h.levels[top-1].has_node("Room%d"%(top-1)))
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
	for id in map.houses:
		var h: Dictionary = map.houses[id]
		var high := -INF
		for i in 9:
			for j in 9:
				var p: Vector3 = h.root.to_global(Vector3(lerpf(-h.w,h.w,i/8.0),0,lerpf(-h.d,h.d,j/8.0)))
				var q: Vector3 = p+map.ORIGIN
				high = maxf(high,map.at(q.x,q.z).y-p.y)
		check("ground %.2f m over the floor of %04d"%[high,id],high<.05)
	if map.later.size()==map.LATER.size():
		for i in map.LATER.size()-4:
			var key := InputEventKey.new()
			key.ctrl_pressed = true
			key.shift_pressed = i>=9 and i<19
			key.alt_pressed = i>=19
			key.keycode = KEY_0 if i==18 else KEY_1+(i-19 if i>18 else i%9)
			key.physical_keycode = key.keycode
			key.pressed = true
			Input.parse_input_event(key)
			await ticks(12)
			var house: Dictionary = map.houses[map.LATER[4+i]]
			var gap := hero.global_position.distance_to(house.root.to_global(Vector3(0,.12,house.d+2.16)))
			check("Ctrl + %s%d, %.2f m off"%["Alt + " if i>18 else "Shift + " if i>=9 else "",key.keycode-KEY_0,gap],gap<.5)
	if map.courts:
		var land: Node3D = map.get_node("Courts")
		for title in ["West","Centre","East"]:
			check("courts section "+title,land.get_node(title).has_node(title))
		for route in map.courts.routes:
			game.jump_to(land.to_global(route[0]))
			await ticks(10)
			var rest := await walk(land,hero,route[1],2400)
			check("courts route %s, %.2f m short"%[route[2],rest],rest<.5 and hero.is_on_floor())
		if render:
			game.arena_camera.current = true
			for picture in map.courts.shots:
				game.jump_to(land.to_global(picture[0]))
				await shot("courts-%s"%picture[1])
			game.focus()
			for part in [["west",-46.0],["centre",22.0],["east",88.0]]:
				var spot := land.to_global(Vector3(part[1],0,0))
				game.view.position = spot+Vector3(0,120,.1)
				game.view.look_at(spot,Vector3.FORWARD)
				await shot("courts-%s-plan"%part[0])
				game.view.position = spot+Vector3(8,38,62)
				game.view.look_at(spot)
				await shot("courts-%s"%part[0])
				game.get_node("DayNight").set_hour(23)
				await shot("courts-%s-night"%part[0])
				game.get_node("DayNight").set_hour(10)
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

## Panes are either cut for this house or belong to windows from the shared library.
func glazed(section: Node, own: String) -> bool:
	return section.has_node(own) or section.get_children().any(func(n): return str(n.name).begins_with("window_"))

## Every thing of the city library loads, copies share one mesh and a hand placed one takes its colours.
func library(map: Node3D) -> void:
	var kind := preload("res://scripts/world/city_asset.gd")
	check("library of %d things"%kind.things().size(),kind.things().keys().all(func(t): return kind.mesh_of(t).get_surface_count()>0))
	var copies := {}
	for node: MeshInstance3D in map.find_children("*","MeshInstance3D",true,false):
		copies[node.mesh] = copies.get(node.mesh,0)+1
	var used := 0
	for title in kind.things():
		used += copies.get(kind.mesh_of(title),0)
	check("%d copies of library meshes"%used,used>0)
	var node := MeshInstance3D.new()
	node.set_script(kind)
	node.title = "barrel_open"
	var dye: Array[Color] = [Color.RED]
	node.tints = dye
	map.add_child(node)
	var paint := node.get_surface_override_material(0) as ShaderMaterial
	check("hand placed thing",node.mesh==kind.mesh_of("barrel_open") and paint != null and paint.get_shader_parameter("first")==Vector3(1,0,0))
	node.free()
