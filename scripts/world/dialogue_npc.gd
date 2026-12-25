class_name DialogueNpc
extends Creature
## A non-combat NPC that opens a dialogue on E.
##
## The dialogue itself lives in `data/dialogues`; this node only carries the id
## and the interaction. It is neutral and never attacks.

@export var dialogue_id: StringName = &""

@onready var body: MeshInstance3D = $Body
@onready var name_label: Label3D = $NameLabel
@onready var health_label: Label3D = $HealthLabel


func _ready() -> void:
	faction = Faction.NEUTRAL
	combat_target = false
	max_hp = maxi(1, max_hp)
	add_to_group("dialogue_npcs")
	# Game.gd offers "E" only for this group.
	add_to_group("interactables")
	super._ready()
	if display_name.is_empty():
		display_name = "NPC"
	name_label.text = display_name
	health_label.text = ""


func is_available() -> bool:
	return is_alive and visible


func prompt_text() -> String:
	return "E — поговорить с «%s»" % get_display_name()


func request_dialogue() -> void:
	var service = get_tree().get_first_node_in_group("dialogue_service")
	if service == null:
		return
	if multiplayer.has_multiplayer_peer() and not multiplayer.is_server():
		service.request_start.rpc_id(1, str(name))
		return
	var player := _local_player()
	if player != null:
		service.start_dialogue(player, self)


func _local_player() -> PlayerCharacter:
	for node in get_tree().get_nodes_in_group("players"):
		if node is PlayerCharacter and node.is_multiplayer_authority():
			return node
	return null
