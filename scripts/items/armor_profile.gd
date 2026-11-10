class_name ArmorProfile
extends Resource
## Armor and shield numbers. `dex_cap` is -1 when Dexterity is uncapped.

@export var armor_type: StringName = &"light"
@export var base_ac: int = 10
@export var dex_cap: int = -1
@export var strength_req: int = 0
@export var stealth_disadvantage: bool = false
@export var don_time: String = ""
@export var doff_time: String = ""
@export var magic_bonus: int = 0


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if armor_type not in [&"light", &"medium", &"heavy", &"shield"]:
		problems.append("armor.armor_type is invalid")
	if base_ac < 0:
		problems.append("armor.base_ac cannot be negative")
	if dex_cap < -1:
		problems.append("armor.dex_cap must be -1 or greater")
	if strength_req < 0:
		problems.append("armor.strength_req cannot be negative")
	return problems
