extends RefCounted

const PORTRAITS := preload("res://assets/portraits.png")
const HEROES := preload("res://assets/heroes.png")
const ICONS := preload("res://assets/relics.png")
const CLASSES := ["barbarian", "bard", "cleric", "druid", "fighter", "monk",
	"paladin", "ranger", "rogue", "sorcerer", "warlock", "wizard"]
const COLORS := ["cbbba4", "84d98c", "77baff", "ce93ff", "ffae53", "ff635a"]
const RARITIES := ["Обычный", "Необычный", "Редкий", "Очень редкий", "Легендарный", "Артефакт"]


const BONUS_NAMES := {
	&"attack": "Атака", &"damage": "Урон", &"ac": "КД", &"saving_throws": "Спасброски",
	&"spell_attack": "Атака заклинанием", &"spell_save_dc": "Сложность заклинаний",
	&"passive_perception": "Пассивное восприятие", &"strength": "Сила",
	&"intelligence": "Интеллект", &"constitution": "Телосложение",
}


class ItemButton extends Button:
	func _make_custom_tooltip(for_text: String) -> Object:
		var parts := for_text.split("\n", true, 1)
		var box := VBoxContainer.new()
		var title := Label.new()
		title.text = parts[0]
		title.add_theme_color_override("font_color", Color("efcb91"))
		title.add_theme_font_size_override("font_size", 17)
		box.add_child(title)
		if parts.size() > 1:
			var body := Label.new()
			body.custom_minimum_size.x = 310
			body.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
			body.text = parts[1]
			body.add_theme_font_size_override("font_size", 14)
			box.add_child(body)
		return box


static func tile(atlas: Texture2D, index: int) -> AtlasTexture:
	var cell := Vector2.ONE * (atlas.get_width() / 4.0)
	var result := AtlasTexture.new()
	result.atlas = atlas
	result.region = Rect2(Vector2(index % 4, floori(index / 4.0)) * cell, cell).grow(-4)
	result.filter_clip = true
	return result


static func portrait(id: String, female := false) -> Texture2D:
	var index := CLASSES.find(id)
	if index < 0:
		return tile(PORTRAITS, 14)
	return tile(HEROES, index * 2 + int(female))


static func _set_icon(button: Button, path: String, pixels: int) -> void:
	button.icon = load(path) if ResourceLoader.exists(path) else tile(ICONS, 15)
	button.icon_alignment = HORIZONTAL_ALIGNMENT_CENTER
	button.add_theme_constant_override("icon_max_width", pixels)
	button.add_theme_constant_override("h_separation", 0)
	button.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS


static func empty_slot(button: Button, slot: int) -> void:
	_set_icon(button, "res://assets/items/slots/%s.png" % ItemTypes.slot_key(slot), 44)
	button.add_theme_color_override("icon_normal_color", Color("cdb79788"))
	button.add_theme_color_override("icon_hover_color", Color("efcb91"))


static func decorate_item(button: Button, id: StringName, instance: ItemInstance,
		quantity: int, pixels := 48) -> void:
	var definition := ItemDatabase.find(id)
	var known := instance == null or instance.identified
	var rarity := definition.rarity if known and definition else 0
	var frame := StyleBoxFlat.new()
	frame.bg_color = Color("171414")
	frame.border_color = Color(COLORS[rarity]).darkened(0.45)
	frame.set_border_width_all(1 if rarity == 0 else 2)
	frame.set_content_margin_all(2)
	button.add_theme_stylebox_override("normal", frame)
	var path := "res://assets/items/icons/%s.png" % id
	if definition and not definition.icon_path.is_empty():
		path = definition.icon_path
	if not known:
		path = "res://assets/items/slots/unknown.png"
	_set_icon(button, path, pixels)
	var title := definition.display_name if definition else String(id)
	if instance:
		title = instance.display_name()
	var lines := PackedStringArray([title])
	if known and definition:
		lines.append(RARITIES[rarity])
		var description := ItemCatalog.describe(id)
		if not description.is_empty():
			lines.append(description)
		if definition.weapon:
			var weapon := definition.weapon
			if not definition.description.is_empty() and not weapon.damage.is_empty():
				lines.append("Урон: " + weapon.damage)
			if not weapon.versatile_damage.is_empty():
				lines.append("Двумя руками: " + weapon.versatile_damage)
			if weapon.range_long_ft > 0:
				lines.append("Дальность: %d / %d фт" % [weapon.range_normal_ft, weapon.range_long_ft])
		if definition.armor and not description.contains("КД"):
			var armor := definition.armor
			var prefix := "Бонус к КД: +" if armor.armor_type == &"shield" else "Базовый КД: "
			lines.append(prefix + str(armor.base_ac + armor.magic_bonus))
		if definition.magic:
			for bonus in definition.magic.bonuses:
				if bonus.condition == &"always" and BONUS_NAMES.has(bonus.stat):
					lines.append("%s: %+d" % [BONUS_NAMES[bonus.stat], bonus.value])
			if definition.magic.requires_attunement and not description.to_lower().contains("настройк"):
				lines.append("Требует настройки")
			if instance and instance.charges >= 0:
				lines.append("Заряды: %d/%d" % [instance.charges, definition.magic.charges_max])
		if instance and instance.durability_max() > 0:
			lines.append("Прочность: %d/%d" % [instance.durability, instance.durability_max()])
		lines.append("Вес: %s · Стоимость: %s" % [
			ItemFormat.weight(definition.weight_lb * quantity),
			ItemFormat.money(definition.value_cp * quantity)])
	elif not known:
		lines.append("Свойства неизвестны.")
	if quantity > 1:
		lines.append("Количество: %d" % quantity)
		var count := Label.new()
		count.text = str(quantity)
		count.mouse_filter = Control.MOUSE_FILTER_IGNORE
		count.add_theme_font_size_override("font_size", 12)
		count.add_theme_constant_override("outline_size", 4)
		count.add_theme_color_override("font_outline_color", Color.BLACK)
		button.add_child(count)
		count.set_anchors_and_offsets_preset(Control.PRESET_BOTTOM_RIGHT)
		count.position -= Vector2(3, 1)
	button.tooltip_text = "\n".join(lines)
