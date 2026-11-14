class_name MasterPanel
extends CanvasLayer
## Master-mode overlay: spawn palette, inspector, combat controls and notes.
##
## The UI is built in code so the scene stays small. Every action calls the
## server-side `WorldMasterService` directly; this panel only exists on the host
## and is hidden on clients.

const REFRESH_INTERVAL: float = 0.25

var game: Node = null
var _selected: Creature = null
var _refresh_accum: float = 0.0
var _log_lines: Array[String] = []

var _root: Control
var _search: LineEdit
var _monster_list: VBoxContainer
var _encounter_list: VBoxContainer
var _name_label: Label
var _stats_label: Label
var _note_edit: TextEdit
var _queue_label: Label
var _log: RichTextLabel


func _ready() -> void:
	game = get_parent()
	layer = 20
	_build()
	visible = false


func bind(host: Node) -> void:
	game = host
	if game == null:
		return
	if game.world_master != null \
			and not game.world_master.command_executed.is_connected(_on_command_executed):
		game.world_master.command_executed.connect(_on_command_executed)
	if game.combat_manager != null \
			and not game.combat_manager.state_changed.is_connected(_refresh_combat):
		game.combat_manager.state_changed.connect(_refresh_combat)


func open() -> void:
	visible = true
	_rebuild_monsters()
	_rebuild_encounters()
	_refresh_inspector()
	_refresh_combat()


func close() -> void:
	visible = false


func select_creature(creature: Creature) -> void:
	_selected = creature
	_refresh_inspector()


func selected_creature() -> Creature:
	return _selected


func monster_count() -> int:
	return MonsterCatalog.load_all().size()


func spawn_button_count() -> int:
	return _monster_list.get_child_count() if _monster_list != null else 0


func encounter_button_count() -> int:
	return _encounter_list.get_child_count() if _encounter_list != null else 0


func inspector_text() -> String:
	return _stats_label.text if _stats_label != null else ""


func queue_text() -> String:
	return _queue_label.text if _queue_label != null else ""


## Forces an immediate inspector/combat refresh (used by smoke tests and UI).
func refresh() -> void:
	_refresh_inspector()
	_refresh_combat()


func _process(delta: float) -> void:
	if not visible:
		return
	_refresh_accum += delta
	if _refresh_accum < REFRESH_INTERVAL:
		return
	_refresh_accum = 0.0
	_refresh_inspector()
	_refresh_combat()


# --- layout -----------------------------------------------------------------

func _build() -> void:
	_root = Control.new()
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)

	var columns := HBoxContainer.new()
	columns.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	columns.offset_left = 12
	columns.offset_top = 12
	columns.offset_right = -12
	columns.offset_bottom = -170
	columns.add_theme_constant_override("separation", 12)
	_root.add_child(columns)

	columns.add_child(_build_spawn_panel())

	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	spacer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	columns.add_child(spacer)

	columns.add_child(_build_inspector_panel())

	var bottom := PanelContainer.new()
	bottom.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_WIDE)
	bottom.offset_left = 12
	bottom.offset_top = -158
	bottom.offset_right = -12
	bottom.offset_bottom = -12
	_root.add_child(bottom)
	bottom.add_child(_build_bottom_content())


func _build_spawn_panel() -> Control:
	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(340, 0)
	var box := VBoxContainer.new()
	panel.add_child(box)

	var title := Label.new()
	title.text = "Монстры"
	box.add_child(title)

	_search = LineEdit.new()
	_search.placeholder_text = "Поиск по имени или id"
	_search.text_changed.connect(_on_search_changed)
	box.add_child(_search)

	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)

	_monster_list = VBoxContainer.new()
	_monster_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_monster_list)

	var encounter_title := Label.new()
	encounter_title.text = "Энкаунтеры"
	box.add_child(encounter_title)

	_encounter_list = VBoxContainer.new()
	box.add_child(_encounter_list)
	return panel


func _build_inspector_panel() -> Control:
	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(340, 0)
	var box := VBoxContainer.new()
	panel.add_child(box)

	var title := Label.new()
	title.text = "Выбранное существо"
	box.add_child(title)

	_name_label = Label.new()
	_name_label.text = "Ничего не выбрано"
	box.add_child(_name_label)

	_stats_label = Label.new()
	_stats_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_stats_label.custom_minimum_size = Vector2(0, 70)
	box.add_child(_stats_label)

	var note_title := Label.new()
	note_title.text = "Заметка мастера"
	box.add_child(note_title)

	_note_edit = TextEdit.new()
	_note_edit.custom_minimum_size = Vector2(0, 80)
	_note_edit.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	box.add_child(_note_edit)

	var note_button := Button.new()
	note_button.text = "Сохранить заметку"
	note_button.pressed.connect(_on_save_note)
	box.add_child(note_button)

	var grid := GridContainer.new()
	grid.columns = 2
	box.add_child(grid)
	_add_button(grid, "Вселиться", _on_possess)
	_add_button(grid, "Освободить", _on_release)
	_add_button(grid, "Телепорт сюда", _on_teleport)
	_add_button(grid, "Начать бой", _on_fight)
	_add_button(grid, "Убрать", _on_despawn)
	return panel


func _build_bottom_content() -> Control:
	var box := VBoxContainer.new()

	var row := HBoxContainer.new()
	box.add_child(row)

	_queue_label = Label.new()
	_queue_label.text = "Бой не идёт."
	_queue_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(_queue_label)

	var end_turn := Button.new()
	end_turn.text = "Завершить ход"
	end_turn.pressed.connect(_on_end_turn)
	row.add_child(end_turn)

	var end_fight := Button.new()
	end_fight.text = "Закончить бой"
	end_fight.pressed.connect(_on_end_fight)
	row.add_child(end_fight)

	_log = RichTextLabel.new()
	_log.custom_minimum_size = Vector2(0, 92)
	_log.scroll_following = true
	_log.text = "Команды мастера появятся здесь."
	box.add_child(_log)
	return box


func _add_button(parent: Node, text: String, callback: Callable) -> void:
	var button := Button.new()
	button.text = text
	button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	button.pressed.connect(callback)
	parent.add_child(button)


# --- data -------------------------------------------------------------------

func _rebuild_monsters() -> void:
	if _monster_list == null:
		return
	for child in _monster_list.get_children():
		child.queue_free()

	var needle := _search.text.strip_edges().to_lower() if _search != null else ""
	for monster in MonsterCatalog.up_to_cr(5.0):
		if not needle.is_empty():
			var haystack := "%s %s" % [monster.display_name.to_lower(), String(monster.id)]
			if not haystack.contains(needle):
				continue
		var button := Button.new()
		button.text = "%s · CR %s" % [monster.display_name, monster.cr]
		button.tooltip_text = "HP %d · КД %d · %s · %s" % [
			monster.max_hp, monster.armor_class, monster.id, monster.ai_profile,
		]
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.pressed.connect(_on_spawn_pressed.bind(String(monster.id)))
		_monster_list.add_child(button)


func _rebuild_encounters() -> void:
	if _encounter_list == null:
		return
	for child in _encounter_list.get_children():
		_encounter_list.remove_child(child)
		child.queue_free()
	for encounter in EncounterCatalog.load_all():
		var row := HBoxContainer.new()
		var start := Button.new()
		start.text = encounter.display_name
		start.tooltip_text = encounter.description
		start.alignment = HORIZONTAL_ALIGNMENT_LEFT
		start.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		start.pressed.connect(_on_encounter_start.bind(String(encounter.id)))
		row.add_child(start)
		var reset := Button.new()
		reset.text = "↺"
		reset.tooltip_text = "Сбросить энкаунтер и вернуть существ"
		reset.pressed.connect(_on_encounter_reset.bind(String(encounter.id)))
		row.add_child(reset)
		_encounter_list.add_child(row)


func _on_encounter_start(encounter_id: String) -> void:
	if game == null or game.encounter_service == null:
		return
	_append_log(str(game.encounter_service.start_encounter(StringName(encounter_id)).get("text", "")))
	_refresh_combat()


func _on_encounter_reset(encounter_id: String) -> void:
	if game == null or game.encounter_service == null:
		return
	_append_log(str(game.encounter_service.reset_encounter(StringName(encounter_id)).get("text", "")))
	_refresh_combat()


func _refresh_inspector() -> void:
	if _name_label == null:
		return
	if _selected == null or not is_instance_valid(_selected):
		_selected = null
		_name_label.text = "Ничего не выбрано"
		_stats_label.text = "ЛКМ по существу в режиме мастера."
		if not _note_edit.has_focus():
			_note_edit.text = ""
		return

	_name_label.text = _selected.get_display_name()
	var kind := StringName(str(Creature.KIND_KEYS.get(_selected.creature_kind, "other")))
	var control := " · под мастером" if _selected.master_controlled else ""
	_stats_label.text = "%s · HP %d/%d · КД %d · %s%s" % [
		kind, _selected.current_hp, _selected.max_hp,
		_selected.armor_class, "монстр" if _selected.faction == Creature.Faction.MONSTERS else "не монстр",
		control,
	]
	if not _note_edit.has_focus():
		_note_edit.text = game.world_master.note_for(_selected)


func _refresh_combat() -> void:
	if _queue_label == null or game == null or game.combat_manager == null:
		return
	var combat: CombatManager = game.combat_manager
	if not combat.active:
		_queue_label.text = "Бой не идёт."
		return
	var current := combat.current_creature()
	var current_name := str(current.name) if current != null else ""
	var entries := PackedStringArray()
	for entry in combat.queue_entries():
		var marker := " ◀" if str(entry.get("name", "")) == current_name else ""
		entries.append("%s%s" % [str(entry.get("display", "?")), marker])
	_queue_label.text = "Раунд %d · %s" % [combat.round_number, " → ".join(entries)]


func _append_log(text: String) -> void:
	if text.strip_edges().is_empty():
		return
	_log_lines.append(text)
	while _log_lines.size() > 8:
		_log_lines.pop_front()
	if _log != null:
		_log.text = "\n".join(_log_lines)


# --- callbacks --------------------------------------------------------------

func _on_search_changed(_text: String) -> void:
	_rebuild_monsters()


func _on_spawn_pressed(monster_id: String) -> void:
	if game == null or not game.has_method("master_spawn"):
		return
	var result: Dictionary = game.master_spawn(monster_id)
	_append_log(str(result.get("text", "")))
	if bool(result.get("ok", false)):
		var creature: Variant = result.get("creature")
		if creature is Creature:
			select_creature(creature)


func _on_possess() -> void:
	if _selected == null or game == null:
		return
	_append_log(str(game.world_master.possess(_selected).get("text", "")))
	_refresh_inspector()


func _on_release() -> void:
	if _selected == null or game == null:
		return
	_append_log(str(game.world_master.release(_selected).get("text", "")))
	_refresh_inspector()


func _on_teleport() -> void:
	if _selected == null or game == null:
		return
	var point: Vector3 = game.master_target_point()
	_append_log(str(game.world_master.teleport(_selected, point).get("text", "")))


func _on_fight() -> void:
	if _selected == null or game == null:
		return
	_append_log(str(game.world_master.start_combat(_selected).get("text", "")))
	_refresh_combat()


func _on_despawn() -> void:
	if _selected == null or game == null:
		return
	var result: Dictionary = game.world_master.despawn_creature(_selected)
	_append_log(str(result.get("text", "")))
	if bool(result.get("ok", false)):
		_selected = null
		_refresh_inspector()


func _on_save_note() -> void:
	if _selected == null or game == null:
		return
	_append_log(str(game.world_master.set_note(_selected, _note_edit.text).get("text", "")))


func _on_end_turn() -> void:
	if game == null or game.combat_manager == null:
		return
	if not game.combat_manager.active:
		return
	var current: Creature = game.combat_manager.current_creature()
	game.combat_manager.end_turn(current)
	_refresh_combat()


func _on_end_fight() -> void:
	if game == null:
		return
	_append_log(str(game.world_master.end_combat().get("text", "")))
	_refresh_combat()


func _on_command_executed(result: Dictionary) -> void:
	_append_log(str(result.get("text", "")))
