class_name AbilityBar
extends PanelContainer

const Art := preload("res://scripts/ui/gothic_art.gd")
## Bottom action grid: 8 columns x 3 rows.
##
## Layout:
##   [0] Attack
##   [1] Dash
##   [2..5] abilities
##   [6] Cancel
##   [7] End Turn (top-right cell)
##   [8..15] empty slots reserved for future actions
##
## Combat itself is server-authoritative; this panel only selects an action or
## asks PlayerCharacter to send the intent.

const COLUMNS: int = 8
const ROWS: int = 3
const SLOT_COUNT: int = COLUMNS * ROWS
const SLOT_ATTACK: int = 0
const SLOT_DASH: int = 1
const SLOT_ABILITY_START: int = 2
const SLOT_ABILITY_ROW1_END: int = 5
const SLOT_CANCEL: int = 6
const SLOT_END_TURN: int = 7
const SLOT_ABILITY_ROW2_START: int = 8
## 4 ability slots in the first row plus the 16 slots of rows two and three.
const MAX_ABILITIES: int = 20
const REFRESH_INTERVAL: float = 0.1

@onready var grid: GridContainer = $Grid

var _player: PlayerCharacter = null
var _buttons: Array[Button] = []
## Ability ids the current buttons were built for.
var _built_ids: Array = []
var _refresh_accumulator: float = 0.0


func _ready() -> void:
	set_process(false)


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
	for child in grid.get_children():
		grid.remove_child(child)
		child.queue_free()
	_buttons.clear()

	if _player == null or not is_instance_valid(_player):
		visible = false
		return
	visible = true

	var abilities := _visible_abilities()
	_built_ids = _ids(abilities)
	grid.columns = mini(COLUMNS, 4 + abilities.size())
	var half_width := grid.columns * 44.0 + 8.0
	offset_left = -half_width
	offset_right = half_width
	for index in SLOT_COUNT:
		var button := Button.new()
		button.custom_minimum_size = Vector2(84, 74)
		button.add_theme_font_size_override("font_size", 10)
		button.focus_mode = Control.FOCUS_NONE
		button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		button.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		button.add_theme_constant_override("icon_max_width", 23)
		button.add_theme_constant_override("h_separation", 0)
		button.clip_text = true

		if index == SLOT_ATTACK:
			button.icon = Art.tile(Art.ICONS, 0)
			button.text = "АТАКА"
			button.tooltip_text = "Обычная атака оружием. Выберите цель кликом."
			button.pressed.connect(_on_attack_pressed)
		elif index == SLOT_DASH:
			button.icon = Art.tile(Art.ICONS, 13)
			button.text = "РЫВОК"
			button.tooltip_text = "Потратить действие и пройти за ход вдвое больше. Чтобы сбежать из боя, отбегите дальше %d от всех врагов и завершите ход." % int(CombatManager.ESCAPE_RADIUS)
			button.pressed.connect(_on_dash_pressed)
		elif _ability_index_for_slot(index) >= 0:
			var ability_index := _ability_index_for_slot(index)
			if ability_index < abilities.size():
				var ability := abilities[ability_index]
				button.icon = Art.tile(Art.ICONS, Art.ability_icon(ability))
				button.tooltip_text = "%s\n%s" % [ability.display_name, ability.description]
				button.pressed.connect(_on_ability_pressed.bind(ability.id))
			else:
				_empty_slot(button)
		elif index == SLOT_CANCEL:
			button.text = "ОТМЕНА"
			button.tooltip_text = "Снять выбранное действие."
			button.pressed.connect(_on_cancel_pressed)
		elif index == SLOT_END_TURN:
			button.theme_type_variation = &"Primary"
			button.text = "ЗАВЕРШИТЬ\nХОД"
			button.tooltip_text = "Закончить текущий ход."
			button.pressed.connect(_on_end_turn_pressed)
		else:
			_empty_slot(button)

		grid.add_child(button)
		_buttons.append(button)

	if abilities.size() > MAX_ABILITIES:
		push_warning("AbilityBar: %d abilities, only %d slots are shown" % [abilities.size(), MAX_ABILITIES])
	_refresh()


func _empty_slot(button: Button) -> void:
	button.text = ""
	button.disabled = true
	button.mouse_filter = Control.MOUSE_FILTER_IGNORE
	button.hide()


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
		_player.select_action(&"")
		_player.request_end_turn()


func _on_ability_pressed(ability_id: StringName) -> void:
	if _player == null or not is_instance_valid(_player):
		return
	var ability := _player.abilities.find(ability_id)
	if ability == null:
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
	attack_button.text = "АТАКА\n%s" % ("готово" if not attack_button.disabled else "недоступно")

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
		button.theme_type_variation = &"Primary" if selected else &""

		var status := ""
		if selected:
			status = "ВЫБРАНО" if not ability.requires_target else "ВЫБРАНО · цель"
		elif extra > 0:
			status = "доп. атака %.0f" % _player.abilities.extra_attack_time_left()
		elif ability.effect_kind == AbilityData.EffectKind.SELF_SMITE and smite_active:
			status = "кара %.0f с" % _player.abilities.smite_time_left()
		elif ability.at_will:
			status = "по желанию"
		elif uses <= 0:
			status = "нет зарядов"
		elif buff > 0.0:
			status = "активно %.0f" % buff
		elif cooldown > 0.0:
			status = "перезарядка %.0f" % cooldown
		elif fighting:
			status = _cost_label(ability)
		else:
			status = "%d/%d" % [uses, capacity]

		var combat_blocked := false
		if fighting:
			if not my_turn:
				combat_blocked = true
			elif ability.action_cost == AbilityData.ActionCost.ACTION:
				combat_blocked = not _player.action_available
			elif ability.action_cost == AbilityData.ActionCost.BONUS:
				combat_blocked = not _player.bonus_available

		button.text = "[%s] %s\n%s" % [
			_cost_short(ability), _wrap_name(ability.display_name), status,
		]
		button.disabled = (
			not _player.is_alive
			or uses <= 0
			or cooldown > 0.0
			or combat_blocked
			or (ability.effect_kind == AbilityData.EffectKind.SELF_SMITE and smite_active)
		)

	var cancel_button := _buttons[SLOT_CANCEL]
	cancel_button.disabled = _player.selected_action == &""

	var end_button := _buttons[SLOT_END_TURN]
	end_button.disabled = not (fighting and my_turn)


## Test/debug helper: does any visible action slot contain this text?
func has_action_text(needle: String) -> bool:
	for button in _buttons:
		var haystack := button.text.replace("\n", " ")
		if haystack.contains(needle):
			return true
	return false


func _wrap_name(value: String) -> String:
	if value.length() <= 9:
		return value
	var middle := value.length() / 2
	var split_at := value.rfind(" ", middle)
	if split_at <= 0:
		split_at = value.find(" ", middle)
	if split_at <= 0:
		return value
	return value.substr(0, split_at) + "\n" + value.substr(split_at + 1)


func _cost_short(ability: AbilityData) -> String:
	match ability.action_cost:
		AbilityData.ActionCost.ACTION:
			return "Д"
		AbilityData.ActionCost.BONUS:
			return "Б"
		_:
			return "С"


func _cost_label(ability: AbilityData) -> String:
	match ability.action_cost:
		AbilityData.ActionCost.ACTION:
			return "действие"
		AbilityData.ActionCost.BONUS:
			return "бонус"
		_:
			return "свободно"
