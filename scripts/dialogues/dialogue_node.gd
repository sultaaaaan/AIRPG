class_name DialogueNode
extends Resource
## One screen of a dialogue.

@export var id: StringName = &""
@export_multiline var text: String = ""
## The NPC introduces himself here: the hero learns `personal_name`.
@export var reveals_name: bool = false
@export var options: Array[DialogueOption] = []


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if id == &"":
		problems.append("dialogue node id is empty")
	if text.strip_edges().is_empty():
		problems.append("dialogue node '%s' has no text" % id)
	if options.is_empty():
		problems.append("dialogue node '%s' has no options" % id)
	for option in options:
		if option == null:
			problems.append("dialogue node '%s' has a null option" % id)
		else:
			problems.append_array(option.validate())
	return problems
