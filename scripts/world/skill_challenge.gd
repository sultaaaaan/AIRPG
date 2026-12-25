class_name SkillChallenge
extends StaticBody3D
## An interactable that asks one player for an active skill check.
##
## The server rolls d20 + the player's skill bonus (including equipment such as
## Boots of Elvenkind / Gloves of Thievery), reports the result to that player
## and, on success, marks the challenge complete and grants an optional item.
## Interact with E; the generic prompt is handled by Game.gd.

const REACH: float = 3.5

@export var display_name: String = "Проверка"
@export var skill: StringName = &"perception"
@export var dc: int = 12
@export var success_text: String = ""
@export var reward_item_id: StringName = &""
@export var reward_item_name: String = ""
@export var reward_quantity: int = 1

@onready var label: Label3D = $Label
@onready var collision_shape: CollisionShape3D = $CollisionShape3D

var completed: bool = false


func _ready() -> void:
	add_to_group("interactables")
	label.text = display_name
	if dc <= 0:
		dc = 12


func is_available() -> bool:
	return not completed


func skill_name() -> String:
	return str(CharacterText.SKILL_NAMES_RU.get(skill, skill))


func prompt_text() -> String:
	return "E — %s: проверка «%s» (Сл %d)" % [display_name, skill_name(), dc]


# --- client -> server -------------------------------------------------------

func request_attempt() -> void:
	if not multiplayer.has_multiplayer_peer() or multiplayer.is_server():
		_request_attempt()
	else:
		_request_attempt.rpc_id(1)


@rpc("any_peer", "reliable")
func _request_attempt() -> void:
	if not multiplayer.is_server() or completed:
		return
	var player := _requesting_player()
	if player == null or not player.is_alive or player.is_dying() or player.is_stable():
		return
	if player.global_position.distance_to(global_position) > REACH:
		return
	attempt(player)


## Server-side resolution. `rng` is optional so smoke tests can force rolls.
func attempt(player: PlayerCharacter, rng: RandomNumberGenerator = null) -> Dictionary:
	if player == null or completed:
		return {"ok": false}
	var result := player.roll_skill_check(skill, dc, rng)
	var total := int(result.get("total", 0))
	var natural := int(result.get("natural", 0))
	var details := "«%s»: проверка «%s» %d против Сл %d (d20 %d)." % [
		display_name, skill_name(), total, dc, natural,
	]
	if bool(result.get("success", false)):
		if not _grant_reward(player):
			player.notify_combat(details + " Успех, но в рюкзаке нет места.", false)
			result["success"] = false
			return result
		completed = true
		_set_completed_local(true)
		if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
			_set_completed.rpc(true)
		var text := details + " Успех."
		if not success_text.is_empty():
			text += " " + success_text
		player.notify_combat(text, true)
	else:
		player.notify_combat(details + " Неудача.", false)
	return result


# --- server -> clients ------------------------------------------------------

@rpc("authority", "call_local", "reliable")
func _set_completed(value: bool) -> void:
	_set_completed_local(value)


func _set_completed_local(value: bool) -> void:
	completed = value
	visible = not value
	# A solved trap or box is gone from the world, so it must not block the way.
	collision_shape.set_deferred("disabled", value)


# --- helpers ----------------------------------------------------------------

func _grant_reward(player: PlayerCharacter) -> bool:
	if reward_item_id == &"" or reward_quantity <= 0:
		return true
	var item_name := reward_item_name
	if item_name.is_empty():
		var definition := ItemDatabase.find(reward_item_id)
		item_name = definition.display_name if definition != null else String(reward_item_id)
	var leftover := player.server_add_item(reward_item_id, item_name, reward_quantity)
	return leftover <= 0


func _requesting_player() -> PlayerCharacter:
	var peer_id := multiplayer.get_remote_sender_id()
	if peer_id == 0:
		peer_id = multiplayer.get_unique_id()
	var players := _players_root()
	if players == null:
		return null
	return players.get_node_or_null(str(peer_id)) as PlayerCharacter


func _players_root() -> Node:
	var scene := get_tree().current_scene
	if scene != null:
		var node := scene.get_node_or_null("Players")
		if node != null:
			return node
	var current: Node = get_parent()
	while current != null:
		var node := current.get_node_or_null("Players")
		if node != null:
			return node
		current = current.get_parent()
	return null
