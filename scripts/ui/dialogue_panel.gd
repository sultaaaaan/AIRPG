class_name DialoguePanel
extends CanvasLayer

const Art := preload("res://scripts/ui/gothic_art.gd")
## Client-side dialogue window. The server sends nodes and options; this panel
## only displays them and sends the chosen index back.

var _service: DialogueService = null
var _npc_name: String = ""
var _node_id: StringName = &""
var _options: Array = []

var _portrait: TextureRect
var _title: Label
var _text: Label
var _options_box: VBoxContainer


func _ready() -> void:
	layer = 19
	_build()
	visible = false


func bind(service: DialogueService) -> void:
	if _service == service:
		return
	_service = service
	if _service != null:
		if not _service.dialogue_shown.is_connected(_on_node):
			_service.dialogue_shown.connect(_on_node)
		if not _service.dialogue_closed.is_connected(close):
			_service.dialogue_closed.connect(close)


func current_text() -> String:
	return _text.text if _text != null else ""


func show_portrait(picture: Texture2D) -> void:
	_portrait.texture = picture


func option_count() -> int:
	return _options_box.get_child_count() if _options_box != null else 0


func close() -> void:
	visible = false
	_options.clear()


func _build() -> void:
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	root.add_child(center)

	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(840, 350)
	center.add_child(panel)

	var margin := MarginContainer.new()
	margin.add_theme_constant_override("margin_left", 18)
	margin.add_theme_constant_override("margin_top", 14)
	margin.add_theme_constant_override("margin_right", 18)
	margin.add_theme_constant_override("margin_bottom", 14)
	panel.add_child(margin)

	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 10)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 24)
	margin.add_child(row)
	_portrait = TextureRect.new()
	_portrait.custom_minimum_size = Vector2(244, 244)
	_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_portrait.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	row.add_child(_portrait)
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(box)

	_title = Label.new()
	_title.add_theme_font_size_override("font_size", 24)
	_title.add_theme_color_override("font_color", Color("e9bc78"))
	box.add_child(_title)

	_text = Label.new()
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.custom_minimum_size = Vector2(0, 70)
	box.add_child(_text)

	_options_box = VBoxContainer.new()
	_options_box.add_theme_constant_override("separation", 6)
	box.add_child(_options_box)

	var close_button := Button.new()
	close_button.text = "Завершить разговор"
	close_button.pressed.connect(close)
	box.add_child(close_button)


func _on_node(
	speaker: String, text: String, options: Array,
	npc_name: String, node_id: StringName
) -> void:
	_npc_name = npc_name
	_node_id = node_id
	_options = options
	_title.text = speaker
	_portrait.texture = Art.tile(Art.PORTRAITS, {"Староста":12, "Странник":13}.get(speaker.get_slice(" ", 0), 14))
	_text.text = text
	for child in _options_box.get_children():
		_options_box.remove_child(child)
		child.queue_free()
	for index in options.size():
		var option: Dictionary = options[index]
		var button := Button.new()
		var label := str(option.get("text", ""))
		var check := StringName(str(option.get("check", "")))
		if check != &"":
			label = "%s — %s КС %d" % [label, _skill_name(check), int(option.get("dc", 0))]
		button.text = "  %02d    %s" % [index + 1, label]
		button.custom_minimum_size.y = 40
		button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		if check != &"":
			button.add_theme_color_override("font_color", Color("ffcc81"))
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.pressed.connect(_on_option_pressed.bind(index))
		_options_box.add_child(button)
	visible = true


func _on_option_pressed(index: int) -> void:
	if _service == null:
		return
	_service.request_choice(_npc_name, _node_id, index)


func _skill_name(skill: StringName) -> String:
	match skill:
		&"persuasion":
			return "Убеждение"
		&"deception":
			return "Обман"
		&"intimidation":
			return "Запугивание"
		&"perception":
			return "Восприятие"
		&"insight":
			return "Проницательность"
		_:
			return String(skill)
