class_name ValrocheTalk
extends DialogueService
## Short talks with the townsfolk: their work, the news, the way to a place, their goods.
## Everything said lives in data/valroche_talk.json. A talk changes nothing in the world, so
## it runs on the computer of the player who asked; only trade goes through the server.

const DATA := preload("res://data/valroche_talk.json")
const Art := preload("res://scripts/ui/gothic_art.gd")
## Portraits by trade, everyone else wears a hood.
const FACES := {
	"guard": ["Стражник"],
	"cleric": ["Священник", "Лекарь", "Служитель", "Ризничий"],
	"druid": ["Хранитель рощи"],
	"ranger": ["Следопыт", "Лесничий", "Зверолов", "Проводник"],
	"wizard": ["Маг"],
	"warlock": ["Колдун"],
	"fighter": ["Авантюрист", "Распорядитель"],
}
const NPC := "townsman"
const SIDES := ["на восток", "на юго-восток", "на юг", "на юго-запад", "на запад", "на северо-запад", "на север", "на северо-восток"]

var game: Node
## Building number -> ValrocheShop.
var shops := {}
var _id := -1
var _choices: Array[Callable] = []
var _said := {}


func _ready() -> void:
	# The town has one service of its own, that of Game stays the one in the group.
	var work: Dictionary = game.people.DATA.data["work"]
	for key: String in DATA.data["shops"]:
		var entry: Array = DATA.data["shops"][key]
		var shop := ValrocheShop.new()
		shop.name = "Shop" + key
		shop.game = game
		shop.number = int(key)
		shop.goods = entry[1]
		shop.display_name = entry[0]
		for job: Dictionary in work[key]:
			if job["role"] == entry[0]:
				shop.opens = float(job["from"])
				shop.closes = float(job["to"])
		add_child(shop)
		shop.global_position = game.city.houses.homes[int(key)].node.global_position
		shops[int(key)] = shop


func _process(_delta: float) -> void:
	if _id < 0:
		return
	var hero: Node3D = game._local_player
	if not game.dialogue_panel.visible or not game.people.shown.has(_id) or hero == null \
			or hero.in_combat or hero.global_position.distance_to(game.people.shown[_id].host.position) > 4.0:
		if game.dialogue_panel.visible and _id >= 0:
			game.dialogue_panel.close()
		_id = -1
		game.people.held = -1


func begin(id: int) -> void:
	_id = id
	game.people.held = id
	var one: Dictionary = game.people.folk[id]
	var at: Dictionary = game.people.state(one)
	var hour: float = game.people.hour
	var mood := "work"
	if hour < 5.5 or hour >= 22.0:
		mood = "night"
	elif at.get("walks", false):
		mood = "walk"
	elif not at.get("works", false):
		mood = "day" if hour < 17.5 else "evening"
	if one.has("guest"):
		mood = "guest"
	_menu(_pick(DATA.data["greet"][mood]))


func title() -> String:
	var one: Dictionary = game.people.folk[_id]
	return game.people.caption(one)


## The shop this townsman sells for right now, or null.
func shop_of(id: int) -> ValrocheShop:
	var one: Dictionary = game.people.folk[id]
	var shop: ValrocheShop = shops.get(one.job)
	if shop == null or shop.display_name != one.role or not shop.is_open():
		return null
	return shop if game.people.state(one).get("works", false) else null


func _menu(text: String) -> void:
	var role: String = game.people.folk[_id].role
	var options := [
		["Как идут дела?", func() -> void: _menu(_pick(DATA.data["roles"].get(role, DATA.data["roles"][""])))],
		["Что говорят в городе?", func() -> void: _menu(_pick(DATA.data["guest_rumours" if game.people.folk[_id].has("guest") else "rumours"]))],
		["Как пройти…", _ask_way],
		["Кто вы?", func() -> void: _menu(_introduce())],
	]
	if shop_of(_id) != null:
		options.push_front(["Показать товар", _trade])
	options.append(["Уйти", func() -> void: dialogue_closed.emit()])
	_say(text, options)


## Name, home and those who share the surname under the same roof.
func _introduce() -> String:
	var one: Dictionary = game.people.folk[_id]
	if one.has("guest"):
		var here := "Меня зовут %s. Я здесь проездом, корабль стоит у причала." % game.people.full_name(one)
		return here + (" Ночую на берегу: %s." % game.people.building(one.home).name if one.home else " Ночую на борту.")
	var b: Dictionary = game.people.building(one.home)
	var text := "Меня зовут %s. Мой дом: %s, %s." % [game.people.full_name(one), b.name, b.address]
	var kin: Array = game.people.family(one).map(func(other: Dictionary) -> String: return other.name)
	return text + (" Там же мои родные: %s." % ", ".join(kin) if kin else " Живу без родных.")


func _ask_way() -> void:
	var options := []
	for place: Array in DATA.data["places"]:
		options.append([place[0], func() -> void: _menu(way_to(int(place[1])))])
	options.append(["Ничего, спасибо", func() -> void: _menu("Как знаете.")])
	_say("Куда вам нужно?", options)


## "Идите на север, шагов двести. Кузница, Среднее кольцо, 9."
func way_to(number: int) -> String:
	var here: Vector3 = game._local_player.global_position
	for b: Dictionary in game.city.data.buildings:
		if int(b.id) != number:
			continue
		var there: Vector3 = game.city.at(b.entry)
		var way := there - here
		var away := Vector2(way.x, way.z).length()
		if away < 14.0:
			return "Так вот же оно, перед вами. %s." % b.name
		var side: String = SIDES[posmod(roundi(atan2(way.z, way.x) / (PI / 4.0)), 8)]
		var stairs := ""
		if there.y < 10.0 and here.y > 15.0:
			stairs = " Спуститесь к порту по лестнице."
		elif there.y > 15.0 and here.y < 10.0:
			stairs = " Сначала поднимитесь из порта по лестнице."
		return "Идите %s, шагов %d.%s %s, %s." % [side, maxi(2, roundi(away / 7.0)) * 10, stairs, b.name, b.address]
	return "Не знаю такого места."


func _portrait() -> Texture2D:
	var one: Dictionary = game.people.folk[_id]
	for kind: String in FACES:
		if one.role in FACES[kind]:
			return Art.tile(Art.PORTRAITS, 4) if kind == "guard" else Art.portrait(kind, one.female)
	# Hooded people of the street.
	return Art.portrait("rogue", true) if one.female and _id % 2 else Art.tile(Art.PORTRAITS, 14 if one.female else [12, 8][_id % 2])


func _trade() -> void:
	var shop := shop_of(_id)
	dialogue_closed.emit()
	if shop != null:
		shop.request_open()
		game.inventory_panel.open_merchant(shop)


func _say(text: String, options: Array) -> void:
	_choices.clear()
	var shown := []
	for option: Array in options:
		shown.append({"text": option[0]})
		_choices.append(option[1])
	dialogue_shown.emit(title(), text, shown, NPC, &"talk")
	game.dialogue_panel.show_portrait(_portrait())


func request_choice(npc_name: String, node_id: StringName, option_index: int) -> void:
	if npc_name != NPC:
		game.dialogue_service.request_choice(npc_name, node_id, option_index)
	elif _id >= 0 and option_index < _choices.size():
		_choices[option_index].call()


## Goes through a list before a line comes again.
func _pick(lines: Array) -> String:
	var fresh := lines.filter(func(line: String) -> bool: return not _said.has(line))
	if fresh.is_empty():
		for line: String in lines:
			_said.erase(line)
		fresh = lines
	var line: String = fresh[randi() % fresh.size()]
	_said[line] = true
	return line
