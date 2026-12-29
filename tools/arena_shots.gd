extends Node
## Pictures of the arena: godot --path . res://tools/ArenaShots.tscn -- <folder> [<name>...]
## Shot by the camera of the game, needs a window (or xvfb-run).
## Optional final argument msaa=0, msaa=2 or msaa=4 selects the AA mode.
## shadow-compare captures the same camera with individual shadow effects disabled.

const PLACES := {
	"camp": [Vector3(-14, 0.1, 1.2), 1.0, 9.0], "centre": [Vector3(0, 0.1, 0), 1.0, 10.0],
	"pond": [Vector3(9, 0.1, -5), 1.4, 11.0], "mountain": [Vector3(-9.5, 0.1, 21.8), 1.6, 10.0],
	"behind": [Vector3(-15, 0.1, 6), 1.2, 10.0], "gate": [Vector3(0, 0.1, -31), 1.7, 14.0],
	"chapel": [Vector3(26.5, 0.1, -26), 1.7, 15.0], "night": [Vector3(-13.5, 0.1, 1.5), 1.3, 0.0],
	"crate": [Vector3(5, 0.1, -5.45), 0.8, 10.0],
}


func _ready() -> void:
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	var asked := OS.get_cmdline_user_args()
	var draft := CharacterDraft.new()
	draft.character_name = "Путник"
	draft.class_data = ClassRepository.find(&"fighter")
	draft.background = BackgroundRepository.find(&"soldier")
	draft.species = SpeciesRepository.find(&"human")
	draft.apply_standard_array({
		&"strength": 15, &"dexterity": 12, &"constitution": 14,
		&"intelligence": 8, &"wisdom": 10, &"charisma": 13,
	})
	NetworkManager.players = {1: "Путник"}
	NetworkManager.characters = {1: draft.to_payload()}
	var game: Node = (load("res://scenes/Game.tscn") as PackedScene).instantiate()
	var places := asked.duplicate()
	var compare := "shadow-compare" in places
	places.erase("shadow-compare")
	for arg in asked:
		if arg.begins_with("msaa="):
			match arg:
				"msaa=0": game.arena_msaa = Viewport.MSAA_DISABLED
				"msaa=2": game.arena_msaa = Viewport.MSAA_2X
				"msaa=4": game.arena_msaa = Viewport.MSAA_4X
			places.erase(arg)
	add_child(game)
	game.encounter_service.set_process(false)
	RenderingServer.render_loop_enabled = false
	for i in 20:
		await get_tree().physics_frame
	var cycle: DayNightCycle = game.get_node("DayNight")
	cycle.cycle_seconds = 0.0
	for place: String in PLACES:
		# Only the last frames are worth drawing.
		RenderingServer.render_loop_enabled = false
		if places.size() > 1 and not place in places:
			continue
		game._local_player.position = PLACES[place][0]
		game._camera_zoom = PLACES[place][1]
		cycle.set_hour(PLACES[place][2])
		for i in 30:
			await get_tree().physics_frame
		game._view_zoom = game._camera_zoom
		RenderingServer.render_loop_enabled = true
		for i in (24 if get_viewport().use_taa else 4):
			await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [asked[0], place])
		if compare:
			await _compare_shadows(game, asked[0], place)
	get_tree().quit()


func _compare_shadows(game: Node, folder: String, place: String) -> void:
	var env: Environment = game.get_node("WorldEnvironment").environment
	var sun: DirectionalLight3D = game.get_node("Sun")
	var angle := sun.light_angular_distance
	for mode: String in ["baseline", "no-ssao", "no-ssil", "no-pcss", "no-shadows", "high", "high-taa"]:
		env.ssao_enabled = mode != "no-ssao"
		env.ssil_enabled = mode != "no-ssil"
		sun.shadow_enabled = mode != "no-shadows"
		sun.light_angular_distance = 0.0 if mode == "no-pcss" else angle
		var high := mode.begins_with("high")
		RenderingServer.directional_shadow_atlas_set_size(8192 if high else 4096, true)
		RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_HIGH if high else RenderingServer.SHADOW_QUALITY_SOFT_LOW)
		get_viewport().use_taa = mode == "high-taa"
		for i in 24:
			await RenderingServer.frame_post_draw
		var shot := get_viewport().get_texture().get_image()
		shot.save_png("%s/%s-%s.png" % [folder, place, mode])
		var centre := shot.get_size() / 2
		var crop := shot.get_region(Rect2i(centre - Vector2i(120, 160), Vector2i(240, 260)))
		crop.resize(720, 780, Image.INTERPOLATE_NEAREST)
		crop.save_png("%s/%s-%s-detail.png" % [folder, place, mode])
	env.ssao_enabled = true
	env.ssil_enabled = true
	sun.shadow_enabled = true
	sun.light_angular_distance = angle
	game._apply_arena_graphics()
