class_name LevelUpPanel
extends CanvasLayer
## In-game level-up editor.
##
## Works on a copy of the committed draft (PlayerProfile.begin_edit()), so
## Cancel changes nothing. The copy is committed only when level_up() and
## validate() both succeed.

signal completed

const PANEL_SIZE := Vector2(780, 640)
const ACCENT := Color(0.937, 0.78, 0.533, 1)
const MUTED := Color(0.749, 0.706, 0.651, 1)
const BAD := Color(0.95, 0.55, 0.45)

var _player: PlayerCharacter = null
var _draft: CharacterDraft = null
## asi_level -> fixed-slot picks, including empty placeholders.
var _asi_edit: Dictionary = {}
## Picks the character already had when the panel opened. Only newer picks can
## be undone inside this level-up, so a level-up is not a free respec.
var _learning_baseline_abilities: Array[StringName] = []
var _learning_baseline_spells: Array[StringName] = []

var _title: Label
var _subtitle: Label
var _content: VBoxContainer
var _problem_label: Label
var _confirm_button: Button


func _ready() -> void:
	visible = false
	_build_ui()


func _unhandled_input(event: InputEvent) -> void:
	if visible and event.is_action_pressed("ui_cancel"):
		close()
		get_viewport().set_input_as_handled()


func open(player: PlayerCharacter, draft: CharacterDraft) -> void:
	if draft == null or not draft.can_level_up():
		return
	_player = player
	_draft = draft
	_asi_edit.clear()
	_learning_baseline_abilities = draft.learned_abilities.duplicate()
	_learning_baseline_spells = draft.learned_spells.duplicate()
	_problem_label.text = ""
	visible = true
	_refresh()


func close() -> void:
	visible = false
	_player = null
	_draft = null


# --- UI --------------------------------------------------------------------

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
	overlay.color = Color(0.02, 0.03, 0.05, 0.78)
	root.add_child(overlay)

	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_child(center)

	var panel := PanelContainer.new()
	panel.custom_minimum_size = PANEL_SIZE
	panel.add_theme_stylebox_override("panel", _panel_style())
	center.add_child(panel)

	var margin := MarginContainer.new()
	margin.add_theme_constant_override("margin_left", 16)
	margin.add_theme_constant_override("margin_top", 14)
	margin.add_theme_constant_override("margin_right", 16)
	margin.add_theme_constant_override("margin_bottom", 14)
	panel.add_child(margin)

	var vbox := VBoxContainer.new()
	vbox.add_theme_constant_override("separation", 8)
	margin.add_child(vbox)

	_title = Label.new()
	_title.add_theme_font_size_override("font_size", 26)
	_title.add_theme_color_override("font_color", Color(0.937, 0.78, 0.533, 1))
	vbox.add_child(_title)
	_subtitle = Label.new()
	_subtitle.add_theme_font_size_override("font_size", 14)
	_subtitle.add_theme_color_override("font_color", MUTED)
	vbox.add_child(_subtitle)

	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	vbox.add_child(scroll)
	_content = VBoxContainer.new()
	_content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_content.add_theme_constant_override("separation", 8)
	scroll.add_child(_content)

	_problem_label = Label.new()
	_problem_label.add_theme_font_size_override("font_size", 12)
	_problem_label.add_theme_color_override("font_color", BAD)
	_problem_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	vbox.add_child(_problem_label)

	var buttons := HBoxContainer.new()
	buttons.alignment = BoxContainer.ALIGNMENT_END
	buttons.add_theme_constant_override("separation", 8)
	vbox.add_child(buttons)
	var cancel := Button.new()
	cancel.text = "Отмена"
	cancel.custom_minimum_size = Vector2(140, 38)
	cancel.pressed.connect(close)
	buttons.add_child(cancel)
	_confirm_button = Button.new()
	_confirm_button.text = "Повысить уровень"
	_confirm_button.custom_minimum_size = Vector2(200, 38)
	_confirm_button.pressed.connect(_on_confirm_pressed)
	buttons.add_child(_confirm_button)


func _panel_style() -> StyleBoxFlat:
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0.067, 0.054, 0.062, 0.97)
	style.border_width_left = 2
	style.border_width_top = 2
	style.border_width_right = 2
	style.border_width_bottom = 2
	style.border_color = Color(0.58, 0.459, 0.302, 1)
	style.corner_radius_top_left = 3
	style.corner_radius_top_right = 3
	style.corner_radius_bottom_right = 3
	style.corner_radius_bottom_left = 3
	return style


func _section(text: String) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", 16)
	label.add_theme_color_override("font_color", ACCENT)
	return label


func _hint(text: String) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", 12)
	label.add_theme_color_override("font_color", MUTED)
	label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	return label


func _refresh() -> void:
	if _draft == null:
		return
	for child in _content.get_children():
		_content.remove_child(child)
		child.queue_free()

	var next_level := _draft.level + 1
	_title.text = "Повышение уровня"
	_subtitle.text = "%s · %d → %d уровень" % [
		_draft.character_name if not _draft.character_name.is_empty() else "Персонаж",
		_draft.level,
		next_level,
	]
	_problem_label.text = ""

	_add_feature_preview(next_level)
	_add_subclass_section(next_level)
	_add_learning_section(next_level)
	_add_asi_section(next_level)


func _add_feature_preview(next_level: int) -> void:
	_content.add_child(_section("Что даёт новый уровень"))
	if _draft.class_data == null:
		return
	var features := _draft.class_data.features_at_level(next_level)
	if features.is_empty():
		_content.add_child(_hint("Новых классовых фич на этом уровне нет."))
	else:
		for feature in features:
			_content.add_child(_hint("• %s — %s" % [feature.display_name, feature.description]))


func _add_subclass_section(next_level: int) -> void:
	if _draft.class_data == null:
		return
	var unlock := _draft.class_data.subclass_unlock_level
	if _draft.subclass == null and next_level < unlock:
		return

	_content.add_child(_section("Подкласс"))
	if _draft.subclass == null:
		_content.add_child(_hint("На %d уровне нужно выбрать подкласс." % unlock))
	else:
		_content.add_child(_hint("Выбран: %s — %s" % [
			_draft.subclass.display_name, _draft.subclass.description,
		]))
		for feature in _draft.subclass.features:
			_content.add_child(_hint("• %s — %s" % [feature.display_name, feature.description]))

	var picker := OptionButton.new()
	picker.add_item("— выберите подкласс —")
	var subclasses := _draft.available_subclasses()
	for subclass in subclasses:
		picker.add_item(subclass.display_name)
		if _draft.subclass != null and _draft.subclass.id == subclass.id:
			picker.select(picker.item_count - 1)
	picker.item_selected.connect(_on_subclass_selected.bind(subclasses))
	_content.add_child(picker)

	if _draft.subclass == null:
		return
	for group in _draft.subclass.choices:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var label := Label.new()
		label.text = group.prompt
		label.custom_minimum_size = Vector2(220, 0)
		row.add_child(label)
		var choice_picker := OptionButton.new()
		choice_picker.add_item("— выберите —")
		var picked := _draft.selected_options(group.id)
		for option in group.options:
			choice_picker.add_item(option.display_name)
			if not picked.is_empty() and picked[0] == option.id:
				choice_picker.select(choice_picker.item_count - 1)
		choice_picker.item_selected.connect(_on_subclass_choice_selected.bind(group, choice_picker))
		row.add_child(choice_picker)
		_content.add_child(row)


## Ability/spell picks for the new level. The player must spend every pick that
## still has an option; validation enforces it on confirm.
func _add_learning_section(next_level: int) -> void:
	_content.add_child(_section("Обучение"))
	if _draft.class_data == null:
		return
	var allowance := Learning.pick_allowance(next_level, _draft.learning_bonus)
	var remaining := _draft.picks_remaining_for(next_level)
	_content.add_child(_hint(
		"Выборов осталось: %d из %d. Каждый уровень после 1-го даёт %d выбора на новые способности и заклинания."
		% [remaining, allowance, Learning.PICKS_PER_LEVEL]
	))

	var fresh: Array = []
	for ability_id in _draft.learned_abilities:
		if ability_id not in _learning_baseline_abilities:
			fresh.append([&"ability", ability_id])
	for spell_id in _draft.learned_spells:
		if spell_id not in _learning_baseline_spells:
			fresh.append([&"spell", spell_id])
	if not fresh.is_empty():
		_content.add_child(_hint("Выбрано на этом уровне:"))
		for entry in fresh:
			var row := HBoxContainer.new()
			row.add_theme_constant_override("separation", 8)
			var label := Label.new()
			label.text = _learning_entry_name(entry[0], entry[1])
			label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(label)
			var undo := Button.new()
			undo.text = "Отменить"
			undo.pressed.connect(_on_unlearn_pressed.bind(entry[0], entry[1]))
			row.add_child(undo)
			_content.add_child(row)

	var options := _draft.learning_options(next_level)
	if options.is_empty():
		_content.add_child(_hint("Все доступные на этом уровне варианты уже изучены."))
		return
	for option in options:
		var button := Button.new()
		button.text = "Выучить: %s (%s)" % [option["name"], option["detail"]]
		button.alignment = HORIZONTAL_ALIGNMENT_LEFT
		button.disabled = remaining <= 0
		button.pressed.connect(_on_learn_pressed.bind(option["kind"], option["id"]))
		_content.add_child(button)


func _learning_entry_name(kind: StringName, entry_id: StringName) -> String:
	if kind == &"ability":
		var ability := AbilityCatalog.find(entry_id)
		return ability.display_name if ability != null else String(entry_id)
	var spell := SpellCatalog.find(entry_id)
	return spell.display_name if spell != null else String(entry_id)


func _on_learn_pressed(kind: StringName, entry_id: StringName) -> void:
	var next_level := _draft.level + 1
	if _draft.learn(kind, entry_id, next_level):
		_refresh()


func _on_unlearn_pressed(kind: StringName, entry_id: StringName) -> void:
	if kind == &"ability" and entry_id in _learning_baseline_abilities:
		return
	if kind == &"spell" and entry_id in _learning_baseline_spells:
		return
	_draft.unlearn(kind, entry_id)
	_refresh()


func _add_asi_section(next_level: int) -> void:
	if not Progression.is_asi_level(next_level):
		return
	_content.add_child(_section("Улучшение характеристик (ASI)"))
	_content.add_child(_hint("Выберите +2 к одной характеристике или +1/+1 к двум."))

	var mode_index := _draft.asi_mode(next_level)
	var mode := OptionButton.new()
	mode.add_item("+2 к одной")
	mode.add_item("+1 / +1 к двум")
	mode.select(mode_index)
	mode.item_selected.connect(_on_asi_mode_selected.bind(next_level))
	_content.add_child(mode)

	var slots := 1 if mode_index == 0 else 2
	if not _asi_edit.has(next_level):
		var source: Array = _draft.asi_picks(next_level)
		var fixed: Array = []
		for slot in slots:
			fixed.append(source[slot] if slot < source.size() else &"")
		_asi_edit[next_level] = fixed
	var picks: Array = _asi_edit[next_level]
	for slot in slots:
		var row := HBoxContainer.new()
		row.add_theme_constant_override("separation", 8)
		var label := Label.new()
		label.text = "Характеристика %d" % (slot + 1)
		label.custom_minimum_size = Vector2(180, 0)
		row.add_child(label)
		var picker := OptionButton.new()
		picker.add_item("— выберите —")
		for ability in CharacterDraft.ABILITIES:
			picker.add_item(String(CharacterDraft.ABILITY_LABELS_RU.get(ability, ability)))
			if slot < picks.size() and picks[slot] == ability:
				picker.select(picker.item_count - 1)
		picker.item_selected.connect(_on_asi_ability_selected.bind(next_level, slot))
		row.add_child(picker)
		_content.add_child(row)


func _on_subclass_selected(index: int, subclasses: Array[SubclassData]) -> void:
	if index <= 0 or index - 1 >= subclasses.size():
		return
	_draft.select_subclass(subclasses[index - 1].id)
	_refresh()


func _on_subclass_choice_selected(index: int, group: ChoiceGroupData, picker: OptionButton) -> void:
	if index <= 0 or index - 1 >= group.options.size():
		return
	_draft.select_option(group.id, group.options[index - 1].id)
	picker.select(index)


func _on_asi_mode_selected(index: int, asi_level: int) -> void:
	_draft.set_asi_mode(asi_level, index)
	_asi_edit.erase(asi_level)
	_refresh()


func _on_asi_ability_selected(index: int, asi_level: int, slot: int) -> void:
	if index <= 0 or index - 1 >= CharacterDraft.ABILITIES.size():
		return
	var ability: StringName = CharacterDraft.ABILITIES[index - 1]
	var picks: Array = _asi_edit.get(asi_level, [])
	while picks.size() <= slot:
		picks.append(&"")
	picks[slot] = ability
	_asi_edit[asi_level] = picks
	var cleaned: Array[StringName] = []
	for pick in picks:
		var value := StringName(pick)
		if value != &"" and value not in cleaned:
			cleaned.append(value)
	_draft.set_asi_choice(asi_level, cleaned)
	_refresh()


func _on_confirm_pressed() -> void:
	if _draft == null:
		return
	var previous_level := _draft.level
	var previous_xp := _draft.xp
	if not _draft.level_up():
		_problem_label.text = "Повышение уровня недоступно."
		return
	var problems := _draft.validate()
	if not problems.is_empty():
		_draft.level = previous_level
		_draft.xp = previous_xp
		_problem_label.text = "Не хватает выбора: " + "; ".join(problems)
		return

	PlayerProfile.commit(_draft)
	NetworkManager.sync_own_character()
	if _player != null and is_instance_valid(_player):
		_player.request_character_update(PlayerProfile.to_payload())
	completed.emit()
	close()
