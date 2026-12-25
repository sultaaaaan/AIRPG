class_name InventoryPanel
extends CanvasLayer

const Art := preload("res://scripts/ui/gothic_art.gd")
## Full inventory screen:
##   left   — character profile / stats / skills
##   centre — 12 equipment slots
##   right  — 5×8 backpack
##   bottom — nearby ground items or an open chest
##
## All item mutations go through the server; this screen only renders synced
## state. Level-up is a local profile action and is sent to the server through
## PlayerCharacter.request_character_update().

signal toggled(open: bool)

const BACKPACK_COLUMNS: int = 5
const SLOT_SIZE := Vector2(72, 54)
const ACCENT := Color(0.937, 0.78, 0.533, 1)
const MUTED := Color(0.749, 0.706, 0.651, 1)
const GOOD := Color(0.6, 0.95, 0.7)
const BAD := Color(0.95, 0.55, 0.5)

var _player: PlayerCharacter = null
var _level_up_panel: LevelUpPanel = null
var _container: LootChest = null
var _merchant: Merchant = null
var _nearby: Array = []
var _nearby_ids: Array = []
var _selection: Dictionary = {}

var _gold_label: Label
var _character_text: RichTextLabel
var _level_button: Button
var _level_hint: Label
var _equipment_grid: GridContainer
var _equipped_label: Label
var _backpack_grid: GridContainer
var _external_panel: PanelContainer
var _external_title: Label
var _external_grid: GridContainer
var _details_label: Label
var _primary_button: Button
var _secondary_button: Button
var _drop_button: Button
var _attune_button: Button
var _use_button: Button
var _identify_button: Button
var _repair_button: Button
var _short_rest_button: Button
var _long_rest_button: Button
var _rest_cancel_button: Button
var _rest_bar: ProgressBar
var _rest_label: Label
var _craft_box: VBoxContainer


func _ready() -> void:
	visible = false
	_build_ui()


func _process(_delta: float) -> void:
	if visible and _player != null and _player.is_resting():
		_refresh_rest_progress()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("inventory"):
		if visible:
			close()
		else:
			open_nearby()
		get_viewport().set_input_as_handled()


func bind_player(hero: PlayerCharacter) -> void:
	if _player != null:
		if _player.equipment_changed.is_connected(_on_equipment_changed):
			_player.equipment_changed.disconnect(_on_equipment_changed)
		if _player.inventory.changed.is_connected(_on_inventory_changed):
			_player.inventory.changed.disconnect(_on_inventory_changed)
		if _player.equipment_error.is_connected(_on_equipment_error):
			_player.equipment_error.disconnect(_on_equipment_error)
		if _player.rest_changed.is_connected(_on_rest_changed):
			_player.rest_changed.disconnect(_on_rest_changed)
		if _player.rest_error.is_connected(_on_rest_error):
			_player.rest_error.disconnect(_on_rest_error)
		if _player.health_changed.is_connected(_on_character_changed):
			_player.health_changed.disconnect(_on_character_changed)
		if _player.abilities_changed.is_connected(_on_character_changed):
			_player.abilities_changed.disconnect(_on_character_changed)
	_player = hero
	if _player == null:
		return
	_player.equipment_changed.connect(_on_equipment_changed)
	_player.inventory.changed.connect(_on_inventory_changed)
	_player.equipment_error.connect(_on_equipment_error)
	_player.rest_changed.connect(_on_rest_changed)
	_player.rest_error.connect(_on_rest_error)
	_player.health_changed.connect(_on_character_changed)
	_player.abilities_changed.connect(_on_character_changed)
	if visible:
		_refresh()


func bind_level_up(panel: LevelUpPanel) -> void:
	if _level_up_panel != null and _level_up_panel.completed.is_connected(_on_level_up_completed):
		_level_up_panel.completed.disconnect(_on_level_up_completed)
	_level_up_panel = panel
	if _level_up_panel != null:
		_level_up_panel.completed.connect(_on_level_up_completed)


func _on_level_up_completed() -> void:
	_refresh()


func set_nearby(pickups: Array) -> void:
	var ids: Array = []
	for pickup in pickups:
		ids.append([pickup.get_instance_id(), pickup.quantity])
	if ids == _nearby_ids:
		return
	_nearby_ids = ids
	_nearby = pickups.duplicate()
	if visible and _container == null and _merchant == null:
		_refresh()


func open_nearby() -> void:
	_disconnect_container()
	if not visible:
		open()
	else:
		_refresh()


func open_container(chest: LootChest) -> void:
	if _container != chest:
		_disconnect_container()
		_container = chest
		if _container != null:
			_container.inventory.changed.connect(_on_container_changed)
	if not visible:
		open()
	else:
		_refresh()


func open_merchant(merchant: Merchant) -> void:
	if _merchant != merchant:
		_disconnect_container()
		_merchant = merchant
		if _merchant != null:
			_merchant.inventory.changed.connect(_on_container_changed)
	if not visible:
		open()
	else:
		_refresh()


func open() -> void:
	visible = true
	_refresh()
	toggled.emit(true)


func close() -> void:
	visible = false
	_disconnect_container()
	toggled.emit(false)


func _disconnect_container() -> void:
	if _container != null and _container.inventory.changed.is_connected(_on_container_changed):
		_container.inventory.changed.disconnect(_on_container_changed)
	if _merchant != null and _merchant.inventory.changed.is_connected(_on_container_changed):
		_merchant.inventory.changed.disconnect(_on_container_changed)
	_container = null
	_merchant = null


func _on_equipment_changed() -> void:
	if visible:
		_refresh()


func _on_inventory_changed() -> void:
	if visible:
		_refresh()


func _on_equipment_error(message: String) -> void:
	if visible:
		_details_label.text = "Нельзя: %s" % message


func _on_rest_changed() -> void:
	if visible:
		_refresh()


func _on_rest_error(message: String) -> void:
	if visible:
		_rest_label.text = message


func _refresh_rest() -> void:
	if _short_rest_button == null:
		return
	if _player == null:
		_short_rest_button.visible = false
		_long_rest_button.visible = false
		_rest_cancel_button.visible = false
		_rest_bar.visible = false
		_rest_label.text = ""
		return

	var resting := _player.is_resting()
	_short_rest_button.visible = not resting
	_long_rest_button.visible = not resting
	_rest_cancel_button.visible = resting
	_rest_bar.visible = resting
	if resting:
		_refresh_rest_progress()
		return

	var short_check := _player.can_start_rest(RestController.State.SHORT)
	var long_check := _player.can_start_rest(RestController.State.LONG)
	var short_ok := bool(short_check.get("ok", false))
	var long_ok := bool(long_check.get("ok", false))
	_short_rest_button.disabled = not short_ok
	_long_rest_button.disabled = not long_ok
	_short_rest_button.tooltip_text = "" if short_ok else RestController.reason_text(
		StringName(str(short_check.get("reason", &"")))
	)
	_long_rest_button.tooltip_text = "" if long_ok else RestController.reason_text(
		StringName(str(long_check.get("reason", &"")))
	)

	if not short_ok:
		_rest_label.text = RestController.reason_text(
			StringName(str(short_check.get("reason", &"")))
		)
	elif not long_ok:
		_rest_label.text = "Длинный: %s" % RestController.reason_text(
			StringName(str(long_check.get("reason", &"")))
		)
	else:
		_rest_label.text = "Короткий 60 с · длинный 180 с в лагере, раз за матч · Еда: %d дн." \
			% _player.food_days


func _refresh_rest_progress() -> void:
	if _player == null or _rest_bar == null:
		return
	var total := maxf(1.0, _player.rest_duration_seconds())
	var remaining := _player.rest_remaining_seconds()
	_rest_bar.max_value = total
	_rest_bar.value = remaining
	var kind := "Короткий" if _player.rest.state == RestController.State.SHORT else "Длинный"
	_rest_label.text = "%s отдых · %d с" % [kind, int(ceil(remaining))]


func _on_rest_pressed(kind: int) -> void:
	if _player != null:
		_player.request_rest(kind)


func _on_cancel_rest_pressed() -> void:
	if _player != null:
		_player.request_cancel_rest()


func _refresh_crafting() -> void:
	if _craft_box == null:
		return
	for child in _craft_box.get_children():
		_craft_box.remove_child(child)
		child.queue_free()
	if _player == null:
		return

	for recipe in CraftingCatalog.load_all():
		var button := Button.new()
		var check := _player.can_craft(recipe)
		button.text = str(recipe.get("name", recipe.get("id", "")))
		button.disabled = not bool(check.get("ok", false))
		var parts := PackedStringArray()
		for raw in recipe.get("inputs", []):
			if not (raw is Dictionary):
				continue
			var definition := ItemDatabase.find(StringName(str(raw.get("id", ""))))
			var item_name := definition.display_name if definition != null \
				else str(raw.get("id", ""))
			parts.append("%d× %s" % [maxi(1, int(raw.get("qty", 1))), item_name])
		var tool_id := StringName(str(recipe.get("tool", "")))
		if tool_id != &"":
			var tool_definition := ItemDatabase.find(tool_id)
			var tool_name := tool_definition.display_name if tool_definition != null \
				else str(tool_id)
			parts.append("инструмент: %s" % tool_name)
		button.tooltip_text = ", ".join(parts)
		if not bool(check.get("ok", false)):
			button.tooltip_text += "\n" + CraftingCatalog.reason_text(
				StringName(str(check.get("reason", &"")))
			)
		button.pressed.connect(_on_craft_pressed.bind(
			StringName(str(recipe.get("id", "")))
		))
		_craft_box.add_child(button)


func _on_craft_pressed(recipe_id: StringName) -> void:
	if _player != null:
		_player.request_craft(recipe_id)


func _on_container_changed() -> void:
	if visible:
		_refresh()


func _on_character_changed(_a: int = 0, _b: int = 0) -> void:
	if visible:
		_refresh()


# --- UI construction --------------------------------------------------------

func _build_ui() -> void:
	for child in get_children():
		remove_child(child)
		child.queue_free()

	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(root)

	var overlay := ColorRect.new()
	overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	overlay.color = Color(0.02, 0.03, 0.05, 0.72)
	root.add_child(overlay)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(center)

	var panel := PanelContainer.new()
	panel.custom_minimum_size = Vector2(1240, 690)
	panel.add_theme_stylebox_override("panel", _panel_style())
	center.add_child(panel)

	var margin := MarginContainer.new()
	margin.add_theme_constant_override("margin_left", 14)
	margin.add_theme_constant_override("margin_top", 12)
	margin.add_theme_constant_override("margin_right", 14)
	margin.add_theme_constant_override("margin_bottom", 12)
	panel.add_child(margin)

	var content := VBoxContainer.new()
	content.add_theme_constant_override("separation", 8)
	margin.add_child(content)

	# Header
	var header := HBoxContainer.new()
	header.add_theme_constant_override("separation", 12)
	content.add_child(header)
	var title := Label.new()
	title.text = "Инвентарь и персонаж"
	title.add_theme_font_size_override("font_size", 26)
	title.add_theme_color_override("font_color", Color(0.937, 0.78, 0.533, 1))
	header.add_child(title)
	var spacer := Control.new()
	spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	header.add_child(spacer)
	_gold_label = Label.new()
	_gold_label.add_theme_font_size_override("font_size", 15)
	_gold_label.add_theme_color_override("font_color", Color(0.9, 0.8, 0.5))
	header.add_child(_gold_label)
	var close_button := Button.new()
	close_button.text = "Закрыть"
	close_button.custom_minimum_size = Vector2(120, 0)
	close_button.pressed.connect(close)
	header.add_child(close_button)

	# Three columns
	var columns := HBoxContainer.new()
	columns.size_flags_vertical = Control.SIZE_EXPAND_FILL
	columns.add_theme_constant_override("separation", 10)
	content.add_child(columns)

	# Left: profile and stats
	var character_panel := PanelContainer.new()
	character_panel.custom_minimum_size = Vector2(360, 0)
	character_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	character_panel.add_theme_stylebox_override("panel", _panel_style())
	columns.add_child(character_panel)
	var character_box := VBoxContainer.new()
	character_box.add_theme_constant_override("separation", 6)
	character_panel.add_child(character_box)
	character_box.add_child(_section_label("ПЕРСОНАЖ"))
	var character_scroll := ScrollContainer.new()
	character_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	character_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	character_box.add_child(character_scroll)
	_character_text = RichTextLabel.new()
	_character_text.bbcode_enabled = true
	_character_text.fit_content = true
	_character_text.scroll_active = false
	_character_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_character_text.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_character_text.add_theme_font_size_override("normal_font_size", 12)
	_character_text.add_theme_font_size_override("bold_font_size", 13)
	character_scroll.add_child(_character_text)

	_level_button = Button.new()
	_level_button.text = "Повысить уровень"
	_level_button.pressed.connect(_on_level_up_pressed)
	character_box.add_child(_level_button)
	_level_hint = Label.new()
	_level_hint.add_theme_font_size_override("font_size", 11)
	_level_hint.add_theme_color_override("font_color", MUTED)
	_level_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	character_box.add_child(_level_hint)

	character_box.add_child(_section_label("ОТДЫХ"))
	var rest_buttons := HBoxContainer.new()
	rest_buttons.add_theme_constant_override("separation", 6)
	character_box.add_child(rest_buttons)
	_short_rest_button = Button.new()
	_short_rest_button.text = "Короткий"
	_short_rest_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_short_rest_button.pressed.connect(
		_on_rest_pressed.bind(RestController.State.SHORT)
	)
	rest_buttons.add_child(_short_rest_button)
	_long_rest_button = Button.new()
	_long_rest_button.text = "Длинный"
	_long_rest_button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_long_rest_button.pressed.connect(
		_on_rest_pressed.bind(RestController.State.LONG)
	)
	rest_buttons.add_child(_long_rest_button)
	_rest_bar = ProgressBar.new()
	_rest_bar.min_value = 0.0
	_rest_bar.max_value = 1.0
	_rest_bar.show_percentage = false
	_rest_bar.custom_minimum_size = Vector2(0, 14)
	character_box.add_child(_rest_bar)
	_rest_label = Label.new()
	_rest_label.add_theme_font_size_override("font_size", 11)
	_rest_label.add_theme_color_override("font_color", MUTED)
	_rest_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	character_box.add_child(_rest_label)
	_rest_cancel_button = Button.new()
	_rest_cancel_button.text = "Отменить отдых"
	_rest_cancel_button.pressed.connect(_on_cancel_rest_pressed)
	character_box.add_child(_rest_cancel_button)

	character_box.add_child(_section_label("КРАФТ"))
	_craft_box = VBoxContainer.new()
	_craft_box.add_theme_constant_override("separation", 4)
	character_box.add_child(_craft_box)

	# Centre: equipment slots
	var equipment_panel := PanelContainer.new()
	equipment_panel.custom_minimum_size = Vector2(366, 0)
	equipment_panel.add_theme_stylebox_override("panel", _panel_style())
	columns.add_child(equipment_panel)
	var equipment_box := VBoxContainer.new()
	equipment_box.add_theme_constant_override("separation", 6)
	equipment_panel.add_child(equipment_box)
	equipment_box.add_child(_section_label("СЛОТЫ ПЕРСОНАЖА"))
	_equipped_label = Label.new()
	_equipped_label.add_theme_font_size_override("font_size", 11)
	_equipped_label.add_theme_color_override("font_color", MUTED)
	_equipped_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	equipment_box.add_child(_equipped_label)
	_equipment_grid = GridContainer.new()
	_equipment_grid.columns = 2
	_equipment_grid.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_equipment_grid.add_theme_constant_override("h_separation", 118)
	_equipment_grid.add_theme_constant_override("v_separation", 4)
	var mannequin := TextureRect.new()
	mannequin.texture = preload("res://assets/knight.png")
	mannequin.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	mannequin.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	mannequin.custom_minimum_size.y = 284
	mannequin.size_flags_vertical = Control.SIZE_EXPAND_FILL
	equipment_box.add_child(mannequin)
	mannequin.add_child(_equipment_grid)
	_equipment_grid.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

	# Right: backpack
	var backpack_panel := PanelContainer.new()
	backpack_panel.custom_minimum_size = Vector2(410, 0)
	backpack_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	backpack_panel.add_theme_stylebox_override("panel", _panel_style())
	columns.add_child(backpack_panel)
	var backpack_box := VBoxContainer.new()
	backpack_box.add_theme_constant_override("separation", 6)
	backpack_panel.add_child(backpack_box)
	backpack_box.add_child(_section_label("РЮКЗАК"))
	var backpack_scroll := ScrollContainer.new()
	backpack_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	backpack_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	backpack_box.add_child(backpack_scroll)
	_backpack_grid = GridContainer.new()
	_backpack_grid.columns = BACKPACK_COLUMNS
	_backpack_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_backpack_grid.add_theme_constant_override("h_separation", 4)
	_backpack_grid.add_theme_constant_override("v_separation", 4)
	backpack_scroll.add_child(_backpack_grid)

	# Bottom: nearby / chest
	_external_panel = PanelContainer.new()
	_external_panel.add_theme_stylebox_override("panel", _panel_style())
	content.add_child(_external_panel)
	var external_box := VBoxContainer.new()
	external_box.add_theme_constant_override("separation", 4)
	_external_panel.add_child(external_box)
	_external_title = _section_label("ПРЕДМЕТЫ РЯДОМ")
	external_box.add_child(_external_title)
	var external_scroll := ScrollContainer.new()
	external_scroll.custom_minimum_size = Vector2(0, 96)
	external_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	external_box.add_child(external_scroll)
	_external_grid = GridContainer.new()
	_external_grid.columns = 10
	_external_grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_external_grid.add_theme_constant_override("h_separation", 4)
	_external_grid.add_theme_constant_override("v_separation", 4)
	external_scroll.add_child(_external_grid)

	# Details
	var details := HBoxContainer.new()
	details.add_theme_constant_override("separation", 8)
	content.add_child(details)
	_details_label = Label.new()
	_details_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_details_label.add_theme_font_size_override("font_size", 12)
	_details_label.add_theme_color_override("font_color", MUTED)
	_details_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	details.add_child(_details_label)
	_primary_button = _action_button("Экипировать", _on_primary_pressed)
	details.add_child(_primary_button)
	_secondary_button = _action_button("В сундук", _on_secondary_pressed)
	details.add_child(_secondary_button)
	_drop_button = _action_button("Выбросить", _on_drop_pressed)
	details.add_child(_drop_button)
	_attune_button = _action_button("Настроиться", _on_attune_pressed)
	details.add_child(_attune_button)
	_use_button = _action_button("Использовать", _on_use_pressed)
	details.add_child(_use_button)
	_identify_button = _action_button("Опознать", _on_identify_pressed)
	details.add_child(_identify_button)
	_repair_button = _action_button("Починить", _on_repair_pressed)
	details.add_child(_repair_button)

	var hint := Label.new()
	hint.text = "I или Esc — закрыть · клик — выбрать · перетаскивание — экипировать/переложить"
	hint.add_theme_font_size_override("font_size", 11)
	hint.add_theme_color_override("font_color", Color(0.45, 0.55, 0.7))
	hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	content.add_child(hint)

	_clear_details()


func _section_label(text: String) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", 14)
	label.add_theme_color_override("font_color", ACCENT)
	return label


func _action_button(text: String, callback: Callable) -> Button:
	var button := Button.new()
	button.text = text
	button.visible = false
	button.custom_minimum_size = Vector2(140, 34)
	button.pressed.connect(callback)
	return button


func _panel_style() -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.067, 0.054, 0.062, 0.97)
	style.border_width_left = 1
	style.border_width_top = 1
	style.border_width_right = 1
	style.border_width_bottom = 1
	style.border_color = Color(0.58, 0.459, 0.302, 1)
	style.corner_radius_top_left = 3
	style.corner_radius_top_right = 3
	style.corner_radius_bottom_right = 3
	style.corner_radius_bottom_left = 3
	style.content_margin_left = 10
	style.content_margin_top = 8
	style.content_margin_right = 10
	style.content_margin_bottom = 8
	return style


# --- rendering --------------------------------------------------------------

func _refresh() -> void:
	_selection = {}
	_clear_grid(_equipment_grid)
	_clear_grid(_backpack_grid)
	_clear_grid(_external_grid)

	if _player == null:
		_gold_label.text = ""
		_character_text.text = "Нет локального игрока."
		_level_button.visible = false
		_level_hint.text = ""
		_equipped_label.text = ""
		_external_panel.visible = false
		_add_empty_slots(_backpack_grid, Inventory.MAX_SLOTS)
		_clear_details()
		_refresh_rest()
		_refresh_crafting()
		return

	var weight := _player.current_weight()
	var capacity := _player.carrying_capacity()
	_gold_label.text = "Деньги: %s · Вес: %.1f / %.0f lb" % [
		ItemFormat.money(_player.inventory.balance_cp), weight, capacity,
	]
	_gold_label.add_theme_color_override(
		"font_color",
		BAD if weight > capacity + 0.001 else Color(0.9, 0.8, 0.5)
	)
	_character_text.text = _build_character_text()
	_update_level_button()
	_equipped_label.text = "Правая рука: %s" % _item_name(_player.weapon_id)
	_build_equipment_grid()
	_fill_backpack()
	_refresh_external()
	_clear_details()
	_refresh_rest()
	_refresh_crafting()


func _build_character_text() -> String:
	var lines := PackedStringArray()
	var subclass := str(_player.character.get("subclass_name", ""))
	var species := str(_player.character.get("species_name", ""))
	var background := str(_player.character.get("background_name", ""))
	var class_line := _player.hero_class if not _player.hero_class.is_empty() else "—"
	if not subclass.is_empty():
		class_line += " · %s" % subclass

	lines.append("[b]ПРОФИЛЬ[/b]")
	lines.append("%s — %d уровень" % [class_line, _player.level])
	lines.append("%s · %s" % [
		species if not species.is_empty() else "—",
		background if not background.is_empty() else "—",
	])
	lines.append("Слоты: %d / %d" % [
		_player.inventory.slots.size(), _player.inventory.capacity,
	])

	lines.append("")
	lines.append("[b]БОЙ[/b]")
	lines.append("HP %d/%d%s · КД %d · %d ур." % [
		_player.current_hp,
		_player.max_hp,
		" (+%d)" % _player.temp_hp if _player.temp_hp > 0 else "",
		_player.armor_class,
		_player.level,
	])
	lines.append("Скорость %d фт · Инициатива %+d · Пасс. восприятие %d" % [
		_player.speed_ft, _player.initiative_bonus, _player.passive_perception,
	])
	lines.append("Бонус мастерства +%d" % _player.proficiency_bonus_value)

	lines.append("")
	lines.append("[b]ХАРАКТЕРИСТИКИ[/b]")
	for ability in CharacterDraft.ABILITIES:
		var score := int(_player.ability_scores.get(String(ability), 10))
		lines.append("%s %d (%+d)" % [
			String(CharacterDraft.ABILITY_LABELS_RU.get(ability, ability)),
			score,
			_player.ability_modifier_for(ability),
		])

	lines.append("")
	lines.append("[b]СПАСБРОСКИ[/b]")
	var saves := PackedStringArray()
	for ability in CharacterDraft.ABILITIES:
		saves.append("%s %+d" % [
			String(CharacterDraft.ABILITY_LABELS_RU.get(ability, ability)),
			int(_player.saves.get(String(ability), 0)),
		])
	lines.append(" · ".join(saves))

	lines.append("")
	lines.append("[b]НАВЫКИ[/b]")
	var skills := PackedStringArray()
	var skill_keys: Array = _player.skills.keys()
	skill_keys.sort()
	for key in skill_keys:
		skills.append("%s %+d" % [
			String(CharacterText.SKILL_NAMES_RU.get(StringName(str(key)), key)),
			int(_player.skills[key]),
		])
	lines.append(" · ".join(skills) if not skills.is_empty() else "—")

	lines.append("")
	lines.append("[b]СПОСОБНОСТИ[/b]")
	var abilities := _player.abilities.granted()
	if abilities.is_empty():
		lines.append("—")
	else:
		for ability in abilities:
			var cost := _cost_label(ability)
			var uses := _player.abilities.uses_left(ability.id)
			var capacity := _player.abilities.uses_capacity(ability.id)
			var suffix := "  (%d/%d)" % [uses, capacity] if capacity > 0 else ""
			lines.append("[color=#8fc7ff]%s[/color] [%s]%s — %s" % [
				ability.display_name, cost, suffix, ability.description,
			])
	return "\n".join(lines)


func _build_equipment_grid() -> void:
	for slot in [ItemCatalog.Slot.HEAD, ItemCatalog.Slot.NECKLACE,
			ItemCatalog.Slot.CLOAK, ItemCatalog.Slot.ARMOR,
			ItemCatalog.Slot.GLOVES, ItemCatalog.Slot.CLOTHING,
			ItemCatalog.Slot.MAIN_HAND, ItemCatalog.Slot.OFF_HAND,
			ItemCatalog.Slot.RING_1, ItemCatalog.Slot.RING_2,
			ItemCatalog.Slot.BELT, ItemCatalog.Slot.BOOTS]:
		var item_id := _player.get_equipped_id(slot)
		var button := Button.new()
		button.custom_minimum_size = Vector2(108, 44)
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		button.size_flags_vertical = Control.SIZE_EXPAND_FILL
		button.clip_text = true
		button.add_theme_font_size_override("font_size", 10)
		var item_name := _item_name(item_id)
		button.text = "%s\n%s" % [ItemCatalog.SLOT_NAMES_RU.get(slot, "—"), item_name]
		button.tooltip_text = "%s\n%s" % [ItemCatalog.SLOT_NAMES_RU.get(slot, "—"), item_name]
		if item_id != &"" and item_id != &"unarmed":
			button.add_theme_color_override("font_color", GOOD)
			var worn := _player.inventory.find_uid(_player.get_equipped_uid(slot))
			if worn == null or worn.identified:
				button.tooltip_text += "\n" + ItemCatalog.describe(item_id)
				Art.decorate_item(button, item_id, true)
		button.pressed.connect(_on_equipment_slot_pressed.bind(slot))
		button.set_drag_forwarding(
			_no_drag,
			_can_drop_equipment.bind(slot),
			_drop_equipment.bind(slot)
		)
		_equipment_grid.add_child(button)


func _fill_backpack() -> void:
	for slot in _player.inventory.slots:
		_backpack_grid.add_child(_make_item_slot(
			slot.uid, slot.def_id, slot.display_name(), slot.quantity, "player"
		))
	_add_empty_slots(_backpack_grid, maxi(0, _player.inventory.capacity - _player.inventory.slots.size()))


func _refresh_external() -> void:
	_external_panel.visible = _container != null or _merchant != null \
		or not _nearby.is_empty()
	if not _external_panel.visible:
		return
	if _container != null:
		_external_title.text = "СУНДУК: %s" % _container.display_name
		for slot in _container.inventory.slots:
			_external_grid.add_child(_make_item_slot(
				slot.uid, slot.def_id, slot.display_name(), slot.quantity, "chest"
			))
		return
	if _merchant != null:
		_external_title.text = "ТОРГОВЕЦ: %s" % _merchant.display_name
		for slot in _merchant.inventory.slots:
			_external_grid.add_child(_make_item_slot(
				slot.uid, slot.def_id, slot.display_name(), slot.quantity, "merchant"
			))
		return
	_external_title.text = "ПРЕДМЕТЫ РЯДОМ"
	for pickup in _nearby:
		if is_instance_valid(pickup) and pickup.is_available():
			_external_grid.add_child(_make_pickup_slot(pickup))


func _show_quantity(button: Button, quantity: int) -> void:
	button.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	if quantity <= 1:
		return
	var count := Label.new()
	count.text = "×%d" % quantity
	count.add_theme_font_size_override("font_size", 13)
	count.add_theme_color_override("font_color", Color("fff2c8"))
	count.add_theme_color_override("font_outline_color", Color.BLACK)
	count.add_theme_constant_override("outline_size", 4)
	button.add_child(count)
	count.set_anchors_and_offsets_preset(Control.PRESET_TOP_RIGHT)
	count.position += Vector2(-4, 2)


func _make_item_slot(uid: int, item_id: StringName, display_name: String, quantity: int, source: String) -> Button:
	var button := Button.new()
	button.custom_minimum_size = SLOT_SIZE
	button.clip_text = true
	button.add_theme_font_size_override("font_size", 10)
	var text := display_name
	_show_quantity(button, quantity)
	if _player.is_uid_equipped(uid):
		text = "• " + text
		button.add_theme_color_override("font_color", GOOD)
	button.text = text
	button.tooltip_text = "%s\n%s\nКоличество: %d\nВес: %s · Стоимость: %s" % [
		display_name,
		_item_description(uid, item_id),
		quantity,
		_item_weight_text(uid, item_id, quantity),
		_item_value_text(uid, item_id, quantity),
	]
	var durability := _durability_text(uid, item_id)
	if not durability.is_empty():
		button.tooltip_text += "\n" + durability
	var owner_inventory := _player.inventory
	if source == "merchant" and _merchant != null:
		owner_inventory = _merchant.inventory
	elif source == "chest" and _container != null:
		owner_inventory = _container.inventory
	var instance := owner_inventory.find_uid(uid)
	if instance == null or instance.identified:
		Art.decorate_item(button, item_id)
	else:
		button.tooltip_text = "%s\nСвойства неизвестны." % display_name
	button.pressed.connect(_on_item_slot_pressed.bind(source, uid, item_id, display_name, quantity))
	button.set_drag_forwarding(
		_slot_drag_data.bind(button, source, uid, item_id, display_name, quantity, null),
		_can_drop_backpack,
		_drop_backpack
	)
	return button


func _make_pickup_slot(pickup: ItemPickup) -> Button:
	var button := Button.new()
	button.custom_minimum_size = SLOT_SIZE
	button.clip_text = true
	button.add_theme_font_size_override("font_size", 10)
	button.text = str(pickup.display_name)
	_show_quantity(button, pickup.quantity)
	button.tooltip_text = "%s\n%s\nКоличество: %d" % [
		pickup.display_name, ItemCatalog.describe(pickup.item_id), pickup.quantity,
	]
	if pickup.instance == null or pickup.instance.identified:
		Art.decorate_item(button, pickup.item_id)
	else:
		button.tooltip_text = "%s\nСвойства неизвестны." % pickup.display_name
	button.pressed.connect(_on_pickup_slot_pressed.bind(pickup))
	button.set_drag_forwarding(
		_slot_drag_data.bind(
			button, "pickup",
			pickup.instance.uid if pickup.instance != null else 0,
			pickup.item_id, pickup.display_name, pickup.quantity, pickup
		),
		_can_drop_backpack,
		_drop_backpack
	)
	return button


func _add_empty_slots(grid: GridContainer, count: int) -> void:
	for _index in maxi(0, count):
		var button := Button.new()
		button.custom_minimum_size = SLOT_SIZE
		button.disabled = true
		button.mouse_filter = Control.MOUSE_FILTER_IGNORE
		button.modulate = Color(1, 1, 1, 0.35)
		grid.add_child(button)


func _clear_grid(grid: GridContainer) -> void:
	for child in grid.get_children():
		grid.remove_child(child)
		child.queue_free()


func _item_name(item_id: StringName) -> String:
	if item_id == &"":
		return "—"
	if item_id == &"unarmed":
		return "Без оружия"
	var name := _player.inventory.get_display_name(item_id)
	return name if not name.is_empty() else String(item_id)


func _cost_label(ability: AbilityData) -> String:
	match ability.action_cost:
		AbilityData.ActionCost.ACTION: return "Д"
		AbilityData.ActionCost.BONUS: return "Б"
		_: return "С"


# --- selection / actions ----------------------------------------------------

func _on_equipment_slot_pressed(slot: int) -> void:
	var item_id := _player.get_equipped_id(slot) if _player != null else &""
	if item_id == &"" or item_id == &"unarmed":
		_selection = {}
		_clear_details()
		return
	_selection = {
		"source": "equipment",
		"slot": slot,
		"uid": _player.get_equipped_uid(slot),
		"item_id": item_id,
		"display_name": _item_name(item_id),
		"quantity": 1,
	}
	_update_details()


func _on_item_slot_pressed(source: String, uid: int, item_id: StringName, display_name: String, quantity: int) -> void:
	_selection = {
		"source": source,
		"uid": uid,
		"item_id": item_id,
		"display_name": display_name,
		"quantity": quantity,
	}
	_update_details()


func _on_pickup_slot_pressed(pickup: ItemPickup) -> void:
	_selection = {
		"source": "pickup",
		"uid": pickup.instance.uid if pickup.instance != null else 0,
		"item_id": pickup.item_id,
		"display_name": pickup.display_name,
		"quantity": pickup.quantity,
		"pickup": pickup,
	}
	_update_details()


func _update_details() -> void:
	if _selection.is_empty() or _player == null:
		_clear_details()
		return
	var item_id: StringName = _selection["item_id"]
	var item_name := str(_selection["display_name"])
	var quantity := int(_selection["quantity"])
	var source := str(_selection["source"])
	var uid := int(_selection.get("uid", 0))
	_details_label.text = "%s%s\n%s\nВес: %s · Стоимость: %s" % [
		item_name,
		" ×%d" % quantity if quantity > 1 else "",
		_item_description(uid, item_id),
		_item_weight_text(uid, item_id, quantity),
		_item_value_text(uid, item_id, quantity),
	]
	var durability := _durability_text(uid, item_id)
	if not durability.is_empty():
		_details_label.text += "\n" + durability
	if _merchant != null:
		if source == "merchant":
			var stock_instance := _merchant.inventory.find_uid(uid)
			var stock_definition := ItemDatabase.find(stock_instance.def_id) \
				if stock_instance != null else null
			if stock_definition != null:
				_details_label.text += "\nЦена: %s" % ItemFormat.money(
					ItemFormat.buy_price(stock_definition, Merchant.BUY_MULTIPLIER) * quantity
				)
		elif source == "player":
			var sale_instance := _player.inventory.find_uid(uid)
			var sale_definition := ItemDatabase.find(sale_instance.def_id) \
				if sale_instance != null else null
			if sale_definition != null:
				_details_label.text += "\nПродажа: %s" % ItemFormat.money(
					ItemFormat.sell_price(sale_definition, Merchant.SELL_MULTIPLIER) * quantity
				)
	_primary_button.visible = false
	_secondary_button.visible = false
	_drop_button.visible = false
	_attune_button.visible = false
	_use_button.visible = false
	_identify_button.visible = false
	_repair_button.visible = false

	match source:
		"player":
			var instance := _player.inventory.find_uid(uid)
			if instance != null and not instance.identified:
				_identify_button.visible = true
				_identify_button.disabled = not _player.is_alive
			elif instance != null:
				var definition := ItemDatabase.find(instance.def_id)
				if definition != null and definition.use != null:
					_use_button.visible = true
					_use_button.disabled = not _player.is_alive
					_use_button.tooltip_text = ""
					if definition.use.target == ItemTypes.UseTarget.CREATURE \
							and not _player.in_combat:
						_use_button.tooltip_text = "Применяется к цели в бою"
			if ItemCatalog.is_equipment(item_id):
				_primary_button.visible = true
				_primary_button.text = "Экипировать"
				_primary_button.disabled = not _player.is_alive
			if _container != null:
				_secondary_button.visible = true
				_secondary_button.text = "В сундук"
				_secondary_button.disabled = not _player.is_alive
			elif _merchant != null:
				_secondary_button.visible = true
				_secondary_button.text = "Продать"
				var sell_check := _merchant.can_sell(_player, uid, quantity)
				_secondary_button.disabled = not bool(sell_check.get("ok", false))
				_secondary_button.tooltip_text = "" if _secondary_button.disabled == false \
					else str(sell_check.get("reason", "Продажа недоступна."))
			_drop_button.visible = true
			_drop_button.disabled = not _player.is_alive
			if _player.is_attunable(uid):
				_attune_button.visible = true
				_attune_button.tooltip_text = ""
				if _player.is_attuned(uid):
					_attune_button.text = "Настроено"
					_attune_button.disabled = true
				elif _player.is_attunement_pending(uid):
					_attune_button.text = "После отдыха"
					_attune_button.disabled = true
				else:
					var check := _player.can_attune(uid)
					_attune_button.text = "Настроиться"
					_attune_button.disabled = not bool(check.get("ok", false))
					if _attune_button.disabled:
						_attune_button.tooltip_text = RestController.reason_text(
							StringName(str(check.get("reason", &"")))
						)
			if instance != null:
				var repair_definition := ItemDatabase.find(instance.def_id)
				if repair_definition != null and repair_definition.durability_max > 0 \
						and instance.durability < repair_definition.durability_max:
					_repair_button.visible = true
					var repair_check := _player.can_repair(uid)
					_repair_button.disabled = not bool(repair_check.get("ok", false))
					_repair_button.tooltip_text = ""
					if _repair_button.disabled:
						_repair_button.tooltip_text = ItemTypes.repair_reason_text(
							StringName(str(repair_check.get("reason", &"")))
						)
		"equipment":
			_primary_button.visible = true
			_primary_button.text = "Снять"
			_primary_button.disabled = not _player.is_alive
		"chest":
			_primary_button.visible = true
			_primary_button.text = "Забрать"
			_primary_button.disabled = not _player.is_alive
		"merchant":
			_primary_button.visible = true
			_primary_button.text = "Купить"
			if _merchant != null:
				var buy_check := _merchant.can_buy(_player, uid, quantity)
				_primary_button.disabled = not bool(buy_check.get("ok", false))
				_primary_button.tooltip_text = "" if _primary_button.disabled == false \
					else str(buy_check.get("reason", "Покупка недоступна."))
			else:
				_primary_button.disabled = true
		"pickup":
			_primary_button.visible = true
			_primary_button.text = "Подобрать"
			_primary_button.disabled = not _player.is_alive


func _clear_details() -> void:
	_details_label.text = "Выберите предмет, чтобы увидеть описание и действия."
	_primary_button.visible = false
	_primary_button.disabled = false
	_secondary_button.visible = false
	_secondary_button.disabled = false
	_drop_button.visible = false
	_drop_button.disabled = false
	_attune_button.visible = false
	_attune_button.disabled = false
	_use_button.visible = false
	_use_button.disabled = false
	_identify_button.visible = false
	_identify_button.disabled = false
	_repair_button.visible = false
	_repair_button.disabled = false


func _on_primary_pressed() -> void:
	if _selection.is_empty():
		return
	match str(_selection["source"]):
		"player":
			_player.request_equip(int(_selection.get("uid", 0)))
		"equipment":
			_player.request_unequip(int(_selection["slot"]))
		"chest":
			if _container != null:
				_container.request_take(int(_selection.get("uid", 0)), int(_selection["quantity"]))
		"merchant":
			if _merchant != null:
				_merchant.request_buy(int(_selection.get("uid", 0)), int(_selection["quantity"]))
		"pickup":
			var pickup: ItemPickup = _selection.get("pickup")
			if is_instance_valid(pickup):
				pickup.request()


func _on_secondary_pressed() -> void:
	if _selection.is_empty():
		return
	if _container != null:
		_container.request_put(int(_selection.get("uid", 0)), int(_selection["quantity"]))
	elif _merchant != null:
		_merchant.request_sell(int(_selection.get("uid", 0)), int(_selection["quantity"]))


func _on_drop_pressed() -> void:
	if _selection.is_empty() or _player == null:
		return
	if str(_selection.get("source", "")) != "player":
		return
	_player.request_drop(int(_selection.get("uid", 0)), int(_selection["quantity"]))


func _on_attune_pressed() -> void:
	if _selection.is_empty() or _player == null:
		return
	_player.request_attune(int(_selection.get("uid", 0)))


func _on_use_pressed() -> void:
	if _selection.is_empty() or _player == null:
		return
	var uid := int(_selection.get("uid", 0))
	var instance := _player.inventory.find_uid(uid)
	if instance == null:
		return
	var definition := ItemDatabase.find(instance.def_id)
	if definition == null or definition.use == null:
		return
	if definition.use.target == ItemTypes.UseTarget.CREATURE:
		if not _player.in_combat:
			_details_label.text = "Этот предмет применяется к цели в бою."
			return
		_player.select_action(StringName("item:%d" % uid))
		_player.combat_message.emit("Выберите цель предмета.", true)
		close()
		return
	if definition.use.target == ItemTypes.UseTarget.POINT:
		_details_label.text = "Применение по точке пока не поддерживается."
		return
	_player.request_use(uid)


func _on_identify_pressed() -> void:
	if _selection.is_empty() or _player == null:
		return
	_player.request_identify(int(_selection.get("uid", 0)))


func _on_repair_pressed() -> void:
	if _selection.is_empty() or _player == null:
		return
	_player.request_repair(int(_selection.get("uid", 0)))


func _durability_text(uid: int, _item_id: StringName) -> String:
	if uid <= 0 or _player == null:
		return ""
	var instance := _player.inventory.find_uid(uid)
	if instance == null or instance.durability_max() <= 0:
		return ""
	var text := "Прочность: %d/%d" % [instance.durability, instance.durability_max()]
	if instance.condition == ItemTypes.Condition.DAMAGED:
		text += " (повреждён)"
	elif instance.condition == ItemTypes.Condition.BROKEN:
		text += " (сломан)"
	return text


func _item_description(uid: int, item_id: StringName) -> String:
	if uid > 0 and _player != null:
		var instance := _player.inventory.find_uid(uid)
		if instance != null and not instance.identified:
			return "Свойства неизвестны."
	return ItemCatalog.describe(item_id)


func _item_weight_text(uid: int, item_id: StringName, quantity: int) -> String:
	if uid > 0 and _player != null:
		var instance := _player.inventory.find_uid(uid)
		if instance != null:
			return ItemFormat.weight(instance.total_weight())
	var definition := ItemDatabase.find(item_id)
	if definition == null:
		return "—"
	return ItemFormat.weight(definition.weight_lb * quantity)


func _item_value_text(uid: int, item_id: StringName, quantity: int) -> String:
	if uid > 0 and _player != null:
		var instance := _player.inventory.find_uid(uid)
		if instance != null:
			if not instance.identified:
				return "?"
			return ItemFormat.money(instance.total_value_cp())
	var definition := ItemDatabase.find(item_id)
	if definition == null:
		return "—"
	return ItemFormat.money(definition.value_cp * quantity)


# --- level up ---------------------------------------------------------------

func _update_level_button() -> void:
	var draft := PlayerProfile.draft
	if draft == null or not draft.can_level_up():
		_level_button.visible = false
		_level_hint.text = "Максимальный уровень." if draft != null else "Персонаж недоступен."
		return
	_level_button.visible = true
	var in_combat := _player != null and _player.in_combat
	_level_button.disabled = in_combat
	if in_combat:
		_level_hint.text = "Нельзя повышать уровень в бою."
	else:
		_level_hint.text = "Откроется редактор: %d → %d уровень." % [
			draft.level, draft.level + 1,
		]


## Shared entry point for the inventory button and the in-arena HUD shortcut.
## Returns false when level-up is blocked (combat, max level, no character).
func request_level_up() -> bool:
	if _player == null or _player.in_combat or _level_up_panel == null:
		return false
	if _level_up_panel.visible:
		return true
	var draft := PlayerProfile.begin_edit()
	if draft == null or not draft.can_level_up():
		return false
	_level_up_panel.open(_player, draft)
	return true


func _on_level_up_pressed() -> void:
	request_level_up()


# --- drag and drop ----------------------------------------------------------

func _no_drag(_at_position: Vector2) -> Variant:
	return null


func _slot_drag_data(
	_at_position: Vector2,
	button: Button,
	source: String,
	uid: int,
	item_id: StringName,
	display_name: String,
	quantity: int,
	pickup: ItemPickup = null
) -> Variant:
	if _player == null or not _player.is_alive:
		return null
	var preview := Label.new()
	preview.text = display_name
	if quantity > 1:
		preview.text += " ×%d" % quantity
	preview.add_theme_color_override("font_color", Color(1, 0.95, 0.7))
	if button.get_viewport().gui_is_dragging():
		button.set_drag_preview(preview)
	return {
		"source": source,
		"uid": uid,
		"item_id": String(item_id),
		"display_name": display_name,
		"quantity": quantity,
		"pickup": pickup,
	}


func _can_drop_equipment(_at_position: Vector2, data: Variant, slot: int) -> bool:
	if not (data is Dictionary) or _player == null or not _player.is_alive:
		return false
	if str(data.get("source", "")) != "player":
		return false
	var item_id := StringName(str(data.get("item_id", "")))
	return slot in ItemCatalog.equip_slots_for(item_id)


func _drop_equipment(_at_position: Vector2, data: Variant, slot: int) -> void:
	if not _can_drop_equipment(_at_position, data, slot):
		return
	var uid := int(data.get("uid", 0))
	if uid <= 0:
		return
	_player.request_equip_slot(uid, slot)


func _can_drop_backpack(_at_position: Vector2, data: Variant) -> bool:
	if not (data is Dictionary) or _player == null or not _player.is_alive:
		return false
	var source := str(data.get("source", ""))
	if source == "chest":
		return _container != null
	if source == "merchant":
		return _merchant != null
	if source == "pickup":
		var pickup: ItemPickup = data.get("pickup")
		return is_instance_valid(pickup) and pickup.is_available()
	return false


func _drop_backpack(_at_position: Vector2, data: Variant) -> void:
	if not _can_drop_backpack(_at_position, data):
		return
	var source := str(data.get("source", ""))
	var uid := int(data.get("uid", 0))
	var quantity := int(data.get("quantity", 1))
	if source == "chest" and _container != null:
		_container.request_take(uid, quantity)
	elif source == "merchant" and _merchant != null:
		_merchant.request_buy(uid, quantity)
	elif source == "pickup":
		var pickup: ItemPickup = data.get("pickup")
		if is_instance_valid(pickup):
			pickup.request()
