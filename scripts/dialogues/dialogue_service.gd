class_name DialogueService
extends Node
## Server-side dialogue runtime: validates choices, rolls skill checks and runs
## effects. The visible panel is client-side; the server sends it the next node.

signal dialogue_shown(speaker: String, text: String, options: Array)
signal dialogue_closed

const SERVICE_GROUP: StringName = &"dialogue_service"

## Server-only: peer id -> "npc/node" the player is looking at. A second click
## sent before the next node arrives must not run the same option twice.
var _shown: Dictionary = {}


func _ready() -> void:
	add_to_group(SERVICE_GROUP)


## Server-only. Starts a dialogue for the given player and NPC.
func start_dialogue(player: PlayerCharacter, npc: Creature) -> bool:
	if not _is_server_context() or player == null or npc == null:
		return false
	var dialogue_id := StringName(str(npc.get("dialogue_id")))
	var dialogue := DialogueCatalog.find(dialogue_id)
	if dialogue == null:
		return false
	_send_node(player, npc, dialogue, dialogue.start_node)
	return true


@rpc("any_peer", "reliable")
func request_start(npc_name: String) -> void:
	if not _is_server_context():
		return
	var player := _remote_player()
	var npc := _find_npc(npc_name)
	if player == null or npc == null or not _in_reach(player, npc):
		return
	start_dialogue(player, npc)


func request_choice(npc_name: String, node_id: StringName, option_index: int) -> void:
	if _is_server_context():
		_server_choice(npc_name, node_id, option_index)
	else:
		_choice.rpc_id(1, npc_name, node_id, option_index)


@rpc("any_peer", "reliable")
func _choice(npc_name: String, node_id: StringName, option_index: int) -> void:
	if not _is_server_context():
		return
	_server_choice(npc_name, node_id, option_index)


func _server_choice(npc_name: String, node_id: StringName, option_index: int) -> void:
	var player := _local_or_remote_player()
	var npc := _find_npc(npc_name)
	if player == null or npc == null or not _in_reach(player, npc):
		return
	var dialogue := DialogueCatalog.find(StringName(str(npc.get("dialogue_id"))))
	if dialogue == null:
		return
	if _shown.get(player.get_multiplayer_authority(), "") != "%s/%s" % [npc.name, node_id]:
		return
	var node := dialogue.node(node_id)
	if node == null or option_index < 0 or option_index >= node.options.size():
		return
	var option := node.options[option_index]
	var next := option.next_node
	var passed := true
	if option.check_skill != &"":
		var check := player.roll_skill_check(option.check_skill, option.check_dc)
		passed = bool(check.get("success", false))
		next = option.success_node if passed else option.failure_node
		player.notify_combat(
			"Проверка «%s»: %d против КС %d — %s." % [
				option.check_skill, int(check.get("total", 0)),
				option.check_dc, "успех" if passed else "провал",
			],
			passed
		)
	if passed:
		_apply_effect(player, option)
	if next == &"" or option.effect == &"end":
		_close(player)
		return
	_send_node(player, npc, dialogue, next)


func _apply_effect(player: PlayerCharacter, option: DialogueOption) -> void:
	match option.effect:
		&"start_encounter":
			var encounter := get_tree().get_first_node_in_group("encounter_service")
			if encounter != null and encounter.has_method("start_encounter"):
				encounter.start_encounter(StringName(option.effect_value))
		&"give_item":
			var item_id := StringName(option.effect_value)
			var definition := ItemDatabase.find(item_id)
			if definition != null:
				player.server_add_item(item_id, definition.display_name, option.effect_quantity)
		_:
			pass


func _send_node(
	player: PlayerCharacter, npc: Creature,
	dialogue: DialogueDefinition, node_id: StringName
) -> void:
	var node := dialogue.node(node_id)
	if node == null:
		_close(player)
		return
	var options: Array = []
	for option in node.options:
		options.append({
			"text": option.text,
			"check": option.check_skill,
			"dc": option.check_dc,
		})
	var text := node.text
	if dialogue.language != &"" and not player.understands_language(dialogue.language):
		text = "«Незнакомая речь: %s». Понимание языков требует знания языка или шлема понимания языков." % CharacterText.language_name(dialogue.language)
	elif node.reveals_name:
		player.learn_name(dialogue.id)
	var speaker: String = npc.name_for(player) if npc is DialogueNpc else npc.get_display_name()
	var peer_id := player.get_multiplayer_authority()
	_shown[peer_id] = "%s/%s" % [npc.name, node.id]
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		show_node.rpc_id(peer_id, speaker, text, options, str(npc.name), node.id)
	else:
		show_node(speaker, text, options, str(npc.name), node.id)


func _close(player: PlayerCharacter) -> void:
	var peer_id := player.get_multiplayer_authority()
	_shown.erase(peer_id)
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		close_dialogue.rpc_id(peer_id)
	else:
		close_dialogue()


@rpc("authority", "call_local", "reliable")
func show_node(
	speaker: String, text: String, options: Array,
	npc_name: String, node_id: StringName
) -> void:
	dialogue_shown.emit(speaker, text, options, npc_name, node_id)


@rpc("authority", "call_local", "reliable")
func close_dialogue() -> void:
	dialogue_closed.emit()


func _remote_player() -> PlayerCharacter:
	var peer_id := multiplayer.get_remote_sender_id()
	if peer_id == 0:
		peer_id = multiplayer.get_unique_id()
	return _player_for_peer(peer_id)


func _local_or_remote_player() -> PlayerCharacter:
	return _remote_player()


func _player_for_peer(peer_id: int) -> PlayerCharacter:
	var game := get_parent()
	if game == null:
		return null
	var root := game.get_node_or_null("Players")
	if root == null:
		return null
	return root.get_node_or_null(str(peer_id)) as PlayerCharacter


func _find_npc(node_name: String) -> Creature:
	for node in get_tree().get_nodes_in_group("dialogue_npcs"):
		if node is Creature and str(node.name) == node_name:
			return node as Creature
	return null


func _in_reach(player: PlayerCharacter, npc: Creature) -> bool:
	return player.is_alive and player.global_position.distance_to(npc.global_position) <= 4.0


func _is_server_context() -> bool:
	if not multiplayer.has_multiplayer_peer():
		return true
	return multiplayer.is_server()
