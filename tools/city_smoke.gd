extends Node
## Launch via CityPrototype with -- city-check / city-frames / city-net.
var game
var hero: PlayerCharacter
var fail := 0

func check(label: String, ok: bool) -> void:
	print("CITY ",label,": ",ok)
	if not ok:
		fail += 1

func wait_ticks(count: int) -> void:
	for i in count:
		await get_tree().physics_frame

func run(root: Node) -> void:
	game = root
	await wait_ticks(15)
	if "city-net" in game.flags:
		await network()
	elif "city-frames" in game.flags:
		await frames()
	else:
		hero = game._local_player
		await physics()
		# Fixed-fps headless runs can finish before the audio mixer drains flight FX.
		var until := Time.get_ticks_msec()+2100
		while Time.get_ticks_msec()<until:
			OS.delay_msec(12)
			await get_tree().process_frame
	print("CITY failures=",fail)
	get_tree().quit(1 if fail else 0)

func physics() -> void:
	var city = game.city
	print("CITY start ",hero.position, " local=",city.shop.to_local(hero.position))
	check("floor",hero.is_on_floor())
	game.interact.rpc_id(1)
	await wait_ticks(3)
	check("open",city.door_open)
	Input.action_press("move_left")
	await wait_ticks(55)
	Input.action_release("move_left")
	check("door passage",city.shop.to_local(hero.position).x<5)
	game.jump_to(city.shop.to_global(Vector3(7.45,.1,5)))
	game.interact.rpc_id(1)
	await wait_ticks(5)
	check("window",city.shop.to_local(hero.position).x<6)
	game.jump_to(city.shop.to_global(Vector3(-5.3,.15,3.1)))
	Input.action_press("move_forward")
	await wait_ticks(96)
	Input.action_release("move_forward")
	print("CITY stairs ",city.shop.to_local(hero.position))
	check("stairs",city.shop.to_local(hero.position).y>3.1)
	game.jump_to(game.places[8])
	await wait_ticks(30)
	check("roof",hero.is_on_floor() and hero.position.y>11)
	for i in [4,5]:
		game.jump_to(game.places[i])
		await wait_ticks(25)
		game.interact.rpc_id(1)
		await wait_ticks(25)
		check("lower %d"%i,hero.position.y<game.places[i].y-2.7 and hero.is_on_floor())
		game.interact.rpc_id(1)
		await wait_ticks(30)
		check("exit %d"%i,hero.position.distance_to(game.places[i])<.5)
	game.jump_to(Vector3(249,-.9,363))
	await wait_ticks(30)
	check("swimming under bridge",hero.is_swimming())
	var x := hero.position.x
	Input.action_press("move_right")
	await wait_ticks(60)
	Input.action_release("move_right")
	check("swim delta",hero.position.x>x+2)
	game.jump_to(Vector3(704,-.82,364))
	await wait_ticks(20)
	Input.action_press("move_forward")
	await wait_ticks(330)
	Input.action_release("move_forward")
	print("CITY landing ",hero.position)
	check("landing",hero.position.y>4.9)
	game.jump_to(game.places[8]+Vector3.UP*2)
	hero.flying_time = 16
	hero.fly_speed_ft = 60
	Input.action_press("move_right")
	await wait_ticks(88)
	Input.action_release("move_right")
	check("fly over facade",hero.is_flying() and city.shop.to_local(hero.position).x>6.5)
	game.jump_to(city.at(72,1074,19))
	Input.action_press("move_right")
	await wait_ticks(430)
	Input.action_release("move_right")
	check("fly over west wall",hero.is_flying() and hero.position.x> -1095)
	hero.flying_time = 0
	for pos in [game.places[7],game.places[0],game.places[6]-Vector3.UP*40,city.shop.position,city.shop.position+Vector3.UP*3.2]:
		game.jump_to(pos)
		await wait_ticks(20)
		for master in [false,true]:
			game.set_master_mode(master)
			await wait_ticks(3)
			var cam: Camera3D = game._active_camera()
			var aim := hero.position+Vector3.UP
			var pixel := cam.unproject_position(aim)
			var picked = game.master_select_at(pixel) if master else game._pick_creature_at(pixel)
			check("pick master=%s at %s"%[master,pos],picked==hero and cam.is_position_in_frustum(aim))
		game.set_master_mode(false)
	for pos in [game.places[0],city.shop.position]:
		game.jump_to(pos)
		await wait_ticks(15)
		var spawned: Dictionary = game.world_master.spawn_creature("goblin",pos+Vector3(0,.1,1.6))
		if spawned.get("ok",false):
			var enemy = game.get_node("MasterSpawns").get_child(0)
			check("combat "+str(pos),game.combat_manager.start_combat(hero,enemy) or game.combat_manager.active)
			game.combat_manager.end_combat()
			game.world_master.despawn_creature(enemy)
		else:
			check(str(spawned),false)
		await wait_ticks(10)
	var slot := "city_check_%d"%OS.get_process_id()
	var service = game.session_save
	check("snapshot",service.save_session(slot).ok)
	var saved := hero.position
	game.jump_to(game.places[2])
	game.set_door.rpc(false)
	check("load",service.load_session(slot).ok)
	await wait_ticks(20)
	check("door restored",game.city.door_open)
	check("position restored",hero.position.distance_to(saved)<1)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(service.path_for(slot)))

func frames() -> void:
	print("CITY GPU ",RenderingServer.get_video_adapter_name()," CPU ",OS.get_processor_name()," res ",get_viewport().size)
	game.status.hide()
	for i in [0,3,8,9,10,1]:
		if i==9:
			game.jump_to(game.city.at(1754,1343,.12))
		elif i==10:
			game.jump_to(game.city.shop.position)
		else:
			game.jump_to(game.places[i])
		if i==1:
			game.overview.current = true
			game.get_node("HUD").hide()
		var start := Time.get_ticks_usec()
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var delay := (Time.get_ticks_usec()-start)*.001
		var times := []
		for j in 62:
			start = Time.get_ticks_usec()
			await RenderingServer.frame_post_draw
			if j>1:
				times.append((Time.get_ticks_usec()-start)*.001)
		times.sort()
		print("CITY frames ",i," median ms=",times[30]," p95=",times[56]," two frames=",delay," static MiB=",OS.get_static_memory_usage()/1048576.0)
		get_viewport().get_texture().get_image().save_png(OS.get_environment("TEMP")+"/airpg-maps/frame%d.png"%i)

func network() -> void:
	for i in 600:
		if game.players_root.get_child_count()==2:
			break
		await wait_ticks(1)
	check("two peers",game.players_root.get_child_count()==2)
	if fail:
		return
	hero = game._local_player
	if multiplayer.is_server():
		game.set_door.rpc(true)
		game.jump_to(game.places[1])
	else:
		game.jump_to(game.places[2])
	await wait_ticks(90)
	check("door synced",game.city.door_open)
	check("different districts",game.players_root.get_child(0).position.distance_to(game.players_root.get_child(1).position)>1900)
	await wait_ticks(35)
	game.jump_to(game.city.shop.position+Vector3.UP*(.1 if multiplayer.is_server() else 3.3))
	await wait_ticks(90)
	check("different floors",absf(game.players_root.get_child(0).position.y-game.players_root.get_child(1).position.y)>3)
	if multiplayer.is_server():
		game.set_master_mode(true)
		game.master_camera.position = game.places[1]+Vector3.UP*22
		await wait_ticks(15)
		game.master_camera.position = game.places[2]+Vector3.UP*22
		game.set_master_mode(false)
		game.world_master.spawn_creature("goblin",hero.position+Vector3(0,0,1.6))
		await wait_ticks(8)
		game.combat_manager.start_combat(hero,game.get_node("MasterSpawns").get_child(0))
	await wait_ticks(65)
	check("replicated enemy",game.get_node("MasterSpawns").get_child_count()==1)
	check("replicated fight",game.combat_manager.active)
	if multiplayer.is_server():
		game.combat_manager.end_combat()
		await wait_ticks(12)
		var slot := "city_net_%d"%OS.get_process_id()
		check("network save",game.session_save.save_session(slot).ok)
		game.set_door.rpc(false)
		await wait_ticks(10)
		check("network load",game.session_save.load_session(slot).ok)
		DirAccess.remove_absolute(ProjectSettings.globalize_path(game.session_save.path_for(slot)))
	await wait_ticks(90 if multiplayer.is_server() else 122)
	check("network door restored",game.city.door_open)
	check("post-load enemy",game.get_node("MasterSpawns").get_child_count()==1)
	if multiplayer.is_server():
		await wait_ticks(8)

