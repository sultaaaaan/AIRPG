extends RefCounted

const PORTRAITS := preload("res://assets/portraits.png")
const ICONS := preload("res://assets/relics.png")
const CLASSES := ["barbarian", "bard", "cleric", "druid", "fighter", "monk",
	"paladin", "ranger", "rogue", "sorcerer", "warlock", "wizard"]
const COLORS := ["cbbba4", "84d98c", "77baff", "ce93ff", "ffae53", "ff635a"]
const RARITIES := ["Обычный", "Необычный", "Редкий", "Очень редкий", "Легендарный", "Артефакт"]


static func tile(atlas: Texture2D, index: int) -> AtlasTexture:
	var cell := atlas.get_size() / 4.0
	var result := AtlasTexture.new()
	result.atlas = atlas
	result.region = Rect2(Vector2(index % 4, floori(index / 4.0)) * cell, cell).grow(-4)
	result.filter_clip = true
	return result


static func portrait(id: String) -> Texture2D:
	var index := CLASSES.find(id)
	return tile(PORTRAITS, index if index >= 0 else 14)


static func item_icon(id: String, category: int) -> int:
	var keywords := {"bow":4, "arrow":4, "axe":5, "shield":6, "boot":7, "ring":3,
			"potion":2, "scroll":15, "book":15, "wand":10, "cloak":1}
	for key in keywords:
		if id.contains(key):
			return keywords[key]
	match category:
		ItemTypes.Category.WEAPON: return 0
		ItemTypes.Category.ARMOR, ItemTypes.Category.CLOTHING: return 1
		ItemTypes.Category.CONSUMABLE: return 2
		ItemTypes.Category.MAGIC_ITEM: return 3
		ItemTypes.Category.CURRENCY: return 14
		ItemTypes.Category.MATERIAL: return 11
	return 15


static func decorate_item(button: Button, id: StringName, equipped_slot := false) -> void:
	var definition := ItemDatabase.find(id)
	var rarity := definition.rarity if definition else 0
	var tint := Color(COLORS[rarity])
	button.tooltip_text += "\nРедкость: " + RARITIES[rarity]
	var frame := StyleBoxFlat.new()
	frame.bg_color = Color("100d0e")
	frame.border_color = tint.darkened(0.35)
	frame.set_border_width_all(1 if rarity == 0 else 2)
	frame.set_content_margin_all(2)
	button.add_theme_stylebox_override("normal", frame)
	var category := definition.category if definition else ItemTypes.Category.MISC
	button.icon = tile(ICONS, item_icon(String(id), category))
	button.add_theme_constant_override("icon_max_width", 22 if equipped_slot else 30)
	if not equipped_slot:
		button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
		button.vertical_icon_alignment = VERTICAL_ALIGNMENT_TOP
		button.add_theme_constant_override("h_separation", 0)
		button.add_theme_color_override("font_color", tint)


static func ability_icon(ability: AbilityData) -> int:
	match ability.effect_kind:
		AbilityData.EffectKind.SELF_HEAL, AbilityData.EffectKind.SPELL_HEAL, AbilityData.EffectKind.WILD_SHAPE: return 11
		AbilityData.EffectKind.SELF_BUFF: return 6
		AbilityData.EffectKind.SELF_ATTACK_SURGE: return 5
		AbilityData.EffectKind.SELF_SMITE, AbilityData.EffectKind.DIVINE_SPARK, AbilityData.EffectKind.TURN_UNDEAD: return 8
		AbilityData.EffectKind.SPELL_CONDITION, AbilityData.EffectKind.ABJURE_FOES: return 12
		AbilityData.EffectKind.SPELL_UTILITY: return 15
	return 9 if "fire" in String(ability.id) else 10
