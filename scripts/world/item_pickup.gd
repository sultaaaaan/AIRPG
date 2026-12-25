class_name ItemPickup
extends Node3D
## A ground item the player can pick up with E.
##
## The node exists on every peer (it is part of the arena scene); the server
## owns the `taken` flag and the player's inventory. Clients only send intent.

@export var item_id: StringName = &""
@export var display_name: String = ""
@export var quantity: int = 1

@onready var label: Label3D = $Label

var taken: bool = false
## Server-owned state for dropped items. Pre-placed pickups may leave this null
## and get an instance only when someone picks them up.
var instance: ItemInstance = null


func _ready() -> void:
	add_to_group("interactables")
	if instance != null:
		_apply_instance_fields()
	if display_name.is_empty():
		display_name = String(item_id)
	if quantity < 1:
		quantity = 1
	_update_label()


func setup_instance(value: ItemInstance) -> void:
	instance = value
	if instance != null:
		_apply_instance_fields()
	_update_label()


func _apply_instance_fields() -> void:
	item_id = instance.def_id
	display_name = instance.display_name()
	quantity = instance.quantity


func is_available() -> bool:
	return not taken


func prompt_text() -> String:
	if quantity > 1:
		return "E — подобрать «%s» ×%d" % [display_name, quantity]
	return "E — подобрать «%s»" % display_name


func request(equip := false) -> void:
	if not multiplayer.has_multiplayer_peer() or multiplayer.is_server():
		_request_pickup(equip)
	else:
		_request_pickup.rpc_id(1, equip)


@rpc("any_peer", "reliable")
func _request_pickup(equip := false) -> void:
	if not multiplayer.is_server() or taken:
		return
	var player := _requesting_player()
	if player == null or not player.is_alive:
		return
	if player.global_position.distance_to(global_position) > 3.0:
		return

	if instance == null:
		var definition := ItemDatabase.find(item_id)
		if definition != null:
			instance = ItemInstance.create(definition, quantity)
		else:
			instance = ItemInstance.from_legacy(item_id, display_name, quantity)

	var original := instance.quantity
	var leftover := player.server_add_instance(instance, equip)
	if leftover <= 0:
		_set_taken.rpc(true)
	elif leftover < original:
		# The inventory took part of the stack; keep the rest on the ground.
		quantity = leftover
		instance.quantity = leftover
		_set_remaining.rpc(leftover)


## Server-only: puts a pre-placed pickup back to its saved state on every peer.
## Zero means it was already taken.
func restore_quantity(value: int) -> void:
	instance = null
	_set_taken.rpc(value <= 0)
	if value > 0:
		_set_remaining.rpc(value)


@rpc("authority", "call_local", "reliable")
func _set_remaining(value: int) -> void:
	quantity = maxi(0, value)
	if instance != null:
		instance.quantity = quantity
	_update_label()


@rpc("authority", "call_local", "reliable")
func _set_taken(value: bool) -> void:
	taken = value
	visible = not value


func _update_label() -> void:
	if not is_instance_valid(label):
		return
	label.text = display_name if quantity <= 1 else "%s ×%d" % [display_name, quantity]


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
