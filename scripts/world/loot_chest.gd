class_name LootChest
extends StaticBody3D
## A shared storage chest. One inventory per chest, owned by the server.
##
## All peers have the node (it is part of the arena scene), but only the server
## fills and mutates it. Opening broadcasts the contents; transferring items is
## validated against distance and ownership before both inventories are synced.

@export var chest_id: StringName = &""
@export var display_name: String = "Сундук"
## Hidden caches are invisible and not interactable until a Wand of Secrets
## reveals them. They join `secret_objects`, which the wand effect scans.
@export var hidden: bool = false

const REACH: float = 3.5

## chest_id -> Array of [item_id, display_name, quantity].
const CHEST_LOOT := {
	&"armory": [
		[&"longsword", "Длинный меч", 1],
		[&"greataxe", "Секира", 1],
		[&"longbow", "Длинный лук", 1],
		[&"arrow", "Стрела", 40],
		[&"chain_shirt", "Кольчужная рубаха", 1],
		[&"leather_cap", "Кожаный шлем", 1],
		[&"chain_helm", "Кольчужный шлем", 1],
		[&"travelers_cloak", "Дорожный плащ", 1],
		[&"leather_gloves", "Кожаные перчатки", 1],
		[&"leather_boots", "Кожаные сапоги", 1],
		[&"amulet", "Амулет", 1],
		[&"ring_of_protection", "Кольцо защиты", 1],
		[&"staff_of_swarming_insects", "Посох роя насекомых", 1],
		[&"wand_of_the_war_mage_plus_2", "Жезл боевого мага +2", 1],
		[&"wand_of_the_war_mage_plus_3", "Жезл боевого мага +3", 1],
		[&"ring_of_elemental_command", "Кольцо повелевания элементалями", 1],
	],
	&"supplies": [
		[&"healers_kit", "Набор целителя", 1],
		[&"potion_of_flying", "Зелье полёта", 1],
		[&"bag_of_beans", "Сумка бобов", 1],
		[&"rope", "Верёвка", 1],
		[&"oil", "Масло", 2],
		[&"dagger", "Кинжал", 1],
		[&"javelin", "Метательное копьё", 4],
		[&"leather_armor", "Кожаный доспех", 1],
		[&"leather_cap", "Кожаный шлем", 1],
		[&"travelers_cloak", "Дорожный плащ", 1],
		[&"leather_boots", "Кожаные сапоги", 1],
		[&"rope_of_climbing", "Верёвка лазания", 1],
		[&"decanter_of_endless_water", "Графин бесконечной воды", 1],
		[&"immovable_rod", "Неподвижный стержень", 1],
		[&"wand_of_secrets", "Жезл секретов", 1],
		[&"rations", "Рационы", 2],
		[&"lantern_of_revealing", "Фонарь проявления", 1],
		[&"potion_of_clairvoyance", "Зелье ясновидения", 1],
	],
	&"secret_cache": [
		[&"potion_of_invisibility", "Зелье невидимости", 1],
		[&"ring_of_protection", "Кольцо защиты", 1],
		[&"sending_stones", "Камни посланий", 1],
		[&"bead_of_nourishment", "Бусина питания", 1],
		[&"rations", "Рационы", 2],
		[&"ring_of_x_ray_vision", "Кольцо рентгеновского зрения", 1],
		[&"ring_of_mind_shielding", "Кольцо защиты разума", 1],
		[&"amulet_of_proof_against_detection_and_location", "Амулет защиты от обнаружения", 1],
		[&"helm_of_comprehending_languages", "Шлем понимания языков", 1],
		[&"hat_of_disguise", "Шляпа маскировки", 1],
		[&"ring_of_shooting_stars", "Кольцо падающих звёзд", 1],
		[&"ring_of_three_wishes", "Кольцо трёх желаний", 1],
		[&"mysterious_deck", "Таинственная колода", 1],
		[&"dragon_orb", "Драконий шар", 1],
		[&"wand_of_the_war_mage_plus_1", "Жезл боевого мага +1", 1],
	],
}

@onready var label: Label3D = $Label

var inventory: Inventory = Inventory.new()
var revealed: bool = true


func _ready() -> void:
	add_to_group("loot_chests")
	if hidden:
		add_to_group("secret_objects")
	label.text = display_name
	if _is_server_context():
		_fill_loot()
	_set_revealed_local(not hidden)


func is_available() -> bool:
	return revealed


## Server-only: a Wand of Secrets found this hidden cache.
func reveal() -> void:
	if not hidden or revealed:
		return
	if multiplayer.has_multiplayer_peer():
		_set_revealed.rpc(true)
	else:
		_set_revealed_local(true)


@rpc("authority", "call_local", "reliable")
func _set_revealed(value: bool) -> void:
	_set_revealed_local(value)


func _set_revealed_local(value: bool) -> void:
	revealed = value
	visible = value
	if value:
		add_to_group("interactables")
	else:
		remove_from_group("interactables")

func prompt_text() -> String:
	return "E — открыть «%s»" % display_name


## Session snapshot: the chest's runtime contents.
func export_state() -> Dictionary:
	return inventory.to_payload()


func restore_state(payload: Dictionary) -> void:
	inventory.apply_payload(payload)
	ItemInstance.renumber(inventory)
	_broadcast()


# --- client -> server -------------------------------------------------------

func request_open() -> void:
	if not multiplayer.has_multiplayer_peer() or multiplayer.is_server():
		_request_open()
	else:
		_request_open.rpc_id(1)


func request_take(uid: int, quantity: int = 1, equip := false) -> void:
	if not multiplayer.has_multiplayer_peer() or multiplayer.is_server():
		_request_take(uid, quantity, equip)
	else:
		_request_take.rpc_id(1, uid, quantity, equip)


func request_put(uid: int, quantity: int = 1) -> void:
	if not multiplayer.has_multiplayer_peer() or multiplayer.is_server():
		_request_put(uid, quantity)
	else:
		_request_put.rpc_id(1, uid, quantity)


@rpc("any_peer", "reliable")
func _request_open() -> void:
	if not multiplayer.is_server():
		return
	var player := _requesting_player()
	if player == null or not _in_reach(player):
		return
	_sync_contents.rpc(inventory.to_payload())


@rpc("any_peer", "reliable")
func _request_take(uid: int, quantity: int, equip := false) -> void:
	if not multiplayer.is_server():
		return
	var player := _requesting_player()
	if player == null or not _in_reach(player):
		return

	var taken := inventory.take_uid(uid, maxi(1, quantity))
	if taken == null:
		return

	var leftover := player.server_add_instance(taken, equip)
	if leftover > 0:
		inventory.add_instance(taken)
	_broadcast()


@rpc("any_peer", "reliable")
func _request_put(uid: int, quantity: int) -> void:
	if not multiplayer.is_server():
		return
	var player := _requesting_player()
	if player == null or not _in_reach(player):
		return

	var taken := player.server_take_uid(uid, maxi(1, quantity))
	if taken == null:
		return

	var leftover := inventory.add_instance(taken)
	if leftover > 0:
		player.server_add_instance(taken)
	_broadcast()


# --- server -> clients ------------------------------------------------------

@rpc("authority", "call_local", "reliable")
func _sync_contents(data: Dictionary) -> void:
	inventory.apply_payload(data)


func _broadcast() -> void:
	if multiplayer.has_multiplayer_peer():
		_sync_contents.rpc(inventory.to_payload())


# --- setup / helpers --------------------------------------------------------

func _fill_loot() -> void:
	var entries: Array = CHEST_LOOT.get(chest_id, [])
	for entry in entries:
		inventory.add_item(StringName(entry[0]), str(entry[1]), int(entry[2]))


func _is_server_context() -> bool:
	if not multiplayer.has_multiplayer_peer():
		return true
	return multiplayer.is_server()


func _in_reach(player: PlayerCharacter) -> bool:
	return player.is_alive and player.global_position.distance_to(global_position) <= REACH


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
