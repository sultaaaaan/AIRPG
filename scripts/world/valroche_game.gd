extends "res://scripts/game.gd"
## The town of Valroche with the players, combat, HUD and sessions of Game.
## Heroes come to life on the road outside the Field Gate and walk in by themselves.
## Nothing is prepared for their coming.

const Castle := preload("res://scripts/world/castle.gd")
const Layout := preload("res://scripts/world/valroche_map.gd")
## Real seconds of one day, the pace of the townsfolk.
const DAY := 3600.0
const DAWN := 8.5
## Taverns where a party may sleep through the night.
const INNS := [40, 77, 115]
## Metres of roof and wall taken away around a hero under a roof and behind one.
const ROOF_WINDOW := 9.0
const WALL_WINDOW := 5.0
const HOUR_SYNC := 5.0

var city := Layout.new()
var lift := preload("res://scripts/world/valroche_lift.gd").new()
var people := preload("res://scripts/world/valroche_people.gd").new()
var talk := ValrocheTalk.new()
var start := Vector3.ZERO
var _window := 0.0
var _opened := false
var _dark := false
var _since_sync := 0.0


class TownSession extends SessionSaveService:
	func path_for(slot: String) -> String:
		return super("valroche_" + slot.get_file().validate_filename())

	func _build_snapshot(game: Node) -> Dictionary:
		var data := super(game)
		data["world"]["hour"] = game.get_node("DayNight").time_hours
		var stock := {}
		for shop: Merchant in _traders(game):
			stock[_key(shop)] = shop.inventory.to_payload()
		data["world"]["shops"] = stock
		return data

	func _apply_snapshot(game: Node, data: Dictionary) -> Dictionary:
		var result := super(game, data)
		if bool(result.get("ok", false)):
			game.get_node("DayNight").set_hour(float(data["world"].get("hour", DAWN)))
			# A save made before the shops kept their stock leaves the goods as they are.
			var stock: Variant = data["world"].get("shops", {})
			for shop: Merchant in _traders(game):
				if stock is Dictionary and stock.get(_key(shop)) is Dictionary:
					shop.inventory.apply_payload(stock[_key(shop)])
					ItemInstance.renumber(shop.inventory)
					shop._broadcast()
		return result

	func _traders(game: Node) -> Array:
		return game.talk.shops.values() + [game.get_node("Merchant")]

	func _key(shop: Merchant) -> String:
		return str(shop.number) if shop is ValrocheShop else "market"


## The faded copies of Game would open one mesh of a house at a time.
class NoFade extends OccluderFade:
	func update(_camera: Camera3D, _target: Node3D) -> void:
		pass


func _enter_tree() -> void:
	super()
	$SessionSaveService.set_script(TownSession)
	# The arena furniture of Game does not belong here.
	for child in get_children():
		if child is StaticBody3D or child is WaterVolume or child is ItemPickup or child.name in [
			"Elder", "ElvenWanderer", "TrainingDummy", "NightLights", "SecretCache", "Scenery", "Chest1", "Chest2",
		] or str(child.name).begins_with("Challenge"):
			remove_child(child)
			child.free()
	$DayNight.cycle_seconds = DAY
	$DayNight.start_hour = DAWN
	# A pale autumn sun, as in the town by itself.
	$DayNight.sun_strength = 0.55
	if not NetworkManager.is_online():
		NetworkManager.players[1] = "Путник"


func _ready() -> void:
	city.name = "City"
	add_child(city)
	city.build()
	lift.name = "Lift"
	add_child(lift)
	lift.build(city)
	people.name = "People"
	people.city = city
	add_child(people)
	people.build()
	_add_bay()
	start = city.at([64, 565]) + Vector3.UP * 0.2
	_occluder_fade = NoFade.new()
	super()
	talk.name = "Talk"
	talk.game = self
	add_child(talk)
	dialogue_panel.bind(talk)
	# Prepared encounters are placed for the arena and would start in these streets.
	encounter_service.set_process(false)
	# Face the gate.
	_camera_focus.yaw = -PI / 2.0
	arena_camera.basis = _camera_focus.view_basis()
	arena_camera.far = 900.0
	_sync_town()
	for flag in OS.get_cmdline_user_args():
		if flag.begins_with("town-"):
			var test: Node = load("res://tools/valroche_game_smoke.gd").new()
			add_child(test)
			test.run.call_deferred(self)
			break


## Swimming water of the harbour, its surface is drawn by the map.
func _add_bay() -> void:
	var bay := WaterVolume.new()
	bay.name = "Bay"
	bay.size = Vector3(1500.0, 7.0, 560.0)
	bay.position = Vector3(0.0, -3.5, 467.0)
	add_child(bay)


func _spawn_player_node(data: Dictionary) -> Node:
	if data.get("character", {}).is_empty():
		data["character"] = Castle._default_hero(str(data.get("nickname", "Путник")))
	var hero := super(data) as PlayerCharacter
	hero.ready.connect(func() -> void:
		hero.position = start + Vector3(-1.6 * (hero.slot / 3), 0.0, 1.6 * (hero.slot % 3 - 1))
	)
	return hero


## A long rest needs a bed: any of the taverns.
func is_in_camp(point: Vector3) -> bool:
	for number: int in INNS:
		if city.houses.homes.has(number) and city.houses.gap(city.houses.homes[number], point) <= 0.0:
			return true
	return false


func _add_camp_marker() -> void:
	pass


## On the market square, by the steps of the hall.
func _add_merchant() -> void:
	var merchant := MERCHANT_SCENE.instantiate()
	merchant.name = "Merchant"
	var spot: Vector3 = city.at([775, 845])
	merchant.position = Vector3(spot.x, city.ground(spot.x, spot.z), spot.z)
	add_child(merchant)


func _process(delta: float) -> void:
	super(delta)
	_sync_town()
	if NetworkManager.is_online() and multiplayer.is_server():
		_since_sync += delta
		if _since_sync > HOUR_SYNC:
			_since_sync = 0.0
			_set_hour.rpc($DayNight.time_hours)
	if not is_instance_valid(_local_player):
		return
	var viewer: Node3D = master_camera if master_mode else _local_player
	city.houses.viewer = viewer
	people.viewer = viewer
	if _local_player.global_position.y < -20.0 and not _local_player.in_combat:
		_local_player.position = start
		_local_player.velocity = Vector3.ZERO
	_open_window(delta)


func _physics_process(delta: float) -> void:
	lift.tick(delta)


## One clock for the sun, the lamps and the people.
func _sync_town() -> void:
	people.hour = $DayNight.time_hours
	var dark: bool = $DayNight.night_amount() > 0.5
	if dark != _dark or not _opened:
		_dark = dark
		_opened = true
		city.town_wall.night(dark)
		city.houses.night(dark)


@rpc("authority", "unreliable")
func _set_hour(hour: float) -> void:
	$DayNight.set_hour(hour)


# --- view into the houses ----------------------------------------------------

func _house_at(point: Vector3) -> int:
	for number: int in city.houses.homes:
		if city.houses.gap(city.houses.homes[number], point) <= 0.0:
			return number
	return 0


## Takes roofs and walls away in front of the hero, together with whoever is upstairs.
func _open_window(delta: float) -> void:
	var hero := _local_player.view_position()
	var goal := 0.0
	if not master_mode:
		if _house_at(hero):
			goal = ROOF_WINDOW
		elif _is_hidden(hero + Vector3.UP * 1.2):
			goal = WALL_WINDOW
	_window = lerpf(_window, goal, 1.0 - exp(-7.0 * delta))
	var size := _window if _window > 0.3 else 0.0
	for material: Material in city.town_wall.looks.values() + [city.atlas]:
		if material is ShaderMaterial:
			material.set_shader_parameter(&"hero", hero + Vector3.UP * 0.9)
			material.set_shader_parameter(&"window_size", size)
			material.set_shader_parameter(&"perspective", true)
	for id: int in people.shown:
		var host: Node3D = people.shown[id].host
		host.visible = size == 0.0 or host.position.y < hero.y + 2.2 or host.position.distance_to(hero) > 14.0


func _is_hidden(point: Vector3) -> bool:
	var query := PhysicsRayQueryParameters3D.create(arena_camera.global_position, point, OccluderFade.SCENERY_MASK)
	query.hit_from_inside = true
	var hit := get_world_3d().direct_space_state.intersect_ray(query)
	return not hit.is_empty() and hit["collider"] is StaticBody3D and not people.is_ancestor_of(hit["collider"])


# --- lift and signs ----------------------------------------------------------

func _update_interaction_prompt() -> void:
	super()
	if not interact_hint.text.is_empty() or inventory_panel.visible or _local_player.in_combat:
		return
	var here := _local_player.global_position
	if lift.station(here):
		interact_hint.text = lift.status().replace("F  ", "E — ")
		return
	var neighbour: int = people.neighbour(here)
	if neighbour >= 0:
		var one: Dictionary = people.folk[neighbour]
		var who: String = one.role if one.role else ("Горожанка" if one.female else "Горожанин")
		interact_hint.text = "E — %s: %s" % ["торговать и поговорить" if talk.shop_of(neighbour) else "поговорить", who]
		return
	var nearest := 5.0
	for b: Dictionary in city.data.buildings:
		var away: float = here.distance_to(city.at(b.entry))
		if away < nearest:
			nearest = away
			interact_hint.text = str(b.name)


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("interact") and _nearest_interactable == null and not master_mode \
			and not inventory_panel.visible and is_instance_valid(_local_player) and not _local_player.in_combat \
			and not dialogue_panel.visible:
		var here := _local_player.global_position
		if not lift.station(here):
			var neighbour: int = people.neighbour(here)
			if neighbour >= 0:
				talk.begin(neighbour)
				get_viewport().set_input_as_handled()
			return
		_ask_lift.rpc_id(1) if NetworkManager.is_online() and not multiplayer.is_server() else _ask_lift()
		get_viewport().set_input_as_handled()
		return
	super(event)


@rpc("any_peer", "reliable")
func _ask_lift() -> void:
	var sender := multiplayer.get_remote_sender_id()
	var hero := players_root.get_node_or_null(str(sender if sender else 1)) as Node3D
	if hero != null and lift.station(hero.global_position):
		_run_lift.rpc(hero.global_position)


@rpc("authority", "call_local", "reliable")
func _run_lift(from: Vector3) -> void:
	lift.operate(from)
