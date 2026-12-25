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
##   {"type": "detect_enemy", "range_ft": 60}
##   {"type": "detect_magic", "range_ft": 60}
##   {"type": "detect_secret", "range_ft": 60}
##   {"type": "create_water", "size": [3.0, 2.0, 3.0]}
##   {"type": "immovable_rod"}
##   {"type": "nourish", "days": 1}
##   {"type": "x_ray_vision", "duration": 60.0, "range_ft": 30}
##   {"type": "reveal_invisible", "duration": 3600.0, "range_ft": 30}
##   {"type": "clairvoyance", "duration": 600.0, "bonus_ft": 60}
##   {"type": "animated_shield", "duration": 60.0}
##   {"type": "clear_condition", "condition": "poisoned"}
##   {"type": "telekinesis", "distance_ft": 30, "save_dc": 15}
##   {"type": "destroy", "save_dc": 20, "disadvantage_vs": ["fiend"]}
##   {"type": "shelter"}
##   {"type": "annihilation_sphere"}
##   {"type": "spell_storing"}
##   {"type": "absorb_to_slot", "max_slot_level": 5, "energy_per_level": 2}
##   {"type": "etherealness", "duration": 600.0}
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
	&"jump", &"climb", &"water_breathing", &"detect_enemy",
	&"detect_magic", &"detect_secret", &"create_water", &"immovable_rod",
	&"nourish", &"x_ray_vision", &"reveal_invisible", &"clairvoyance",
	&"animated_shield", &"clear_condition", &"telekinesis", &"destroy",
	&"shelter", &"annihilation_sphere", &"spell_storing",
	&"absorb_to_slot", &"etherealness",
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
				_apply_damage(subject, final_amount, damage_type)
				damage += final_amount
				notes.append("%d урона" % final_amount)
			&"condition":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для эффекта."}
				var condition := StringName(str(effect.get("condition", "")))
				var duration := maxf(0.0, float(effect.get("duration", 6.0)))
				var required_kind := StringName(str(effect.get("requires_kind", "")))
				if required_kind != &"" and subject.kind_key() != required_kind:
					return {"ok": false, "text": "Цель не подходит."}
				var save_dc := int(effect.get("save_dc", 0))
				if save_dc > 0:
					var save_ability := StringName(str(effect.get("save_ability", "wisdom")))
					var is_spell := bool(effect.get("_from_spell", false))
					var saved := subject.roll_saving_throw(save_ability, save_dc, rng, is_spell)
					if bool(saved.get("success", false)):
						if bool(saved.get("turned", false)):
							notes.append("заклинание отражено")
						elif bool(saved.get("evaded", false)):
							notes.append("уклонение")
						else:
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
			&"detect_enemy":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для поиска врагов."}
				var enemy_range := maxf(0.0, float(effect.get("range_ft", 60.0))) * 0.2
				var nearest := subject.find_nearest_hostile(enemy_range, true)
				if nearest == null:
					notes.append("врагов в радиусе нет")
				else:
					var enemy_distance := _flat_distance(subject, nearest)
					notes.append("ближайший враг «%s» в %d фт" % [
						nearest.get_display_name(),
						roundi(enemy_distance / 0.2),
					])
			&"detect_magic":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для поиска магии."}
				var magic_range := maxf(0.0, float(effect.get("range_ft", 60.0))) * 0.2
				var sources := _magic_sources(subject, magic_range)
				if sources.is_empty():
					notes.append("магических источников рядом нет")
				else:
					notes.append("магических источников: %d, ближайший — «%s»" % [
						sources.size(),
						str(sources[0].get("name", "?")),
					])
			&"detect_secret":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для поиска тайников."}
				var secret_range := maxf(0.0, float(effect.get("range_ft", 60.0))) * 0.2
				var secrets := PackedStringArray()
				for node in subject.get_tree().get_nodes_in_group("secret_objects"):
					var secret := node as Node3D
					if secret == null or bool(secret.get("revealed")):
						continue
					if _flat_distance(subject, secret) > secret_range:
						continue
					if secret.has_method("reveal"):
						secret.call("reveal")
					secrets.append(str(secret.get("display_name")))
				if secrets.is_empty():
					notes.append("скрытых объектов рядом нет")
				else:
					notes.append("раскрыто тайников: %d — %s" % [
						secrets.size(), ", ".join(secrets),
					])
			&"create_water":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для воды."}
				var world := _method_owner(subject, &"spawn_water_volume")
				if world == null:
					return {"ok": false, "text": "Вода недоступна в этой сцене."}
				var water_size := _size_vector(effect.get("size", [3.0, 2.0, 3.0]))
				var water_center := subject.global_position \
					+ _flat_forward(subject) * maxf(0.5, float(effect.get("distance", 2.5)))
				water_center.y = water_size.y * 0.5
				world.call("spawn_water_volume", water_center, water_size)
				notes.append("вода разлита")
			&"immovable_rod":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для стержня."}
				var rod_world := _method_owner(subject, &"toggle_immovable_rod")
				if rod_world == null:
					return {"ok": false, "text": "Стержень недоступен в этой сцене."}
				var anchor := subject.global_position + _flat_forward(subject) * 1.5
				anchor.y = subject.global_position.y + 0.5
				var toggled: Dictionary = rod_world.call(
					"toggle_immovable_rod", str(subject.name), anchor
				)
				if not bool(toggled.get("ok", false)):
					return toggled
				notes.append(str(toggled.get("text", "стержень закреплён")))
			&"nourish":
				if subject == null or not subject.has_method("add_food_days"):
					return {"ok": false, "text": "Это существо не нуждается в еде."}
				var food := maxi(1, int(effect.get("days", 1)))
				subject.call("add_food_days", food)
				notes.append("еды в запасе +%d дн." % food)
			&"x_ray_vision":
				if subject == null or not subject.has_method("apply_x_ray_vision"):
					return {"ok": false, "text": "Это существо не может видеть сквозь стены."}
				var xray_duration := maxf(0.0, float(effect.get("duration", 60.0)))
				var xray_range := maxi(0, int(effect.get("range_ft", 30)))
				subject.call("apply_x_ray_vision", xray_duration, xray_range)
				notes.append("рентгеновское зрение %d фт на %.0f с" % [
					xray_range, xray_duration,
				])
			&"reveal_invisible":
				if subject == null or not subject.has_method("apply_reveal_invisible"):
					return {"ok": false, "text": "Это существо не может проявить невидимое."}
				var reveal_duration := maxf(0.0, float(effect.get("duration", 3600.0)))
				var reveal_range := maxi(1, int(effect.get("range_ft", 30)))
				subject.call("apply_reveal_invisible", reveal_duration, reveal_range)
				notes.append("невидимые видны в %d фт на %.0f с" % [
					reveal_range, reveal_duration,
				])
			&"clairvoyance":
				if subject == null or not subject.has_method("apply_far_sight"):
					return {"ok": false, "text": "Это существо не может получить ясновидение."}
				var sight_duration := maxf(0.0, float(effect.get("duration", 600.0)))
				var sight_bonus := maxi(0, int(effect.get("bonus_ft", 60)))
				subject.call("apply_far_sight", sight_duration, sight_bonus)
				notes.append("обзор +%d фт на %.0f с" % [sight_bonus, sight_duration])
			&"animated_shield":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для щита."}
				var shield_duration := maxf(0.0, float(effect.get("duration", 60.0)))
				if not subject.has_method("animate_shield"):
					return {"ok": false, "text": "Это существо не может анимировать щит."}
				var animated: Dictionary = subject.call("animate_shield", shield_duration)
				if not bool(animated.get("ok", false)):
					return animated
				notes.append(str(animated.get("text", "щит анимирован")))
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
				subject.broadcast_status()
				notes.append("снято состояние %s" % cleared)
			&"telekinesis":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для телекинеза."}
				var push_save := StringName(str(effect.get("save_ability", "strength")))
				var push_dc := int(effect.get("save_dc", 15))
				var push_saved := subject.roll_saving_throw(push_save, push_dc, rng)
				if bool(push_saved.get("success", false)):
					notes.append("цель устояла (спасбросок %d)" % int(push_saved.get("total", 0)))
				else:
					var push_ft := maxf(0.0, float(effect.get("distance_ft", 30.0)))
					var away := subject.global_position - user.global_position
					var moved := subject.force_move(away, push_ft * 0.2)
					if moved < 0.05:
						notes.append("цель упёрлась в препятствие")
					else:
						notes.append("цель перемещена на %d фт" % roundi(moved / 0.2))
			&"destroy":
				if subject == null:
					return {"ok": false, "text": "Нужна цель для уничтожения."}
				var destroy_ability := StringName(str(effect.get("save_ability", "dexterity")))
				var destroy_dc := int(effect.get("save_dc", 20))
				var weakened := subject.kind_key() in _kind_list(effect.get("disadvantage_vs", []))
				var destroy_save := _roll_save_with_penalty(
					subject, destroy_ability, destroy_dc, rng, weakened
				)
				if bool(destroy_save.get("success", false)):
					notes.append("цель устояла (спасбросок %d против СЛ %d)" % [
						int(destroy_save.get("total", 0)), destroy_dc,
					])
				else:
					_apply_damage(subject, 9999, &"force")
					notes.append("цель уничтожена")
			&"shelter":
				if not user.has_method("apply_shelter_rest"):
					return {"ok": false, "text": "Это существо не может укрыться в демиплане."}
				var shelter_result: Dictionary = user.call("apply_shelter_rest")
				if not bool(shelter_result.get("ok", false)):
					return shelter_result
				notes.append(str(shelter_result.get("text", "убежище открыто")))
			&"annihilation_sphere":
				var sphere_world := _method_owner(user, &"place_annihilation_sphere")
				if sphere_world == null:
					return {"ok": false, "text": "Сфера недоступна в этой сцене."}
				var advantage := user.has_method("sphere_control_advantage") \
					and bool(user.call("sphere_control_advantage"))
				var existing := bool(sphere_world.call("has_annihilation_sphere"))
				if not existing:
					var spawn_point := user.global_position + _flat_forward(user) * 2.0
					spawn_point.y = 0.6
					sphere_world.call("place_annihilation_sphere", spawn_point)
					notes.append("сфера аннигиляции появилась в 10 футах")
				else:
					var sphere_point: Vector3 = sphere_world.call("annihilation_sphere_position")
					var sphere_distance := Vector2(
						user.global_position.x - sphere_point.x,
						user.global_position.z - sphere_point.z
					).length()
					if sphere_distance > 12.0:
						notes.append("сфера слишком далеко (дальше 60 фт)")
					else:
						var control := _roll_arcana(user, 25, rng, advantage)
						if bool(control.get("success", false)):
							var excess := maxi(0, int(control.get("total", 0)) - 25)
							var extra_ft := 0
							if advantage:
								extra_ft = (excess / 5) * 10
							var move_units := (30 + extra_ft) * 0.2
							sphere_world.call(
								"move_annihilation_sphere",
								_flat_forward(user),
								move_units
							)
							notes.append("сфера движется на %d фт (проверка %d)" % [
								30 + extra_ft, int(control.get("total", 0)),
							])
						else:
							var angle := rng.randf_range(0.0, TAU)
							var random_dir := Vector3(cos(angle), 0.0, sin(angle))
							var random_units := float(rng.randi_range(1, 10)) * 0.2
							sphere_world.call(
								"move_annihilation_sphere", random_dir, random_units
							)
							notes.append("сфера вышла из-под контроля (проверка %d)" % [
								int(control.get("total", 0)),
							])
			&"spell_storing":
				notes.append("кольцо готово принять заклинания")
			&"absorb_to_slot":
				if not user.has_method("convert_absorbed_levels"):
					return {"ok": false, "text": "Это существо не может использовать стержень."}
				var converted: Dictionary = user.call(
					"convert_absorbed_levels",
					maxi(1, int(effect.get("max_slot_level", 5))),
					maxi(1, int(effect.get("energy_per_level", 2)))
				)
				if not bool(converted.get("ok", false)):
					return converted
				notes.append(str(converted.get("text", "запас превращён в ячейку")))
			&"etherealness":
				if not user.has_method("apply_etherealness"):
					return {"ok": false, "text": "Это существо не может стать бесплотным."}
				var ethereal: Dictionary = user.call(
					"apply_etherealness", maxf(0.0, float(effect.get("duration", 600.0)))
				)
				if not bool(ethereal.get("ok", false)):
					return ethereal
				notes.append(str(ethereal.get("text", "бесплотность активна")))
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
					var is_spell := bool(effect.get("_from_spell", false))
					var saved := subject.roll_saving_throw(save_ability, save_dc, rng, is_spell)
					if bool(saved.get("success", false)):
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
			merged["_from_spell"] = true
			for key in effect:
				if key == "type" or key == "spell":
					continue
				merged[key] = effect[key]
			out.append(merged)
	return out


## First node up the tree (or the current scene) that implements `method`.
## Item-made world objects live on the arena scene, not on the player.
static func _method_owner(node: Node, method: StringName) -> Node:
	var tree := node.get_tree()
	if tree != null and tree.current_scene != null \
			and tree.current_scene.has_method(method):
		return tree.current_scene
	var current: Node = node.get_parent()
	while current != null:
		if current.has_method(method):
			return current
		current = current.get_parent()
	return null


## Horizontal direction the user is facing.
static func _flat_forward(node: Node3D) -> Vector3:
	var forward := -node.global_transform.basis.z
	forward.y = 0.0
	if forward.length_squared() < 0.0001:
		return Vector3.FORWARD
	return forward.normalized()


static func _size_vector(value: Variant) -> Vector3:
	if value is Vector3:
		return value
	if value is Array and value.size() >= 3:
		return Vector3(float(value[0]), float(value[1]), float(value[2]))
	return Vector3(3.0, 2.0, 3.0)


static func _flat_distance(a: Node3D, b: Node3D) -> float:
	return Vector2(
		a.global_position.x - b.global_position.x,
		a.global_position.z - b.global_position.z
	).length()


## Magic items carried by nearby creatures and dropped on the ground.
## Chest contents are not scanned yet; the wand reports what it can prove.
static func _magic_sources(observer: Creature, range_units: float) -> Array:
	var out: Array = []
	var tree := observer.get_tree()
	if tree == null:
		return out

	for node in tree.get_nodes_in_group("creatures"):
		var other := node as Creature
		if other == null or other == observer or not other.is_alive:
			continue
		# Mind shielding / proof against detection hides the carrier's magic.
		if other.is_divination_blocked():
			continue
		if _flat_distance(observer, other) > range_units:
			continue
		var inventory_value: Variant = other.get("inventory")
		if not (inventory_value is Inventory):
			continue
		for instance in inventory_value.slots:
			var definition := ItemDatabase.find(instance.def_id)
			if definition != null and definition.is_magical():
				out.append({
					"name": definition.display_name,
					"distance": _flat_distance(observer, other),
				})
				break

	for node in tree.get_nodes_in_group("interactables"):
		var item_value: Variant = node.get("item_id")
		if item_value == null or node.get("taken") == true:
			continue
		var definition := ItemDatabase.find(StringName(str(item_value)))
		var pickup := node as Node3D
		if definition == null or not definition.is_magical() or pickup == null:
			continue
		if _flat_distance(observer, pickup) > range_units:
			continue
		out.append({
			"name": definition.display_name,
			"distance": _flat_distance(observer, pickup),
		})

	out.sort_custom(func(a: Dictionary, b: Dictionary) -> bool:
		return float(a.get("distance", 0.0)) < float(b.get("distance", 0.0))
	)
	return out


static func _kind_list(value: Variant) -> Array:
	var out: Array = []
	if value is Array:
		for raw in value:
			var key := StringName(str(raw))
			if key != &"":
				out.append(key)
	return out


## Disadvantage is two saves with the worse total; roll_saving_throw has no
## advantage parameter, so the caller compares the two results.
static func _roll_save_with_penalty(
	target: Creature,
	ability: StringName,
	dc: int,
	rng: RandomNumberGenerator,
	disadvantage: bool
) -> Dictionary:
	var first := target.roll_saving_throw(ability, dc, rng)
	if not disadvantage:
		return first
	var second := target.roll_saving_throw(ability, dc, rng)
	return second if int(second.get("total", 0)) < int(first.get("total", 0)) else first


## Intelligence (Arcana) check for sphere control. PlayerCharacter owns skill
## bonuses; other creatures fall back to a plain d20 so the item still works.
static func _roll_arcana(
	subject: Creature,
	dc: int,
	rng: RandomNumberGenerator,
	advantage: bool
) -> Dictionary:
	var check: Dictionary
	if subject.has_method("roll_skill_check"):
		check = subject.call("roll_skill_check", &"arcana", dc, rng)
	else:
		var natural := rng.randi_range(1, 20)
		check = {
			"natural": natural,
			"total": natural,
			"success": natural == 20 or natural >= dc,
		}
	if advantage:
		var second: Dictionary
		if subject.has_method("roll_skill_check"):
			second = subject.call("roll_skill_check", &"arcana", dc, rng)
		else:
			var natural := rng.randi_range(1, 20)
			second = {
				"natural": natural,
				"total": natural,
				"success": natural == 20 or natural >= dc,
			}
		if int(second.get("total", 0)) > int(check.get("total", 0)):
			check = second
	return check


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


static func _apply_damage(target: Creature, amount: int, damage_type: StringName = &"") -> void:
	if target == null or amount <= 0 or not target.is_alive:
		return
	target.note_damage_type(damage_type)
	if _has_peers(target):
		target.receive_damage.rpc(amount)
	else:
		target.receive_damage(amount)


static func _has_peers(node: Node) -> bool:
	return node.multiplayer.has_multiplayer_peer() \
		and not node.multiplayer.get_peers().is_empty()
