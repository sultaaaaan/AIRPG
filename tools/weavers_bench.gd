extends Node
## Frame cost of the weavers' quarter, day and night, with and without the detailed houses:
##   godot --disable-vsync scenes/WeaversQuarter.tscn -- weavers-bench

func run(game: Node) -> void:
	Engine.max_fps = 0
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(),true)
	var map = game.city
	for hour in [10,23]:
		game.get_node("DayNight").set_hour(hour)
		for id in map.houses:
			var h: Dictionary = map.houses[id]
			game.jump_to(h.root.to_global(Vector3(0,.12,h.d+2.16)))
			await sample("%dh door %d"%[hour,id])
		game.selected = 20
		game.angle = -.46
		game.zoom = 1.6
		game.focus()
		await sample("%dh wide view"%hour)
		for id in map.houses:
			map.houses[id].root.hide()
		await sample("%dh wide view, houses hidden"%hour)
		for id in map.houses:
			map.houses[id].root.show()
		game.arena_camera.current = true
	get_tree().quit()

func sample(label: String) -> void:
	for i in 60:
		await get_tree().process_frame
	var rid := get_viewport().get_viewport_rid()
	var times: Array[float] = []
	var gpu := 0.0
	var cpu := 0.0
	var last := Time.get_ticks_usec()
	for i in 180:
		await get_tree().process_frame
		var now := Time.get_ticks_usec()
		times.append((now-last)/1000.0)
		last = now
		gpu += RenderingServer.viewport_get_measured_render_time_gpu(rid)
		cpu += RenderingServer.viewport_get_measured_render_time_cpu(rid)
	times.sort()
	print("BENCH %s | median %.2f ms p95 %.2f | gpu %.2f cpu %.2f | %d draws %.2f M tris | vram %d MB"%[label,times[90],times[171],gpu/180,cpu/180,
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)/1e6,
		RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)/1048576])
