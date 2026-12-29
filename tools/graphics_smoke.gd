extends Node
## Picture settings: presets, single choices, the file, the panel in the pause menu, the maps.
## godot --headless --path . res://tools/GraphicsSmoke.tscn
## With a screen, graphics-shot=<folder> after -- saves the arena and the pause menu.

const FILE := "user://graphics_smoke.cfg"
const MAPS := ["res://scenes/Game.tscn", "res://scenes/Castle.tscn", "res://scenes/ValrocheGame.tscn"]
var failures := 0


func check(ok: bool, what: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL: ", what)


func _ready() -> void:
	PlayerProfile.persistence_enabled = false
	GraphicsSettings.persistence_enabled = true
	GraphicsSettings.save_path = FILE
	_check_settings()
	for path: String in MAPS:
		await _check_map(path)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(FILE))
	print("Graphics smoke OK" if failures == 0 else "Graphics smoke FAILED: %d" % failures)
	get_tree().quit(1 if failures else 0)


func _check_settings() -> void:
	for key: String in GraphicsSettings.PRESETS:
		GraphicsSettings.use_preset(key)
		check(GraphicsSettings.preset() == key, "preset " + key)
		check(GraphicsSettings.PRESETS[key].keys() == GraphicsSettings.PRESETS["high"].keys(), "same settings in " + key)
	GraphicsSettings.change("fog", 1)
	GraphicsSettings.change("msaa", 7)
	GraphicsSettings.change("taa", 1)
	check(GraphicsSettings.preset() == GraphicsSettings.CUSTOM, "one change makes the choice custom")
	check(GraphicsSettings.values["msaa"] == 4 and GraphicsSettings.values["taa"] is bool, "wrong values stay out")
	GraphicsSettings.values["fog"] = 2
	GraphicsSettings.load_from_disk()
	check(GraphicsSettings.values["fog"] == 1, "the choice comes back from the file")
	GraphicsSettings.use_preset("high")


func _check_map(path: String) -> void:
	var view := get_viewport()
	var before := [view.msaa_3d, view.use_taa, view.scaling_3d_scale, view.mesh_lod_threshold]
	var game: Node = load(path).instantiate()
	add_child(game)
	for i in 5:
		await get_tree().process_frame
	var sun: DirectionalLight3D = game.get_node("Sun")
	var environment: Environment = game.get_node("WorldEnvironment").environment
	check(view.msaa_3d == Viewport.MSAA_4X and view.use_taa and sun.shadow_enabled, path + " high")
	check(environment.ssao_enabled and sun.light_angular_distance > 0.0, path + " high shading")

	var menu: Node = game.get_node("PauseMenu")
	menu.open()
	menu.find_child("GraphicsButton", true, false).pressed.emit()
	var panel: GraphicsPanel = menu.get_node("GraphicsPanel")
	check(panel.visible and not menu.get_node("Center").visible, path + " panel opens")
	for setting: String in GraphicsSettings.values:
		check(panel._controls.has(setting), "the panel has " + setting)
	panel._presets["low"].pressed.emit()
	check(view.msaa_3d == Viewport.MSAA_DISABLED and not view.use_taa and view.scaling_3d_scale < 1.0, path + " low")
	check(not environment.ssao_enabled and sun.light_angular_distance == 0.0 and sun.shadow_enabled, path + " low shading")
	if "air" in game:
		check(not game.air.parts["smoke"].visible and not game.air.parts["life"].visible, "air of the low preset")
		check(game.city.detail.share < 1.0, "small things end closer")
	await _shot(path, "low")
	var shadows: OptionButton = panel._controls["shadows"]
	shadows.item_selected.emit(0)
	check(not sun.shadow_enabled and panel._controls["soft"].disabled, path + " shadows off")
	(panel._controls["glow"] as CheckBox).button_pressed = false
	check(not environment.glow_enabled, path + " glow off")
	check(panel._custom.modulate.a == 1.0, path + " own choice is marked")
	panel._presets["high"].pressed.emit()
	check(sun.shadow_enabled and environment.glow_enabled and view.use_taa, path + " high again")
	await _shot(path, "high")
	if "air" in game:
		check(game.air.parts["smoke"].visible and game.city.detail.share == 1.0, "air of the high preset")
	var escape := InputEventAction.new()
	escape.action = "ui_cancel"
	escape.pressed = true
	Input.parse_input_event(escape)
	for i in 3:
		await get_tree().process_frame
	check(not panel.visible and menu.visible and menu.get_node("Center").visible, path + " Esc leads back to the pause menu")
	menu.close()
	game.queue_free()
	for i in 3:
		await get_tree().process_frame
	check([view.msaa_3d, view.use_taa, view.scaling_3d_scale, view.mesh_lod_threshold] == before, path + " gives the viewport back")
	GraphicsSettings.use_preset("medium")
	GraphicsSettings.use_preset("high")


func _shot(path: String, key: String) -> void:
	for argument in OS.get_cmdline_user_args():
		if not argument.begins_with("graphics-shot="):
			continue
		for i in 20:
			await get_tree().process_frame
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/%s-%s.png" % [argument.trim_prefix("graphics-shot="), path.get_file().get_basename(), key])
