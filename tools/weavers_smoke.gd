extends Node
var failures := 0

func ticks(n: int) -> void:
	for i in n:
		await get_tree().physics_frame

func check(label: String, ok: bool) -> void:
	print("WEAVERS ",label," ",ok)
	if not ok:
		failures += 1

func run(game: Node) -> void:
	await ticks(12)
	var map = game.city
	var hero: PlayerCharacter = game._local_player
	var render: bool = "weavers-frames" in game.flags
	if render:
		game.status.hide()
		game.get_node("HUD").hide()
	for i in 4:
		var id: int = map.IDS[i]
		var h: Dictionary = map.houses[id]
		var root: Node3D = h.root
		game.jump_to(game.places[i])
		await ticks(20)
		var inspect := InputEventKey.new()
		inspect.keycode = KEY_F4
		inspect.pressed = true
		game._input(inspect)
		check("inspect %d"%id,game.view.current and game.selected==id)
		if render:
			await shot(game,str(id))
			if id==19:
				game.angle = .24
				game.elevation = .06
				game.zoom = .59
				game.focus()
				await shot(game,"detail")
				game.angle = -.46
				game.elevation = .43
				game.zoom = 1.0
				game.focus()
				game.get_node("DayNight").set_hour(23)
				await shot(game,"night")
				game.get_node("DayNight").set_hour(10)
				var center: Vector3 = (root.global_position+map.houses[20].root.global_position)*.5+Vector3.UP*4
				game.view.position = center+Vector3(17,24,39)
				game.view.look_at(center)
				await shot(game,"20-street")
				game.focus()
			if id==21:
				game.get_node("DayNight").set_hour(23)
				await shot(game,"21-night")
				game.get_node("DayNight").set_hour(10)
				game.angle = .21
				game.elevation = .105
				game.zoom = .69
				game.focus()
				await shot(game,"21-entry")
				var yard_center := root.to_global(Vector3(-8.2,1.45,-.6))
				game.view.position = yard_center+root.global_basis*Vector3(-15,10,12)
				game.view.look_at(yard_center)
				await shot(game,"21-yard")
				game.angle = -.46
				game.elevation = .43
				game.zoom = 1.0
				game.focus()
			if id==1:
				game.get_node("DayNight").set_hour(23)
				await shot(game,"1-night")
				game.get_node("DayNight").set_hour(10)
				game.angle = .16
				game.elevation = .1
				game.zoom = .6
				game.focus()
				await shot(game,"1-entry")
				var dye_yard := root.to_global(Vector3(20.6,1.6,-2.6))
				game.view.position = dye_yard+root.global_basis*Vector3(11,10,15)
				game.view.look_at(dye_yard)
				await shot(game,"1-yard")
				game.angle = -.46
				game.elevation = .43
				game.zoom = 1.0
				game.focus()
			if id==20:
				game.angle = .19
				game.elevation = .078
				game.zoom = .535
				game.focus()
				await shot(game,"20-entry")
				game.angle = -.46
				game.elevation = .43
				game.zoom = 1.0
				game.focus()
				game.get_node("DayNight").set_hour(23)
				await shot(game,"20-night")
				game.get_node("DayNight").set_hour(10)
		game._input(inspect)
		if id==20:
			var glass: StandardMaterial3D = map.home_glass
			check("home glass",glass != null and glass.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and not glass.emission_enabled and glass.albedo_color.a<.2)
			check("home roof",glazed(h.roof,"RoofGlass") and h.roof.has_node("Roof"))
			for j in 3:
				check("home floor %d"%j,glazed(h.shells[j],"Exterior%dGlass"%j) and h.levels[j].has_node("Room%d"%j))
			if render:
				await shot(game,"20-game")
				game.jump_to(root.to_global(Vector3(0,.13,h.d+7)))
				await shot(game,"20-lane")
				game.jump_to(game.places[i])
				await ticks(20)
		if id==1:
			var pane1: StandardMaterial3D = map.workshop_glass
			check("workshop glazing",pane1 != null and pane1.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and not pane1.emission_enabled and pane1.albedo_color.a<.2)
			check("workshop sections",glazed(h.roof,"RoofGlass") and glazed(h.shells[0],"Exterior0Glass") and glazed(h.shells[1],"Exterior1Glass") and h.levels[0].has_node("Room0") and h.levels[1].has_node("Room1") and root.has_node("Yard/Yard"))
			await ticks(4)
			await get_tree().process_frame
			check("workshop door in view",not h.roof.visible and not h.shells[1].visible and h.shells[0].visible)
			if render:
				await shot(game,"1-game")
		if id==21:
			var pane21: StandardMaterial3D = map.warehouse_glass
			check("warehouse glazing",pane21 != null and pane21.transparency==BaseMaterial3D.TRANSPARENCY_ALPHA and not pane21.emission_enabled and pane21.albedo_color.a<.2)
			check("warehouse sections",glazed(h.shells[0],"Exterior0Glass") and glazed(h.roof,"RoofGlass") and h.levels[0].has_node("Room0") and root.has_node("Yard/Yard"))
			if render:
				await shot(game,"21-game")
		if render and id==19:
			await shot(game,"player")
		check("landing %d"%id,hero.is_on_floor())
		if id==19:
			var pane: StandardMaterial3D = map.shop_glass
			check("transparent panes",pane != null and pane.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA and pane.albedo_color.a < .2 and not pane.emission_enabled)
			check("glass sections",glazed(h.roof,"RoofGlass") and glazed(h.shells[0],"Exterior0Glass") and glazed(h.shells[1],"Exterior1Glass"))
			check("shop mesh mounted",h.roof.has_node("Roof") and h.levels[0].has_node("Room0") and h.levels[1].has_node("Room1"))
			game.interact.rpc_id(1)
			await ticks(3)
		var action := "move_back" if id==1 else "move_left"
		Input.action_press(action)
		await ticks(53)
		Input.action_release(action)
		await ticks(12)
		check("enter %d at %s"%[id,root.to_local(hero.position)],map.current_house==id and not h.roof.visible)
		if render:
			game.jump_to(root.to_global(Vector3(5.4,.13,-4.8) if id==1 else Vector3(0,.13,1.85)))
			await shot(game,str(id)+"-inside")
			if id==1:
				game.jump_to(root.to_global(Vector3(0,.13,2.4)))
				await shot(game,"1-hall")
				game.jump_to(root.to_global(Vector3(5.86,.13,6.1)))
				await shot(game,"1-dye")
				game.jump_to(root.to_global(Vector3(5.86,3.35,-5.4)))
				await shot(game,"1-cutting")
				game.jump_to(root.to_global(Vector3(5.86,3.35,6.0)))
				await shot(game,"1-stores")
			if id==20:
				game.jump_to(root.to_global(Vector3(.32,.13,-1.35)))
				await shot(game,"20-kitchen")
				game.jump_to(root.to_global(Vector3(0,3.35,0)))
				await shot(game,"20-upper")
				game.jump_to(root.to_global(Vector3(2.16,6.55,-.68)))
				await shot(game,"20-top")
			if id==19:
				game.jump_to(root.to_global(Vector3(1.9,.16,-.38)))
				await shot(game,"counter")
				game.jump_to(root.to_global(Vector3(0,3.38,0)))
				await shot(game,"upper")
		if id==21:
			if render:
				game.jump_to(root.to_global(Vector3(2.59,.13,-2.06)))
				await shot(game,"21-scales")
				var detail := Camera3D.new()
				game.add_child(detail)
				detail.fov = 45
				detail.position = root.to_global(Vector3(3.02,2.87,-.64))
				detail.look_at(root.to_global(Vector3(4.48,1.41,-2.98)))
				detail.current = true
				await shot(game,"21-balance")
				game.arena_camera.current = true
				detail.queue_free()
				game.jump_to(root.to_global(Vector3(-1.13,.13,-.3)))
				await shot(game,"21-cargo")
			game.jump_to(root.to_global(Vector3(-8.25,.14,3.76)))
			await ticks(12)
			for direction in ["move_forward","move_back"]:
				Input.action_press(direction)
				await ticks(43)
				Input.action_release(direction)
				await ticks(13)
				var entered: bool = direction=="move_forward"
				check("warehouse yard "+direction,(map.current_house==21)==entered and hero.is_on_floor() and h.roof.visible!=entered)
			game.jump_to(root.to_global(Vector3(.05,.13,-2.15)))
			await ticks(12)
			Input.action_press("move_forward")
			await ticks(32)
			Input.action_release("move_forward")
			await ticks(9)
			check("warehouse scales",root.to_local(hero.position).x>2.37 and hero.is_on_floor())
		for j in h.levels.size()-1:
			var start := Vector3(-h.w+1.33,j*3.2+.12,3.17)
			game.jump_to(root.to_global(start))
			await ticks(10)
			var up := "move_back" if id==1 else "move_left"
			# Local -Z faces into the building.
			Input.action_press(up)
			await ticks(109 if id==1 else 94)
			Input.action_release(up)
			await ticks(9)
			var end := root.to_local(hero.position)
			check("stairs %d / %d at %s"%[id,j+2,end],map.current_house==id and map.current_floor==j+1 and hero.is_on_floor())
		for j in h.levels.size()-1:
			game.jump_to(root.to_global(Vector3(-h.w+1.33,(j+1)*3.2+.1,-3.15)))
			await ticks(12)
			var down := "move_forward" if id==1 else "move_right"
			Input.action_press(down)
			await ticks(93)
			Input.action_release(down)
			await ticks(18)
			check("descend %d / %d at %s"%[id,j+1,root.to_local(hero.position)],map.current_house==id and map.current_floor==j and hero.is_on_floor() and absf(root.to_local(hero.position).y-j*3.2)<.1)
	# The workshop faces north, so move_back goes deeper inside and move_left towards local +X.
	var works: Node3D = map.houses[1].root
	for route in [[Vector3(0,.13,8.9),"move_back",150,"weaving hall"],[Vector3(1.0,.13,-5.6),"move_left",140,"behind the looms"],[Vector3(1.4,.13,6.0),"move_left",140,"dye aisle"],[Vector3(1.4,3.33,-5.6),"move_left",140,"cutting aisle"],[Vector3(1.4,3.33,6.2),"move_left",140,"store aisle"]]:
		game.jump_to(works.to_global(route[0]))
		await ticks(12)
		Input.action_press(route[1])
		await ticks(route[2])
		Input.action_release(route[1])
		await ticks(8)
		var gone := (works.to_local(hero.position)-Vector3(route[0]))*Vector3(1,0,1)
		check("workshop %s %s"%[route[3],gone],gone.length()>8.0 and hero.is_on_floor() and map.current_house==1)
	var home: Node3D = map.houses[20].root
	for j in [1,2]:
		for side in [-1,1]:
			game.jump_to(home.to_global(Vector3(0,j*3.2+.13,0)))
			await ticks(12)
			var direction := "move_back" if side<0 else "move_forward"
			Input.action_press(direction)
			await ticks(37)
			Input.action_release(direction)
			await ticks(8)
			check("home flat %d/%d"%[j,side],home.to_local(hero.position).x*side>2.35 and hero.is_on_floor() and map.current_floor==j)
	game.jump_to(home.to_global(Vector3(0,.13,3.5)))
	await ticks(10)
	Input.action_press("move_right")
	await ticks(49)
	Input.action_release("move_right")
	await ticks(12)
	check("leave home",map.current_house==0 and map.houses[20].roof.visible and hero.is_on_floor())
	var shop: Node3D = map.houses[19].root
	for side in [-1,1]:
		game.jump_to(shop.to_global(Vector3(0,3.36,0)))
		await ticks(12)
		var key := "move_back" if side<0 else "move_forward"
		Input.action_press(key)
		await ticks(44)
		Input.action_release(key)
		await ticks(10)
		check("flat %d"%side,shop.to_local(hero.position).x*side>3 and hero.is_on_floor())
	game.jump_to(shop.to_global(Vector3(-5,.12,7.6)))
	await ticks(10)
	game.interact.rpc_id(1)
	await ticks(12)
	check("window",map.current_house==19)
	game.jump_to(game.places[8])
	await ticks(40)
	check("shop ridge",hero.position.y>14.9 and hero.is_on_floor())
	if not render:
		for i in 45:
			OS.delay_msec(12)
			await get_tree().process_frame
	print("WEAVERS failures=",failures)
	get_tree().quit(1 if failures else 0)

func shot(game: Node,label: String) -> void:
	await ticks(12)
	await RenderingServer.frame_post_draw
	var file := OS.get_environment("TEMP")+"/weavers-"+label+".png"
	check(file,game.get_viewport().get_texture().get_image().save_png(file)==OK)

## Panes are either cut for this house or belong to windows from the shared library.
func glazed(section: Node, own: String) -> bool:
	return section.has_node(own) or section.get_children().any(func(n): return str(n.name).begins_with("window_"))
