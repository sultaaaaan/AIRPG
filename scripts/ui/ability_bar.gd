class_name AbilityBar
extends PanelContainer

## Emitted before the button selects a new target or executes an instant action.
signal action_pressed

const Art := preload("res://scripts/ui/gothic_art.gd")
## Logical slot indices stay stable when Cancel and End Turn move outside the grid.
## Combat itself is server-authoritative; this panel only selects an action or
## asks PlayerCharacter to send the intent.

const COLUMNS: int = 11
const ROWS: int = 2
const SLOT_COUNT: int = COLUMNS * ROWS + 2
const SLOT_ATTACK: int = 0
const SLOT_DASH: int = 1
const SLOT_ABILITY_START: int = 2
const SLOT_ABILITY_ROW1_END: int = 5
const SLOT_CANCEL: int = 6
const SLOT_END_TURN: int = 7
const SLOT_ABILITY_ROW2_START: int = 8

const MAX_ABILITIES: int = 20
const REFRESH_INTERVAL: float = 0.1

@onready var grid: GridContainer = $Grid

var _player: PlayerCharacter = null
var _buttons: Array[ActionButton] = []
## Ability ids the current buttons were built for.
var _built_ids: Array = []
var _refresh_accumulator: float = 0.0
var _strip := HBoxContainer.new()


func _ready() -> void:
	set_process(false)
	add_child(_strip)
	grid.reparent(_strip)
	grid.columns = COLUMNS
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_strip.add_theme_constant_override("separation", 10)
	var frame := StyleBoxFlat.new()
	frame.bg_color = Color("211c1bf8")
	frame.border_color = Color("ac8255")
	frame.set_border_width_all(1)
	frame.set_content_margin_all(7)
	add_theme_stylebox_override("panel", frame)


class ActionButton extends Art.ItemButton:
	var remaining := 0
	var maximum := 0
	var seconds := 0

	func configure(action_id: StringName, pixels := 46) -> void:
		var path := "res://assets/actions/%s.png" % action_id
		icon = load(path) if ResourceLoader.exists(path) else Art.tile(Art.ICONS, 15)
		add_theme_constant_override("icon_max_width", pixels)
		add_theme_color_override("icon_disabled_color", Color("69696d"))
		expand_icon = true
		icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR

	func update_meter(left: int, capacity: int, cooldown: float) -> void:
		var time := ceili(cooldown)
		if left == remaining and capacity == maximum and seconds == time:
			return
		remaining = left
		maximum = capacity
		seconds = time
		queue_redraw()

	func _draw() -> void:
		var gold := Color("a99b82") if disabled else Color("efcb91")
		if maximum > 0 and maximum <= 5:
			for i in maximum:
				var point := Vector2(size.x * 0.5 + (i - (maximum - 1) * 0.5) * 9, size.y - 6)
				draw_circle(point, 4, Color("130f0e"), true, -1, true)
				draw_circle(point, 2.5, gold, i < remaining, -1 if i < remaining else 1, true)
		if maximum > 5 or seconds > 0:
			var font := get_theme_font("font")
			var value := str(remaining) if seconds <= 0 else "%dс" % seconds
			var pos := Vector2(size.x - 5 - font.get_string_size(value, HORIZONTAL_ALIGNMENT_LEFT, -1, 13).x, 15 if seconds > 0 else size.y - 5)
			draw_string_outline(font, pos, value, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, 4, Color.BLACK)
			draw_string(font, pos, value, HORIZONTAL_ALIGNMENT_LEFT, -1, 13, gold)


func _exit_tree() -> void:
	_disconnect_player()


func bind_player(hero: PlayerCharacter) -> void:
	if _player == hero:
		_refresh()
		return
	_disconnect_player()
	_player = hero
	if _player != null and not _player.abilities_changed.is_connected(_on_abilities_changed):
		_player.abilities_changed.connect(_on_abilities_changed)
	set_process(_player != null)
	_rebuild()


func _on_abilities_changed() -> void:
	_refresh()


func _process(delta: float) -> void:
	if _player == null or not is_instance_valid(_player):
		set_process(false)
		return
	_refresh_accumulator += delta
	if _refresh_accumulator < REFRESH_INTERVAL:
		return
	_refresh_accumulator = 0.0
	_refresh()


func _disconnect_player() -> void:
	if _player != null and is_instance_valid(_player):
		if _player.abilities_changed.is_connected(_on_abilities_changed):
			_player.abilities_changed.disconnect(_on_abilities_changed)
	_player = null


## Spells and class features share the action grid; the spell panel adds
## preparation and slot selection on top of the same actions.
func _visible_abilities() -> Array[AbilityData]:
	var out: Array[AbilityData] = []
	if _player == null or not is_instance_valid(_player):
		return out
	for ability in _player.abilities.granted():
		if ability != null:
			out.append(ability)
	return out


## Grid slot index for ability number `index`, or -1 for non-ability slots.
func _ability_index_for_slot(slot: int) -> int:
	if slot >= SLOT_ABILITY_START and slot <= SLOT_ABILITY_ROW1_END:
		return slot - SLOT_ABILITY_START
	if slot >= SLOT_ABILITY_ROW2_START and slot < SLOT_COUNT:
		return (SLOT_ABILITY_ROW1_END - SLOT_ABILITY_START + 1) + (slot - SLOT_ABILITY_ROW2_START)
	return -1


func _slot_for_ability(index: int) -> int:
	if index < SLOT_ABILITY_ROW1_END - SLOT_ABILITY_START + 1:
		return SLOT_ABILITY_START + index
	return SLOT_ABILITY_ROW2_START + (index - (SLOT_ABILITY_ROW1_END - SLOT_ABILITY_START + 1))


func _ids(abilities: Array[AbilityData]) -> Array:
	return abilities.map(func(ability: AbilityData) -> StringName: return ability.id)


func _rebuild() -> void:
	for child in _buttons:
		child.get_parent().remove_child(child)
		child.queue_free()
	_buttons.clear()

	if _player == null or not is_instance_valid(_player):
		visible = false
		return
	visible = true

	var abilities := _visible_abilities()
	_built_ids = _ids(abilities)
	for index in SLOT_COUNT:
		var button := ActionButton.new()
		button.custom_minimum_size = Vector2(68, 56)
		button.size_flags_vertical = Control.SIZE_EXPAND_FILL
		button.focus_mode = Control.FOCUS_NONE
		button.pressed.connect(action_pressed.emit)
		button.size_flags_horizontal = Control.SIZE_EXPAND_FILL

		if index == SLOT_ATTACK:
			button.configure(&"attack")
			button.tooltip_text = "АТАКА\nОбычная атака оружием. Выберите цель кликом."
			button.pressed.connect(_on_attack_pressed)
		elif index == SLOT_DASH:
			button.configure(&"dash")
			button.tooltip_text = "РЫВОК\nПотратить действие и пройти за ход вдвое больше. Чтобы сбежать из боя, отбегите дальше %d от всех врагов и завершите ход." % int(CombatManager.ESCAPE_RADIUS)
			button.pressed.connect(_on_dash_pressed)
		elif _ability_index_for_slot(index) >= 0:
			var ability_index := _ability_index_for_slot(index)
			if ability_index < abilities.size():
				var ability := abilities[ability_index]
				button.configure(ability.id)
				button.tooltip_text = "%s\n%s" % [ability.display_name, ability.description]
				button.pressed.connect(_on_ability_pressed.bind(ability.id))
			else:
				_empty_slot(button)
		elif index == SLOT_CANCEL:
			button.configure(&"cancel", 72)
			button.tooltip_text = "ОТМЕНА\nСнять выбранное действие."
			button.pressed.connect(_on_cancel_pressed)
		elif index == SLOT_END_TURN:
			button.configure(&"end_turn", 72)
			button.tooltip_text = "ЗАВЕРШИТЬ ХОД\nЗакончить текущий ход."
			button.pressed.connect(_on_end_turn_pressed)
		else:
			_empty_slot(button)

		if index == SLOT_CANCEL or index == SLOT_END_TURN:
			var cancel := index == SLOT_CANCEL
			button.theme_type_variation = &"" if cancel else &"Primary"
			button.custom_minimum_size = Vector2(96, 116)
			button.size_flags_horizontal = Control.SIZE_SHRINK_CENTER
			_strip.add_child(button)
		else:
			grid.add_child(button)
		_buttons.append(button)

	if abilities.size() > MAX_ABILITIES:
		push_warning("AbilityBar: %d abilities, only %d slots are shown" % [abilities.size(), MAX_ABILITIES])
	_refresh()


func _empty_slot(button: Button) -> void:
	button.text = ""
	button.disabled = true
	button.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.modulate = Color(1, 1, 1, 0.48)


func _on_attack_pressed() -> void:
	if _player != null:
		_player.select_action(&"attack")


func _on_dash_pressed() -> void:
	if _player != null:
		_player.request_dash()


func _on_cancel_pressed() -> void:
	if _player != null:
		_player.select_action(&"")


func _on_end_turn_pressed() -> void:
	if _player != null:
		_player.request_end_turn()


func _on_ability_pressed(ability_id: StringName) -> void:
	if _player == null or not is_instance_valid(_player):
		return
	var ability := _player.abilities.find(ability_id)
	if ability == null:
		return
	if _player.is_sustaining_flight(ability_id):
		_player.request_end_flight(ability_id)
		return
	if ability.is_spell and ability.spell_area_shape != SpellDefinition.AreaShape.NONE:
		_player.begin_spell_targeting(ability.id, 0, true)
		return
	# Targeted abilities wait for an LMB target both inside and outside combat.
	if ability.requires_target:
		_player.select_action(ability_id)
		return
	if _player.in_combat:
		_player.request_combat_ability(ability_id)
		return
	_player.request_use_ability(ability_id)


func _refresh() -> void:
	if _player == null or not is_instance_valid(_player):
		return
	if _buttons.size() != SLOT_COUNT:
		_rebuild()
		return

	var abilities := _visible_abilities()
	if _ids(abilities) != _built_ids:
		# A level-up or a new spell: each button is tied to one ability.
		_rebuild()
		return
	var fighting := _player.in_combat
	var my_turn := _player.is_current_turn and _player.is_alive

	var attack_button := _buttons[SLOT_ATTACK]
	attack_button.theme_type_variation = &"Primary" if _player.selected_action == &"attack" else &""
	attack_button.disabled = not _player.is_alive \
		or (fighting and (not my_turn or not _player.action_available))

	var dash_button := _buttons[SLOT_DASH]
	dash_button.disabled = not (fighting and my_turn and _player.action_available)

	for ability_index in mini(abilities.size(), MAX_ABILITIES):
		var ability := abilities[ability_index]
		var button := _buttons[_slot_for_ability(ability_index)]
		var uses := _player.abilities.uses_left(ability.id)
		var capacity := _player.abilities.uses_capacity(ability.id)
		var cooldown := _player.abilities.cooldown_left(ability.id)
		var buff := _player.abilities.buff_left(ability.id)
		var extra := _player.abilities.extra_attacks_left()
		var smite_active := _player.abilities.has_smite()
		var selected := _player.selected_action == ability.id
		var flying := _player.is_sustaining_flight(ability.id)
		button.theme_type_variation = &"Primary" if selected or flying else &""

		var lines := PackedStringArray([ability.display_name, ability.description, _cost_label(ability)])
		if not ability.at_will:
			var pool := "Ячейки заклинаний" if ability.spell_slot_level > 0 else "Заряды"
			lines.append("%s: %d/%d" % [pool, uses, capacity])
		if cooldown > 0:
			lines.append("Перезарядка: %d с" % ceili(cooldown))
		if selected:
			lines.append("Выберите цель" if ability.requires_target else "Выбрано")
		if flying:
			lines.append("Активно: %d с. Нажмите ещё раз, чтобы выключить" % ceili(
				_player.abilities.concentration_time_left()
			))
		if buff > 0:
			lines.append("Активно: %d с" % ceili(buff))
		if extra > 0 and ability.effect_kind == AbilityData.EffectKind.SELF_ATTACK_SURGE:
			lines.append("Доп. атака: %d с" % ceili(_player.abilities.extra_attack_time_left()))
		if smite_active and ability.effect_kind == AbilityData.EffectKind.SELF_SMITE:
			lines.append("Кара: %d с" % ceili(_player.abilities.smite_time_left()))

		var combat_blocked := false
		if fighting:
			if not my_turn:
				combat_blocked = true
			elif ability.action_cost == AbilityData.ActionCost.ACTION:
				combat_blocked = not _player.action_available
			elif ability.action_cost == AbilityData.ActionCost.BONUS:
				combat_blocked = not _player.bonus_available

		button.tooltip_text = "\n".join(lines)
		button.update_meter(uses, 0 if ability.at_will else capacity, cooldown)
		# Ending a flight spell is free, so an empty slot pool cannot block it.
		button.disabled = not _player.is_alive or (not flying and (
			uses <= 0
			or cooldown > 0.0
			or combat_blocked
			or (ability.effect_kind == AbilityData.EffectKind.SELF_SMITE and smite_active)
		))

	var cancel_button := _buttons[SLOT_CANCEL]
	cancel_button.disabled = _player.selected_action == &"" and _player.selected_spell_id == &""

	var end_button := _buttons[SLOT_END_TURN]
	end_button.disabled = not (fighting and my_turn)


## Test/debug helper: match the action name in the tooltip.
func has_action_text(needle: String) -> bool:
	for button in _buttons:
		var haystack := button.tooltip_text.get_slice("\n", 0)
		if haystack.contains(needle):
			return true
	return false


func _cost_label(ability: AbilityData) -> String:
	match ability.action_cost:
		AbilityData.ActionCost.ACTION:
			return "действие"
		AbilityData.ActionCost.BONUS:
			return "бонус"
		_:
			return "свободно"
