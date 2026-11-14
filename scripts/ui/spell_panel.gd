class_name SpellPanel
extends CanvasLayer
## Spell picker for the local hero.
##
## Spells are adapted into AbilityData by SpellAdapter, so this panel only picks
## an id and a slot level; the existing ability RPCs and AbilityComponent do the
## authoritative work. Class features stay in the bottom action bar.

var game: Node = null
var _player: PlayerCharacter = null
var _root: Control
var _list: VBoxContainer
var _slot_select: OptionButton
var _status: Label
var _log: Label
var _log_lines: Array[String] = []


func _ready() -> void:
	game = get_parent()
	layer = 18
	_build()
	visible = false


func bind_player(hero: PlayerCharacter) -> void:
	if _player == hero:
		return
	if _player != null and is_instance_valid(_player) \
			and _player.abilities_changed.is_connected(_refresh):
		_player.abilities_changed.disconnect(_refresh)
	_player = hero
	if _player != null and not _player.abilities_changed.is_connected(_refresh):
		_player.abilities_changed.connect(_refresh)
	if _player != null and not _player.prepared_changed.is_connected(_refresh):
		_player.prepared_changed.connect(_refresh)
	if visible:
		_refresh()


func open() -> void:
	visible = true
	_refresh()


func close() -> void:
	visible = false


func spell_button_count() -> int:
	return _list.get_child_count() if _list != null else 0


func status_text() -> String:
	return _status.text if _status != null else ""


func select_slot(level: int) -> void:
	if _slot_select == null:
		return
	for index in _slot_select.item_count:
		if _slot_select.get_item_id(index) == level:
			_slot_select.select(index)
			return


func selected_slot_level() -> int:
	return _slot_select.get_selected_id() if _slot_select != null else 0


## Test/debug helper: presses the row for a spell id.
func press_spell(spell_id: StringName) -> bool:
	var spell := SpellCatalog.find(spell_id)
	if spell == null:
		return false
	_on_spell_pressed(spell)
	return true


func _build() -> void:
	_root = Control.new()
	_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_root)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_root.add_child(center)

	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(560, 520)
	center.add_child(panel)

	var margin := MarginContainer.new()
	margin.add_theme_constant_override("margin_left", 16)
	margin.add_theme_constant_override("margin_top", 12)
	margin.add_theme_constant_override("margin_right", 16)
	margin.add_theme_constant_override("margin_bottom", 12)
	panel.add_child(margin)

	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 8)
	margin.add_child(box)

	var header := HBoxContainer.new()
	box.add_child(header)
	var title := Label.new()
	title.text = "Заклинания"
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(title)
	var close_button := Button.new()
	close_button.text = "Закрыть"
	close_button.pressed.connect(close)
	header.add_child(close_button)

	_status = Label.new()
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	box.add_child(_status)

	var slot_row := HBoxContainer.new()
	box.add_child(slot_row)
	var slot_label := Label.new()
	slot_label.text = "Круг ячейки:"
	slot_row.add_child(slot_label)
	_slot_select = OptionButton.new()
	_slot_select.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	slot_row.add_child(_slot_select)

	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	box.add_child(scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(_list)

	_log = Label.new()
	_log.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_log.custom_minimum_size = Vector2(0, 44)
	box.add_child(_log)


func _refresh() -> void:
	if _slot_select == null:
		return
	if _player == null or not is_instance_valid(_player):
		_status.text = "Персонаж недоступен."
		return

	var slots := _player.abilities.spell_slots_text()
	if slots.is_empty():
		slots = "нет"
	var concentration := _player.abilities.concentration_id()
	var concentration_text := "нет"
	if concentration != &"":
		var spell := SpellCatalog.find(concentration)
		concentration_text = spell.display_name if spell != null else String(concentration)
	var cantrip_cap := SpellCatalog.cantrip_limit(_player.character)
	var spell_cap := SpellCatalog.spell_limit(_player.character)
	_status.text = "Ячейки: %s · Заговоры %d/%d · Заклинания %d/%d · Концентрация: %s" % [
		slots, _player.prepared_cantrips.size(), cantrip_cap,
		_player.prepared_spells.size(), spell_cap, concentration_text,
	]

	var previous := _slot_select.get_selected_id()
	_slot_select.clear()
	_slot_select.add_item("Авто", 0)
	var has_slots := false
	for level in range(1, 10):
		var count := _player.abilities.spell_slot_count(level)
		if count > 0:
			_slot_select.add_item("Ячейка %d (%d)" % [level, count], level)
			has_slots = true
	_slot_select.disabled = not has_slots
	if previous > 0:
		select_slot(previous)

	for child in _list.get_children():
		_list.remove_child(child)
		child.queue_free()
	var spells := SpellCatalog.for_character(_player.character)
	for spell in spells:
		if _player.abilities.find(spell.id) == null:
			continue
		var row := HBoxContainer.new()
		var prepared := _player.is_spell_prepared(spell.id)
		var check := CheckBox.new()
		check.button_pressed = prepared
		check.tooltip_text = "Подготовлено (лимит %d)" % _player.prepared_limit_for(spell.id)
		check.toggled.connect(_on_prepare_toggled.bind(spell.id))
		row.add_child(check)

		var button := Button.new()
		var range_text := "касание" if spell.range_ft <= 5 else "%d фт" % spell.range_ft
		var area_text := ""
		if spell.is_area():
			area_text = " · область %d фт" % spell.area_size_ft
		button.text = "%s · %s · %s%s" % [
			spell.display_name, spell.level_text(), range_text, area_text,
		]
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		button.tooltip_text = "%s\n%s" % [spell.description, spell.components_text()]
		button.disabled = not prepared
		button.pressed.connect(_on_spell_pressed.bind(spell))
		row.add_child(button)
		_list.add_child(row)


func _on_spell_pressed(spell: SpellDefinition) -> void:
	if _player == null or not is_instance_valid(_player):
		return
	if not _player.is_spell_prepared(spell.id):
		_append_log("Сначала подготовьте «%s»." % spell.display_name)
		return
	var slot_level := _cast_slot_for(spell)
	if spell.is_area():
		_player.begin_spell_targeting(spell.id, slot_level, true)
		close()
		_append_log("Выберите точку для «%s»." % spell.display_name)
		return
	if spell.effect == SpellDefinition.Effect.UTILITY:
		_cast_immediately(spell, slot_level)
		return
	_player.begin_spell_targeting(spell.id, slot_level)
	close()
	_append_log("Выберите цель для «%s»." % spell.display_name)


func _cast_slot_for(spell: SpellDefinition) -> int:
	if spell.level == 0 or _slot_select == null:
		return 0
	var selected := _slot_select.get_selected_id()
	return selected if selected >= spell.level else 0


func _cast_immediately(spell: SpellDefinition, slot_level: int) -> void:
	if _player.in_combat:
		_player.request_combat_ability(spell.id, null, slot_level)
	else:
		_player.request_spell_cast(spell.id, null, slot_level)
	_append_log("«%s» сотворено." % spell.display_name)


func _on_prepare_toggled(pressed: bool, spell_id: StringName) -> void:
	if _player == null or not is_instance_valid(_player):
		return
	_player.request_prepare_spell(spell_id, pressed)


func _append_log(text: String) -> void:
	_log_lines.append(text)
	while _log_lines.size() > 3:
		_log_lines.pop_front()
	if _log != null:
		_log.text = "\n".join(_log_lines)
