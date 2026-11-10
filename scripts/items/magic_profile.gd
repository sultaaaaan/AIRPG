class_name MagicProfile
extends Resource
## Attunement, charges and passive bonuses for magic items.

@export var requires_attunement: bool = false
@export var attunement_by: Array[StringName] = []
@export var charges_max: int = 0
@export var recharge: int = 0
@export var binds_on_pickup: bool = false
@export var cursed: bool = false
@export var bonuses: Array[BonusEntry] = []
@export var activated_effects: Array[Dictionary] = []


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if charges_max < 0:
		problems.append("magic.charges_max cannot be negative")
	if recharge < 0 or recharge > ItemTypes.Recharge.LONG_REST:
		problems.append("magic.recharge is invalid")
	for bonus in bonuses:
		if bonus == null or bonus.stat == &"":
			problems.append("every magic bonus needs a stat")
			break
	return problems
