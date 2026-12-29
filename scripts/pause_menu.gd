extends CanvasLayer
## In-game Esc menu: resume, return to the lobby (disconnect) or quit the game.
##
## The layer runs with PROCESS_MODE_ALWAYS so it keeps receiving input while
## the rest of the scene tree is paused.

@onready var resume_button: Button = $Center/Panel/Content/ResumeButton
@onready var lobby_button: Button = $Center/Panel/Content/LobbyButton
@onready var quit_button: Button = $Center/Panel/Content/QuitButton

var _graphics_panel := GraphicsPanel.new()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	visible = false
	resume_button.pressed.connect(close)
	lobby_button.pressed.connect(_on_lobby_pressed)
	quit_button.pressed.connect(_on_quit_pressed)
	_build_session_buttons()
	_build_graphics_button()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		if visible:
			close()
		else:
			# Esc first closes an open interface window; the menu opens only
			# when nothing is covering the game.
			var game := get_parent()
			if game != null and game.has_method("try_close_top_ui") and game.try_close_top_ui():
				get_viewport().set_input_as_handled()
				return
			open()
		get_viewport().set_input_as_handled()


func open() -> void:
	visible = true
	get_tree().paused = true
	resume_button.grab_focus()


func close() -> void:
	_graphics_panel.close()
	visible = false
	get_tree().paused = false


func _on_lobby_pressed() -> void:
	close()
	NetworkManager.return_to_menu("Вы вышли в лобби.", false)


func _on_quit_pressed() -> void:
	NetworkManager.quit_game()


## The panel stands at the side without the dark cover: the choice shows in the world at once.
func _build_graphics_button() -> void:
	var button := Button.new()
	button.name = "GraphicsButton"
	button.text = "Настройки графики"
	button.custom_minimum_size.y = 42.0
	button.pressed.connect(_graphics_panel.open)
	resume_button.add_sibling(button)
	add_child(_graphics_panel)
	_graphics_panel.opened.connect(func() -> void:
		$Overlay.visible = false
		$Center.visible = false
	)
	_graphics_panel.closed.connect(func() -> void:
		$Overlay.visible = true
		$Center.visible = true
		button.grab_focus()
	)


# --- session save / load ----------------------------------------------------

func _build_session_buttons() -> void:
	var content := get_node_or_null("Center/Panel/Content")
	if content == null:
		return
	var host := not NetworkManager.is_online() or NetworkManager.is_host()
	var save_button := Button.new()
	save_button.text = "СОХРАНИТЬ СЕССИЮ"
	save_button.disabled = not host
	save_button.pressed.connect(_on_save_session)
	content.add_child(save_button)
	content.move_child(save_button, 2)

	var load_button := Button.new()
	load_button.text = "ЗАГРУЗИТЬ СЕССИЮ"
	load_button.disabled = not host
	load_button.pressed.connect(_on_load_session)
	content.add_child(load_button)
	content.move_child(load_button, 3)

	var hint := Label.new()
	hint.name = "SessionHint"
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	content.add_child(hint)
	content.move_child(hint, 4)
	if not host:
		hint.text = "Сессию сохраняет только хост."


func _on_save_session() -> void:
	var game := get_parent()
	if game == null or not game.has_method("save_session"):
		return
	var result: Dictionary = game.save_session("default")
	_set_session_hint(str(result.get("text", "")), bool(result.get("ok", false)))


func _on_load_session() -> void:
	var game := get_parent()
	if game == null or not game.has_method("load_session"):
		return
	var result: Dictionary = game.load_session("default")
	_set_session_hint(str(result.get("text", "")), bool(result.get("ok", false)))


func _set_session_hint(text: String, ok: bool) -> void:
	var hint := get_node_or_null("Center/Panel/Content/SessionHint") as Label
	if hint != null:
		hint.text = text
		hint.modulate = Color(0.7, 1.0, 0.7) if ok else Color(1.0, 0.6, 0.6)
