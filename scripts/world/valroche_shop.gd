class_name ValrocheShop
extends Merchant
## Goods of one workplace in Valroche. The trader is a townsman (valroche_people.gd), this node
## keeps the stock on the server and trades while the workplace is open.

var game: Node
var number := 0
var goods: Array = []
## Hours of the trader.
var opens := 8.0
var closes := 18.0


func _init() -> void:
	# Merchant writes its name on this board, here the townsman stands instead.
	var board := Label3D.new()
	board.name = "Label"
	board.visible = false
	add_child(board)


func _ready() -> void:
	super()
	# Trade begins with a talk, not with the nearest thing on E.
	remove_from_group("interactables")


func is_open() -> bool:
	return fposmod(game.people.hour - opens, 24.0) < fposmod(closes - opens, 24.0)


func _in_reach(player: Node) -> bool:
	return player.is_alive and is_open() \
		and game.city.houses.gap(game.city.houses.homes[number], player.global_position) < 1.5


func _fill_stock() -> void:
	for entry: Array in goods:
		inventory.add_item(StringName(str(entry[0])), "", int(entry[1]))
