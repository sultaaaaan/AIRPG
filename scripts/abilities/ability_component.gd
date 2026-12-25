class_name AbilityComponent
extends Node
## Runtime state for one character's abilities.
##
## Owns uses, cooldowns and active buffs. It never talks to the network: the
## player node calls try_activate() on the server, applies the returned effect,
## and broadcasts state_payload() to the other peers. This keeps the component
## reusable for NPCs and test scenes.

signal state_changed
signal ability_activated(ability: AbilityData)
signal ability_failed(ability: AbilityData, reason: String)
signal buff_expired(ability: AbilityData)
## Concentration was broken or replaced before the spell ran out.
signal concentration_broken(ability_id: StringName)

const REASON_UNKNOWN := "unknown"
const REASON_COOLDOWN := "cooldown"
const REASON_NO_USES := "no_uses"
const REASON_ALREADY_ACTIVE := "already_active"

var caster_level: int = 1
## Ability id -> modifier, e.g. "wisdom" -> +3. Used by Dice+modifier effects.
var ability_modifiers: Dictionary = {}

var _abilities: Array[AbilityData] = []
## resource key -> uses left
var _uses: Dictionary = {}
## resource key -> maximum uses
var _uses_max: Dictionary = {}
## ability id -> seconds left
var _cooldowns: Dictionary = {}
## ability id -> seconds left
var _buffs: Dictionary = {}
## Extra attacks that bypass the normal attack cooldown.
var _extra_attacks: int = 0
var _extra_attack_time: float = 0.0
## Current and maximum spell slots per level; index 0 is level 1.
var _spell_slots: Array[int] = []
var _spell_slots_max: Array[int] = []
## Smite charge: extra damage on the next melee hit.
var _smite_charges: int = 0
var _smite_time: float = 0.0
var _smite_ability_id: StringName = &""
var _smite_dice_count: int = 0
var _smite_dice_faces: int = 8
## Active concentration spell: id and seconds left.
var _concentration_id: StringName = &""
var _concentration_time: float = 0.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.randomize()


func _process(delta: float) -> void:
	var parent := get_parent()
	if parent is Creature and (parent as Creature).in_combat:
		return
	_tick(delta)


## Called by CombatManager at the start of every round (6 seconds).
func tick_combat_round() -> void:
	_tick(6.0)


func _tick(delta: float) -> void:
	var changed := false

	for ability_id in _cooldowns.keys():
		var left := float(_cooldowns[ability_id]) - delta
		if left <= 0.0:
			_cooldowns.erase(ability_id)
			changed = true
		else:
			_cooldowns[ability_id] = left

	for ability_id in _buffs.keys():
		var left := float(_buffs[ability_id]) - delta
		if left <= 0.0:
			_buffs.erase(ability_id)
			var ability := find(StringName(ability_id))
			if ability != null:
				buff_expired.emit(ability)
			changed = true
		else:
			_buffs[ability_id] = left

	if _extra_attacks > 0:
		_extra_attack_time -= delta
		if _extra_attack_time <= 0.0:
			_extra_attacks = 0
			_extra_attack_time = 0.0
			changed = true

	if _smite_charges > 0:
		_smite_time -= delta
		if _smite_time <= 0.0:
			_smite_charges = 0
			_smite_time = 0.0
			_smite_ability_id = &""
			changed = true

	if _concentration_id != &"":
		_concentration_time -= delta
		if _concentration_time <= 0.0:
			_concentration_id = &""
			_concentration_time = 0.0
			changed = true

	if changed:
		state_changed.emit()


## Replaces the granted set and the spell slot pool. Called once when the
## character payload is applied.
func setup(
	abilities: Array[AbilityData],
	p_caster_level: int = 1,
	spell_slots: Array[int] = [],
	p_ability_modifiers: Dictionary = {}
) -> void:
	break_concentration()
	_abilities.clear()
	_abilities.append_array(abilities)
	caster_level = maxi(1, p_caster_level)
	ability_modifiers = p_ability_modifiers.duplicate(true)
	_uses.clear()
	_uses_max.clear()
	_cooldowns.clear()
	_buffs.clear()
	_extra_attacks = 0
	_extra_attack_time = 0.0
	_smite_charges = 0
	_smite_time = 0.0
	_smite_ability_id = &""
	_spell_slots_max = _normalize_slots(spell_slots)
	_spell_slots = _spell_slots_max.duplicate()
	for ability in _abilities:
		if ability == null:
			continue
		var key := _resource_key(ability)
		_uses_max[key] = maxi(int(_uses_max.get(key, 0)), ability.max_uses)
		_uses[key] = int(_uses_max[key])
	state_changed.emit()


func granted() -> Array[AbilityData]:
	var out: Array[AbilityData] = []
	out.append_array(_abilities)
	return out


func find(ability_id: StringName) -> AbilityData:
	for ability in _abilities:
		if ability != null and ability.id == ability_id:
			return ability
	return null


## Server-side activation. Returns a plain dictionary so the caller can send
## the outcome over RPC:
##   { ok: bool, reason: String, ability: AbilityData, heal: int, duration: float }
func try_activate(ability_id: StringName, requested_slot_level: int = 0) -> Dictionary:
	var ability := find(ability_id)
	if ability == null:
		return {"ok": false, "reason": REASON_UNKNOWN, "ability": null}

	if uses_left(ability_id) <= 0:
		ability_failed.emit(ability, REASON_NO_USES)
		return {"ok": false, "reason": REASON_NO_USES, "ability": ability}

	# A buff that is already running is the most useful failure to report; the
	# cooldown check would otherwise mask it for the whole buff duration.
	if ability.effect_kind == AbilityData.EffectKind.SELF_BUFF and is_buff_active(ability_id):
		ability_failed.emit(ability, REASON_ALREADY_ACTIVE)
		return {"ok": false, "reason": REASON_ALREADY_ACTIVE, "ability": ability}

	if ability.effect_kind == AbilityData.EffectKind.SELF_SMITE and has_smite():
		ability_failed.emit(ability, REASON_ALREADY_ACTIVE)
		return {"ok": false, "reason": REASON_ALREADY_ACTIVE, "ability": ability}

	if cooldown_left(ability_id) > 0.0:
		ability_failed.emit(ability, REASON_COOLDOWN)
		return {"ok": false, "reason": REASON_COOLDOWN, "ability": ability}

	# Spell-slot abilities draw their uses from the slot pool instead of a
	# per-ability counter. Abilities with the same resource_id share charges.
	var result := {"ok": true, "reason": "", "ability": ability}
	if ability.spell_slot_level > 0:
		var spent_slot := 0
		if requested_slot_level > 0 and requested_slot_level >= ability.spell_slot_level:
			if spend_spell_slot_exact(requested_slot_level):
				spent_slot = requested_slot_level
		else:
			spent_slot = spend_spell_slot(ability.spell_slot_level)
		if spent_slot <= 0:
			return {"ok": false, "reason": REASON_NO_USES, "ability": ability}
		# Upcasting: one extra damage die per slot level above the base.
		result["slot_level"] = spent_slot
	elif not ability.at_will:
		var key := _resource_key(ability)
		_uses[key] = uses_left(ability_id) - 1
	if ability.cooldown > 0.0:
		_cooldowns[ability_id] = ability.cooldown

	match ability.effect_kind:
		AbilityData.EffectKind.SELF_HEAL:
			result["heal"] = roll_heal(ability)
		AbilityData.EffectKind.SELF_BUFF:
			_buffs[ability_id] = ability.duration
			result["duration"] = ability.duration
		AbilityData.EffectKind.SELF_ATTACK_SURGE:
			_extra_attacks = ability.extra_attacks
			_extra_attack_time = ability.charge_duration
			result["duration"] = ability.charge_duration
			result["extra_attacks"] = ability.extra_attacks
		AbilityData.EffectKind.SELF_SMITE:
			var slot_level := int(result.get("slot_level", ability.spell_slot_level))
			_smite_charges = 1
			_smite_time = ability.charge_duration
			_smite_ability_id = ability.id
			# Upcasting: one extra damage die per slot level above the base.
			_smite_dice_count = ability.smite_dice_count + maxi(0, slot_level - ability.spell_slot_level)
			_smite_dice_faces = ability.smite_dice_faces
			result["duration"] = ability.charge_duration
		AbilityData.EffectKind.DIVINE_SPARK:
			result["amount"] = roll_spark(ability)
		AbilityData.EffectKind.TURN_UNDEAD:
			result["duration"] = ability.turn_duration
		AbilityData.EffectKind.ABJURE_FOES:
			result["duration"] = ability.fear_duration

	state_changed.emit()
	ability_activated.emit(ability)
	return result


func roll_heal(ability: AbilityData) -> int:
	var total := ability.heal_flat_per_level * caster_level
	for _index in ability.heal_dice_count:
		total += _rng.randi_range(1, ability.heal_dice_faces)
	return maxi(1, total)


## 1d8 + Wisdom (or whatever spark_ability says). Server rolls it once.
func roll_spark(ability: AbilityData) -> int:
	var total := int(ability_modifiers.get(String(ability.spark_ability), 0))
	for _index in ability.spark_dice_count:
		total += _rng.randi_range(1, ability.spark_dice_faces)
	return maxi(1, total)


func uses_left(ability_id: StringName) -> int:
	var ability := find(ability_id)
	if ability == null:
		return 0
	if ability.spell_slot_level > 0:
		return spell_slots_available(ability.spell_slot_level)
	if ability.at_will:
		return 1
	return int(_uses.get(_resource_key(ability), 0))


## The denominator for HUD "готово · N/M" text.
func uses_capacity(ability_id: StringName) -> int:
	var ability := find(ability_id)
	if ability == null:
		return 0
	if ability.spell_slot_level > 0:
		return spell_slots_capacity(ability.spell_slot_level)
	if ability.at_will:
		return 1
	return int(_uses_max.get(_resource_key(ability), ability.max_uses))


## Sum of remaining slots at `min_level` or above.
func spell_slots_available(min_level: int) -> int:
	var total := 0
	for index in range(maxi(0, min_level - 1), _spell_slots.size()):
		total += int(_spell_slots[index])
	return total


func spell_slots_capacity(min_level: int) -> int:
	var total := 0
	for index in range(maxi(0, min_level - 1), _spell_slots_max.size()):
		total += int(_spell_slots_max[index])
	return total


func spell_slot_count(level: int) -> int:
	if level < 1 or level > _spell_slots.size():
		return 0
	return int(_spell_slots[level - 1])


## Consumes the lowest available slot at `level` or above. Returns the level of
## the slot that was spent, or 0 when the pool has no matching slot.
func spend_spell_slot(level: int) -> int:
	for index in range(maxi(0, level - 1), _spell_slots.size()):
		if int(_spell_slots[index]) > 0:
			_spell_slots[index] = int(_spell_slots[index]) - 1
			state_changed.emit()
			return index + 1
	return 0


## Rod of Absorption: grants one slot at `level`. The temporary slot is not
## added to the maximum, so a long rest removes it with the normal refill.
func grant_temporary_slot(level: int) -> bool:
	if level < 1 or level > 9:
		return false
	while _spell_slots.size() < level:
		_spell_slots.append(0)
	while _spell_slots_max.size() < level:
		_spell_slots_max.append(0)
	_spell_slots[level - 1] = int(_spell_slots[level - 1]) + 1
	state_changed.emit()
	return true


## Spends a slot at exactly `level`. Used by the upcast selector.
func spend_spell_slot_exact(level: int) -> bool:
	if level < 1 or level > _spell_slots.size():
		return false
	if int(_spell_slots[level - 1]) <= 0:
		return false
	_spell_slots[level - 1] = int(_spell_slots[level - 1]) - 1
	state_changed.emit()
	return true


## Human-readable slot strip for the HUD, e.g. "1 ур.: 2 · 2 ур.: 1".
func spell_slots_text() -> String:
	var parts := PackedStringArray()
	for index in _spell_slots.size():
		if int(_spell_slots[index]) > 0:
			parts.append("%d ур.: %d" % [index + 1, int(_spell_slots[index])])
	return " · ".join(parts)


# --- concentration ----------------------------------------------------------

## Starts (or replaces) a concentration effect. Casting another concentration
## spell ends the previous one, matching the D&D rule.
func begin_concentration(ability_id: StringName, duration: float) -> void:
	if ability_id == &"":
		return
	break_concentration()
	_concentration_id = ability_id
	_concentration_time = maxf(0.0, duration)
	state_changed.emit()


func is_concentrating() -> bool:
	return _concentration_id != &""


func concentration_id() -> StringName:
	return _concentration_id


func concentration_time_left() -> float:
	return maxf(0.0, _concentration_time)


func break_concentration() -> void:
	if _concentration_id == &"" and _concentration_time <= 0.0:
		return
	var broken := _concentration_id
	_concentration_id = &""
	_concentration_time = 0.0
	concentration_broken.emit(broken)
	state_changed.emit()


func cooldown_left(ability_id: StringName) -> float:
	return maxf(0.0, float(_cooldowns.get(ability_id, 0.0)))


func buff_left(ability_id: StringName) -> float:
	return maxf(0.0, float(_buffs.get(ability_id, 0.0)))


func is_buff_active(ability_id: StringName) -> bool:
	return float(_buffs.get(ability_id, 0.0)) > 0.0


func extra_attacks_left() -> int:
	return _extra_attacks


func extra_attack_time_left() -> float:
	return maxf(0.0, _extra_attack_time)


func has_extra_attack() -> bool:
	return _extra_attacks > 0


## Spends one extra attack. Called by the server only after a target is found.
func consume_extra_attack() -> bool:
	if _extra_attacks <= 0:
		return false
	_extra_attacks -= 1
	if _extra_attacks == 0:
		_extra_attack_time = 0.0
	state_changed.emit()
	return true


func has_smite() -> bool:
	return _smite_charges > 0


func smite_time_left() -> float:
	return maxf(0.0, _smite_time)


## Server-side: rolls the smite dice and consumes the charge. A critical hit
## doubles the dice, matching the weapon critical rule.
func consume_smite(critical: bool = false) -> Dictionary:
	if _smite_charges <= 0:
		return {"ok": false, "damage": 0, "ability_id": &""}
	var count := _smite_dice_count * (2 if critical else 1)
	var damage := 0
	for _index in count:
		damage += _rng.randi_range(1, _smite_dice_faces)
	var ability_id := _smite_ability_id
	_smite_charges -= 1
	if _smite_charges <= 0:
		_smite_charges = 0
		_smite_time = 0.0
		_smite_ability_id = &""
	state_changed.emit()
	return {"ok": true, "damage": maxi(1, damage), "ability_id": ability_id}


## Extra melee damage from every active buff.
func damage_bonus() -> int:
	var total := 0
	for ability_id in _buffs.keys():
		var ability := find(StringName(ability_id))
		if ability != null:
			total += ability.damage_bonus
	return total


## Extra attack rolls from active buffs (Bardic Inspiration).
func attack_bonus() -> int:
	var total := 0
	for ability_id in _buffs.keys():
		var ability := find(StringName(ability_id))
		if ability != null:
			total += ability.attack_bonus
	return total


func has_damage_resistance() -> bool:
	for ability_id in _buffs.keys():
		var ability := find(StringName(ability_id))
		if ability != null and ability.damage_resistance:
			return true
	return false


## Resistance in D&D does not stack: any source halves the damage once.
func incoming_damage_multiplier() -> float:
	return 0.5 if has_damage_resistance() else 1.0


## Restores all uses and clears cooldowns/buffs. Used on respawn.
func reset_uses() -> void:
	break_concentration()
	for ability in _abilities:
		if ability != null:
			var key := _resource_key(ability)
			_uses[key] = int(_uses_max.get(key, ability.max_uses))
	_cooldowns.clear()
	_buffs.clear()
	_extra_attacks = 0
	_extra_attack_time = 0.0
	_smite_charges = 0
	_smite_time = 0.0
	_smite_ability_id = &""
	_spell_slots = _spell_slots_max.duplicate()
	state_changed.emit()


## Short rest: restores non-spell abilities and cooldowns. Spell slots and
## spell-slot abilities are refreshed by a long rest, except Pact Magic.
func restore_short_rest(pact_magic: bool = false) -> void:
	if pact_magic:
		for index in _spell_slots_max.size():
			_spell_slots[index] = maxi(_spell_slots[index], _spell_slots_max[index])
	for ability in _abilities:
		if ability == null or ability.spell_slot_level > 0:
			continue
		var key := _resource_key(ability)
		_uses[key] = int(_uses_max.get(key, ability.max_uses))
	_cooldowns.clear()
	state_changed.emit()


## Ends timed effects on death: buffs, pending extra attacks and smite charges.
func clear_buffs() -> void:
	break_concentration()
	if _buffs.is_empty() and _extra_attacks == 0 and _smite_charges == 0:
		return
	_buffs.clear()
	_extra_attacks = 0
	_extra_attack_time = 0.0
	_smite_charges = 0
	_smite_time = 0.0
	_smite_ability_id = &""
	state_changed.emit()


## Plain-data snapshot for RPCs. String keys survive serialisation.
func state_payload() -> Dictionary:
	var uses := {}
	for ability_id in _uses:
		uses[String(ability_id)] = int(_uses[ability_id])
	var cooldowns := {}
	for ability_id in _cooldowns:
		cooldowns[String(ability_id)] = float(_cooldowns[ability_id])
	var buffs := {}
	for ability_id in _buffs:
		buffs[String(ability_id)] = float(_buffs[ability_id])
	var slots: Array = []
	for count in _spell_slots:
		slots.append(int(count))
	return {
		"uses": uses,
		"cooldowns": cooldowns,
		"buffs": buffs,
		"extra_attacks": _extra_attacks,
		"extra_attack_time": _extra_attack_time,
		"spell_slots": slots,
		"smite_charges": _smite_charges,
		"smite_time": _smite_time,
		"concentration": String(_concentration_id),
		"concentration_time": _concentration_time,
	}


## Client-side mirror of the server snapshot.
func apply_state(data: Dictionary) -> void:
	_uses.clear()
	_cooldowns.clear()
	_buffs.clear()
	_extra_attacks = maxi(0, int(data.get("extra_attacks", 0)))
	_extra_attack_time = maxf(0.0, float(data.get("extra_attack_time", 0.0)))
	_smite_charges = maxi(0, int(data.get("smite_charges", 0)))
	_smite_time = maxf(0.0, float(data.get("smite_time", 0.0)))
	_concentration_id = StringName(str(data.get("concentration", "")))
	_concentration_time = maxf(0.0, float(data.get("concentration_time", 0.0)))

	var slots: Variant = data.get("spell_slots", null)
	if slots is Array:
		# Not clamped to the maximum: a Rod of Absorption slot is above it.
		_spell_slots.clear()
		for index in maxi(slots.size(), _spell_slots_max.size()):
			_spell_slots.append(maxi(0, int(slots[index])) if index < slots.size() else 0)

	var uses: Variant = data.get("uses", {})
	if uses is Dictionary:
		for ability in _abilities:
			if ability != null:
				var key := _resource_key(ability)
				var maximum := int(_uses_max.get(key, ability.max_uses))
				var value := int(uses.get(String(key), maximum))
				_uses[key] = clampi(value, 0, maximum)

	var cooldowns: Variant = data.get("cooldowns", {})
	if cooldowns is Dictionary:
		for key in cooldowns:
			var ability_id := StringName(str(key))
			if find(ability_id) != null:
				_cooldowns[ability_id] = maxf(0.0, float(cooldowns[key]))

	var buffs: Variant = data.get("buffs", {})
	if buffs is Dictionary:
		for key in buffs:
			var ability_id := StringName(str(key))
			if find(ability_id) != null:
				_buffs[ability_id] = maxf(0.0, float(buffs[key]))

	state_changed.emit()


func _normalize_slots(values: Array) -> Array[int]:
	var out: Array[int] = []
	for value in values:
		out.append(maxi(0, int(value)))
	return out


func _resource_key(ability: AbilityData) -> StringName:
	return ability.resource_id if ability.resource_id != &"" else ability.id
