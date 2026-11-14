class_name ItemDefinition
extends Resource
## Read-only item type. Runtime state lives in ItemInstance, never here.

@export var id: StringName = &""
@export var display_name: String = ""
@export var display_name_en: String = ""
@export var description: String = ""
@export var category: int = ItemTypes.Category.MISC
@export var subcategory: StringName = &""
@export var tags: Array[StringName] = []
@export var rarity: int = ItemTypes.Rarity.COMMON
@export var weight_lb: float = 0.0
@export var value_cp: int = 0
@export var max_stack: int = 1
@export_range(0, 1000, 1) var durability_max: int = 0
@export var equip_slots: Array[int] = []
@export var requirements: ItemRequirements
@export var weapon: WeaponProfile
@export var armor: ArmorProfile
@export var use: ItemUseProfile
@export var magic: MagicProfile
@export var summon: SummonProfile
@export var random_effect: RandomEffectTable
@export var container: ContainerProfile
@export var icon_path: String = ""


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if id == &"":
		problems.append("id is empty")
	if display_name.is_empty():
		problems.append("display_name is empty")
	if category < 0 or category > ItemTypes.Category.MISC:
		problems.append("category is invalid")
	if not ItemTypes.is_valid_subcategory(category, subcategory):
		problems.append("subcategory '%s' does not belong to category %s" % [
			subcategory, ItemTypes.category_key(category),
		])
	if rarity < 0 or rarity > ItemTypes.Rarity.ARTIFACT:
		problems.append("rarity is invalid")
	if weight_lb < 0.0:
		problems.append("weight_lb cannot be negative")
	if value_cp < 0:
		problems.append("value_cp cannot be negative")
	if max_stack < 1:
		problems.append("max_stack must be at least 1")
	if durability_max < 0:
		problems.append("durability_max cannot be negative")

	for slot in equip_slots:
		if ItemTypes.slot_key(slot) == &"" or slot == ItemTypes.Slot.NONE:
			problems.append("unknown equip slot %d" % slot)

	if requirements == null:
		problems.append("requirements resource is missing")
	else:
		problems.append_array(requirements.validate())

	if category == ItemTypes.Category.WEAPON and subcategory != &"ammunition":
		if weapon == null:
			problems.append("weapon profile is missing")
	if category == ItemTypes.Category.ARMOR and armor == null:
		problems.append("armor profile is missing")
	if weapon != null:
		problems.append_array(weapon.validate())
	if armor != null:
		problems.append_array(armor.validate())
	if use != null:
		problems.append_array(use.validate())
	if magic != null:
		problems.append_array(magic.validate())
	if summon != null:
		if use == null:
			problems.append("summon requires a use profile")
		problems.append_array(summon.validate())
	if random_effect != null:
		if use == null:
			problems.append("random_effect requires a use profile")
		problems.append_array(random_effect.validate())
	if container != null:
		problems.append_array(container.validate())

	if not icon_path.is_empty() and not icon_path.begins_with("res://"):
		problems.append("icon_path must start with res://")
	return problems


func has_tag(tag: StringName) -> bool:
	return tag in tags


func is_magical() -> bool:
	return has_tag(&"magical") or rarity != ItemTypes.Rarity.COMMON
