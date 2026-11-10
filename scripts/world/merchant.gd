class_name Merchant
extends StaticBody3D
## Server-authoritative merchant. Stock lives in an Inventory on the server and
## is synced when a player opens the shop. Buy/sell requests validate distance,
## stock, money, weight and free slots.

const REACH: float = 3.5
const BUY_MULTIPLIER: float = 1.0
const SELL_MULTIPLIER: float = 0.5

const STOCK := [
	{"id": &"potion_of_healing", "qty": 3},
	{"id": &"antitoxin", "qty": 3},
	{"id": &"alchemists_fire", "qty": 3},
	{"id": &"spell_scroll_cure_wounds", "qty": 1},
	{"id": &"wand_of_healing", "qty": 1},
	{"id": &"arrow", "qty": 40},
	{"id": &"crossbow_bolts", "qty": 40},
	{"id": &"torch", "qty": 10},
	{"id": &"rope", "qty": 2},
	{"id": &"backpack", "qty": 2},
	{"id": &"smiths_tools", "qty": 1},
	{"id": &"leatherworkers_tools", "qty": 1},
	{"id": &"iron_ingot", "qty": 10},
	{"id": &"linen", "qty": 10},
	{"id": &"healing_herb", "qty": 10},
	{"id": &"vial", "qty": 10},
	{"id": &"oil", "qty": 5},
	{"id": &"rations", "qty": 10},
	{"id": &"shield", "qty": 1},
	{"id": &"longsword", "qty": 1},
	{"id": &"leather_armor", "qty": 1},
]

@export var display_name: String = "Торговец"

@onready var label: Label3D = $Label

var inventory: Inventory = Inventory.new()


func _ready() -> void:
	add_to_group("interactables")
	label.text = display_name
	if _is_server_context():
		_fill_stock()


func is_available() -> bool:
	return true


func prompt_text() -> String:
	return "E — торговец «%s»" % display_name


func request_open() -> void:
	if not multiplayer.has_multiplayer_peer() or multiplayer.is_server():
		_request_open()
	else:
		_request_open.rpc_id(1)


func request_buy(uid: int, quantity: int = 1) -> void:
	if not multiplayer.has_multiplayer_peer() or multiplayer.is_server():
		_request_buy(uid, quantity)
	else:
		_request_buy.rpc_id(1, uid, quantity)


func request_sell(uid: int, quantity: int = 1) -> void:
	if not multiplayer.has_multiplayer_peer() or multiplayer.is_server():
		_request_sell(uid, quantity)
	else:
		_request_sell.rpc_id(1, uid, quantity)


@rpc("any_peer", "reliable")
func _request_open() -> void:
	if not multiplayer.is_server():
		return
	var player := _requesting_player()
	if player == null or not _in_reach(player):
		return
	_sync_stock.rpc(inventory.to_payload())


@rpc("any_peer", "reliable")
func _request_buy(uid: int, quantity: int) -> void:
	if not multiplayer.is_server():
		return
	var player := _requesting_player()
	if player == null or not _in_reach(player):
		return
	var check := can_buy(player, uid, quantity)
	if not bool(check.get("ok", false)):
		player.notify_combat(str(check.get("reason", "Покупка недоступна.")), false)
		return

	var instance: ItemInstance = inventory.find_uid(uid)
	var take := mini(maxi(1, quantity), instance.quantity)
	var definition := ItemDatabase.find(instance.def_id)
	var taken: ItemInstance = inventory.take_uid(uid, take)
	if taken == null:
		return
	var leftover: int = player.server_add_instance(taken)
	if leftover > 0:
		inventory.add_instance(taken)
	var added: int = take - leftover
	if added > 0:
		player.server_adjust_balance(-ItemFormat.buy_price(definition, BUY_MULTIPLIER) * added)
	_broadcast()


@rpc("any_peer", "reliable")
func _request_sell(uid: int, quantity: int) -> void:
	if not multiplayer.is_server():
		return
	var player := _requesting_player()
	if player == null or not _in_reach(player):
		return
	var taken: ItemInstance = player.server_take_uid(uid, quantity)
	if taken == null:
		return
	var original: int = taken.quantity
	var definition := ItemDatabase.find(taken.def_id)
	var leftover: int = inventory.add_instance(taken)
	var sold: int = original - leftover
	if definition != null and sold > 0:
		player.server_adjust_balance(ItemFormat.sell_price(definition, SELL_MULTIPLIER) * sold)
	if leftover > 0:
		player.server_add_instance(taken)
	_broadcast()


func can_buy(player: Node, uid: int, quantity: int) -> Dictionary:
	var instance: ItemInstance = inventory.find_uid(uid)
	if instance == null:
		return _result(false, "Предмет закончился.")
	var definition := ItemDatabase.find(instance.def_id)
	if definition == null:
		return _result(false, "Неизвестный предмет.")
	var take := mini(maxi(1, quantity), instance.quantity)
	var price := ItemFormat.buy_price(definition, BUY_MULTIPLIER) * take
	var player_inventory: Inventory = player.inventory as Inventory
	if player_inventory.balance_cp < price:
		return _result(false, "Недостаточно денег.")
	if player_inventory.total_weight() + definition.weight_lb * take \
			> player.carrying_capacity() + 0.001:
		return _result(false, "Слишком тяжело.")
	if not player_inventory.can_add_item(definition.id, take):
		return _result(false, "Нет места в рюкзаке.")
	return _result(true, "")


func can_sell(player: Node, uid: int, quantity: int) -> Dictionary:
	var player_inventory: Inventory = player.inventory as Inventory
	var instance: ItemInstance = player_inventory.find_uid(uid)
	if instance == null:
		return _result(false, "Предмет не найден.")
	var definition := ItemDatabase.find(instance.def_id)
	if definition == null:
		return _result(false, "Неизвестный предмет.")
	var take := mini(maxi(1, quantity), instance.quantity)
	if not inventory.can_add_item(definition.id, take):
		return _result(false, "У торговца нет места.")
	return _result(true, "")




@rpc("authority", "call_local", "reliable")
func _sync_stock(data: Dictionary) -> void:
	inventory.apply_payload(data)


func _broadcast() -> void:
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		_sync_stock.rpc(inventory.to_payload())


func _fill_stock() -> void:
	for entry in STOCK:
		inventory.add_item(
			StringName(str(entry.get("id", ""))),
			"",
			maxi(1, int(entry.get("qty", 1)))
		)


func _is_server_context() -> bool:
	if not multiplayer.has_multiplayer_peer():
		return true
	return multiplayer.is_server()


func _in_reach(player: Node) -> bool:
	return player.is_alive and player.global_position.distance_to(global_position) <= REACH


func _requesting_player() -> Node:
	var peer_id := multiplayer.get_remote_sender_id()
	if peer_id == 0:
		peer_id = multiplayer.get_unique_id()
	var players := _players_root()
	if players == null:
		return null
	return players.get_node_or_null(str(peer_id))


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


func _result(ok: bool, reason: String) -> Dictionary:
	return {"ok": ok, "reason": reason}
