class_name MagicProfile
extends Resource
## Attunement, charges and passive bonuses for magic items.

const KNOWN_DAMAGE_TYPES := [
	&"acid", &"bludgeoning", &"cold", &"fire", &"force", &"lightning",
	&"necrotic", &"piercing", &"poison", &"psychic", &"radiant",
	&"slashing", &"thunder",
]

@export var requires_attunement: bool = false
@export var attunement_by: Array[StringName] = []
@export var charges_max: int = 0
@export var recharge: int = 0
@export var binds_on_pickup: bool = false
@export var cursed: bool = false
@export var bonuses: Array[BonusEntry] = []
## Damage types this item grants resistance to while equipped and attuned.
@export var resistances: Array[StringName] = []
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
	for damage_type in resistances:
		if damage_type not in KNOWN_DAMAGE_TYPES:
			problems.append("magic.resistances has unknown damage type '%s'" % damage_type)
	return problems
