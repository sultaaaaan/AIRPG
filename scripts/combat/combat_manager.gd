class_name CombatManager
extends Node
## Server-authoritative turn-based combat.
##
## A combat starts when a creature attacks or a monster aggroes. Nearby
## creatures (12 units) join, roll initiative and act in order. Each turn gives
## one action, one bonus action, movement equal to speed_ft * 0.2 and a 60 s
## timer. Players are allies by default; monsters are enemies; attacking another
## player marks both as enemies for the combat.
##
## Clients only display the queue and send intent RPCs. Damage, initiative,
## turn order, timers and actions are resolved here on the server.

signal combat_started
signal combat_ended
signal turn_started(creature: Creature)
signal turn_ended(creature: Creature)
signal state_changed
## A creature ran far enough and left the fight alive.
signal creature_escaped(creature: Creature)

const START_RADIUS: float = 12.0
const JOIN_RADIUS: float = 12.0
## A creature that ends its turn farther than this from every enemy, after
## moving away from them, leaves the fight. Well above JOIN_RADIUS, so a runner
## is not pulled straight back in.
const ESCAPE_RADIUS: float = 20.0
## An escaped monster does not pick a new fight by itself for this long.
const CALM_MS: int = 20000
const TURN_DURATION: float = 60.0
const AI_THINK_DELAY: float = 0.7
const AI_AFTER_ACTION_DELAY: float = 0.4
const JOIN_SCAN_INTERVAL: float = 0.5

var active: bool = false
var round_number: int = 0
var order: Array[Creature] = []
var turn_index: int = -1
var turn_serial: int = 0
var time_left: float = 0.0

var _initiative_by_name: Dictionary = {}
var _order_entries: Array[Dictionary] = []
var _join_scan_timer: float = 0.0
## turn_serial the current AI task was started for. A new turn has a new serial,
## so an AI coroutine left over from a previous turn can never block the next
## enemy's turn (e.g. when two monsters act back to back).
var _ai_turn_serial: int = -1
var _last_turn_serial: Dictionary = {}
var _death_check_pending: bool = false
## Instance ids of creatures that got away from the current fight.
var _escaped: Dictionary = {}
## Instance id -> time until which an escaped creature stays calm.
var _calm_until: Dictionary = {}
var _losses: Dictionary = {}
## Arrows in the air: their damage lands on arrival, or when the turn ends.
var shots: ShotResolver = ShotResolver.new()


func _ready() -> void:
	add_to_group("combat_manager")
	shots.name = "Shots"
	add_child(shots)


func _process(delta: float) -> void:
	if not _is_server_context() or not active:
		return
	time_left = maxf(0.0, time_left - delta)
	if time_left <= 0.0:
		end_turn()
		return
	_join_scan_timer += delta
	if _join_scan_timer >= JOIN_SCAN_INTERVAL:
		_join_scan_timer = 0.0
		_scan_for_joiners()


# --- server: start / stop ---------------------------------------------------

func start_combat(initiator: Creature, target: Creature = null) -> bool:
	if not _is_server_context() or active or initiator == null or not initiator.is_alive:
		return false
	if initiator.practice_target or (target != null and target.practice_target):
		return false
	if target != null and target.is_alive:
		initiator.add_combat_enemy(target)

	var participants := _gather_participants(initiator)
	if not participants.has(initiator):
		participants.append(initiator)
	if target != null and not participants.has(target):
		participants.append(target)
	if participants.size() < 2 or not _has_hostile_pair(participants):
		if target != null:
			initiator.combat_enemies.erase(target)
			target.combat_enemies.erase(initiator)
		return false

	order.clear()
	_escaped.clear()
	_losses.clear()
	_initiative_by_name.clear()
	var rolls: Array[Dictionary] = []
	for index in participants.size():
		var creature := participants[index]
		var roll := _roll_initiative(creature)
		rolls.append({"creature": creature, "roll": roll, "index": index})
		_initiative_by_name[str(creature.name)] = roll
	rolls.sort_custom(_sort_initiative)
	for entry in rolls:
		order.append(entry["creature"])

	for creature in order:
		creature.enter_combat()
		_connect_death(creature)
	active = true
	round_number = 1
	turn_index = -1
	turn_serial = 0
	time_left = 0.0
	_join_scan_timer = 0.0
	_last_turn_serial.clear()
	_ai_turn_serial = -1
	combat_started.emit()
	_begin_next_turn()
	return true


func end_combat() -> void:
	if not active:
		return
	active = false
	var finished := order.duplicate()
	for creature in finished:
		if creature == null or not is_instance_valid(creature):
			continue
		if creature is PlayerCharacter and not creature.is_alive:
			# respawn_at is a call_local RPC, so clients get the new position too.
			var player := creature as PlayerCharacter
			player.respawn_at.rpc(player.get_respawn_position(), player.max_hp)
		elif creature is PlayerCharacter and creature.current_hp <= 0:
			# A dying or stabilized hero comes back with 1 HP when combat ends.
			var downed := creature as PlayerCharacter
			downed.respawn_at.rpc(downed.get_respawn_position(), 1)
		creature.clear_combat_enemies()
		creature.leave_combat()
		_disconnect_death(creature)
	order.clear()
	_escaped.clear()
	_losses.clear()
	_death_check_pending = false
	turn_index = -1
	turn_serial = 0
	round_number = 0
	time_left = 0.0
	_initiative_by_name.clear()
	_last_turn_serial.clear()
	_ai_turn_serial = -1
	_publish_state()
	combat_ended.emit()


func end_turn(creature: Creature = null) -> void:
	if not _is_server_context() or not active:
		return
	var current := current_creature()
	if creature != null and current != null and creature != current:
		return
	shots.flush()
	if current != null:
		current.end_combat_turn()
		_try_escape(current)
	time_left = 0.0
	turn_ended.emit(current)
	if _should_end_combat():
		end_combat()
		return
	_begin_next_turn()


# --- server: turn flow ------------------------------------------------------

func current_creature() -> Creature:
	if turn_index < 0 or turn_index >= order.size():
		return null
	return order[turn_index]


# --- server: leaving the fight ----------------------------------------------

## Distance to the nearest living enemy in this fight, INF when there is none.
func nearest_enemy_distance(creature: Creature, from: Vector3) -> float:
	var nearest := INF
	for other in order:
		if other == null or not is_instance_valid(other) or other == creature \
				or not other.is_alive or not other.in_combat:
			continue
		if creature.is_hostile_to(other) or other.is_hostile_to(creature):
			nearest = minf(nearest, other._flat_distance_to(from))
	return nearest


## Only a creature that moved away counts as running: an archer standing far
## back, shooting on the retreat, or a fighter still closing in stays in the fight.
func can_escape(creature: Creature) -> bool:
	if creature == null or not creature.is_alive or creature.is_incapacitated() \
			or creature.attacked_this_turn:
		return false
	var distance := nearest_enemy_distance(creature, creature.global_position)
	if distance == INF or distance <= ESCAPE_RADIUS:
		return false
	return distance > nearest_enemy_distance(creature, creature.turn_start_position) + 0.5


func _try_escape(creature: Creature) -> void:
	if not can_escape(creature):
		return
	announce("%s убегает из боя." % creature.get_display_name(), creature)
	creature.notify_combat("Вы оторвались от врагов и вышли из боя.", true)
	_remove_from_fight(creature)
	creature_escaped.emit(creature)


func _remove_from_fight(creature: Creature) -> void:
	var index := order.find(creature)
	if index < 0:
		return
	order.remove_at(index)
	# Keep the pointer just before whoever acts next.
	if index <= turn_index:
		turn_index -= 1
	var id := creature.get_instance_id()
	_escaped[id] = true
	_calm_until[id] = Time.get_ticks_msec() + CALM_MS
	_count_loss(creature)
	for other in creature.combat_enemies:
		if other != null and is_instance_valid(other):
			other.combat_enemies.erase(creature)
	creature.clear_combat_enemies()
	creature.leave_combat()
	_disconnect_death(creature)


func has_escaped(creature: Creature) -> bool:
	return creature != null and _escaped.has(creature.get_instance_id())


func is_calm(creature: Creature) -> bool:
	return Time.get_ticks_msec() < int(_calm_until.get(creature.get_instance_id(), 0))


func _count_loss(creature: Creature) -> void:
	_losses[creature.faction] = int(_losses.get(creature.faction, 0)) + 1


## True when the creature had allies in this fight and all of them are gone.
func is_last_of_side(creature: Creature) -> bool:
	if int(_losses.get(creature.faction, 0)) == 0:
		return false
	for other in order:
		if other != null and is_instance_valid(other) and other != creature \
				and other.is_alive and other.faction == creature.faction:
			return false
	return true


## Combat log line for every player in the fight.
func announce(text: String, except: Creature = null) -> void:
	for creature in order:
		if is_instance_valid(creature) and creature is PlayerCharacter and creature != except:
			creature.notify_combat(text, true)


func _begin_next_turn() -> void:
	if not active:
		return
	if _should_end_combat():
		end_combat()
		return

	var count := order.size()
	if count == 0:
		end_combat()
		return

	var next_index := turn_index
	var wrapped := false
	for _step in count:
		next_index = (next_index + 1) % count
		if next_index == 0 and turn_index >= 0 and not wrapped:
			round_number += 1
			wrapped = true
			_advance_round_timers()
		var creature := order[next_index]
		if creature != null and is_instance_valid(creature) and creature.is_alive:
			turn_index = next_index
			turn_serial += 1
			creature.begin_combat_turn()
			time_left = TURN_DURATION
			_publish_state()
			turn_started.emit(creature)
			if not (creature is PlayerCharacter) and not creature.master_controlled:
				_run_ai_turn(creature)
			return
	end_combat()


## Timed effects advance once per round in turn-based combat.
func _advance_round_timers() -> void:
	for creature in order:
		if creature == null or not is_instance_valid(creature) or not creature.is_alive:
			continue
		creature.tick_combat_round()
		creature.broadcast_status()
		if creature is PlayerCharacter:
			var player := creature as PlayerCharacter
			player.abilities.tick_combat_round()
			player.broadcast_ability_state()


func _should_end_combat() -> bool:
	var living: Array[Creature] = []
	for creature in order:
		if creature != null and is_instance_valid(creature) and creature.is_alive:
			living.append(creature)
	if living.size() < 2:
		return true
	for first in living.size():
		for second in range(first + 1, living.size()):
			if living[first].is_hostile_to(living[second]) or living[second].is_hostile_to(living[first]):
				return false
	return true


func _has_hostile_pair(creatures: Array[Creature]) -> bool:
	for first in creatures.size():
		for second in range(first + 1, creatures.size()):
			if creatures[first].is_hostile_to(creatures[second]) or creatures[second].is_hostile_to(creatures[first]):
				return true
	return false


func _connect_death(creature: Creature) -> void:
	if creature == null:
		return
	if not creature.died.is_connected(_on_creature_died):
		creature.died.connect(_on_creature_died)
	var on_left := _on_creature_left.bind(creature)
	if not creature.tree_exiting.is_connected(on_left):
		creature.tree_exiting.connect(on_left)


func _disconnect_death(creature: Creature) -> void:
	if creature != null and creature.tree_exiting.is_connected(_on_creature_left.bind(creature)):
		creature.tree_exiting.disconnect(_on_creature_left.bind(creature))
	if creature != null and creature.died.is_connected(_on_creature_died):
		creature.died.disconnect(_on_creature_died)


## A player disconnected or a creature was removed: take it out of the queue
## before the node is freed, and pass the turn on if it was theirs.
func _on_creature_left(creature: Creature) -> void:
	var index := order.find(creature)
	if index < 0:
		return
	var was_current := index == turn_index
	order.remove_at(index)
	if index <= turn_index:
		turn_index -= 1
	if _is_server_context() and active:
		_continue_after_leaving.call_deferred(was_current)


func _continue_after_leaving(was_current: bool) -> void:
	if not is_inside_tree() or not active:
		return
	if _should_end_combat():
		end_combat()
	elif was_current:
		_begin_next_turn()
	else:
		_publish_state()


## Bystanders such as villagers do not roll initiative unless someone attacks them;
## a training dummy never does.
func _takes_part(creature: Creature) -> bool:
	return creature.is_alive and not creature.practice_target and (creature.faction != Creature.Faction.NEUTRAL \
		or not creature.combat_enemies.is_empty())


## If the last hostile dies, finish the encounter immediately instead of
## waiting for the current player to press End Turn.
func _on_creature_died(creature: Creature) -> void:
	if not _is_server_context() or not active:
		return
	_count_loss(creature)
	if _death_check_pending:
		return
	_death_check_pending = true
	call_deferred("_check_end_after_death")


func _check_end_after_death() -> void:
	_death_check_pending = false
	if active and _is_server_context() and _should_end_combat():
		end_combat()


func _roll_initiative(creature: Creature) -> int:
	var first := randi_range(1, 20)
	if creature.has_initiative_advantage():
		first = maxi(first, randi_range(1, 20))
	return first + creature.initiative_bonus


func _sort_initiative(first: Dictionary, second: Dictionary) -> bool:
	if int(first["roll"]) != int(second["roll"]):
		return int(first["roll"]) > int(second["roll"])
	if int(first["creature"].initiative_bonus) != int(second["creature"].initiative_bonus):
		return int(first["creature"].initiative_bonus) > int(second["creature"].initiative_bonus)
	return int(first["index"]) < int(second["index"])


func _gather_participants(initiator: Creature) -> Array[Creature]:
	var participants: Array[Creature] = []
	for node in get_tree().get_nodes_in_group("creatures"):
		if not (node is Creature):
			continue
		var creature := node as Creature
		if not _takes_part(creature):
			continue
		if initiator._flat_distance_to(creature.global_position) <= START_RADIUS:
			participants.append(creature)
	return participants


func _scan_for_joiners() -> void:
	if not active:
		return
	var joined: Array[Creature] = []
	for node in get_tree().get_nodes_in_group("creatures"):
		if not (node is Creature):
			continue
		var creature := node as Creature
		if not _takes_part(creature) or creature.in_combat:
			continue
		for member in order:
			# Someone who got away is only drawn back in by an enemy, not by a
			# friend who is still fighting nearby.
			if member != null and is_instance_valid(member) and member.is_alive \
					and (not has_escaped(creature) or member.is_hostile_to(creature)) \
					and member._flat_distance_to(creature.global_position) <= JOIN_RADIUS:
				joined.append(creature)
				break
	if joined.is_empty():
		return
	for creature in joined:
		_escaped.erase(creature.get_instance_id())
		creature.enter_combat()
		order.append(creature)
		_connect_death(creature)
		_initiative_by_name[str(creature.name)] = _roll_initiative(creature)
	_publish_state()


# --- server: requests from clients -----------------------------------------

@rpc("any_peer", "reliable")
func request_attack(attacker_name: String, target_name: String) -> void:
	if not _is_server_context():
		return
	var attacker := _find_creature(attacker_name)
	var target := _find_creature(target_name)
	if attacker == null or target == null or not _validate_sender(attacker):
		return

	if target.practice_target and not attacker.in_combat:
		if attacker is PlayerCharacter:
			(attacker as PlayerCharacter).practice_attack(target)
		return

	if not active:
		var opener := attacker as PlayerCharacter
		var refusal := opener.opening_attack_problem(target, START_RADIUS) \
			if opener != null else ""
		if not refusal.is_empty():
			attacker.notify_combat(refusal, false)
			return
		if not start_combat(attacker, target):
			attacker.notify_combat("Не удалось начать бой.", false)
			return
		# A declared shot is made at once by an archer who wins the initiative.
		if opener == null or not opener.is_ranged_mode(opener.attack_mode_for(target)):
			return
		if current_creature() != attacker:
			attacker.notify_combat("Бой начался. Стреляйте в свой ход.", true)
			return

	var player := attacker as PlayerCharacter
	if player == null:
		return
	# Action Surge grants one attack without spending the normal action.
	var free_attack := player.abilities.has_extra_attack()
	if current_creature() != attacker or not attacker.is_alive:
		attacker.notify_combat("Сейчас не ваш ход.", false)
		return
	if target == attacker:
		attacker.notify_combat("Нельзя атаковать себя.", false)
		return
	if not target.is_alive:
		attacker.notify_combat("Цель уже мертва.", false)
		return
	if not player.can_attack_now():
		attacker.notify_combat("В этой форме нельзя атаковать.", false)
		return
	if not attacker.action_available and not free_attack:
		attacker.notify_combat("Действие уже потрачено.", false)
		return
	var problem := player.attack_problem(target)
	if not problem.is_empty():
		attacker.notify_combat(problem, false)
		return

	if not target.practice_target:
		attacker.add_combat_enemy(target)
	attacker.attacked_this_turn = true
	player.perform_attack(target, true)
	if not free_attack:
		attacker.spend_action()
	_publish_state()


@rpc("any_peer", "reliable")
func request_area_spell(
	attacker_name: String, ability_id: StringName, point: Vector3, slot_level: int = 0
) -> void:
	if not _is_server_context():
		return
	var attacker := _find_creature(attacker_name)
	if attacker == null or not (attacker is PlayerCharacter) or not _validate_sender(attacker):
		return
	var actor := attacker as PlayerCharacter
	if not active:
		attacker.notify_combat("Бой не идёт.", false)
		return
	if current_creature() != attacker or not attacker.is_alive:
		attacker.notify_combat("Сейчас не ваш ход.", false)
		return
	var ability := actor.abilities.find(ability_id)
	if ability == null or ability.spell_area_shape == SpellDefinition.AreaShape.NONE:
		return
	if ability.range_ft > 0 \
			and attacker._flat_distance_to(point) > float(ability.range_ft) * 0.2 + 1.0:
		attacker.notify_combat("Точка вне дистанции заклинания.", false)
		return

	match ability.action_cost:
		AbilityData.ActionCost.ACTION:
			if not attacker.action_available:
				attacker.notify_combat("Действие уже потрачено.", false)
				return
		AbilityData.ActionCost.BONUS:
			if not attacker.bonus_available:
				attacker.notify_combat("Бонусное действие уже потрачено.", false)
				return
		_:
			pass

	if not actor.combat_cast_area_spell(ability_id, point, slot_level):
		return
	attacker.attacked_this_turn = true

	match ability.action_cost:
		AbilityData.ActionCost.ACTION:
			attacker.spend_action()
		AbilityData.ActionCost.BONUS:
			attacker.spend_bonus()
		_:
			pass
	_publish_state()


@rpc("any_peer", "reliable")
func request_ability(
	attacker_name: String, ability_id: StringName, target_name: String, slot_level: int = 0
) -> void:
	if not _is_server_context():
		return
	var attacker := _find_creature(attacker_name)
	if attacker == null or not (attacker is PlayerCharacter) or not _validate_sender(attacker):
		return
	var actor := attacker as PlayerCharacter
	if not active:
		start_combat(attacker)
		return
	if current_creature() != attacker or not attacker.is_alive:
		attacker.notify_combat("Сейчас не ваш ход.", false)
		return

	# Spells live in the caster's AbilityComponent (adapters built at runtime),
	# not in the class-ability catalog, so resolve there first.
	var ability := actor.abilities.find(ability_id)
	if ability == null:
		ability = AbilityCatalog.find(ability_id)
	if ability == null:
		return
	var target: Creature = null
	if not target_name.is_empty():
		target = _find_creature(target_name)
	if ability.requires_target and target == null:
		attacker.notify_combat("Нужно выбрать цель.", false)
		return
	if target != null and target != attacker and not attacker.is_hostile_to(target) \
			and ability.effect_kind != AbilityData.EffectKind.DIVINE_SPARK \
			and ability.effect_kind != AbilityData.EffectKind.SPELL_ATTACK \
			and ability.effect_kind != AbilityData.EffectKind.AUTO_DAMAGE \
			and ability.effect_kind != AbilityData.EffectKind.SPELL_HEAL:
		attacker.notify_combat("Это не враждебная цель.", false)
		return
	if target != null and target != attacker and ability.range_ft > 0 \
			and attacker._flat_distance_to(target.global_position) > float(ability.range_ft) * 0.2:
		attacker.notify_combat("Цель вне дистанции способности.", false)
		return

	match ability.action_cost:
		AbilityData.ActionCost.ACTION:
			if not attacker.action_available:
				attacker.notify_combat("Действие уже потрачено.", false)
				return
		AbilityData.ActionCost.BONUS:
			if not attacker.bonus_available:
				attacker.notify_combat("Бонусное действие уже потрачено.", false)
				return
		_:
			pass

	if not actor.combat_use_ability(ability_id, target, slot_level):
		return
	if target != null and attacker.is_hostile_to(target):
		attacker.attacked_this_turn = true
	# Cunning Action is a bonus-action Dash; haste alone does not add distance.
	if ability.id == &"cunning_action":
		attacker.grant_dash()

	match ability.action_cost:
		AbilityData.ActionCost.ACTION:
			attacker.spend_action()
		AbilityData.ActionCost.BONUS:
			attacker.spend_bonus()
		_:
			pass
	_publish_state()


@rpc("any_peer", "reliable")
func request_item(attacker_name: String, uid: int, target_name: String) -> void:
	if not _is_server_context():
		return
	var attacker := _find_creature(attacker_name)
	if attacker == null or not (attacker is PlayerCharacter) or not _validate_sender(attacker):
		return
	var actor := attacker as PlayerCharacter
	if not active:
		return
	if current_creature() != attacker or not attacker.is_alive:
		attacker.notify_combat("Сейчас не ваш ход.", false)
		return

	var instance := actor.inventory.find_uid(uid)
	if instance == null:
		attacker.notify_combat("Предмет не найден.", false)
		return
	var definition := ItemDatabase.find(instance.def_id)
	if definition == null or definition.use == null:
		attacker.notify_combat("Этот предмет нельзя использовать.", false)
		return
	if not instance.identified:
		attacker.notify_combat("Сначала опознайте предмет.", false)
		return

	var use := definition.use
	var target: Creature = null
	if not target_name.is_empty():
		target = _find_creature(target_name)
	if use.target == ItemTypes.UseTarget.CREATURE and target == null:
		attacker.notify_combat("Нужно выбрать цель.", false)
		return
	if target != null and target != attacker and use.range_ft > 0 \
			and attacker._flat_distance_to(target.global_position) > float(use.range_ft) * 0.2:
		attacker.notify_combat("Цель вне дистанции предмета.", false)
		return

	match use.action:
		ItemTypes.UseAction.ACTION:
			if not attacker.action_available:
				attacker.notify_combat("Действие уже потрачено.", false)
				return
		ItemTypes.UseAction.BONUS:
			if not attacker.bonus_available:
				attacker.notify_combat("Бонусное действие уже потрачено.", false)
				return
		_:
			pass

	if not actor.use_item(uid, target):
		return

	match use.action:
		ItemTypes.UseAction.ACTION:
			attacker.spend_action()
		ItemTypes.UseAction.BONUS:
			attacker.spend_bonus()
		_:
			pass
	_publish_state()


## Dash: spend the action to move twice as far this turn.
@rpc("any_peer", "reliable")
func request_dash(attacker_name: String) -> void:
	if not _is_server_context() or not active:
		return
	var attacker := _find_creature(attacker_name)
	if attacker == null or not _validate_sender(attacker):
		return
	if current_creature() != attacker or not attacker.is_alive:
		attacker.notify_combat("Сейчас не ваш ход.", false)
		return
	if attacker.is_restrained() or attacker.is_incapacitated():
		attacker.notify_combat("Сейчас вы не можете бежать.", false)
		return
	if not attacker.action_available:
		attacker.notify_combat("Действие уже потрачено.", false)
		return
	attacker.spend_action()
	attacker.grant_dash()
	attacker.notify_combat("Рывок: можно пройти ещё столько же.", true)
	_publish_state()


@rpc("any_peer", "reliable")
func request_end_turn(attacker_name: String) -> void:
	if not _is_server_context():
		return
	var attacker := _find_creature(attacker_name)
	if attacker == null or not _validate_sender(attacker):
		return
	if current_creature() != attacker:
		return
	if shots.is_busy():
		var serial := turn_serial
		await shots.wait_until_settled()
		if not active or serial != turn_serial:
			return
	end_turn(attacker)


# --- AI ---------------------------------------------------------------------

func _run_ai_turn(creature: Creature) -> void:
	if not active or creature == null or current_creature() != creature:
		return
	# Guard against scheduling the same turn twice. Comparing the serial (not a
	# plain bool) means the next turn's AI is never blocked by the coroutine of
	# the turn that just ended.
	if _ai_turn_serial == turn_serial:
		return
	_ai_turn_serial = turn_serial
	var serial := turn_serial

	await get_tree().create_timer(AI_THINK_DELAY).timeout
	if not is_instance_valid(creature) or not _can_continue_ai(creature, serial):
		return
	await creature.take_combat_turn(self)
	await get_tree().create_timer(AI_AFTER_ACTION_DELAY).timeout
	if not is_instance_valid(creature) or not _can_continue_ai(creature, serial):
		return
	_ai_turn_serial = -1
	end_turn(creature)


## True while `creature` still owns the turn that started this AI task.
func _can_continue_ai(creature: Creature, serial: int) -> bool:
	if not active or serial != turn_serial or current_creature() != creature:
		if _ai_turn_serial == serial:
			_ai_turn_serial = -1
		return false
	if not creature.is_alive or creature.master_controlled:
		if _ai_turn_serial == serial:
			_ai_turn_serial = -1
		return false
	return true


## World master released a possessed creature during its turn: let AI finish it.
func resume_ai_for(creature: Creature) -> void:
	if not _is_server_context() or not active or creature == null:
		return
	if current_creature() != creature or creature.master_controlled:
		return
	_run_ai_turn(creature)


## Public state refresh for systems that change combat state outside this node
## (the world master's manual attack).
func refresh_state() -> void:
	_publish_state()


# --- state sync -------------------------------------------------------------

func queue_entries() -> Array[Dictionary]:
	return _order_entries


func current_entry() -> Dictionary:
	if turn_index < 0 or turn_index >= _order_entries.size():
		return {}
	return _order_entries[turn_index]


func is_local_turn(creature_name: String) -> bool:
	var entry := current_entry()
	return active and not entry.is_empty() and str(entry.get("name", "")) == creature_name


func state_payload() -> Dictionary:
	var current := current_creature()
	return {
		"active": active,
		"round": round_number,
		"index": turn_index,
		"turn_serial": turn_serial,
		"time": time_left,
		"order": _order_entries,
		"movement_left": current.movement_left if current != null else 0.0,
		"action": current.action_available if current != null else false,
		"bonus": current.bonus_available if current != null else false,
		"dash": current.dash_movement if current != null else 0.0,
		"fleeing": _fleeing_names(),
		"enemies": _enemy_map(),
	}


func _publish_state() -> void:
	_order_entries = _build_order_entries()
	state_changed.emit()
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		_sync_combat.rpc(state_payload())


func _build_order_entries() -> Array[Dictionary]:
	var entries: Array[Dictionary] = []
	for creature in order:
		if creature == null or not is_instance_valid(creature):
			continue
		entries.append({
			"name": str(creature.name),
			"display": creature.get_display_name(),
			"initiative": int(_initiative_by_name.get(str(creature.name), 0)),
			"alive": creature.is_alive,
			"side": "monster" if creature.faction == Creature.Faction.MONSTERS else "player",
		})
	return entries


func _fleeing_names() -> Array[String]:
	var names: Array[String] = []
	for creature in order:
		if creature != null and is_instance_valid(creature) and creature.fleeing:
			names.append(str(creature.name))
	return names


func _enemy_map() -> Dictionary:
	var map := {}
	for creature in order:
		if creature == null or not is_instance_valid(creature) or creature.combat_enemies.is_empty():
			continue
		var names: Array[String] = []
		for enemy in creature.combat_enemies:
			if enemy != null and is_instance_valid(enemy):
				names.append(str(enemy.name))
		map[str(creature.name)] = names
	return map


@rpc("authority", "call_local", "reliable")
func _sync_combat(payload: Dictionary) -> void:
	if _is_server_context():
		return
	active = bool(payload.get("active", false))
	round_number = int(payload.get("round", 0))
	turn_index = int(payload.get("index", -1))
	turn_serial = int(payload.get("turn_serial", 0))
	time_left = float(payload.get("time", 0.0))
	_order_entries.clear()
	var entries: Variant = payload.get("order", [])
	if entries is Array:
		for entry in entries:
			if entry is Dictionary:
				_order_entries.append(entry)
	_apply_client_enemies(payload.get("enemies", {}))
	_apply_client_turn_flags(payload)
	state_changed.emit()


func _apply_client_turn_flags(payload: Dictionary) -> void:
	var current_name := str(current_entry().get("name", ""))
	var participant_names := {}
	for entry in _order_entries:
		participant_names[str(entry.get("name", ""))] = true
	for node in get_tree().get_nodes_in_group("creatures"):
		if not (node is Creature):
			continue
		var creature := node as Creature
		if not active or not participant_names.has(str(creature.name)):
			creature.leave_combat()
			continue
		creature.in_combat = true
		creature.is_current_turn = str(creature.name) == current_name
		creature.fleeing = str(creature.name) in payload.get("fleeing", [])
		if creature.is_current_turn:
			var serial := int(payload.get("turn_serial", 0))
			if int(_last_turn_serial.get(str(creature.name), -1)) != serial:
				creature.movement_left = float(payload.get("movement_left", 0.0))
				creature.dash_movement = float(payload.get("dash", 0.0))
				_last_turn_serial[str(creature.name)] = serial
			# The owner tracks its own steps, so only a new Dash is added on top.
			var dash := float(payload.get("dash", 0.0))
			if dash > creature.dash_movement:
				creature.movement_left += dash - creature.dash_movement
				creature.dash_movement = dash
			creature.action_available = bool(payload.get("action", true))
			creature.bonus_available = bool(payload.get("bonus", true))
		else:
			creature.movement_left = 0.0
			creature.action_available = false
			creature.bonus_available = false


func _apply_client_enemies(data: Variant) -> void:
	for node in get_tree().get_nodes_in_group("creatures"):
		if node is Creature:
			(node as Creature).clear_combat_enemies()
	if not (data is Dictionary):
		return
	for attacker_name in data:
		var attacker := _find_creature(str(attacker_name))
		if attacker == null:
			continue
		for enemy_name in data[attacker_name]:
			var enemy := _find_creature(str(enemy_name))
			if enemy != null:
				attacker.add_combat_enemy(enemy)


# --- helpers ----------------------------------------------------------------

func _find_creature(creature_name: String) -> Creature:
	for node in get_tree().get_nodes_in_group("creatures"):
		if node is Creature and str(node.name) == creature_name:
			return node as Creature
	return null


func _validate_sender(creature: Creature) -> bool:
	var sender := multiplayer.get_remote_sender_id()
	if sender == 0:
		return true
	return sender == creature.get_multiplayer_authority()


func _is_server_context() -> bool:
	if not multiplayer.has_multiplayer_peer():
		return true
	return multiplayer.is_server()
