class_name ItemCatalog
extends RefCounted
## Static catalogue for the inventory prototype.
##
## Starting gear is authored as `EquipmentEntry` subresources inside class and
## background packs, keyed by stable item ids. This table adds the metadata the
## inventory UI needs (category, stacking, description) without migrating the
## whole content set to individual ItemData resources. Weapon numbers stay in
## WeaponTable so combat has a single source of truth.

enum Category {
	WEAPON,
	ARMOR,
	CLOTHING,
	SHIELD,
	HEAD,
	CLOAK,
	GLOVES,
	BOOTS,
	NECKLACE,
	RING,
	AMMO,
	PACK,
	FOCUS,
	TOOL,
	CONSUMABLE,
	GEAR,
	TREASURE,
}

## Equipment slots a slot grid can equip into.
enum Slot {
	NONE,
	HEAD,
	CLOAK,
	ARMOR,
	GLOVES,
	BOOTS,
	NECKLACE,
	RING_1,
	RING_2,
	CLOTHING,
	MAIN_HAND,
	OFF_HAND,
	BELT,
}

const SLOT_NAMES_RU := {
	Slot.HEAD: "Голова",
	Slot.CLOAK: "Плащ",
	Slot.ARMOR: "Броня",
	Slot.GLOVES: "Перчатки",
	Slot.BOOTS: "Ботинки",
	Slot.NECKLACE: "Ожерелье",
	Slot.RING_1: "Кольцо 1",
	Slot.RING_2: "Кольцо 2",
	Slot.CLOTHING: "Одежда",
	Slot.MAIN_HAND: "Правая рука",
	Slot.OFF_HAND: "Левая рука",
	Slot.BELT: "Пояс",
}

## Fixed order for the character equipment grid.
const EQUIPMENT_SLOT_ORDER := [
	Slot.HEAD,
	Slot.CLOAK,
	Slot.ARMOR,
	Slot.GLOVES,
	Slot.BOOTS,
	Slot.NECKLACE,
	Slot.RING_1,
	Slot.RING_2,
	Slot.CLOTHING,
	Slot.BELT,
	Slot.MAIN_HAND,
	Slot.OFF_HAND,
]

const CATEGORY_NAMES_RU := {
	Category.WEAPON: "Оружие",
	Category.ARMOR: "Доспехи",
	Category.CLOTHING: "Одежда",
	Category.SHIELD: "Щиты",
	Category.HEAD: "Головные уборы",
	Category.CLOAK: "Плащи",
	Category.GLOVES: "Перчатки",
	Category.BOOTS: "Обувь",
	Category.NECKLACE: "Ожерелья",
	Category.RING: "Кольца",
	Category.AMMO: "Боеприпасы",
	Category.PACK: "Наборы",
	Category.FOCUS: "Фокусы",
	Category.TOOL: "Инструменты",
	Category.CONSUMABLE: "Расходники",
	Category.GEAR: "Снаряжение",
	Category.TREASURE: "Ценности",
}

## Display order for grouped lists.
const CATEGORY_ORDER := [
	Category.WEAPON,
	Category.ARMOR,
	Category.CLOTHING,
	Category.SHIELD,
	Category.HEAD,
	Category.CLOAK,
	Category.GLOVES,
	Category.BOOTS,
	Category.NECKLACE,
	Category.RING,
	Category.AMMO,
	Category.FOCUS,
	Category.TOOL,
	Category.CONSUMABLE,
	Category.PACK,
	Category.GEAR,
	Category.TREASURE,
]

const ARMOR_IDS := [
	&"leather_armor", &"studded_leather_armor", &"chain_shirt", &"chain_mail",
]
const CLOTHING_IDS := [
	&"travelers_clothes", &"fine_clothes", &"robe", &"costume",
]
const SHIELD_IDS := [&"shield"]
const HEAD_IDS := [&"leather_cap", &"chain_helm", &"helm"]
const CLOAK_IDS := [&"travelers_cloak", &"cloak", &"cloak_of_protection"]
const GLOVES_IDS := [&"leather_gloves", &"gloves"]
const BOOTS_IDS := [&"leather_boots", &"boots"]
const NECKLACE_IDS := [&"amulet", &"necklace", &"amulet_of_health"]
const RING_IDS := [&"ring", &"ring_of_protection"]
const AMMO_IDS := [&"arrow", &"crossbow_bolts"]
const FOCUS_IDS := [&"arcane_focus", &"druidic_focus", &"holy_symbol", &"musical_instrument"]
const TOOL_IDS := [
	&"artisan_tools", &"artisans_tools", &"calligraphers_supplies",
	&"carpenters_tools", &"cartographers_tools", &"forgery_kit",
	&"gaming_set", &"herbalism_kit", &"healers_kit", &"navigators_tools",
	&"thieves_tools", &"spellbook",
]

## Ids that stack in one slot. Everything else is one item per slot.
const STACK_OVERRIDES := {
	&"arrow": 999,
	&"crossbow_bolts": 999,
	&"javelin": 20,
	&"oil": 10,
	&"parchment": 50,
	&"perfume": 5,
	&"iron_pot": 5,
}


static func category(item_id: StringName) -> Category:
	var definition := ItemDatabase.find(item_id)
	if definition != null:
		return _category_from_definition(definition)
	return _category_legacy(item_id)


static func category_name(item_id: StringName) -> String:
	return CATEGORY_NAMES_RU.get(category(item_id), "Снаряжение")


## Primary equipment slot this item occupies, or NONE for non-equipment.
static func equip_slot(item_id: StringName) -> Slot:
	var slots := equip_slots_for(item_id)
	return slots[0] if not slots.is_empty() else Slot.NONE


## Every slot this item can occupy. Rings have two, weapons two hands.
static func equip_slots_for(item_id: StringName) -> Array[int]:
	var definition := ItemDatabase.find(item_id)
	if definition != null:
		var out: Array[int] = []
		out.assign(definition.equip_slots)
		return out
	return _equip_slots_legacy(item_id)


static func is_equipment(item_id: StringName) -> bool:
	return not equip_slots_for(item_id).is_empty()


## [base AC, max DEX bonus] where -1 means uncapped.
const ARMOR_STATS := {
	&"leather_armor": [11, -1],
	&"studded_leather_armor": [12, -1],
	&"chain_shirt": [13, 2],
	&"chain_mail": [16, 0],
}
const SHIELD_BONUS := 2


## Shared AC arithmetic for the character builder and the runtime equipment.
## `unarmored_modifier` is 0 when the class has no Unarmored Defense.
static func armor_class(
	dex_modifier: int,
	armor_id: StringName,
	has_shield: bool,
	unarmored_modifier: int,
	allows_shield: bool
) -> int:
	var definition := ItemDatabase.find(armor_id)
	if definition != null and definition.armor != null \
			and definition.armor.armor_type != &"shield":
		var profile := definition.armor
		var dex_part := dex_modifier if profile.dex_cap < 0 else mini(dex_modifier, profile.dex_cap)
		return profile.base_ac + dex_part + (SHIELD_BONUS if has_shield else 0)

	if ARMOR_STATS.has(armor_id):
		var row: Array = ARMOR_STATS[armor_id]
		var dex_part := dex_modifier if int(row[1]) < 0 else mini(dex_modifier, int(row[1]))
		return int(row[0]) + dex_part + (SHIELD_BONUS if has_shield else 0)

	var base := 10 + dex_modifier
	if allows_shield or not has_shield:
		base += unarmored_modifier
	if has_shield:
		base += SHIELD_BONUS
	return base


## True for body armor (light/medium/heavy), false for shields and non-armor.
static func is_body_armor(item_id: StringName) -> bool:
	var definition := ItemDatabase.find(item_id)
	return definition != null and definition.armor != null \
		and definition.armor.armor_type != &"shield"


static func stack_size(item_id: StringName) -> int:
	var definition := ItemDatabase.find(item_id)
	if definition != null:
		return maxi(1, definition.max_stack)
	return int(STACK_OVERRIDES.get(item_id, 1))


static func is_weapon(item_id: StringName) -> bool:
	return WeaponTable.has_weapon(item_id)


## Short stat line shown under an inventory row.
static func describe(item_id: StringName) -> String:
	if item_id == &"unarmed":
		return "1к1 · рукопашная · СИЛ"
	var definition := ItemDatabase.find(item_id)
	if definition != null and not definition.description.is_empty():
		return definition.description
	if WeaponTable.has_weapon(item_id):
		var weapon := WeaponTable.get_weapon(item_id)
		var parts := PackedStringArray()
		parts.append("%dк%d" % [int(weapon.get("count", 1)), int(weapon.get("faces", 1))])
		if bool(weapon.get("ranged", false)):
			parts.append("дистанция %d фт" % int(float(weapon.get("range", 0.0)) / 0.2))
		else:
			parts.append("рукопашная")
		parts.append(_weapon_ability_label(weapon))
		if bool(weapon.get("finesse", false)):
			parts.append("фехтовальное")
		if bool(weapon.get("light", false)):
			parts.append("лёгкое")
		return " · ".join(parts)

	var cat := category(item_id)
	match cat:
		Category.ARMOR:
			return _armor_description(item_id)
		Category.CLOTHING:
			return "Одежда · не влияет на КД"
		Category.SHIELD:
			return "+2 к КД, пока щит экипирован"
		Category.HEAD:
			return "Головной убор"
		Category.CLOAK:
			return "Плащ"
		Category.GLOVES:
			return "Перчатки"
		Category.BOOTS:
			return "Обувь"
		Category.NECKLACE:
			return "Ожерелье"
		Category.RING:
			return "Кольцо"
		Category.AMMO:
			return "Боеприпасы для дальнобойного оружия"
		Category.PACK:
			return "Готовый набор снаряжения"
		Category.FOCUS:
			return "Заклинательный фокус"
		Category.TOOL:
			return "Инструменты / набор"
		_:
			return "Снаряжение"


static func _weapon_ability_label(weapon: Dictionary) -> String:
	if bool(weapon.get("ranged", false)):
		return "ЛОВ"
	if bool(weapon.get("finesse", false)):
		return "СИЛ/ЛОВ"
	return "СИЛ" if str(weapon.get("ability", "strength")) == "strength" else "ЛОВ"


static func _armor_description(item_id: StringName) -> String:
	match item_id:
		&"leather_armor":
			return "Лёгкий доспех · КД 11 + ЛОВ"
		&"studded_leather_armor":
			return "Лёгкий доспех · КД 12 + ЛОВ"
		&"chain_shirt":
			return "Средний доспех · КД 13 + ЛОВ (макс. 2)"
		&"chain_mail":
			return "Тяжёлый доспех · КД 16"
		_:
			return "Доспех"


## Maps the new category/subcategory vocabulary back to the UI's legacy
## category enum. Equipment slots win over category so a magic ring still
## groups under "Кольца".
static func _category_from_definition(definition: ItemDefinition) -> Category:
	if not definition.equip_slots.is_empty():
		for slot in definition.equip_slots:
			match slot:
				ItemTypes.Slot.HEAD:
					return Category.HEAD
				ItemTypes.Slot.CLOAK:
					return Category.CLOAK
				ItemTypes.Slot.ARMOR:
					return Category.ARMOR
				ItemTypes.Slot.GLOVES:
					return Category.GLOVES
				ItemTypes.Slot.BOOTS:
					return Category.BOOTS
				ItemTypes.Slot.NECKLACE:
					return Category.NECKLACE
				ItemTypes.Slot.RING_1, ItemTypes.Slot.RING_2:
					return Category.RING
				ItemTypes.Slot.CLOTHING:
					return Category.CLOTHING
				ItemTypes.Slot.MAIN_HAND, ItemTypes.Slot.OFF_HAND:
					if definition.category == ItemTypes.Category.ARMOR \
							and definition.subcategory == &"shield":
						return Category.SHIELD
					if definition.subcategory == &"ammunition":
						return Category.AMMO
					return Category.WEAPON
				ItemTypes.Slot.BELT:
					return Category.GEAR

	match definition.category:
		ItemTypes.Category.WEAPON:
			return Category.AMMO if definition.subcategory == &"ammunition" else Category.WEAPON
		ItemTypes.Category.ARMOR:
			return Category.SHIELD if definition.subcategory == &"shield" else Category.ARMOR
		ItemTypes.Category.CONSUMABLE:
			return Category.CONSUMABLE
		ItemTypes.Category.MAGIC_ITEM:
			return Category.TREASURE
		ItemTypes.Category.GEAR:
			if definition.subcategory == &"pack":
				return Category.PACK
			if definition.subcategory == &"focus":
				return Category.FOCUS
			if definition.subcategory in [&"tool", &"kit", &"gaming_set", &"instrument"]:
				return Category.TOOL
			return Category.GEAR
		ItemTypes.Category.CLOTHING:
			match definition.subcategory:
				&"footwear":
					return Category.BOOTS
				&"gloves":
					return Category.GLOVES
				&"cloak":
					return Category.CLOAK
				&"headwear":
					return Category.HEAD
				_:
					return Category.CLOTHING
		ItemTypes.Category.CURRENCY:
			return Category.TREASURE
		_:
			return Category.GEAR


## Fallback for ids that have no ItemDefinition yet. Keeps unknown ids behaving
## exactly like the old hardcoded catalogue.
static func _category_legacy(item_id: StringName) -> Category:
	if WeaponTable.has_weapon(item_id):
		return Category.WEAPON
	if item_id in ARMOR_IDS:
		return Category.ARMOR
	if item_id in CLOTHING_IDS:
		return Category.CLOTHING
	if item_id in SHIELD_IDS:
		return Category.SHIELD
	if item_id in HEAD_IDS:
		return Category.HEAD
	if item_id in CLOAK_IDS:
		return Category.CLOAK
	if item_id in GLOVES_IDS:
		return Category.GLOVES
	if item_id in BOOTS_IDS:
		return Category.BOOTS
	if item_id in NECKLACE_IDS:
		return Category.NECKLACE
	if item_id in RING_IDS:
		return Category.RING
	if item_id in AMMO_IDS:
		return Category.AMMO
	if item_id in FOCUS_IDS:
		return Category.FOCUS
	if item_id in TOOL_IDS:
		return Category.TOOL
	if String(item_id).ends_with("_pack"):
		return Category.PACK
	return Category.GEAR


static func _equip_slots_legacy(item_id: StringName) -> Array[int]:
	match category(item_id):
		Category.WEAPON:
			return [Slot.MAIN_HAND, Slot.OFF_HAND]
		Category.SHIELD:
			return [Slot.OFF_HAND]
		Category.ARMOR:
			return [Slot.ARMOR]
		Category.CLOTHING:
			return [Slot.CLOTHING]
		Category.HEAD:
			return [Slot.HEAD]
		Category.CLOAK:
			return [Slot.CLOAK]
		Category.GLOVES:
			return [Slot.GLOVES]
		Category.BOOTS:
			return [Slot.BOOTS]
		Category.NECKLACE:
			return [Slot.NECKLACE]
		Category.RING:
			return [Slot.RING_1, Slot.RING_2]
		_:
			return []
