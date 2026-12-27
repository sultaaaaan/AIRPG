class_name CombatHUD
extends Control
## Turn queue, round number and timer. Actions live in the 8x3 bottom grid.

@onready var turn_panel: PanelContainer = $TurnPanel
@onready var round_label: Label = $TurnPanel/Margin/VBox/Round
@onready var queue_label: Label = $TurnPanel/Margin/VBox/Queue
@onready var selected_label: Label = $TurnPanel/Margin/VBox/Selected

var _portrait := TextureRect.new()
var _vitals := PanelContainer.new()
var _life := ProgressBar.new()
var _name := Label.new()
var _value := Label.new()
var _effects := Label.new()

var _player: PlayerCharacter = null
var _manager: CombatManager = null
var _display_time: float = 0.0
var _refresh_accumulator: float = 0.0


func _ready() -> void:
	set_process(false)
	turn_panel.visible = false
	_build_vitals()


func _exit_tree() -> void:
	_disconnect_all()


func bind_player(player: PlayerCharacter) -> void:
	if _player == player:
		return
	if _player != null and is_instance_valid(_player):
		if _player.abilities_changed.is_connected(_on_player_changed):
			_player.abilities_changed.disconnect(_on_player_changed)
	_player = player
	if is_instance_valid(player):
		_portrait.texture = preload("res://scripts/ui/gothic_art.gd").portrait(
			str(player.character.get("class", "")), player.character.get("gender") == "female"
		)
	if _player != null:
		_player.abilities_changed.connect(_on_player_changed)
	_refresh()


func bind_combat(manager: CombatManager) -> void:
	if _manager == manager:
		return
	if _manager != null and is_instance_valid(_manager):
		if _manager.state_changed.is_connected(_on_combat_changed):
			_manager.state_changed.disconnect(_on_combat_changed)
	_manager = manager
	if _manager != null:
		_manager.state_changed.connect(_on_combat_changed)
	_refresh()


func _disconnect_all() -> void:
	if _player != null and is_instance_valid(_player) and _player.abilities_changed.is_connected(_on_player_changed):
		_player.abilities_changed.disconnect(_on_player_changed)
	if _manager != null and is_instance_valid(_manager) and _manager.state_changed.is_connected(_on_combat_changed):
		_manager.state_changed.disconnect(_on_combat_changed)


func _on_player_changed() -> void:
	_refresh()


func _on_combat_changed() -> void:
	_display_time = _manager.time_left if _manager != null else 0.0
	_refresh()


func _process(delta: float) -> void:
	if _refresh_accumulator + delta >= 0.1:
		_refresh_vitals()
	if _manager == null or not _manager.active:
		_refresh_accumulator += delta
		if _refresh_accumulator >= 0.1:
			_refresh_accumulator = 0.0
			_refresh_selected()
		return
	_display_time = maxf(0.0, _display_time - delta)
	_refresh_accumulator += delta
	if _refresh_accumulator >= 0.1:
		_refresh_accumulator = 0.0
		_refresh_selected()
	round_label.text = _turn_status_text()


func _turn_status_text() -> String:
	var text := "Раунд %d · %d с" % [_manager.round_number, ceili(_display_time)]
	if _player == null or not _player.in_combat:
		return text
	text += _escape_text()
	if not _player.is_current_turn:
		return text + "\nОжидание хода"
	return text + "\nДвижение %.1f · Д %s · Б %s" % [
		_player.movement_left,
		"✓" if _player.action_available else "—",
		"✓" if _player.bonus_available else "—",
	]


## Tells the player how far they still have to run to leave the fight.
func _escape_text() -> String:
	var nearest := INF
	for other in _player.find_hostiles_in_range(INF):
		if other.in_combat:
			nearest = minf(nearest, other._flat_distance_to(_player.global_position))
	if nearest == INF:
		return ""
	if nearest > CombatManager.ESCAPE_RADIUS:
		return "\nВраги далеко: отбегите и\nзавершите ход, чтобы уйти"
	return "\nДо врага %.0f · побег дальше %.0f" % [nearest, CombatManager.ESCAPE_RADIUS]


func _refresh() -> void:
	var fighting := _manager != null and _manager.active
	turn_panel.visible = fighting
	set_process(_player != null)
	_refresh_vitals()
	if not fighting:
		_refresh_selected()
		return
	_display_time = _manager.time_left
	round_label.text = _turn_status_text()

	var lines := PackedStringArray()
	var entries := _manager.queue_entries()
	for index in entries.size():
		var entry := entries[index]
		var marker := "▶ " if index == _manager.turn_index else "  "
		var dead := " ☠" if not bool(entry.get("alive", true)) else ""
		lines.append("%s%s (%d)%s" % [
			marker,
			str(entry.get("display", "?")),
			int(entry.get("initiative", 0)),
			dead,
		])
	queue_label.text = "\n".join(lines)
	_refresh_selected()


func _refresh_selected() -> void:
	if _player == null or _player.selected_action == &"":
		selected_label.text = "Действие не выбрано"
		return
	if _player.selected_action == &"attack":
		selected_label.text = "Выбрано: Атака — кликните цель"
		return
	var ability := _player.abilities.find(_player.selected_action)
	if ability == null:
		selected_label.text = "Действие не выбрано"
		return
	selected_label.text = "Выбрано: %s — кликните цель" % ability.display_name


func _build_vitals() -> void:
	add_child(_vitals)
	_vitals.visible = false
	_vitals.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_vitals.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_vitals.grow_vertical = Control.GROW_DIRECTION_BEGIN
	_vitals.offset_left = -602
	_vitals.offset_right = -420
	_vitals.offset_top = -153
	_vitals.offset_bottom = -12
	var stack := VBoxContainer.new()
	stack.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_vitals.add_child(stack)
	stack.alignment = BoxContainer.ALIGNMENT_CENTER
	_portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	_portrait.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	_portrait.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_portrait.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stack.add_child(_portrait)
	stack.add_child(_effects)
	_effects.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_effects.add_theme_font_size_override("font_size", 13)
	_effects.add_theme_color_override("font_color", Color("ffda91"))
	_life.custom_minimum_size.y = 30
	_life.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_life.show_percentage = false
	for key in ["background", "fill"]:
		var style := StyleBoxFlat.new()
		style.bg_color = Color("250d13") if key == "background" else Color("8e3437")
		style.border_color = Color("bd8955")
		style.set_border_width_all(1)
		style.set_corner_radius_all(5)
		_life.add_theme_stylebox_override(key, style)
	stack.add_child(_life)
	var row := HBoxContainer.new()
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_life.add_child(row)
	row.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	row.offset_left = 8
	row.offset_right = -8
	# A long name is cut short; the hit points always stay whole.
	_name.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_name.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	for label: Label in [_name, _value]:
		row.add_child(label)
		label.size_flags_vertical = Control.SIZE_FILL
		label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
		label.add_theme_constant_override("outline_size", 4)
		label.add_theme_color_override("font_outline_color", Color("230a0e"))


func _refresh_vitals() -> void:
	_vitals.visible = is_instance_valid(_player)
	if not _vitals.visible:
		return
	_life.max_value = maxi(1, _player.max_hp)
	_life.value = _player.current_hp
	_name.text = _player.nickname
	_value.text = "%d / %d" % [_player.current_hp, _player.max_hp]
	if _player.temp_hp > 0:
		_value.text += " +%d" % _player.temp_hp
	var active := PackedStringArray()
	var timers := {"Яд": _player.poisoned_time, "Паралич": _player.paralyzed_time,
		"Оглушение": _player.stunned_time, "Страх": _player.frightened_time,
		"Опутан": _player.restrained_time, "Очарование": _player.charmed_time,
		"Невидимость": _player.invisible_time, "Полёт": _player.flying_time,
		"Ускорение": _player.haste_time, "Неуязвимость": _player.invulnerable_time,
		"Превращение": _player.transform_time, "Изгнание": _player.turned_time}
	for effect in timers:
		if timers[effect] > 0:
			active.append("%s %d с" % [effect, ceili(timers[effect])])
	_effects.text = "  •  ".join(active)
	_effects.visible = not active.is_empty()
