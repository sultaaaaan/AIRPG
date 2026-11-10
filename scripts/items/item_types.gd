class_name ItemTypes
extends RefCounted
## Shared vocabulary for item definitions.
##
## Enums are the runtime representation; the string maps are the stable keys used
## by the JSON sources and by network payloads. Numeric enum values are never
## written to disk.

enum Category {
	WEAPON,
	ARMOR,
	CONSUMABLE,
	MAGIC_ITEM,
	GEAR,
	CLOTHING,
	MATERIAL,
	CURRENCY,
	QUEST,
	MISC,
}

enum Rarity {
	COMMON,
	UNCOMMON,
	RARE,
	VERY_RARE,
	LEGENDARY,
	ARTIFACT,
}

## Slot numbers intentionally match the legacy ItemCatalog.Slot values so both
## can be used during the migration.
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

enum Condition {
	NORMAL,
	DAMAGED,
	BROKEN,
}

enum UseAction {
	ACTION,
	BONUS,
	REACTION,
	FREE,
}

enum UseTarget {
	SELF,
	CREATURE,
	POINT,
	NONE,
}

enum Recharge {
	NONE,
	DAWN,
	SHORT_REST,
	LONG_REST,
}

const CATEGORY_KEYS := {
	Category.WEAPON: &"weapon",
	Category.ARMOR: &"armor",
	Category.CONSUMABLE: &"consumable",
	Category.MAGIC_ITEM: &"magic_item",
	Category.GEAR: &"gear",
	Category.CLOTHING: &"clothing",
	Category.MATERIAL: &"material",
	Category.CURRENCY: &"currency",
	Category.QUEST: &"quest",
	Category.MISC: &"misc",
}

const CATEGORY_FROM_KEY := {
	&"weapon": Category.WEAPON,
	&"armor": Category.ARMOR,
	&"consumable": Category.CONSUMABLE,
	&"magic_item": Category.MAGIC_ITEM,
	&"gear": Category.GEAR,
	&"clothing": Category.CLOTHING,
	&"material": Category.MATERIAL,
	&"currency": Category.CURRENCY,
	&"quest": Category.QUEST,
	&"misc": Category.MISC,
}

const RARITY_KEYS := {
	Rarity.COMMON: &"common",
	Rarity.UNCOMMON: &"uncommon",
	Rarity.RARE: &"rare",
	Rarity.VERY_RARE: &"very_rare",
	Rarity.LEGENDARY: &"legendary",
	Rarity.ARTIFACT: &"artifact",
}

const RARITY_FROM_KEY := {
	&"common": Rarity.COMMON,
	&"uncommon": Rarity.UNCOMMON,
	&"rare": Rarity.RARE,
	&"very_rare": Rarity.VERY_RARE,
	&"legendary": Rarity.LEGENDARY,
	&"artifact": Rarity.ARTIFACT,
}

const SLOT_KEYS := {
	Slot.NONE: &"none",
	Slot.HEAD: &"head",
	Slot.CLOAK: &"cloak",
	Slot.ARMOR: &"armor",
	Slot.GLOVES: &"gloves",
	Slot.BOOTS: &"boots",
	Slot.NECKLACE: &"necklace",
	Slot.RING_1: &"ring_1",
	Slot.RING_2: &"ring_2",
	Slot.CLOTHING: &"clothing",
	Slot.MAIN_HAND: &"main_hand",
	Slot.OFF_HAND: &"off_hand",
	Slot.BELT: &"belt",
}

const SLOT_FROM_KEY := {
	&"none": Slot.NONE,
	&"head": Slot.HEAD,
	&"cloak": Slot.CLOAK,
	&"armor": Slot.ARMOR,
	&"gloves": Slot.GLOVES,
	&"boots": Slot.BOOTS,
	&"necklace": Slot.NECKLACE,
	&"ring_1": Slot.RING_1,
	&"ring_2": Slot.RING_2,
	&"clothing": Slot.CLOTHING,
	&"main_hand": Slot.MAIN_HAND,
	&"off_hand": Slot.OFF_HAND,
	&"belt": Slot.BELT,
}

const CONDITION_KEYS := {
	Condition.NORMAL: &"normal",
	Condition.DAMAGED: &"damaged",
	Condition.BROKEN: &"broken",
}

const USE_ACTION_KEYS := {
	UseAction.ACTION: &"action",
	UseAction.BONUS: &"bonus",
	UseAction.REACTION: &"reaction",
	UseAction.FREE: &"free",
}

const USE_ACTION_FROM_KEY := {
	&"action": UseAction.ACTION,
	&"bonus": UseAction.BONUS,
	&"reaction": UseAction.REACTION,
	&"free": UseAction.FREE,
}

const USE_TARGET_KEYS := {
	UseTarget.SELF: &"self",
	UseTarget.CREATURE: &"creature",
	UseTarget.POINT: &"point",
	UseTarget.NONE: &"none",
}

const USE_TARGET_FROM_KEY := {
	&"self": UseTarget.SELF,
	&"creature": UseTarget.CREATURE,
	&"point": UseTarget.POINT,
	&"none": UseTarget.NONE,
}

const RECHARGE_KEYS := {
	Recharge.NONE: &"none",
	Recharge.DAWN: &"dawn",
	Recharge.SHORT_REST: &"short_rest",
	Recharge.LONG_REST: &"long_rest",
}

const RECHARGE_FROM_KEY := {
	&"none": Recharge.NONE,
	&"dawn": Recharge.DAWN,
	&"short_rest": Recharge.SHORT_REST,
	&"long_rest": Recharge.LONG_REST,
}

const REPAIR_REASON_NAMES_RU := {
	&"dead": "персонаж мёртв",
	&"in_combat": "нельзя чинить в бою",
	&"not_owned": "предмет не найден",
	&"not_repairable": "этот предмет нельзя починить",
	&"already_full": "прочность уже полная",
	&"no_tool": "нужен инструмент",
	&"no_material": "нужен материал",
}


static func repair_reason_text(reason: StringName) -> String:
	return str(REPAIR_REASON_NAMES_RU.get(reason, "ремонт недоступен"))

const SUBCATEGORIES := {
	Category.WEAPON: [
		&"simple_melee", &"simple_ranged", &"martial_melee",
		&"martial_ranged", &"ammunition",
	],
	Category.ARMOR: [&"light", &"medium", &"heavy", &"shield"],
	Category.CONSUMABLE: [
		&"potion", &"elixir", &"spell_scroll", &"poison", &"explosive",
		&"alchemical", &"food", &"drink",
	],
	Category.MAGIC_ITEM: [
		&"ring", &"amulet", &"staff", &"wand", &"rod", &"wondrous",
		&"artifact", &"magic_container",
	],
	Category.GEAR: [
		&"tool", &"kit", &"light_source", &"camping", &"container",
		&"climbing", &"lock", &"trap", &"focus", &"spell_component",
		&"instrument", &"gaming_set", &"book", &"document", &"mount",
		&"vehicle_land", &"vehicle_water", &"pack", &"misc_gear",
	],
	Category.CLOTHING: [
		&"everyday", &"traveler", &"robe", &"footwear", &"gloves",
		&"cloak", &"headwear", &"jewelry",
	],
	Category.MATERIAL: [
		&"ore", &"metal", &"gem", &"wood", &"cloth", &"leather",
		&"herb", &"monster_part", &"alchemy",
	],
	Category.CURRENCY: [&"coin", &"gem", &"art_object", &"trade_bar"],
	Category.QUEST: [
		&"key", &"letter", &"map", &"relic", &"plot_artifact",
		&"evidence",
	],
	Category.MISC: [&"trade_good", &"art", &"household", &"other"],
}


static func category_key(value: int) -> StringName:
	return CATEGORY_KEYS.get(value, &"")


static func category_from_key(key: StringName) -> int:
	return int(CATEGORY_FROM_KEY.get(key, -1))


static func rarity_key(value: int) -> StringName:
	return RARITY_KEYS.get(value, &"")


static func rarity_from_key(key: StringName) -> int:
	return int(RARITY_FROM_KEY.get(key, -1))


static func slot_key(value: int) -> StringName:
	return SLOT_KEYS.get(value, &"")


static func slot_from_key(key: StringName) -> int:
	return int(SLOT_FROM_KEY.get(key, -1))


static func use_action_from_key(key: StringName) -> int:
	return int(USE_ACTION_FROM_KEY.get(key, -1))


static func use_target_from_key(key: StringName) -> int:
	return int(USE_TARGET_FROM_KEY.get(key, -1))


static func recharge_from_key(key: StringName) -> int:
	return int(RECHARGE_FROM_KEY.get(key, -1))


static func is_valid_subcategory(category: int, subcategory: StringName) -> bool:
	var allowed: Array = SUBCATEGORIES.get(category, [])
	return subcategory in allowed
