class_name RandomEffectEntry
extends Resource
## One row of a random-effect table.
##
## A row covers an inclusive roll range, carries narration, and may apply
## structured item effects and/or summon a creature. Rows without mechanics are
## valid: they still report the rolled outcome.

@export_range(1, 100, 1) var min_roll: int = 1
@export_range(1, 100, 1) var max_roll: int = 1
@export_multiline var text: String = ""
## Same dictionaries as ItemUseProfile.effects, applied to the user by default.
@export var effects: Array[Dictionary] = []
## Optional ally created through SummonService when this row is rolled.
@export var summon: SummonProfile


func matches(roll: int) -> bool:
	return roll >= min_roll and roll <= max_roll


func validate(faces: int = 100) -> PackedStringArray:
	var problems := PackedStringArray()
	if min_roll < 1 or max_roll > faces:
		problems.append("random_effect row range %d-%d is outside 1-%d" % [
			min_roll, max_roll, faces,
		])
	if min_roll > max_roll:
		problems.append("random_effect row min_roll exceeds max_roll")
	if text.strip_edges().is_empty():
		problems.append("random_effect row text is empty")
	for effect in effects:
		if not (effect is Dictionary) or str(effect.get("type", "")).is_empty():
			problems.append("random_effect row effect needs a type")
			break
		var apply_to := str(effect.get("apply_to", ""))
		if not apply_to.is_empty() and apply_to != "self":
			problems.append("random_effect row apply_to must be 'self' or empty")
	if summon != null:
		problems.append_array(summon.validate())
	return problems
