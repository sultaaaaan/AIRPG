class_name SendingStonePanel
extends CanvasLayer
## Text message box for the local hero's Sending Stones.
##
## The panel only talks to the local PlayerCharacter: the server validates the
## stone, its daily charge and the text, then echoes the message to every player.

const MAX_HISTORY: int = 20
const PANEL_SIZE := Vector2(480, 380)

var _player: PlayerCharacter = null
var _uid: int = 0
var _root: Control
var _history: RichTextLabel
var _input: LineEdit
var _status: Label
var _lines: Array[String] = []


func _ready() -> void:
	layer = 19
	_build()
	visible = false


func bind_player(hero: PlayerCharacter) -> void:
	if _player == hero:
		return
	if is_instance_valid(_player):
		if _player.sending_stone_requested.is_connected(_on_stone_requested):
			_player.sending_stone_requested.disconnect(_on_stone_requested)
		if _player.sending_message_received.is_connected(_on_message_received):
			_player.sending_message_received.disconnect(_on_message_received)
	_player = hero
	if _player == null:
		return
	if not _player.sending_stone_requested.is_connected(_on_stone_requested):
		_player.sending_stone_requested.connect(_on_stone_requested)
	if not _player.sending_message_received.is_connected(_on_message_received):
		_player.sending_message_received.connect(_on_message_received)


func open_for(uid: int) -> void:
	_uid = uid
	visible = true
	_status.text = "Один заряд до рассвета. Послание увидят все игроки."
	_input.text = ""
	_refresh_history()
	_input.grab_focus()


func close() -> void:
	visible = false


func _on_stone_requested(uid: int) -> void:
	open_for(uid)


func _on_message_received(sender_name: String, text: String) -> void:
	_lines.append("%s: %s" % [sender_name, text])
	while _lines.size() > MAX_HISTORY:
		_lines.pop_front()
	_refresh_history()
	visible = true
	_status.text = "Новое послание от %s." % sender_name


func _on_send_pressed() -> void:
	if _player == null or not is_instance_valid(_player) or _uid <= 0:
		return
	var text := _input.text.strip_edges()
	if text.is_empty():
		_status.text = "Введите текст послания."
		return
	_player.request_sending_message(_uid, text)
	_input.text = ""
	_status.text = "Послание отправлено."


func _refresh_history() -> void:
	if _history == null:
		return
	_history.text = "\n".join(_lines)


func _build() -> void:
	_root = Control.new()
	_root.name = "Root"
	_root.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(_root)
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var overlay := ColorRect.new()
	overlay.color = Color(0.02, 0.03, 0.05, 0.55)
	overlay.mouse_filter = Control.MOUSE_FILTER_STOP
	_root.add_child(overlay)
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var center := CenterContainer.new()
	_root.add_child(center)
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	var panel := PanelContainer.new()
	panel.custom_minimum_size = PANEL_SIZE
	center.add_child(panel)

	var margin := MarginContainer.new()
	margin.add_theme_constant_override("margin_left", 16)
	margin.add_theme_constant_override("margin_right", 16)
	margin.add_theme_constant_override("margin_top", 12)
	margin.add_theme_constant_override("margin_bottom", 12)
	panel.add_child(margin)

	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 8)
	margin.add_child(content)

	var title := Label.new()
	title.text = "Камни посланий"
	title.add_theme_font_size_override("font_size", 18)
	content.add_child(title)

	_history = RichTextLabel.new()
	_history.custom_minimum_size = Vector2(0, 180)
	_history.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_history.scroll_following = true
	_history.bbcode_enabled = false
	_history.text = "Сообщений пока нет."
	content.add_child(_history)

	_input = LineEdit.new()
	_input.placeholder_text = "Текст послания"
	_input.max_length = PlayerCharacter.MAX_SENDING_LENGTH
	_input.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_input.text_submitted.connect(func(_text: String) -> void: _on_send_pressed())
	content.add_child(_input)

	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 8)
	content.add_child(buttons)

	var send := Button.new()
	send.text = "Отправить"
	send.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	send.pressed.connect(_on_send_pressed)
	buttons.add_child(send)

	var close_button := Button.new()
	close_button.text = "Закрыть"
	close_button.pressed.connect(close)
	buttons.add_child(close_button)

	_status = Label.new()
	_status.add_theme_font_size_override("font_size", 11)
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	content.add_child(_status)
