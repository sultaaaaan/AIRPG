class_name MonsterTrait
extends Resource
## A named trait from a stat block. Mechanics that are implemented carry
## `mechanical = true`; everything else is honest description only.

@export var id: StringName = &""
@export var name: String = ""
@export var description: String = ""
@export var mechanical: bool = false


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if id == &"":
		problems.append("trait id is empty")
	if name.strip_edges().is_empty():
		problems.append("trait '%s' has an empty name" % id)
	if description.strip_edges().is_empty():
		problems.append("trait '%s' has no description" % id)
	return problems
