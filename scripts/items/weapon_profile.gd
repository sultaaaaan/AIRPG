class_name WeaponProfile
extends Resource
## Combat numbers for a weapon definition. The legacy WeaponTable facade turns
## this into the dictionary combat already understands.

@export var damage: String = ""
@export var damage_type: StringName = &""
@export var properties: Array[StringName] = []
@export var versatile_damage: String = ""
@export var range_normal_ft: int = 0
@export var range_long_ft: int = 0
@export var reach_ft: int = 0
## Exact world-unit range used by the arena prototype. Negative means "derive
## from range_normal_ft using the 1 ft = 0.2 units scale".
@export var range_units: float = -1.0
@export var ammunition_id: StringName = &""
@export var mastery: StringName = &""
@export var ability: StringName = &"strength"
@export var category: StringName = &"simple"
@export var ranged: bool = false


func dice_count() -> int:
	var parts := damage.split("d", false, 1)
	if parts.size() != 2:
		return 0
	return int(parts[0])


func dice_faces() -> int:
	var parts := damage.split("d", false, 1)
	if parts.size() != 2:
		return 0
	return int(parts[1])


func world_range() -> float:
	if range_units >= 0.0:
		return range_units
	return float(range_normal_ft) * 0.2


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if damage.is_empty():
		problems.append("weapon.damage is empty")
	elif dice_count() <= 0 or dice_faces() <= 0:
		problems.append("weapon.damage must look like 1d8")
	if damage_type == &"":
		problems.append("weapon.damage_type is empty")
	if category != &"simple" and category != &"martial":
		problems.append("weapon.category must be simple or martial")
	if ability != &"strength" and ability != &"dexterity":
		problems.append("weapon.ability must be strength or dexterity")
	if range_normal_ft < 0 or range_long_ft < 0 or reach_ft < 0:
		problems.append("weapon ranges cannot be negative")
	return problems
