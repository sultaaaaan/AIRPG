class_name GraphicsPanel
extends Control
## Window with the settings of GraphicsSettings: presets above, every setting by itself below.
## The main menu and the pause menu own one each. Changes work at once and are saved at once.

signal opened
signal closed

const WIDTH := 500.0
## Setting, title, choices as [value, name] or none for a switch, hint.
const ROWS := [
	["", "Экран"],
	["fullscreen", "Во весь экран", [], ""],
	["vsync", "Вертикальная синхронизация", [], "Убирает разрывы кадра, держит частоту монитора."],
	["fps", "Предел кадров", [[0, "Нет"], [30, "30"], [60, "60"], [90, "90"], [120, "120"], [144, "144"]], ""],
	["", "Качество"],
	["scale", "Масштаб картинки", [[1.0, "100 %"], [0.85, "85 %"], [0.77, "77 %"], [0.67, "67 %"], [0.5, "50 %"]],
		"Мир рисуется мельче и растягивается. Сильно поднимает частоту кадров."],
	["shadows", "Тени", [[0, "Выключены"], [1, "Низкие"], [2, "Средние"], [3, "Высокие"]], ""],
	["soft", "Мягкие края теней", [], "Чем дальше тень от предмета, тем мягче её край."],
	["ssao", "Затенение в углах", [[0, "Выключено"], [1, "Простое"], [2, "Полное"]], "Тёмные стыки стен, земли и предметов."],
	["msaa", "Сглаживание краёв (MSAA)", [[0, "Выключено"], [2, "2x"], [4, "4x"]], ""],
	["taa", "Сглаживание по кадрам (TAA)", [], "Убирает мерцание листвы и шум теней."],
	["fxaa", "Быстрое сглаживание (FXAA)", [], "Дешёвое, немного размывает картинку."],
	["glow", "Свечение огней", [], ""],
	["distance", "Дальность деталей", [[0, "Близко"], [1, "Средне"], [2, "Далеко"]],
		"Как далеко видны мелкие предметы, их тени и подробные модели."],
	["", "Воздух Вальроша"],
	["fog", "Объёмный туман", [[0, "Выключен"], [1, "Лёгкий"], [2, "Полный"]], ""],
	["smoke", "Дым и искры", [], ""],
	["life", "Брызги, мошкара, светлячки", [], ""],
]

var _presets := {}
var _controls := {}
var _custom := Label.new()
var _rate := Label.new()
var _done := Button.new()


func _ready() -> void:
	name = "GraphicsPanel"
	visible = false
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var panel := PanelContainer.new()
	add_child(panel)
	panel.set_anchors_preset(Control.PRESET_LEFT_WIDE)
	panel.offset_left = 24.0
	panel.offset_top = 20.0
	panel.offset_bottom = -20.0
	panel.offset_right = 24.0 + WIDTH
	var margin := MarginContainer.new()
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 10)
	panel.add_child(margin)
	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 10)
	margin.add_child(content)

	var head := HBoxContainer.new()
	content.add_child(head)
	head.add_child(_label("Настройки графики", 24, Color(0.937, 0.78, 0.533)))
	_rate.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_rate.add_theme_font_size_override("font_size", 14)
	head.add_child(_rate)

	var row := HBoxContainer.new()
	content.add_child(row)
	for key: String in GraphicsSettings.PRESET_NAMES:
		var button := Button.new()
		button.text = GraphicsSettings.PRESET_NAMES[key]
		button.toggle_mode = true
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		button.pressed.connect(func() -> void:
			GraphicsSettings.use_preset(key)
			_show_values()
		)
		row.add_child(button)
		_presets[key] = button
	_custom.text = "Свои"
	_custom.custom_minimum_size.x = 60.0
	_custom.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	row.add_child(_custom)

	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	content.add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 5)
	scroll.add_child(list)
	for entry: Array in ROWS:
		list.add_child(_label(entry[1], 16, Color(0.937, 0.78, 0.533)) if entry[0] == "" else _row(entry))

	_done.text = "Готово"
	_done.custom_minimum_size.y = 40.0
	_done.pressed.connect(close)
	content.add_child(_done)
	GraphicsSettings.changed.connect(_show_values)
	_show_values()


func _process(_delta: float) -> void:
	if visible:
		_rate.text = "%d кадр/с" % roundi(Engine.get_frames_per_second())


## Before the menu behind it hears of the key.
func _input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()


func open() -> void:
	visible = true
	_show_values()
	_done.grab_focus()
	opened.emit()


func close() -> void:
	if not visible:
		return
	visible = false
	closed.emit()


func _label(text: String, size: int, color: Color) -> Label:
	var label := Label.new()
	label.text = text
	label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	return label


func _row(entry: Array) -> Control:
	var setting: String = entry[0]
	var row := HBoxContainer.new()
	row.tooltip_text = entry[3]
	var title := Label.new()
	title.text = entry[1]
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(title)
	var control: Control
	if entry[2].is_empty():
		var box := CheckBox.new()
		box.toggled.connect(func(on: bool) -> void: GraphicsSettings.change(setting, on))
		control = box
	else:
		var choice := OptionButton.new()
		choice.custom_minimum_size.x = 140.0
		for option: Array in entry[2]:
			choice.add_item(option[1])
			choice.set_item_metadata(-1, option[0])
		choice.item_selected.connect(func(index: int) -> void:
			GraphicsSettings.change(setting, choice.get_item_metadata(index))
		)
		control = choice
	control.tooltip_text = entry[3]
	row.add_child(control)
	_controls[setting] = control
	return row


func _show_values() -> void:
	for setting: String in _controls:
		var value: Variant = GraphicsSettings.values[setting]
		if _controls[setting] is OptionButton:
			var choice: OptionButton = _controls[setting]
			for index in choice.item_count:
				if choice.get_item_metadata(index) == value:
					choice.select(index)
		else:
			(_controls[setting] as CheckBox).set_pressed_no_signal(value)
	# Without shadows there are no edges to soften.
	(_controls["soft"] as CheckBox).disabled = GraphicsSettings.values["shadows"] == 0
	var now := GraphicsSettings.preset()
	for key: String in _presets:
		(_presets[key] as Button).set_pressed_no_signal(key == now)
	_custom.modulate.a = 1.0 if now == GraphicsSettings.CUSTOM else 0.25
