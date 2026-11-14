class_name MonsterAction
extends Resource
## One attack or a multiattack sequence from an SRD stat block.
##
## `MULTIATTACK` actions spend a single action and then resolve each id listed in
## `multiattack`, in order. Every other kind is a weapon attack.

enum Kind {
	MELEE,
	RANGED,
	MULTIATTACK,
}

const DICE_SEPARATOR := "d"

@export var id: StringName = &""
@export var name: String = ""
@export var kind: Kind = Kind.MELEE
@export var attack_bonus: int = 0
## Reach in feet for melee attacks.
@export var reach_ft: int = 5
## Normal and long range in feet for ranged attacks.
@export var range_normal_ft: int = 0
@export var range_long_ft: int = 0
## Dice expression such as "1d6"; the bonus is added once after the roll.
@export var damage_dice: String = "1d6"
@export var damage_bonus: int = 0
@export var damage_type: StringName = &"bludgeoning"
## Action ids resolved by a MULTIATTACK, repeats allowed.
@export var multiattack: Array[StringName] = []
## Optional on-hit save. Empty `save_ability` means the condition applies
## without a save.
@export var save_ability: StringName = &""
@export var save_dc: int = 0
@export var condition: StringName = &""
## Seconds the condition lasts; combat round timers use 6 s per round.
@export var condition_duration: float = 0.0

@export_group("Ammunition")
## Item id consumed by a ranged attack, e.g. "arrow" or "crossbow_bolts".
## Empty means the attack has no ammunition.
@export var ammunition_id: StringName = &""
@export_range(1, 999, 1) var ammunition_count: int = 20

@export var description: String = ""


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if id == &"":
		problems.append("action id is empty")
	if name.strip_edges().is_empty():
		problems.append("action '%s' has an empty name" % id)
	if kind == Kind.MULTIATTACK:
		if multiattack.is_empty():
			problems.append("multiattack '%s' has no actions" % id)
	else:
		if not damage_dice.strip_edges().is_empty() \
				and not _is_dice(damage_dice.strip_edges()):
			problems.append("action '%s' damage_dice must look like 1d8" % id)
		if damage_dice.strip_edges().is_empty() and condition == &"":
			problems.append("action '%s' has neither damage nor a condition" % id)
		if not damage_dice.strip_edges().is_empty() and damage_type == &"":
			problems.append("action '%s' has no damage type" % id)
		if kind == Kind.MELEE and reach_ft < 5:
			problems.append("action '%s' reach_ft must be at least 5" % id)
		if kind == Kind.RANGED and range_normal_ft <= 0:
			problems.append("action '%s' needs a normal range" % id)
		if kind == Kind.RANGED and range_long_ft < range_normal_ft:
			problems.append("action '%s' long range is shorter than normal" % id)
	if save_ability != &"" and save_dc < 1:
		problems.append("action '%s' has a save without a DC" % id)
	if condition != &"" and condition_duration <= 0.0:
		problems.append("action '%s' condition has no duration" % id)
	if ammunition_id != &"" and ammunition_count < 1:
		problems.append("action '%s' has ammunition with no count" % id)
	if ammunition_id != &"" and kind != Kind.RANGED:
		problems.append("action '%s' has ammunition but is not ranged" % id)
	return problems


static func _is_dice(text: String) -> bool:
	var parts := text.split(DICE_SEPARATOR, false, 1)
	if parts.size() != 2:
		return false
	if not parts[0].is_valid_int() or not parts[1].is_valid_int():
		return false
	return int(parts[0]) > 0 and int(parts[1]) > 0
