class_name CombatHUD
extends Control
## Turn queue, round number and timer. Actions live in the 12x4 bottom grid.

@onready var turn_panel: PanelContainer = $TurnPanel
@onready var round_label: Label = $TurnPanel/Margin/VBox/Round
@onready var queue_label: Label = $TurnPanel/Margin/VBox/Queue
@onready var selected_label: Label = $TurnPanel/Margin/VBox/Selected

var _player: PlayerCharacter = null
var _manager: CombatManager = null
var _display_time: float = 0.0
var _refresh_accumulator: float = 0.0


func _ready() -> void:
	set_process(false)
	turn_panel.visible = false


func _exit_tree() -> void:
	_disconnect_all()


func bind_player(player: PlayerCharacter) -> void:
	if _player == player:
		return
	if _player != null and is_instance_valid(_player):
		if _player.abilities_changed.is_connected(_on_player_changed):
			_player.abilities_changed.disconnect(_on_player_changed)
	_player = player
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
