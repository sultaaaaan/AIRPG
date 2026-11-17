class_name SpellStoringPanel
extends CanvasLayer
## D10b: Ring of Spell Storing window.
##
## The panel only renders synced ring state and sends intent to the server:
## `request_store_spell` spends a slot and adds a spell, `request_cast_stored_spell`
## spends a stored level. All validation stays on the server.

const PANEL_SIZE := Vector2(560, 620)

var _player: PlayerCharacter = null
var _uid: int = 0
var _targets: Array[Creature] = []
var _root: Control
var _status: Label
var _stored_list: VBoxContainer
var _spell_list: VBoxContainer
var _target_select: OptionButton
var _close_button: Button


func _ready() -> void:
	layer = 19
	_build()
	visible = false


func bind_player(hero: PlayerCharacter) -> void:
	if _player == hero:
		return
	if is_instance_valid(_player):
		if _player.spell_storing_requested.is_connected(_on_ring_requested):
			_player.spell_storing_requested.disconnect(_on_ring_requested)
		if _player.inventory.changed.is_connected(_refresh):
			_player.inventory.changed.disconnect(_refresh)
		if _player.abilities_changed.is_connected(_refresh):
			_player.abilities_changed.disconnect(_refresh)
	_player = hero
	if _player == null:
		return
	if not _player.spell_storing_requested.is_connected(_on_ring_requested):
		_player.spell_storing_requested.connect(_on_ring_requested)
	_player.inventory.changed.connect(_refresh)
	_player.abilities_changed.connect(_refresh)


func open_for(uid: int) -> void:
	_uid = uid
	visible = true
	_refresh()
	_close_button.grab_focus()


func close() -> void:
	visible = false


## Test/debug helpers.
func stored_row_count() -> int:
	return _stored_list.get_child_count() if _stored_list != null else 0


func status_text() -> String:
	return _status.text if _status != null else ""


func press_cast(index: int) -> bool:
	if _player == null or not is_instance_valid(_player):
		return false
	_player.request_cast_stored_spell(_uid, index, _selected_target())
	_refresh()
	return true


func press_store(spell_id: StringName) -> bool:
	if _player == null or not is_instance_valid(_player):
		return false
	_player.request_store_spell(_uid, spell_id)
	_refresh()
	return true


func _on_ring_requested(uid: int) -> void:
	open_for(uid)


func _selected_target() -> Creature:
	if _target_select == null:
		return null
	var index := _target_select.selected
	if index <= 0 or index > _targets.size():
		return null
	return _targets[index - 1]


func _refresh() -> void:
	if _stored_list == null:
		return
	if _player == null or not is_instance_valid(_player):
		_status.text = "Персонаж недоступен."
		return
	var ring := _player.inventory.find_uid(_uid)
	if ring == null or ring.def_id != &"ring_of_spell_storing":
		_status.text = "Кольцо не найдено."
		return

	var free_levels := maxi(0, ring.charges)
	_status.text = "Свободно %d из 5 уровней. Кольцо хранит заклинания 1 круга и выше; областные заклинания пока не сохраняются." % free_levels
	if _player.in_combat:
		_status.text += " В бою кольцо не работает."

	_rebuild_targets()
	_rebuild_stored(ring)
	_rebuild_known(free_levels)


func _rebuild_targets() -> void:
	var previous := _target_select.selected
	_target_select.clear()
	_targets.clear()
	_target_select.add_item("На себя", 0)
	for node in get_tree().get_nodes_in_group("creatures"):
		var creature := node as Creature
		if creature == null or creature == _player or not creature.is_alive:
			continue
		_targets.append(creature)
		_target_select.add_item(
			"%s (%d фт)" % [
				creature.get_display_name(),
				roundi(_player.global_position.distance_to(creature.global_position) / 0.2),
			],
			_targets.size()
		)
	if previous >= 0 and previous < _target_select.item_count:
		_target_select.select(previous)


func _rebuild_stored(ring: ItemInstance) -> void:
	for child in _stored_list.get_children():
		_stored_list.remove_child(child)
		child.queue_free()
	if ring.stored_spells.is_empty():
		var empty := Label.new()
		empty.text = "В кольце нет заклинаний."
		_stored_list.add_child(empty)
		return
	for index in ring.stored_spells.size():
		var entry: Dictionary = ring.stored_spells[index]
		var spell := SpellCatalog.find(StringName(str(entry.get("id", ""))))
		var row := HBoxContainer.new()
		var label := Label.new()
		var level := int(entry.get("level", 1))
		label.text = "%s · %d ур." % [
			spell.display_name if spell != null else str(entry.get("id", "?")),
			level,
		]
		label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(label)
		var cast := Button.new()
		cast.text = "Сотворить"
		cast.tooltip_text = "Потратить сохранённые %d ур. и сотворить заклинание." % level
		cast.pressed.connect(press_cast.bind(index))
		row.add_child(cast)
		_stored_list.add_child(row)


func _rebuild_known(free_levels: int) -> void:
	for child in _spell_list.get_children():
		_spell_list.remove_child(child)
		child.queue_free()
	var shown := 0
	for spell in SpellCatalog.for_character(_player.character):
		if spell.level <= 0 or spell.is_area():
			continue
		if _player.abilities.find(spell.id) == null:
			continue
		if spell.level > free_levels:
			continue
		var button := Button.new()
		button.text = "%s · %d ур." % [spell.display_name, spell.level]
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.tooltip_text = "%s\nВложение потратит ячейку %d круга." % [
			spell.description, spell.level,
		]
		button.pressed.connect(press_store.bind(spell.id))
		_spell_list.add_child(button)
		shown += 1
	if shown == 0:
		var empty := Label.new()
		empty.text = "Нет подходящих изученных заклинаний."
		empty.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		_spell_list.add_child(empty)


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
	title.text = "Кольцо хранения заклинаний"
	title.add_theme_font_size_override("font_size", 18)
	content.add_child(title)

	_status = Label.new()
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	content.add_child(_status)

	var target_row := HBoxContainer.new()
	content.add_child(target_row)
	var target_label := Label.new()
	target_label.text = "Цель:"
	target_row.add_child(target_label)
	_target_select = OptionButton.new()
	_target_select.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	target_row.add_child(_target_select)

	var stored_title := Label.new()
	stored_title.text = "Сохранённые заклинания"
	content.add_child(stored_title)

	var stored_scroll := ScrollContainer.new()
	stored_scroll.custom_minimum_size = Vector2(0, 150)
	stored_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	content.add_child(stored_scroll)
	_stored_list = VBoxContainer.new()
	_stored_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	stored_scroll.add_child(_stored_list)

	var known_title := Label.new()
	known_title.text = "Вложить заклинание"
	content.add_child(known_title)

	var spell_scroll := ScrollContainer.new()
	spell_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	spell_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	content.add_child(spell_scroll)
	_spell_list = VBoxContainer.new()
	_spell_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	spell_scroll.add_child(_spell_list)

	_close_button = Button.new()
	_close_button.text = "Закрыть"
	_close_button.pressed.connect(close)
	content.add_child(_close_button)
