class_name EquipmentState
extends RefCounted
## Equipped items for one creature. Slots store ItemInstance uids, not ids, so
## two identical swords remain distinguishable. The owning node caches display
## ids for combat and UI.

signal changed

const MAX_ATTUNED: int = 3

const REASON_NAMES_RU := {
	&"not_owned": "предмет не найден в рюкзаке",
	&"wrong_slot": "этот предмет нельзя надеть в выбранный слот",
	&"broken": "предмет сломан",
	&"requirements": "не выполнены требования предмета",
	&"two_handed": "двуручное оружие занимает обе руки",
	&"already_equipped": "этот предмет уже надет в другой слот",
}

const LEGACY_SLOT_KEYS := {
	&"head": ItemTypes.Slot.HEAD,
	&"cloak": ItemTypes.Slot.CLOAK,
	&"armor": ItemTypes.Slot.ARMOR,
	&"gloves": ItemTypes.Slot.GLOVES,
	&"boots": ItemTypes.Slot.BOOTS,
	&"necklace": ItemTypes.Slot.NECKLACE,
	&"ring1": ItemTypes.Slot.RING_1,
	&"ring2": ItemTypes.Slot.RING_2,
	&"clothing": ItemTypes.Slot.CLOTHING,
	&"main_hand": ItemTypes.Slot.MAIN_HAND,
	&"off_hand": ItemTypes.Slot.OFF_HAND,
}

## ItemTypes.Slot -> ItemInstance.uid.
var slots: Dictionary = {}
## Attuned ItemInstance uids. Bonuses apply only while the item is equipped.
var attuned: Array[int] = []


static func reason_text(reason: StringName) -> String:
	return str(REASON_NAMES_RU.get(reason, "предмет нельзя экипировать"))


func clear() -> void:
	slots.clear()
	attuned.clear()
	changed.emit()


func equipped_uid(slot: int) -> int:
	return int(slots.get(slot, 0))


func equipped_instance(slot: int, inventory: Inventory) -> ItemInstance:
	var uid := equipped_uid(slot)
	if uid <= 0 or inventory == null:
		return null
	return inventory.find_uid(uid)


func equipped_def(slot: int, inventory: Inventory) -> ItemDefinition:
	var instance := equipped_instance(slot, inventory)
	return ItemDatabase.find(instance.def_id) if instance != null else null


func equipped_def_id(slot: int, inventory: Inventory) -> StringName:
	var instance := equipped_instance(slot, inventory)
	return instance.def_id if instance != null else &""


func is_uid_equipped(uid: int) -> bool:
	return uid > 0 and slots.values().has(uid)


func is_attuned(uid: int) -> bool:
	return uid in attuned


## Set-style bonuses (Amulet of Health, Belt of Giant Strength, etc.) override
## an ability score rather than adding to it. The best value wins.
func ability_score_override(
	ability: StringName,
	current: int,
	inventory: Inventory
) -> int:
	var best := current
	for slot in slots:
		var uid := int(slots[slot])
		var instance := inventory.find_uid(uid) if inventory != null else null
		if instance == null:
			continue
		var definition := ItemDatabase.find(instance.def_id)
		if definition == null or definition.magic == null:
			continue
		if definition.magic.requires_attunement and uid not in attuned:
			continue
		for bonus in definition.magic.bonuses:
			if bonus != null and bonus.stat == ability and bonus.condition == &"set":
				best = maxi(best, bonus.value)
	return best


func first_free_slot(allowed: Array[int]) -> int:
	for slot in allowed:
		if equipped_uid(slot) == 0:
			return slot
	return ItemTypes.Slot.NONE


func can_equip(
	instance: ItemInstance,
	slot: int,
	inventory: Inventory,
	context: Dictionary,
	replace_conflicts := false
) -> Dictionary:
	if instance == null or inventory == null or inventory.find_uid(instance.uid) == null:
		return _result(false, &"not_owned")

	var definition := ItemDatabase.find(instance.def_id)
	if definition == null:
		return _result(false, &"not_owned")
	if slot == ItemTypes.Slot.NONE or slot not in definition.equip_slots:
		return _result(false, &"wrong_slot")
	if instance.condition == ItemTypes.Condition.BROKEN:
		return _result(false, &"broken")
	if not _requirements_met(definition, context):
		return _result(false, &"requirements")
	for equipped_slot in slots:
		if int(slots[equipped_slot]) == instance.uid and int(equipped_slot) != slot:
			return _result(false, &"already_equipped")

	var two_handed := &"two_handed" in _weapon_properties(definition)
	if two_handed and slot == ItemTypes.Slot.OFF_HAND:
		return _result(false, &"two_handed")
	var conflict := ItemTypes.Slot.NONE
	if slot == ItemTypes.Slot.MAIN_HAND and two_handed and equipped_uid(ItemTypes.Slot.OFF_HAND) != 0:
		conflict = ItemTypes.Slot.OFF_HAND
	elif slot == ItemTypes.Slot.OFF_HAND:
		var main_definition := equipped_def(ItemTypes.Slot.MAIN_HAND, inventory)
		if &"two_handed" in _weapon_properties(main_definition):
			conflict = ItemTypes.Slot.MAIN_HAND
	if conflict != ItemTypes.Slot.NONE:
		if not replace_conflicts:
			return _result(false, &"two_handed")
		return {"ok": true, "reason": &"", "remove_slot": conflict}
	return _result(true, &"")


func equip(
	instance: ItemInstance,
	slot: int,
	inventory: Inventory,
	context: Dictionary,
	replace_conflicts := false
) -> Dictionary:
	var result := can_equip(instance, slot, inventory, context, replace_conflicts)
	if not bool(result["ok"]):
		return result
	# Commit a requested hand swap only after all requirements pass.
	if result.has("remove_slot"):
		slots.erase(result.remove_slot)
	slots[slot] = instance.uid
	changed.emit()
	return result


func unequip(slot: int) -> void:
	if slots.has(slot):
		slots.erase(slot)
		changed.emit()


func revalidate(inventory: Inventory) -> bool:
	var dirty := false
	for slot in slots.keys():
		var uid := int(slots[slot])
		var instance := inventory.find_uid(uid) if inventory != null else null
		if instance == null or instance.condition == ItemTypes.Condition.BROKEN:
			slots.erase(slot)
			dirty = true
	for uid in attuned.duplicate():
		if inventory == null or inventory.find_uid(int(uid)) == null:
			attuned.erase(uid)
			dirty = true
	if dirty:
		changed.emit()
	return dirty


func can_attune(instance: ItemInstance, inventory: Inventory) -> bool:
	if instance == null or inventory == null or inventory.find_uid(instance.uid) == null:
		return false
	var definition := ItemDatabase.find(instance.def_id)
	if definition == null or definition.magic == null:
		return false
	if not definition.magic.requires_attunement:
		return false
	if instance.uid in attuned or attuned.size() >= MAX_ATTUNED:
		return false
	for uid in attuned:
		var other := inventory.find_uid(int(uid))
		if other != null and other.def_id == instance.def_id:
			return false
	return true


func attune(instance: ItemInstance, inventory: Inventory) -> bool:
	if not can_attune(instance, inventory):
		return false
	attuned.append(instance.uid)
	changed.emit()
	return true


func unattune(uid: int) -> void:
	if uid in attuned:
		attuned.erase(uid)
		changed.emit()


## Sums passive bonuses from equipped, attuned items. Conditions other than
## `always`, `unarmored` and `no_shield` are deferred to the effect system.
func total_bonus(stat: StringName, inventory: Inventory, _context: Dictionary) -> int:
	var total := 0
	for slot in slots:
		var uid := int(slots[slot])
		var instance := inventory.find_uid(uid) if inventory != null else null
		if instance == null:
			continue
		var definition := ItemDatabase.find(instance.def_id)
		if definition == null or definition.magic == null:
			continue
		if definition.magic.requires_attunement and uid not in attuned:
			continue
		for bonus in definition.magic.bonuses:
			if bonus == null or bonus.stat != stat:
				continue
			if not _condition_met(bonus.condition, inventory):
				continue
			total += bonus.value
	return total


## True when any equipped, attuned item grants resistance to `damage_type`.
func has_resistance(damage_type: StringName, inventory: Inventory) -> bool:
	if damage_type == &"":
		return false
	for definition in _active_magics(inventory):
		if damage_type in definition.magic.resistances:
			return true
	return false


## True when any equipped, attuned item makes the wearer vulnerable.
func has_vulnerability(damage_type: StringName, inventory: Inventory) -> bool:
	if damage_type == &"":
		return false
	for definition in _active_magics(inventory):
		if damage_type in definition.magic.vulnerabilities:
			return true
	return false


## Adamantine armor turns critical hits into normal hits.
func has_crit_immunity(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.crit_immunity:
			return true
	return false


func has_immunity(condition: StringName, inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if condition in definition.magic.immunities:
			return true
	return false


func has_attacker_disadvantage(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.attacker_disadvantage:
			return true
	return false


func has_initiative_advantage(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.initiative_advantage:
			return true
	return false


## Flat bonus to one active skill check (Gloves of Thievery).
func skill_bonus(skill: StringName, inventory: Inventory) -> int:
	var total := 0
	for definition in _active_magics(inventory):
		total += int(definition.magic.skill_bonuses.get(skill, 0))
	return total


## Advantage on one active skill check (Boots of Elvenkind).
func has_skill_advantage(skill: StringName, inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if skill in definition.magic.skill_advantages:
			return true
	return false


## Heavy armor imposes disadvantage on Stealth; mithral armor does not.
func has_stealth_disadvantage(inventory: Inventory) -> bool:
	var armor := equipped_def(ItemTypes.Slot.ARMOR, inventory)
	return armor != null and armor.armor != null and armor.armor.stealth_disadvantage


## Periapt of Wound Closure raises low death saving throws to this floor.
func death_save_floor(inventory: Inventory) -> int:
	var best := 0
	for definition in _active_magics(inventory):
		best = maxi(best, definition.magic.death_save_floor)
	return best


## Ring of Mind Shielding / Amulet of Proof: divination cannot inspect the owner.
func divination_blocked(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.divination_blocked:
			return true
	return false


## Helm of Comprehending Languages.
func comprehend_languages(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.comprehend_languages:
			return true
	return false


## Talisman of the Sphere: advantage on checks to control an Annihilation Sphere.
func sphere_control_advantage(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.sphere_control_advantage:
			return true
	return false


## Hat of Disguise.
func disguise_self(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.disguise_self:
			return true
	return false


func has_feather_fall(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.feather_fall:
			return true
	return false


func climb_speed_ft(current_speed: int, inventory: Inventory) -> int:
	var best := 0
	for definition in _active_magics(inventory):
		if definition.magic.climb_speed_equal:
			best = maxi(best, current_speed)
		elif definition.magic.climb_speed_ft > best:
			best = definition.magic.climb_speed_ft
	return best


func swim_speed_ft(current_speed: int, inventory: Inventory) -> int:
	var best := 0
	for definition in _active_magics(inventory):
		if definition.magic.swim_speed_equal:
			best = maxi(best, current_speed)
		elif definition.magic.swim_speed_ft > best:
			best = definition.magic.swim_speed_ft
	return best


func has_water_walking(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.water_walking:
			return true
	return false


func has_water_breathing(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.water_breathing:
			return true
	return false


func darkvision_bonus_ft(inventory: Inventory) -> int:
	var best := 0
	for definition in _active_magics(inventory):
		if definition.magic.darkvision_bonus_ft > best:
			best = definition.magic.darkvision_bonus_ft
	return best


func speed_floor_ft(inventory: Inventory) -> int:
	var best := 0
	for definition in _active_magics(inventory):
		if definition.magic.speed_floor_ft > best:
			best = definition.magic.speed_floor_ft
	return best


func _unarmored_ac_base(inventory: Inventory) -> int:
	var best := 0
	for definition in _active_magics(inventory):
		if definition.magic.unarmored_ac_base > best:
			best = definition.magic.unarmored_ac_base
	return best


func ranged_ac_bonus(inventory: Inventory) -> int:
	var best := 0
	for definition in _active_magics(inventory):
		best = maxi(best, definition.magic.ac_vs_ranged)
	return best


func has_ranged_damage_resistance(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.ranged_damage_resistance:
			return true
	return false


func has_spell_save_advantage(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.spell_save_advantage:
			return true
	return false


func has_spell_turning(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.spell_turning:
			return true
	return false


func has_evasion(inventory: Inventory) -> bool:
	for definition in _active_magics(inventory):
		if definition.magic.evasion:
			return true
	return false


func regeneration_dice(inventory: Inventory) -> String:
	for definition in _active_magics(inventory):
		if not definition.magic.regeneration_dice.is_empty():
			return definition.magic.regeneration_dice
	return ""


func regeneration_interval_sec(inventory: Inventory) -> float:
	for definition in _active_magics(inventory):
		if not definition.magic.regeneration_dice.is_empty():
			return definition.magic.regeneration_interval_sec
	return 0.0


## Equipped, attuned magic definitions in slot order.
func _active_magics(inventory: Inventory) -> Array[ItemDefinition]:
	var out: Array[ItemDefinition] = []
	for slot in slots:
		var uid := int(slots[slot])
		var instance := inventory.find_uid(uid) if inventory != null else null
		if instance == null:
			continue
		var definition := ItemDatabase.find(instance.def_id)
		if definition == null or definition.magic == null:
			continue
		if definition.magic.requires_attunement and uid not in attuned:
			continue
		out.append(definition)
	return out


func armor_class(
	dex_modifier: int,
	unarmored_modifier: int,
	allows_shield: bool,
	inventory: Inventory,
	context: Dictionary
) -> int:
	var armor := equipped_def(ItemTypes.Slot.ARMOR, inventory)
	var armor_instance := equipped_instance(ItemTypes.Slot.ARMOR, inventory)
	var off_hand := equipped_def(ItemTypes.Slot.OFF_HAND, inventory)
	var off_hand_instance := equipped_instance(ItemTypes.Slot.OFF_HAND, inventory)
	var has_shield := off_hand != null \
		and off_hand.category == ItemTypes.Category.ARMOR \
		and off_hand.subcategory == &"shield"
	var armor_id := armor.id if armor != null else &""
	var base := ItemCatalog.armor_class(
		dex_modifier,
		armor_id,
		has_shield,
		unarmored_modifier,
		allows_shield
	)
	var magic_unarmored := _unarmored_ac_base(inventory)
	if magic_unarmored > 0 and not ItemCatalog.is_body_armor(armor_id):
		var shield_bonus := 2 if has_shield else 0
		base = maxi(base, magic_unarmored + dex_modifier + shield_bonus)
	var condition_penalty := 0
	if armor_instance != null and armor_instance.condition == ItemTypes.Condition.DAMAGED:
		condition_penalty += 1
	if has_shield and off_hand_instance != null \
			and off_hand_instance.condition == ItemTypes.Condition.DAMAGED:
		condition_penalty += 1
	return maxi(0, base + total_bonus(&"ac", inventory, context) - condition_penalty)


func to_payload() -> Dictionary:
	var out_slots := {}
	for slot in slots:
		out_slots[String(ItemTypes.slot_key(int(slot)))] = int(slots[slot])
	return {
		"version": 2,
		"slots": out_slots,
		"attuned": attuned.duplicate(),
	}


func apply_payload(data: Dictionary, inventory: Inventory) -> void:
	slots.clear()
	attuned.clear()
	var version := int(data.get("version", 1))
	var raw: Variant = data.get("slots", data)
	if raw is Dictionary:
		for key in raw:
			var slot := ItemTypes.slot_from_key(StringName(str(key)))
			if slot < 0:
				slot = int(LEGACY_SLOT_KEYS.get(StringName(str(key)), ItemTypes.Slot.NONE))
			if slot == ItemTypes.Slot.NONE:
				continue
			var uid := 0
			if version >= 2:
				uid = int(raw[key])
			else:
				var instance := _first_instance_by_def(inventory, StringName(str(raw[key])))
				if instance != null:
					uid = instance.uid
			if uid > 0:
				slots[slot] = uid

	var raw_attuned: Variant = data.get("attuned", [])
	if raw_attuned is Array:
		for value in raw_attuned:
			attuned.append(int(value))
	changed.emit()


func _first_instance_by_def(inventory: Inventory, def_id: StringName) -> ItemInstance:
	if inventory == null or def_id == &"" or def_id == &"unarmed":
		return null
	for instance in inventory.slots:
		if instance.def_id == def_id:
			return instance
	return null


func _requirements_met(definition: ItemDefinition, context: Dictionary) -> bool:
	var requirements := definition.requirements
	if requirements == null:
		return true
	for tag in requirements.proficiency:
		if not _has_proficiency(definition, tag, context):
			return false
	if requirements.strength > 0 \
			and int(context.get("strength", 0)) < requirements.strength:
		return false
	if not requirements.class_ids.is_empty() \
			and StringName(str(context.get("class_id", ""))) not in requirements.class_ids:
		return false
	if not requirements.species_ids.is_empty() \
			and StringName(str(context.get("species_id", ""))) not in requirements.species_ids:
		return false
	if requirements.level > 0 and int(context.get("level", 0)) < requirements.level:
		return false
	if requirements.alignment != &"" \
			and StringName(str(context.get("alignment", ""))) != requirements.alignment:
		return false
	return true


func _has_proficiency(definition: ItemDefinition, tag: StringName, context: Dictionary) -> bool:
	var weapon_training: Array = context.get("weapon_training", [])
	var armor_training: Array = context.get("armor_training", [])
	match tag:
		&"simple", &"martial":
			if tag in weapon_training:
				return true
			if tag == &"martial" and &"martial_light" in weapon_training:
				return &"light" in _weapon_properties(definition)
			return false
		&"martial_light":
			return tag in weapon_training
		&"light_armor":
			return &"light" in armor_training
		&"medium_armor":
			return &"medium" in armor_training
		&"heavy_armor":
			return &"heavy" in armor_training
		&"shield":
			return &"shields" in armor_training
		_:
			return tag in weapon_training or tag in armor_training


func _weapon_properties(definition: ItemDefinition) -> Array[StringName]:
	if definition == null or definition.weapon == null:
		return []
	return definition.weapon.properties


func _condition_met(condition: StringName, inventory: Inventory) -> bool:
	match condition:
		&"", &"always":
			return true
		&"unarmored":
			return equipped_def(ItemTypes.Slot.ARMOR, inventory) == null
		&"no_shield":
			var off_hand := equipped_def(ItemTypes.Slot.OFF_HAND, inventory)
			return off_hand == null \
				or off_hand.category != ItemTypes.Category.ARMOR \
				or off_hand.subcategory != &"shield"
		_:
			return false


func _result(ok: bool, reason: StringName) -> Dictionary:
	return {"ok": ok, "reason": reason}
