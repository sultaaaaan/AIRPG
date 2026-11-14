class_name BeastProfile
extends Resource
## Read-only stat block of a beast available to Polymorph.
##
## Polymorph replaces the target's combat statistics with these fields while the
## transformation is active. The original values are snapshotted on the creature
## and restored when the form ends.

const KNOWN_SIZES := [
	&"tiny", &"small", &"medium", &"large", &"huge", &"gargantuan",
]

@export var id: StringName = &""
@export var display_name: String = ""
@export var size: StringName = &"medium"
@export var max_hp: int = 1
@export var armor_class: int = 10
@export var speed_ft: int = 30
@export var attack_bonus: int = 0
## Dice expression such as "1d8" or "4d12".
@export var damage_dice: String = "1d6"
@export var damage_bonus: int = 0
@export var damage_type: StringName = &"piercing"
@export var reach_ft: int = 5
@export var initiative_bonus: int = 0
@export var creature_kind: int = 2
@export var level: int = 1


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if id == &"":
		problems.append("beast id is empty")
	if display_name.strip_edges().is_empty():
		problems.append("beast display_name is empty")
	if not (size in KNOWN_SIZES):
		problems.append("beast size '%s' is unknown" % size)
	if max_hp < 1:
		problems.append("beast max_hp must be positive")
	if armor_class < 1:
		problems.append("beast armor_class must be positive")
	if speed_ft < 0:
		problems.append("beast speed_ft cannot be negative")
	var parts := damage_dice.split("d", false, 1)
	if parts.size() != 2 or int(parts[0]) <= 0 or int(parts[1]) <= 0:
		problems.append("beast damage_dice must look like 1d8")
	if reach_ft < 5:
		problems.append("beast reach_ft must be at least 5")
	if creature_kind < 0 or creature_kind > Creature.Kind.PLANT:
		problems.append("beast creature_kind is invalid")
	if level < 1:
		problems.append("beast level must be at least 1")
	return problems
