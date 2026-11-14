class_name DialogueOption
extends Resource
## One reply in a dialogue node.
##
## A skill check rolls on the server and picks `success_node` or `failure_node`.
## Effects run only when the option is actually taken (and on success for a
## check).

@export var text: String = ""
@export var next_node: StringName = &""
@export var check_skill: StringName = &""
@export_range(0, 30, 1) var check_dc: int = 0
@export var success_node: StringName = &""
@export var failure_node: StringName = &""
## "end", "start_encounter" or "give_item".
@export var effect: StringName = &""
@export var effect_value: String = ""
@export_range(1, 99, 1) var effect_quantity: int = 1


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if text.strip_edges().is_empty():
		problems.append("dialogue option has no text")
	if check_skill != &"":
		if check_dc < 1:
			problems.append("dialogue check has no DC")
		if success_node == &"" or failure_node == &"":
			problems.append("dialogue check has no success/failure node")
	if effect == &"start_encounter" and EncounterCatalog.find(StringName(effect_value)) == null:
		problems.append("dialogue option references unknown encounter '%s'" % effect_value)
	if effect == &"give_item" and ItemDatabase.find(StringName(effect_value)) == null:
		problems.append("dialogue option references unknown item '%s'" % effect_value)
	return problems
