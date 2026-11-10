class_name ItemRequirements
extends Resource
## Restrictions checked by the server before an item can be equipped or used.
## Empty values mean "no restriction".

@export var proficiency: Array[StringName] = []
@export var strength: int = 0
@export var class_ids: Array[StringName] = []
@export var species_ids: Array[StringName] = []
@export var level: int = 0
@export var alignment: StringName = &""


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if strength < 0:
		problems.append("requirements.strength cannot be negative")
	if level < 0:
		problems.append("requirements.level cannot be negative")
	return problems
