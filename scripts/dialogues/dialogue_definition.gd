class_name DialogueDefinition
extends Resource
## A branching dialogue authored as data.

@export var id: StringName = &""
@export var display_name: String = ""
## Learned from a node with `reveals_name`; empty when the NPC has no name to tell.
@export var personal_name: String = ""
## Spoken language id; empty means Common and is always understood.
@export var language: StringName = &""
@export var start_node: StringName = &"start"
@export var nodes: Array[DialogueNode] = []


func node(node_id: StringName) -> DialogueNode:
	for entry in nodes:
		if entry != null and entry.id == node_id:
			return entry
	return null


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if id == &"":
		problems.append("dialogue id is empty")
	if display_name.strip_edges().is_empty():
		problems.append("dialogue '%s' has an empty display_name" % id)
	if nodes.is_empty():
		problems.append("dialogue '%s' has no nodes" % id)
		return problems
	var seen := {}
	for node in nodes:
		if node == null:
			problems.append("dialogue '%s' has a null node" % id)
			continue
		problems.append_array(node.validate())
		if node.reveals_name and personal_name.is_empty():
			problems.append("dialogue '%s' reveals a name but has no personal_name" % id)
		if seen.has(node.id):
			problems.append("dialogue '%s' repeats node '%s'" % [id, node.id])
		seen[node.id] = true
	if not seen.has(start_node):
		problems.append("dialogue '%s' start node '%s' is missing" % [id, start_node])
	for node in nodes:
		if node == null:
			continue
		for option in node.options:
			if option == null:
				continue
			var targets: Array[StringName] = [option.next_node, option.success_node, option.failure_node]
			for target in targets:
				if target != &"" and not seen.has(target):
					problems.append("dialogue '%s' option points to missing node '%s'" % [id, target])
	return problems
