class_name ItemEffectResolver
extends RefCounted
## Server-only application of structured ItemUseProfile effects.
##
## Effects are plain dictionaries so JSON and .tres carry the same shape:
##   {"type": "heal", "dice": "2d4", "bonus": 2}
##   {"type": "damage", "dice": "1d4", "bonus": 0, "damage_type": "fire"}
##   {"type": "condition", "condition": "frightened", "duration": 6.0}
##   {"type": "flight", "duration": 3600.0, "speed_ft": 30}
##   {"type": "resistance", "damage_type": "fire", "duration": 3600.0}
##   {"type": "status_immunity", "condition": "restrained", "duration": 28800.0}
##   {"type": "weapon_bonus", "attack": 3, "damage": 3, "duration": 60.0}
##   {"type": "jump", "multiplier": 3.0, "duration": 60.0}
##   {"type": "climb", "equal_speed": true, "duration": 3600.0}
##   {"type": "water_breathing", "duration": 86400.0}
##   {"type": "clear_condition", "condition": "poisoned"}
##   {"type": "spell", "spell": "fear"}
##
## `apply_to` is optional. Default is the selected target; `"self"` applies the
## effect to the user even when the item was used on another creature. Random
## tables use it for rows such as "you are stunned".
##
## `condition` effects accept an optional `save_dc`/`save_ability` and a
## `source` of `"target"` for charms such as Philter of Love.

const KNOWN_EFFECTS := [
	&"heal", &"damage", &"condition", &"flight",
	&"temp_hp", &"invulnerability", &"haste", &"strength_override",
	&"transform", &"resistance", &"status_immunity", &"weapon_bonus",
	&"jump", &"climb", &"water_breathing", &"clear_condition",
]


static func apply_effects(
	item_name: String,
	effects: Array,
	user: Creature,
	target: Creature,
	rng: RandomNumberGenerator
) -> Dictionary:
	if user == null or rng == null:
		return {"ok": false, "text": "Предмет не сработал."}

	var notes := PackedStringArray()
	var healed := 0
	var damage := 0
	var recognised := false

	var expanded := _expand_spells(effects)
	for raw in expanded:
		if not (raw is Dictionary):
			continue
		var effect: Dictionary = raw
		var kind := StringName(str(effect.get("type", "")))
		if kind not in KNOWN_EFFECTS:
			continue
		recognised = true

		# `apply_to: self` lets a random table hit the user even when the item
		# was aimed at another creature. Everything else keeps old behaviour:
		# no target means "no target", except heal which falls back to the user.
		var applies_to_self := str(effect.get("apply_to", "")) == "self"
		var subject := user if applies_to_self else target

		match kind:
			&"heal":
				var recipient := subject if subject != null else user
				var amount := _roll(effect, rng)
				var actual := _apply_heal(recipient, amount)
				healed += actual
				notes.append("восстановлено %d HP" % actual)
			&"damage":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для урона."}
				if user.is_invisible() and user.invisible_break_on_attack:
					user.break_invisibility()
				var amount := maxi(1, _roll(effect, rng))
				var damage_type := StringName(str(effect.get("damage_type", "")))
				var final_amount := subject.modify_incoming_damage(amount, damage_type)
				_apply_damage(subject, final_amount)
				damage += final_amount
				notes.append("%d урона" % final_amount)
			&"condition":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для эффекта."}
				var condition := StringName(str(effect.get("condition", "")))
				var duration := maxf(0.0, float(effect.get("duration", 6.0)))
				var save_dc := int(effect.get("save_dc", 0))
				if save_dc > 0:
					var save_ability := StringName(str(effect.get("save_ability", "wisdom")))
					var save_natural := rng.randi_range(1, 20)
					var save_total := save_natural + subject.get_save_bonus(save_ability)
					if save_natural == 20 or (save_natural != 1 and save_total >= save_dc):
						notes.append("цель сопротивлялась эффекту")
						continue
				match condition:
					&"frightened":
						subject.apply_frightened(duration, user.global_position)
						notes.append("испуг на %.0f с" % duration)
					&"turned":
						subject.apply_turned(duration, user.global_position)
						notes.append("изгнание на %.0f с" % duration)
					&"invisible":
						var break_on_attack := bool(effect.get("break_on_attack", false))
						var break_on_damage := bool(effect.get("break_on_damage", false))
						subject.apply_invisible(duration, break_on_attack, break_on_damage)
						notes.append("невидимость на %.0f с" % duration)
					&"charmed":
						var charm_source := user
						if str(effect.get("source", "")) == "target" and target != null:
							charm_source = target
						subject.apply_charmed(duration, charm_source)
						notes.append("очарование на %.0f с" % duration)
					&"poisoned":
						subject.apply_poisoned(duration)
						notes.append("отравление на %.0f с" % duration)
					&"restrained":
						subject.apply_restrained(duration)
						notes.append("опутанность на %.0f с" % duration)
					&"paralyzed":
						subject.apply_paralyzed(duration)
						notes.append("паралич на %.0f с" % duration)
					&"stunned":
						subject.apply_stunned(duration)
						notes.append("оглушение на %.0f с" % duration)
					_:
						notes.append("неизвестный эффект")
			&"flight":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для полёта."}
				var flight_duration := maxf(0.0, float(effect.get("duration", 3600.0)))
				var flight_speed := int(effect.get("speed_ft", subject.speed_ft))
				subject.apply_flight(flight_duration, flight_speed)
				notes.append("полёт на %.0f с" % flight_duration)
			&"temp_hp":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для временных HP."}
				var hp_amount := maxi(0, int(effect.get("amount", 0)))
				var hp_duration := maxf(0.0, float(effect.get("duration", 3600.0)))
				subject.apply_temp_hp(hp_amount, hp_duration)
				notes.append("%d временных HP" % hp_amount)
			&"invulnerability":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для неуязвимости."}
				var invuln_duration := maxf(0.0, float(effect.get("duration", 60.0)))
				subject.apply_invulnerability(invuln_duration)
				notes.append("неуязвимость на %.0f с" % invuln_duration)
			&"haste":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для ускорения."}
				var haste_duration := maxf(0.0, float(effect.get("duration", 60.0)))
				subject.apply_haste(haste_duration)
				notes.append("ускорение на %.0f с" % haste_duration)
			&"strength_override":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для зелья силы."}
				var strength_value := maxi(0, int(effect.get("value", 0)))
				var strength_duration := maxf(0.0, float(effect.get("duration", 3600.0)))
				subject.apply_strength_override(strength_value, strength_duration)
				notes.append("Сила %d на %.0f с" % [strength_value, strength_duration])
			&"resistance":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для сопротивления."}
				var resistance_type := StringName(str(effect.get("damage_type", "")))
				if resistance_type == &"":
					return {"ok": false, "text": "Не указан тип урона."}
				var resistance_duration := maxf(0.0, float(effect.get("duration", 3600.0)))
				subject.apply_resistance(resistance_type, resistance_duration)
				notes.append("сопротивление %s на %.0f с" % [
					resistance_type, resistance_duration,
				])
			&"status_immunity":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для иммунитета."}
				var immunity_condition := StringName(str(effect.get("condition", "")))
				if immunity_condition == &"":
					return {"ok": false, "text": "Не указано состояние."}
				var immunity_duration := maxf(0.0, float(effect.get("duration", 3600.0)))
				subject.apply_status_immunity(immunity_condition, immunity_duration)
				notes.append("иммунитет к %s на %.0f с" % [
					immunity_condition, immunity_duration,
				])
			&"weapon_bonus":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для бонуса оружию."}
				var weapon_attack := int(effect.get("attack", 0))
				var weapon_damage := int(effect.get("damage", 0))
				var weapon_duration := maxf(0.0, float(effect.get("duration", 60.0)))
				subject.apply_weapon_bonus(weapon_attack, weapon_damage, weapon_duration)
				notes.append("оружие %+d/%+d на %.0f с" % [
					weapon_attack, weapon_damage, weapon_duration,
				])
			&"jump":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для прыжка."}
				var jump_value := maxf(1.0, float(effect.get("multiplier", 3.0)))
				var jump_duration := maxf(0.0, float(effect.get("duration", 60.0)))
				subject.apply_jump_boost(jump_value, jump_duration)
				notes.append("прыжок x%.1f на %.0f с" % [jump_value, jump_duration])
			&"climb":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для лазания."}
				var climb_value := int(effect.get("speed_ft", 0))
				if bool(effect.get("equal_speed", false)) or climb_value <= 0:
					climb_value = subject.speed_ft
				var climb_duration := maxf(0.0, float(effect.get("duration", 3600.0)))
				subject.apply_climb_speed(climb_value, climb_duration)
				notes.append("лазание %d фт на %.0f с" % [climb_value, climb_duration])
			&"water_breathing":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для дыхания под водой."}
				var breath_duration := maxf(0.0, float(effect.get("duration", 86400.0)))
				subject.apply_water_breathing(breath_duration)
				notes.append("дыхание под водой на %.0f с" % breath_duration)
			&"clear_condition":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для снятия состояния."}
				var cleared := StringName(str(effect.get("condition", "")))
				match cleared:
					&"poisoned":
						subject.clear_poisoned()
					&"restrained":
						subject.clear_restrained()
					&"paralyzed":
						subject.clear_paralyzed()
					&"stunned":
						subject.clear_stunned()
					&"invisible":
						subject.clear_invisibility()
					&"flight":
						subject.clear_flight()
					&"temp_hp":
						subject.clear_temp_hp()
					&"invulnerability":
						subject.clear_invulnerability()
					&"haste":
						subject.clear_haste()
					_:
						notes.append("неизвестное состояние")
						continue
				notes.append("снято состояние %s" % cleared)
			&"transform":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для превращения."}
				var transform_id := StringName(str(effect.get("transform", "")))
				var profile := TransformationCatalog.find(transform_id)
				if profile == null:
					return {"ok": false, "text": "Неизвестное превращение."}
				var save_dc := int(effect.get("save_dc", 0))
				if save_dc > 0 and subject != user and subject.is_hostile_to(user):
					var save_ability := StringName(str(effect.get("save_ability", "wisdom")))
					var save_natural := rng.randi_range(1, 20)
					var save_total := save_natural + subject.get_save_bonus(save_ability)
					if save_natural == 20 or (save_natural != 1 and save_total >= save_dc):
						notes.append("цель сопротивлялась превращению")
						continue
				var transform_duration := maxf(0.0, float(effect.get("duration", 0.0)))
				var beast_id := StringName(str(effect.get("beast", "")))
				var transform_result := TransformationService.apply(
					subject, profile, transform_duration, beast_id
				)
				if not bool(transform_result.get("ok", false)):
					return transform_result
				notes.append("превращение «%s» на %.0f с" % [
					profile.display_name,
					float(transform_result.get("duration", 0.0)),
				])

	if not recognised:
		return {"ok": false, "text": "У предмета нет эффекта."}
	if notes.is_empty():
		notes.append("без видимого результата")
	return {
		"ok": true,
		"text": "«%s»: %s." % [item_name, ", ".join(notes)],
		"healed": healed,
		"damage": damage,
	}


static func _expand_spells(effects: Array) -> Array:
	var out: Array = []
	for raw in effects:
		if not (raw is Dictionary):
			continue
		var effect: Dictionary = raw
		if StringName(str(effect.get("type", ""))) != &"spell":
			out.append(effect)
			continue
		var spell_id := StringName(str(effect.get("spell", "")))
		for sub in SpellEffectCatalog.effects_for(spell_id):
			var merged: Dictionary = sub
			for key in effect:
				if key == "type" or key == "spell":
					continue
				merged[key] = effect[key]
			out.append(merged)
	return out


static func _roll(effect: Dictionary, rng: RandomNumberGenerator) -> int:
	var total := maxi(0, int(effect.get("bonus", 0)))
	var dice := str(effect.get("dice", ""))
	var parts := dice.split("d", false, 1)
	if parts.size() != 2:
		return total
	var count := maxi(0, int(parts[0]))
	var faces := maxi(1, int(parts[1]))
	for _index in count:
		total += rng.randi_range(1, faces)
	return total


static func _apply_heal(target: Creature, amount: int) -> int:
	if target == null or amount <= 0 or not target.is_alive:
		return 0
	var actual := mini(amount, maxi(0, target.max_hp - target.current_hp))
	if actual <= 0:
		return 0
	if _has_peers(target):
		target.receive_heal.rpc(actual)
	else:
		target.heal(actual)
	return actual


static func _apply_damage(target: Creature, amount: int) -> void:
	if target == null or amount <= 0 or not target.is_alive:
		return
	if _has_peers(target):
		target.receive_damage.rpc(amount)
	else:
		target.receive_damage(amount)


static func _has_peers(node: Node) -> bool:
	return node.multiplayer.has_multiplayer_peer() \
		and not node.multiplayer.get_peers().is_empty()
