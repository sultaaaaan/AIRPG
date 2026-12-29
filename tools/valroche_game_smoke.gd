extends Node
## Check of the town as a map of the game. Arguments of scenes/ValrocheGame.tscn after --:
##   town-check             walks a hero from the road through the gate, then looks into a tavern
##   town-fps               frame time of the game camera, needs a real graphics card
##   town-shot=<folder>     pictures of the game camera, only=road,talk takes some of them

var game: Node
var failures := 0


func expect(ok: bool, what: String) -> void:
	print("TOWN ", "ok    " if ok else "FAILED ", what)
	if not ok:
		failures += 1


func wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, true).timeout


func run(owner_: Node) -> void:
	game = owner_
	var folder := ""
	for flag in OS.get_cmdline_user_args():
		if flag.begins_with("town-shot="):
			folder = flag.get_slice("=", 1)
	# Nothing is drawn while the hero settles. Run the pictures with --fixed-fps 60.
	RenderingServer.render_loop_enabled = folder.is_empty()
	await wait(1.0)
	var hero: PlayerCharacter = game._find_local_player()
	if "town-fps" in OS.get_cmdline_user_args():
		await _measure(hero)
	elif folder:
		await _shots(hero, folder)
	else:
		await _check(hero)
	print("TOWN failures=", failures)
	get_tree().quit(1 if failures else 0)


func _measure(hero: PlayerCharacter) -> void:
	var city: Node3D = game.city
	var screen: RID = game.get_viewport().get_viewport_rid()
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	RenderingServer.viewport_set_measure_render_time(screen, true)
	print("TOWN fps on ", RenderingServer.get_video_adapter_name(), " at ", game.get_viewport().size)
	var tavern: Node3D = city.houses.homes[77].node
	for place: Array in [
		["road", game.start, 11.0], ["market", city.at([765, 850]), 11.0], ["ring", city.polar(330, 1.32), 11.0],
		["dock", city.at([750, 1120]), 11.0], ["crown", city.polar(212, PI), 11.0], ["tavern", tavern.to_global(Vector3(-1, 0.4, 2)), 19.0],
		["market-night", city.at([765, 850]), 22.0],
	]:
		for zoom: float in [1.0, 2.0]:
			hero.global_position = place[1] + Vector3.UP * 0.3
			hero.velocity = Vector3.ZERO
			game._camera_zoom = zoom
			game.get_node("DayNight").set_hour(place[2])
			await wait(2.5)
			var begun := Time.get_ticks_usec()
			var frames := 0
			var gpu := 0.0
			var cpu := 0.0
			while Time.get_ticks_usec() - begun < 1500000:
				await get_tree().process_frame
				frames += 1
				gpu += RenderingServer.viewport_get_measured_render_time_gpu(screen)
				cpu += RenderingServer.viewport_get_measured_render_time_cpu(screen) + RenderingServer.get_frame_setup_time_cpu()
			print("TOWN fps %-13s zoom %.0f  %4d   gpu %.1f ms   render cpu %.1f ms   draws %d   triangles %.2f M" % [
				place[0], zoom, frames * 1000000 / (Time.get_ticks_usec() - begun), gpu / frames, cpu / frames,
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
				RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME) / 1000000.0])


func _shots(hero: PlayerCharacter, folder: String) -> void:
	var city: Node3D = game.city
	var tavern: Node3D = city.houses.homes[77].node
	var places := [
		["road", game.start, 9.0], ["crown", city.polar(212, PI), 11.0], ["gate", city.polar(543, PI), 9.0], ["market", city.at([765, 850]), 12.0],
		["floor0", tavern.to_global(Vector3(-1, 0.4, 2)), 11.0], ["floor1", tavern.to_global(Vector3(-1, 3.5, 1)), 11.0], ["floor2", tavern.to_global(Vector3(-1, 6.6, 1)), 19.0], ["floor3", tavern.to_global(Vector3(-1, 9.7, 1)), 11.0],
		["tavern", tavern.to_global(Vector3(-1, 0.3, 2)), 19.0], ["talk", tavern.to_global(Vector3(-1, 0.3, 2)), 18.0], ["street-night", city.polar(330, 1.32), 23.0],
	]
	var only := ""
	for flag in OS.get_cmdline_user_args():
		if flag.begins_with("only="):
			only = flag.get_slice("=", 1)
	for place: Array in places:
		if only and not place[0] in only.split(","):
			continue
		hero.global_position = place[1] + Vector3.UP * 0.3
		hero.velocity = Vector3.ZERO
		game.get_node("DayNight").set_hour(place[2])
		RenderingServer.render_loop_enabled = false
		await wait(4.0)
		if place[0] == "talk":
			var near: int = game.people.neighbour(hero.global_position, 9.0)
			if near >= 0:
				game.talk.begin(near)
		RenderingServer.render_loop_enabled = true
		for i in 4:
			await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png(folder.path_join("town-%s.png" % place[0]))


func _check(hero: PlayerCharacter) -> void:
	expect(hero != null and hero.is_on_floor(), "the hero stands on the road")
	expect(hero.global_position.x < -205.0, "outside the gate")
	Input.action_press("move_forward")
	await wait(16.0)
	Input.action_release("move_forward")
	print("TOWN at ", hero.global_position)
	expect(hero.global_position.x > -190.0, "walked in through the gate")
	expect(not hero.in_combat and not game.dialogue_panel.visible, "nothing happens on entry")
	expect(not game.is_in_camp(hero.global_position), "no long rest in the street")
	var home: Dictionary = game.city.houses.homes[77]
	hero.global_position = home.node.to_global(Vector3(-1, 0.4, 2))
	await wait(3.0)
	expect(hero.is_on_floor() and game.is_in_camp(hero.global_position), "a bed in the tavern")
	expect(game._inside == 77, "only his storey is shown")
	expect(home.things != null and home.next == 0, "the tavern is furnished")
	# A talk with the landlord and his goods.
	game.get_node("DayNight").set_hour(18.0)
	await wait(1.5)
	var landlord := -1
	for id: int in game.people.shown:
		if game.people.folk[id].role == "Хозяин таверны":
			landlord = id
	expect(landlord >= 0, "the landlord is at work")
	if landlord >= 0:
		hero.global_position = game.people.shown[landlord].host.position + home.node.global_basis.z * 1.2 + Vector3.UP * 0.2
		await wait(0.6)
		game.talk.begin(landlord)
		expect(game.dialogue_panel.visible and game.dialogue_panel.option_count() == 6, "he talks and trades")
		print("TOWN name: ", game.talk.title())
		print("TOWN he says: ", game.dialogue_panel.current_text())
		game.dialogue_panel._on_option_pressed(4)
		expect(game.people.folk[landlord].surname in game.dialogue_panel.current_text(), "he gives his name")
		print("TOWN he is: ", game.dialogue_panel.current_text())
		game.dialogue_panel._on_option_pressed(2)
		print("TOWN rumour: ", game.dialogue_panel.current_text())
		game.dialogue_panel._on_option_pressed(3)
		expect(game.dialogue_panel.option_count() == 9, "he knows the way to eight places")
		game.dialogue_panel._on_option_pressed(3)
		print("TOWN way: ", game.dialogue_panel.current_text())
		game.dialogue_panel._on_option_pressed(0)
		expect(game.inventory_panel.visible and not game.dialogue_panel.visible, "the goods are open")
		var shop: Merchant = game.talk.shops[77]
		hero.inventory.balance_cp = 100000
		var had: int = shop.inventory.slots.size()
		var first: ItemInstance = shop.inventory.slots[0]
		var stock: int = first.quantity
		shop.request_buy(first.uid, 1)
		expect(had > 0 and first.quantity == stock - 1 and hero.inventory.balance_cp < 100000, "a purchase goes through")
		# The save remembers what was sold.
		SessionSaveService.save_dir = "user://test_sessions"
		var trader: Merchant = game.get_node("Merchant")
		var left: int = trader.inventory.get_item_count(&"rope")
		var id := first.def_id
		var kept: int = shop.inventory.get_item_count(id)
		expect(bool(game.get_node("SessionSaveService").save_session("stock").ok), "the session is saved")
		shop.inventory.remove_item(id, 1)
		trader.inventory.remove_item(&"rope", 1)
		game.get_node("SessionSaveService").load_session("stock")
		expect(shop.inventory.get_item_count(id) == kept, "the stock of the tavern comes back")
		expect(left > 0 and trader.inventory.get_item_count(&"rope") == left, "so does the stock on the square")
		expect(shop.inventory.find_uid(first.uid) == null, "loaded goods get ids of this run")
		DirAccess.remove_absolute(ProjectSettings.globalize_path(game.get_node("SessionSaveService").path_for("stock")))
		game.inventory_panel.close()
		await wait(0.3)
		expect(game.people.held == -1, "he goes back to work")
	hero.global_position = game.city.at([773, 851]) + Vector3.UP * 0.5
	await wait(2.0)
	expect(game._inside == 0 and game._window < 0.5, "the house closes again")
	expect(game._nearest_interactable is Merchant, "the merchant is on the square")
	hero.global_position = game.lift.position + Vector3(2.7, 0.3, 5.6)
	await wait(1.0)
	print("TOWN hint: ", game.interact_hint.text)
	expect(game.interact_hint.text.contains("E — "), "the lift can be started")
	game._ask_lift()
	expect(game.lift.phase == game.lift.Phase.LOADING, "the lift moves")
	SessionSaveService.save_dir = "user://town_smoke_sessions"
	game.get_node("DayNight").set_hour(21.0)
	expect(game.session_save.save_session("t").ok, "session saved")
	game.get_node("DayNight").set_hour(3.0)
	expect(game.session_save.load_session("t").ok and absf(game.get_node("DayNight").time_hours - 21.0) < 0.1, "the hour comes back")
	# The harbour: into the water and out again.
	hero.global_position = game.city.at([780, 1440]) + Vector3(0, 1.5, 0)
	hero.global_position.y = 0.5
	await wait(3.0)
	expect(hero.is_swimming(), "the bay is for swimming")
