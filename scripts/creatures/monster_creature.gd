class_name MonsterCreature
extends Creature
## Data-driven SRD monster.
##
## The stat block is a `MonsterDefinition` resolved by id on every peer; this
## node applies it before entering the tree, so clients build the same creature.
## Combat movement uses the same direct seek/flee steering as the skeleton and
## summons: the arena is open, so a NavigationAgent3D would add cost without
## changing the result.
##
## Limits of the first pass: ranged attacks have no projectile visual, monster
## ammunition is not tracked, and traits that are not marked mechanical are
## description only.

const GRAVITY: float = 20.0
const SYNC_RATE: float = 15.0
const REMOTE_SMOOTHING: float = 12.0
const HOVER_HEIGHT: float = 1.6
const HOVER_RESPONSE: float = 4.0
const FLIGHT_ACCELERATION: float = 12.0
const PROJECTILE_SECONDS: float = 0.18

const KIND_COLORS := {
	&"undead": Color(0.82, 0.8, 0.7),
	&"humanoid": Color(0.72, 0.55, 0.4),
	&"beast": Color(0.55, 0.45, 0.3),
	&"monstrosity": Color(0.5, 0.35, 0.5),
	&"dragon": Color(0.7, 0.2, 0.2),
	&"fiend": Color(0.6, 0.15, 0.25),
	&"celestial": Color(0.9, 0.85, 0.5),
	&"fey": Color(0.45, 0.8, 0.55),
	&"giant": Color(0.6, 0.5, 0.35),
	&"elemental": Color(0.3, 0.6, 0.85),
	&"construct": Color(0.6, 0.6, 0.65),
	&"ooze": Color(0.4, 0.7, 0.3),
	&"plant": Color(0.35, 0.6, 0.3),
	&"aberration": Color(0.55, 0.3, 0.6),
	&"other": Color(0.7, 0.7, 0.7),
}

@export var definition_id: StringName = &""

var definition: MonsterDefinition = null
var _action_by_id: Dictionary = {}
var _ammo: Dictionary = {}
var _move_speed: float = 2.6
var _spawn_position: Vector3 = Vector3.ZERO
var _aggro_units: float = 6.0
var _rng := RandomNumberGenerator.new()

var _sync_timer: float = 0.0
var _vitals_timer: float = 0.0
var _remote_position: Vector3 = Vector3.ZERO
var _remote_yaw: float = 0.0
var _has_remote_target: bool = false
var _time_since_sync: float = 0.0

var _material: StandardMaterial3D

@onready var body: MeshInstance3D = $Body
@onready var name_label: Label3D = $NameLabel
@onready var health_label: Label3D = $HealthLabel
@onready var state_label: Label3D = $StateLabel


## Called by the spawner on every peer, before the node is added to the tree.
func setup_from_payload(data: Dictionary) -> void:
	definition_id = StringName(str(data.get("definition_id", "")))
	definition = MonsterCatalog.find(definition_id)
	_spawn_position = data.get("position", Vector3.ZERO)
	_apply_definition(str(data.get("display_name", "")))


func _apply_definition(name_override: String = "") -> void:
	if definition == null:
		push_error("MonsterCreature: unknown monster '%s'" % definition_id)
		display_name = "Неизвестное существо"
		nickname = display_name
		return

	display_name = name_override.strip_edges()
	if display_name.is_empty():
		display_name = definition.display_name
	nickname = display_name
	creature_kind = _kind_from_key(definition.creature_kind)
	faction = Faction.MONSTERS
	combat_target = true

	max_hp = maxi(1, definition.max_hp)
	armor_class = maxi(1, definition.armor_class)
	speed_ft = maxi(0, definition.speed_ft)
	innate_fly_speed_ft = maxi(0, definition.fly_speed_ft)
	level = maxi(1, definition.level)
	initiative_bonus = definition.initiative_bonus()
	saves = definition.saves.duplicate()
	_move_speed = maxf(1.0, float(maxi(speed_ft, innate_fly_speed_ft)) * 0.2)

	_action_by_id.clear()
	for action in definition.actions:
		if action != null:
			_action_by_id[action.id] = action
	_ammo.clear()
	for action in definition.actions:
		if action != null and action.ammunition_id != &"":
			_ammo[action.id] = action.ammunition_count

	var profile := AIProfile.get_profile(definition.ai_profile)
	var aggro_ft := definition.aggro_range_ft
	if aggro_ft <= 0:
		aggro_ft = int(profile.get("aggro_range_ft", 30))
	_aggro_units = float(aggro_ft) * 0.2


func _ready() -> void:
	if definition == null:
		definition = MonsterCatalog.find(definition_id)
		_apply_definition()
	super._ready()
	add_to_group("monsters")
	_rng.randomize()
	status_changed.connect(_on_status_changed)
	scale = Vector3.ONE * (definition.size_scale() if definition != null else 1.0)

	_material = StandardMaterial3D.new()
	var kind_key := StringName(str(definition.creature_kind)) if definition != null else &"other"
	_material.albedo_color = KIND_COLORS.get(kind_key, KIND_COLORS[&"other"])
	_material.roughness = 0.85
	if body != null:
		body.material_override = _material
	if name_label != null:
		name_label.text = display_name
	global_position = _spawn_position if _spawn_position != Vector3.ZERO else global_position
	_remote_position = global_position
	_update_labels()


# --- server AI --------------------------------------------------------------

func _physics_process(delta: float) -> void:
	if not _is_server_context() or not is_alive or in_combat:
		return
	if has_flight():
		_maintain_altitude(delta)
	else:
		_apply_gravity(delta)
	move_and_slide()
	_sync_tick(delta)

	var manager = get_combat_manager()
	if manager == null or manager.active or manager.is_calm(self):
		return
	var target := find_nearest_hostile(_aggro_units)
	if target != null:
		manager.start_combat(self, target)


## Regeneration happens before the creature's action, so a troll that was not
## burned or dissolved since its last turn heals first and then acts.
func begin_combat_turn() -> void:
	_regenerate()
	super.begin_combat_turn()
	last_damage_type = &""


func _regenerate() -> void:
	if definition == null or definition.regeneration_hp <= 0 or not is_alive:
		return
	if definition.regeneration_blockers.has(last_damage_type):
		return
	if current_hp >= max_hp:
		return
	heal(definition.regeneration_hp)
	_sync_vitals()
	_update_labels()


func take_combat_turn(_combat: Node) -> void:
	if not is_alive or not is_current_turn or is_incapacitated():
		return
	if definition == null:
		return

	var profile := AIProfile.get_profile(definition.ai_profile)
	if await _try_flee(_combat, profile):
		return
	# Inside a fight every opponent counts, a distant sniper too.
	var target := find_combat_target(INF)
	if target == null:
		await get_tree().process_frame
		return

	var behavior := int(profile.get("behavior", AIProfile.Behavior.MELEE))
	if _try_cast_spell(target):
		return
	if behavior == AIProfile.Behavior.RANGED:
		await _ranged_turn(target, profile)
		return
	await _melee_turn(target)


## Runs when scared by magic or when morale breaks. A cornered creature fights.
func _try_flee(combat: Node, profile: Dictionary) -> bool:
	var scared := is_frightened() or is_turned()
	if not scared and not FleeBehavior.wants_to_flee(
			self, combat, float(profile.get("flee_hp_ratio", 0.25)), _rng):
		fleeing = false
		return false
	if not FleeBehavior.has_way_out(self):
		fleeing = false
		return false
	if not fleeing:
		fleeing = true
		_update_labels()
		if combat != null:
			combat.announce("%s убегает!" % display_name)
	await FleeBehavior.run(self, _move_speed, _vertical_step)
	return true


## A caster monster uses the first spell that can reach the target; otherwise it
## falls back to its weapon. Area spells are not cast by monsters yet.
func _try_cast_spell(target: Creature) -> bool:
	if definition == null or definition.spells.is_empty():
		return false
	for spell_id in definition.spells:
		var spell := SpellCatalog.find(spell_id)
		if spell == null or spell.is_area():
			continue
		if spell.effect != SpellDefinition.Effect.ATTACK \
				and spell.effect != SpellDefinition.Effect.AUTO_DAMAGE \
				and spell.effect != SpellDefinition.Effect.SAVE_DAMAGE:
			continue
		if spell.range_ft > 0 \
				and _flat_distance(target.global_position) > float(spell.range_ft) * 0.2 + 0.2:
			continue
		if not spend_action():
			return false
		_cast_monster_spell(spell, target)
		return true
	return false


func _cast_monster_spell(spell: SpellDefinition, target: Creature) -> void:
	# Rod of Absorption cancels a single-target spell before its attack or save.
	if target.has_method("try_absorb_spell") \
			and bool(target.call("try_absorb_spell", spell.level, spell.is_area())):
		target.notify_combat(
			"%s: «%s» поглощено стержнем." % [display_name, spell.display_name],
			true
		)
		return
	var damage_type := spell.damage_type
	show_action(&"cast", target.global_position)
	_play_projectile(
		global_position + Vector3(0.0, 1.1, 0.0),
		target.global_position + Vector3(0.0, 1.0, 0.0),
		_projectile_color(damage_type)
	)
	match spell.effect:
		SpellDefinition.Effect.ATTACK:
			var natural := _rng.randi_range(1, 20)
			var total := natural + definition.spell_attack_bonus
			var ac := target.armor_class_against(false) \
				+ VisibilityService.cover_from(self, target)
			if natural == 1 or (natural != 20 and total < ac):
				target.notify_combat("%s: «%s» промахивается (%d против КД %d)." % [
					display_name, spell.display_name, total, ac,
				], false)
				return
			var critical := natural == 20 and not target.is_crit_immune()
			var damage := _roll_monster_spell_damage(spell, critical)
			damage = target.modify_incoming_damage(damage, damage_type)
			_apply_damage(target, damage, damage_type)
			target.notify_combat("%s: «%s» по «%s» — %d урона." % [
				display_name, spell.display_name, target.get_display_name(), damage,
			], false)
		SpellDefinition.Effect.AUTO_DAMAGE:
			var damage := _roll_monster_spell_damage(spell, false)
			damage = target.modify_incoming_damage(damage, damage_type)
			_apply_damage(target, damage, damage_type)
			target.notify_combat("%s: «%s» по «%s» — %d урона." % [
				display_name, spell.display_name, target.get_display_name(), damage,
			], false)
		SpellDefinition.Effect.SAVE_DAMAGE:
			var save := target.roll_saving_throw(
				spell.save_ability, definition.spell_save_dc, _rng, true
			)
			var saved := bool(save.get("success", false))
			var damage := _roll_monster_spell_damage(spell, false)
			if saved:
				damage = floori(damage * 0.5) if spell.half_on_save else 0
			damage = target.modify_incoming_damage(damage, damage_type)
			_apply_damage(target, damage, damage_type)
			target.notify_combat("%s: «%s» — спасбросок %d против КС %d, %s, %d урона." % [
				display_name, spell.display_name, int(save.get("total", 0)),
				definition.spell_save_dc, "успех" if saved else "провал", damage,
			], false)


func _roll_monster_spell_damage(spell: SpellDefinition, critical: bool) -> int:
	var rolls := spell.dice_count * (2 if critical else 1)
	var total := spell.flat_damage
	for _index in rolls:
		total += _rng.randi_range(1, maxi(1, spell.dice_faces))
	return maxi(1, total)


## Test/debug helper: casts a known spell without spending the AI action.
func cast_spell_on(spell_id: StringName, target: Creature) -> bool:
	var spell := SpellCatalog.find(spell_id)
	if spell == null or target == null or not target.is_alive:
		return false
	_cast_monster_spell(spell, target)
	return true


func _melee_turn(target: Creature) -> void:
	var reach := definition.primary_melee()
	if reach == null:
		return
	var stop := _reach_units(reach)
	await _move_into_range(target, stop)
	if not is_alive or not action_available:
		return
	if not in_melee_reach(target, stop):
		# Too far to strike this turn: a swordsman who carries a bow shoots.
		await _shoot(definition.primary_ranged(), target)
		return
	if not spend_action():
		return
	var sequence := definition.multiattack_action()
	_perform_action(sequence if sequence != null else reach, target)
	await _wait_for_shots()


## Spends the action on one shot when range, ammunition and cover allow it.
func _shoot(attack: MonsterAction, target: Creature) -> void:
	if attack == null or not _has_ammo(attack) \
			or shot_distance_to(target) > float(attack.range_long_ft) * 0.2 + 0.2 \
			or not VisibilityService.has_clear_shot(self, target):
		return
	if not spend_action():
		return
	_perform_action(attack, target)
	await _wait_for_shots()


## The turn goes on only after every projectile has landed.
func _wait_for_shots() -> void:
	var manager = get_combat_manager()
	if manager != null:
		await manager.shots.wait_until_settled()


func max_attack_range_units() -> float:
	var reach := 0.0
	if definition == null:
		return super.max_attack_range_units()
	for action in definition.actions:
		if action == null:
			continue
		if action.kind == MonsterAction.Kind.MELEE:
			reach = maxf(reach, _reach_units(action) + 0.2)
		elif action.kind == MonsterAction.Kind.RANGED and _has_ammo(action):
			reach = maxf(reach, float(action.range_long_ft) * 0.2 + 0.2)
	for spell_id in definition.spells:
		var spell := SpellCatalog.find(spell_id)
		if spell != null and not spell.is_area() and spell.effect in [
			SpellDefinition.Effect.ATTACK,
			SpellDefinition.Effect.AUTO_DAMAGE,
			SpellDefinition.Effect.SAVE_DAMAGE,
		]:
			reach = maxf(reach, float(spell.range_ft) * 0.2 + 0.2)
	return reach


func _ranged_turn(target: Creature, profile: Dictionary) -> void:
	var attack := definition.primary_ranged()
	if attack == null or not _has_ammo(attack):
		await _melee_turn(target)
		return
	var min_units := float(profile.get("min_range_ft", 15)) * 0.2
	var normal_units := float(attack.range_normal_ft) * 0.2
	var distance := _flat_distance(target.global_position)
	if distance < min_units:
		await _move_away_from(target.global_position)
		distance = _flat_distance(target.global_position)
	elif distance > normal_units * 0.9:
		await _move_into_range(target, normal_units * 0.9)
	if not VisibilityService.has_clear_shot(self, target):
		await _move_into_range(target, normal_units * 0.9, true)
	if not is_alive or not action_available:
		return
	await _shoot(attack, target)


func _perform_action(action: MonsterAction, target: Creature) -> void:
	if action == null or target == null or not target.is_alive:
		return
	if action.kind == MonsterAction.Kind.MULTIATTACK:
		for action_id in action.multiattack:
			var step: MonsterAction = _action_by_id.get(action_id, null)
			if step == null or not target.is_alive:
				continue
			_attack_with(step, target)
		return
	_attack_with(action, target)


func _attack_with(action: MonsterAction, target: Creature) -> void:
	if action == null or target == null or not target.is_alive:
		return
	if is_invisible() and invisible_break_on_attack:
		break_invisibility()

	var ranged := action.kind == MonsterAction.Kind.RANGED
	var distance := shot_distance_to(target)
	if ranged and distance > float(action.range_long_ft) * 0.2 + 0.2:
		return
	if ranged and action.ammunition_id != &"":
		var left := int(_ammo.get(action.id, 0))
		if left <= 0:
			return
		_ammo[action.id] = left - 1
	show_action(action.id, target.global_position)

	var natural := _rng.randi_range(1, 20)
	var advantage := target.is_restrained() or _has_pack_advantage(target)
	var disadvantage := is_poisoned() or target.has_attacker_disadvantage()
	if ranged and distance > float(action.range_normal_ft) * 0.2:
		disadvantage = true
	if advantage != disadvantage:
		var second := _rng.randi_range(1, 20)
		natural = maxi(natural, second) if advantage else mini(natural, second)

	var total := natural + action.attack_bonus
	var target_ac := target.armor_class_against(ranged) \
		+ (VisibilityService.cover_from(self, target) if ranged else 0)
	var hit := natural != 1 and (natural == 20 or total >= target_ac)
	var flight := _launch_shot(action, target, hit) if ranged else 0.0
	if not hit:
		_resolve_impact(flight, target, {"text": "%s промахивается: %d против КД %d." % [
			display_name, total, target_ac,
		]})
		return

	var critical := natural == 20 or target.is_paralyzed()
	if critical and target.is_crit_immune():
		critical = false
	var damage := action.damage_bonus + _roll_damage(action.damage_dice, critical)
	damage = target.modify_incoming_damage(damage, action.damage_type, ranged)
	var verb := "Критический удар" if critical else "Попадание"
	var text := "%s: %s по «%s»" % [display_name, verb, target.get_display_name()]
	text += " — %d урона." % damage if damage > 0 else "."
	_resolve_impact(flight, target, {"text": text, "damage": damage, "action": action})


## Damage waits for the projectile only inside this monster's own combat turn;
## CombatManager lands it before the turn can end.
func _resolve_impact(delay: float, target: Creature, impact: Dictionary) -> void:
	var manager = get_combat_manager()
	if delay > 0.0 and in_combat and is_current_turn and manager != null and manager.active:
		manager.shots.schedule(
			delay, _land_attack.bind(target.get_instance_id(), impact)
		)
	else:
		_land_attack(target.get_instance_id(), impact)


func _land_attack(target_id: int, impact: Dictionary) -> void:
	var target := instance_from_id(target_id) as Creature
	if target == null:
		return
	if impact.has("damage") and target.is_alive:
		var action := impact["action"] as MonsterAction
		_apply_damage(target, int(impact["damage"]), action.damage_type)
		if action.condition != &"":
			_apply_on_hit_condition(action, target)
	target.notify_combat(str(impact["text"]), false)


func _apply_on_hit_condition(action: MonsterAction, target: Creature) -> void:
	if action.save_ability != &"":
		var save := target.roll_saving_throw(action.save_ability, action.save_dc, _rng)
		if bool(save.get("success", false)):
			target.notify_combat(
				"«%s» сопротивляется эффекту «%s»." % [target.get_display_name(), action.name],
				false
			)
			return
	match action.condition:
		&"paralyzed":
			target.apply_paralyzed(action.condition_duration)
		&"restrained":
			target.apply_restrained(action.condition_duration)
		&"poisoned":
			target.apply_poisoned(action.condition_duration)
		&"stunned":
			target.apply_stunned(action.condition_duration)
		&"frightened":
			target.apply_frightened(action.condition_duration, global_position)
		&"charmed":
			target.apply_charmed(action.condition_duration, self)
		_:
			return
	target.notify_combat(
		"«%s» под эффектом «%s»." % [target.get_display_name(), action.name],
		false
	)


## An ally within 5 ft of the target. Distances are measured between centres, so
## this is the same 1.9 units a 5 ft melee attack reaches (see _reach_units).
func _has_pack_advantage(target: Creature) -> bool:
	if definition == null or not definition.has_trait(&"pack_tactics"):
		return false
	for node in get_tree().get_nodes_in_group("creatures"):
		if node == self or not (node is Creature):
			continue
		var ally := node as Creature
		if not ally.is_alive or ally.is_incapacitated():
			continue
		if not ally.is_hostile_to(target):
			continue
		if ally._flat_distance_to(target.global_position) <= 1.9:
			return true
	return false


func _roll_damage(dice: String, critical: bool) -> int:
	var parts := dice.split("d", false, 1)
	if parts.size() != 2:
		return 0
	var count := maxi(0, int(parts[0])) * (2 if critical else 1)
	var faces := maxi(1, int(parts[1]))
	var total := 0
	for _index in count:
		total += _rng.randi_range(1, faces)
	return total


func _apply_damage(target: Creature, amount: int, damage_type: StringName = &"") -> void:
	if target == null or amount <= 0:
		return
	target.note_damage_type(damage_type)
	if _has_peers(target):
		target.receive_damage.rpc(amount)
	else:
		target.receive_damage(amount)


func ammo_left(action_id: StringName) -> int:
	return int(_ammo.get(action_id, 0))


func _has_ammo(action: MonsterAction) -> bool:
	if action == null or action.ammunition_id == &"":
		return true
	return int(_ammo.get(action.id, 0)) > 0


# --- master control ---------------------------------------------------------

func master_attack(target: Creature) -> bool:
	if not is_alive or target == null or not target.is_alive or definition == null:
		return false
	if not action_available:
		return false
	var reach := definition.primary_melee()
	if reach == null:
		return false
	if not in_melee_reach(target, _reach_units(reach)):
		return false
	if not spend_action():
		return false
	var sequence := definition.multiattack_action()
	_perform_action(sequence if sequence != null else reach, target)
	return true


func master_teleport(position: Vector3) -> void:
	super.master_teleport(position)
	if multiplayer.has_multiplayer_peer() \
			and not (multiplayer.multiplayer_peer is OfflineMultiplayerPeer):
		_sync_state.rpc(global_position, rotation.y)


# --- damage, death ----------------------------------------------------------

func modify_incoming_damage(
	amount: int, damage_type: StringName = &"", _ranged: bool = false
) -> int:
	if definition == null:
		return maxi(0, amount)
	var damage := maxi(0, amount)
	if damage_type != &"" and definition.immunities.has(damage_type):
		return 0
	if damage_type != &"" and definition.resistances.has(damage_type):
		damage = floori(damage * 0.5)
	if damage_type != &"" and definition.vulnerabilities.has(damage_type):
		damage *= 2
	return damage


func has_status_immunity(condition: StringName) -> bool:
	if definition != null and definition.condition_immunities.has(condition):
		return true
	return super.has_status_immunity(condition)


func _on_vitals_changed() -> void:
	_update_labels()


func _on_alive_changed(alive: bool) -> void:
	if is_instance_valid(body):
		body.visible = alive
	if is_instance_valid(name_label):
		name_label.visible = alive
	if is_instance_valid(health_label):
		health_label.visible = alive
	if is_instance_valid(state_label):
		state_label.visible = alive
	if not alive:
		_stop_horizontal()
		velocity = Vector3.ZERO
	_update_labels()


func _on_death() -> void:
	_sync_vitals()


func _on_status_changed() -> void:
	if not is_instance_valid(body):
		return
	var shown := is_alive and not is_invisible()
	body.visible = shown
	name_label.visible = shown
	health_label.visible = shown
	state_label.visible = shown
	_update_labels()


# --- movement helpers -------------------------------------------------------

func _reach_units(action: MonsterAction) -> float:
	return maxf(1.6, float(action.reach_ft) * 0.2 + 0.9)


func _move_into_range(
	target: Creature, stop_distance: float, until_clear_shot: bool = false
) -> void:
	while movement_left > 0.05 and is_alive:
		if _flat_distance(target.global_position) <= stop_distance * 0.9 \
				and (not until_clear_shot or VisibilityService.has_clear_shot(self, target)):
			break
		var direction := target.global_position - global_position
		direction.y = 0.0
		if direction.length_squared() < 0.001:
			break
		direction = direction.normalized()
		velocity.x = direction.x * _move_speed
		velocity.z = direction.z * _move_speed
		_face_towards(target.global_position, get_physics_process_delta_time())
		var before := global_position
		_vertical_step(get_physics_process_delta_time())
		move_and_slide()
		var moved := _flat_distance(before)
		spend_movement(moved)
		_sync_tick(get_physics_process_delta_time())
		if moved < 0.001:
			break
		await get_tree().physics_frame
	_stop_horizontal()


func _move_away_from(point: Vector3) -> void:
	while movement_left > 0.05 and is_alive:
		var away := global_position - point
		away.y = 0.0
		if away.length_squared() < 0.01:
			away = -global_transform.basis.z
		away = away.normalized()
		velocity.x = away.x * _move_speed
		velocity.z = away.z * _move_speed
		_face_towards(global_position + away, get_physics_process_delta_time())
		var before := global_position
		_vertical_step(get_physics_process_delta_time())
		move_and_slide()
		var moved := _flat_distance(before)
		spend_movement(moved)
		_sync_tick(get_physics_process_delta_time())
		if moved < 0.001:
			break
		await get_tree().physics_frame
	_stop_horizontal()


func _face_towards(point: Vector3, delta: float) -> void:
	var direction := point - global_position
	direction.y = 0.0
	if direction.length_squared() < 0.0001:
		return
	var target_yaw := atan2(-direction.x, -direction.z)
	rotation.y = lerp_angle(rotation.y, target_yaw, minf(1.0, 10.0 * delta))


func _stop_horizontal() -> void:
	velocity.x = 0.0
	velocity.z = 0.0


func _apply_gravity(delta: float) -> void:
	if not is_on_floor():
		velocity.y -= GRAVITY * delta
	else:
		velocity.y = 0.0


func _vertical_step(delta: float) -> void:
	if has_flight():
		_maintain_altitude(delta)
	else:
		_apply_gravity(delta)


## Keeps a flyer HOVER_HEIGHT above the world geometry. The server raycasts
## down so crates and raised ground work without extra data.
func _maintain_altitude(delta: float) -> void:
	var target := _ground_height() + HOVER_HEIGHT
	var desired := clampf(
		(target - global_position.y) * HOVER_RESPONSE,
		-_move_speed * 0.8,
		_move_speed * 0.8
	)
	velocity.y = move_toward(velocity.y, desired, FLIGHT_ACCELERATION * delta)


func _ground_height() -> float:
	var space := get_world_3d().direct_space_state
	if space == null:
		return _spawn_position.y
	var query := PhysicsRayQueryParameters3D.create(
		global_position + Vector3.UP * 0.1,
		global_position + Vector3.DOWN * 100.0
	)
	query.collision_mask = 1
	query.exclude = [get_rid()]
	var hit := space.intersect_ray(query)
	if hit.is_empty():
		return _spawn_position.y
	var point: Vector3 = hit.get("position", global_position)
	return WaterVolume.ground_or_surface(self, point.y)


func _flat_distance(point: Vector3) -> float:
	return Vector2(global_position.x, global_position.z).distance_to(Vector2(point.x, point.z))


func get_respawn_position() -> Vector3:
	return _spawn_position


## Server-only: restores hit points from a session snapshot.
func restore_hp(value: int) -> void:
	current_hp = clampi(value, 1, max_hp)
	health_changed.emit(current_hp, max_hp)
	_update_labels()
	_sync_vitals()


# --- ranged visuals ---------------------------------------------------------

## Shows the projectile on every peer; returns the seconds until it arrives.
func _launch_shot(action: MonsterAction, target: Creature, hit: bool) -> float:
	var shot := ArrowProjectile.plan(self, target, hit)
	var kind := ArrowProjectile.kind_for(String(action.ammunition_id), String(action.id))
	_spawn_shot.rpc(
		shot["from"], shot["to"], target.global_position, float(shot["seconds"]), kind, not hit
	)
	return float(shot["impact"])


@rpc("authority", "call_local", "reliable")
func _spawn_shot(
	from: Vector3, to: Vector3, aim: Vector3, seconds: float, kind: StringName, missed: bool
) -> void:
	var toward := aim - global_position
	if Vector2(toward.x, toward.z).length_squared() > 0.0001:
		rotation.y = atan2(-toward.x, -toward.z)
		_remote_yaw = rotation.y
	var scene := get_tree().current_scene
	if scene != null:
		ArrowProjectile.launch(scene, from, to, seconds, kind, missed)


func _play_projectile(from: Vector3, to: Vector3, color: Color) -> void:
	if _has_peers(self):
		_spawn_projectile.rpc(from, to, color)
	else:
		_spawn_projectile(from, to, color)


@rpc("authority", "call_local", "unreliable")
func _spawn_projectile(from: Vector3, to: Vector3, color: Color) -> void:
	var scene := get_tree().current_scene
	if scene == null:
		return
	var mesh := MeshInstance3D.new()
	var sphere := SphereMesh.new()
	sphere.radius = 0.1
	sphere.height = 0.2
	mesh.mesh = sphere
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.emission_enabled = true
	material.emission = color
	material.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mesh.material_override = material
	scene.add_child(mesh)
	mesh.global_position = from
	var tween := mesh.create_tween()
	tween.tween_property(mesh, "global_position", to, PROJECTILE_SECONDS)
	tween.tween_callback(mesh.queue_free)


func _projectile_color(damage_type: StringName) -> Color:
	match damage_type:
		&"fire":
			return Color(1.0, 0.45, 0.1)
		&"cold":
			return Color(0.55, 0.85, 1.0)
		&"lightning":
			return Color(0.9, 0.9, 0.4)
		&"acid":
			return Color(0.5, 0.9, 0.3)
		&"necrotic":
			return Color(0.55, 0.25, 0.7)
		&"poison":
			return Color(0.4, 0.9, 0.3)
		&"radiant":
			return Color(1.0, 0.95, 0.7)
		_:
			return Color(0.85, 0.85, 0.85)


# --- multiplayer sync -------------------------------------------------------

func _sync_tick(delta: float) -> void:
	_sync_timer += delta
	_vitals_timer += delta
	if _vitals_timer >= 2.0:
		_vitals_timer = 0.0
		_sync_vitals()
	if _sync_timer < 1.0 / SYNC_RATE:
		return
	_sync_timer = 0.0
	if _has_peers(self):
		_sync_state.rpc(global_position, rotation.y)


@rpc("authority", "call_local", "unreliable_ordered", 1)
func _sync_state(new_position: Vector3, yaw: float) -> void:
	if _is_server_context():
		return
	_remote_position = new_position
	_remote_yaw = yaw
	_has_remote_target = true
	_time_since_sync = 0.0


@rpc("authority", "call_local", "reliable")
func _vitals_sync(hp: int) -> void:
	if _is_server_context():
		return
	current_hp = clampi(hp, 0, max_hp)
	health_changed.emit(current_hp, max_hp)
	_update_labels()


func _sync_vitals() -> void:
	if not _is_server_context():
		return
	if _has_peers(self):
		_vitals_sync.rpc(current_hp)


func _remote_tick(delta: float) -> void:
	if not _has_remote_target:
		return
	_time_since_sync += delta
	var predicted := _remote_position
	if not has_flight():
		predicted.y = global_position.y
	var weight := minf(1.0, REMOTE_SMOOTHING * delta)
	global_position = global_position.lerp(predicted, weight)
	rotation.y = lerp_angle(rotation.y, _remote_yaw, weight)


func _process(delta: float) -> void:
	super._process(delta)
	if _is_server_context():
		return
	_remote_tick(delta)


# --- helpers ----------------------------------------------------------------

func _kind_from_key(key: StringName) -> int:
	for kind in Creature.KIND_KEYS:
		if Creature.KIND_KEYS[kind] == key:
			return kind
	return Creature.Kind.OTHER


func _has_peers(node: Node) -> bool:
	return node.multiplayer.has_multiplayer_peer() \
		and not node.multiplayer.get_peers().is_empty()


func _update_labels() -> void:
	if not is_instance_valid(health_label):
		return
	health_label.text = vitals_line()
	if not is_alive:
		state_label.text = "ПОВЕРЖЕН"
	elif is_paralyzed():
		state_label.text = "ПАРАЛИЗОВАН %.0f" % paralyzed_time
	elif is_restrained():
		state_label.text = "СВЯЗАН %.0f" % restrained_time
	elif is_poisoned():
		state_label.text = "ОТРАВЛЕН %.0f" % poisoned_time
	elif is_frightened():
		state_label.text = "ИСПУГАН %.0f" % frightened_time
	elif is_fleeing():
		state_label.text = "УБЕГАЕТ"
	else:
		state_label.text = ""
