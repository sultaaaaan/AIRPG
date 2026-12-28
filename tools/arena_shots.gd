extends Node
## Pictures of the arena: godot --path . res://tools/ArenaShots.tscn -- <folder> [<name>...]
## Shot by the camera of the game, needs a window (or xvfb-run).

const PLACES := {
	"camp": [Vector3(-14, 0.1, 1.2), 1.0, 9.0], "centre": [Vector3(0, 0.1, 0), 1.0, 10.0],
	"pond": [Vector3(9, 0.1, -5), 1.4, 11.0], "mountain": [Vector3(-9.5, 0.1, 21.8), 1.6, 10.0],
	"behind": [Vector3(-15, 0.1, 6), 1.2, 10.0], "gate": [Vector3(0, 0.1, -31), 1.7, 14.0],
	"chapel": [Vector3(26.5, 0.1, -26), 1.7, 15.0], "night": [Vector3(-13.5, 0.1, 1.5), 1.3, 0.0],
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
		if asked.size() > 1 and not place in asked:
			continue
		game._local_player.position = PLACES[place][0]
		game._camera_zoom = PLACES[place][1]
		cycle.set_hour(PLACES[place][2])
		for i in 30:
			await get_tree().physics_frame
		game._view_zoom = game._camera_zoom
		RenderingServer.render_loop_enabled = true
		for i in 4:
			await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s.png" % [asked[0], place])
	get_tree().quit()
