class_name ItemUseProfile
extends Resource
## What happens when a consumable or activated item is used.

@export var action: int = 0
@export var target: int = 0
@export var effects: Array[Dictionary] = []
@export var consumes: bool = true
@export var charges_cost: int = 0
@export var range_ft: int = 0
@export var spell_level: int = 0
@export var save_dc: int = 0
## True when the item must be used from the ground (planting, burying, etc.).
@export var requires_ground: bool = false


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if action < 0 or action > ItemTypes.UseAction.FREE:
		problems.append("use.action is invalid")
	if target < 0 or target > ItemTypes.UseTarget.NONE:
		problems.append("use.target is invalid")
	if charges_cost < 0:
		problems.append("use.charges_cost cannot be negative")
	if range_ft < 0:
		problems.append("use.range_ft cannot be negative")
	for effect in effects:
		if not (effect is Dictionary) or str(effect.get("type", "")).is_empty():
			problems.append("every use effect needs a type")
			break
		var apply_to := str(effect.get("apply_to", ""))
		if not apply_to.is_empty() and apply_to != "self":
			problems.append("use effect apply_to must be 'self' or empty")
	return problems
