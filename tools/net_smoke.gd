extends Node
## Headless check of a real two-process match: host plus one client over ENet.
##
##   godot --headless --path . res://tools/NetSmoke.tscn          (-- town for the city)
##
## The host process starts the client itself (same scene, `-- client`), drives
## the match and asks the client what it sees. It uses the game port, so it
## cannot run while a real host is open on this computer.

const WAIT_LIMIT: float = 30.0

var _failures := 0
var _client_pid: int = 0
var _client_id: int = 0
var _is_client := false
var _report: Dictionary = {}
var _messages: Array[String] = []
## Client: "node name:action" of every animation it was told to play.
var _acted: Array[String] = []


func _ready() -> void:
	# Survive change_scene_to_file(): the node moves next to the autoloads and
	# keeps the same path in both processes, so its RPCs work.
	if get_parent() != get_tree().root or name != &"NetRunner":
		var runner := Node.new()
		runner.name = "NetRunner"
		runner.set_script(get_script())
		get_tree().root.add_child.call_deferred(runner)
		return
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	SessionSaveService.save_dir = "user://net_smoke_sessions"
	_is_client = "client" in OS.get_cmdline_user_args()
	PlayerProfile.draft = _draft(&"fighter" if _is_client else &"cleric")
	if _is_client:
		await get_tree().process_frame
		NetworkManager.join_game("Клиент", "127.0.0.1")
		NetworkManager.disconnected.connect(get_tree().quit)
		get_tree().create_timer(120.0).timeout.connect(get_tree().quit)
	else:
		await get_tree().process_frame
		await _run_host()
		_finish()


# --- host -------------------------------------------------------------------

## With `-- town`: both heroes stand outside the gate of Valroche, the client gets the hour,
## the lift and a purchase of its own.
func _run_town(game: Node) -> void:
	var hero := game.get_node("Players/%d" % _client_id) as PlayerCharacter
	_expect(hero.global_position.distance_to(game.start) < 6.0, true, "the client stands on the road")
	game.get_node("DayNight").set_hour(12.0)
	game._set_hour.rpc(12.0)
	_town_step.rpc_id(_client_id)
	_expect(await _until(func() -> bool: return _report.has("hour")), true, "the client answers")
	_expect(absf(float(_report.get("hour", 0.0)) - 12.0) < 0.1, true, "one clock")
	_expect(await _until(func() -> bool: return game.lift.phase != game.lift.Phase.READY), true, "the client starts the lift")
	var shop: Merchant = game.talk.shops[28]
	var before: int = shop.inventory.slots[0].quantity
	_expect(before > 0, true, "the smith has goods")
	hero.inventory.balance_cp = 1000000
	_town_buy.rpc_id(_client_id, shop.inventory.slots[0].uid)
	_expect(await _until(func() -> bool:
		return shop.inventory.slots.is_empty() or shop.inventory.find_uid(int(_report.get("uid", 0))) == null \
			or shop.inventory.find_uid(int(_report.get("uid", 0))).quantity < before), true, "the client buys")


@rpc("authority", "reliable")
func _town_step() -> void:
	var game := get_tree().current_scene
	_town_report.rpc_id(1, {"hour": game.get_node("DayNight").time_hours})
	game._local_player.global_position = game.lift.position + Vector3(2.7, 0.3, 5.6)
	await get_tree().create_timer(1.5).timeout
	game._ask_lift.rpc_id(1)


@rpc("authority", "reliable")
func _town_buy(uid: int) -> void:
	var game := get_tree().current_scene
	game._local_player.global_position = game.city.houses.homes[28].node.to_global(Vector3(0, 0.4, 0))
	await get_tree().create_timer(1.5).timeout
	_town_report.rpc_id(1, {"uid": uid})
	game.talk.shops[28].request_buy(uid, 1)


@rpc("any_peer", "reliable")
func _town_report(data: Dictionary) -> void:
	_report = data


func _run_host() -> void:
	var town := "town" in OS.get_cmdline_user_args()
	NetworkManager.map = "valroche" if town else "arena"
	var error := NetworkManager.host_game("Хост")
	if error != OK:
		_fail("cannot host on port %d (error %d); is a match open?" % [NetworkManager.PORT, error])
		return
	_client_pid = OS.create_process(OS.get_executable_path(), [
		"--headless", "--path", ProjectSettings.globalize_path("res://"),
		"res://tools/NetSmoke.tscn", "--", "client",
	])
	if not await _until(func() -> bool: return NetworkManager.characters.size() == 2):
		_fail("the client did not join the lobby")
		return
	_expect(NetworkManager.start_game(), "", "the match starts")
	if not await _until(func() -> bool: return _heroes().size() == 2):
		_fail("both heroes did not spawn")
		return
	for hero in _heroes():
		if hero.get_multiplayer_authority() != 1:
			_client_id = hero.get_multiplayer_authority()
	await _settle()
	var game := get_tree().current_scene
	if town:
		await _run_town(game)
		return
	var hero := game.get_node("Players/%d" % _client_id) as PlayerCharacter
	await _check_statuses(hero)
	await _check_dying(hero)
	await _check_messages(game)
	await _check_animations(game, hero)
	await _check_session(game)


func _check_statuses(hero: PlayerCharacter) -> void:
	hero.apply_poisoned(60.0)
	hero.apply_temp_hp(7, 60.0)
	var state := await _ask()
	_expect(state.get("poisoned"), true, "the client sees its hero poisoned")
	_expect(state.get("temp_hp"), 7, "the client sees its temporary HP")
	hero.clear_poisoned()
	hero.clear_temp_hp()
	hero.broadcast_status()
	state = await _ask()
	_expect(state.get("poisoned"), false, "the client sees the poison end")


func _check_dying(hero: PlayerCharacter) -> void:
	hero.receive_damage.rpc(hero.max_hp)
	var state := await _ask()
	_expect(hero.is_dying(), true, "the client's hero is dying on the server")
	_expect(state.get("dying"), true, "the client sees its hero dying")
	hero.apply_death_save(20)
	state = await _ask()
	_expect(state.get("dying"), false, "the client sees its hero recover")
	_expect(state.get("hp"), hero.current_hp, "HP matches after recovery")

	hero.receive_damage.rpc(hero.max_hp)
	hero.receive_damage.rpc(1)
	hero.receive_damage.rpc(1)
	hero.receive_damage.rpc(1)
	state = await _ask()
	_expect(hero.is_alive, false, "three failures kill the hero")
	_expect(state.get("alive"), false, "the client sees its hero dead")
	await get_tree().create_timer(PlayerCharacter.RESPAWN_DELAY + 0.5).timeout
	state = await _ask()
	_expect(state.get("alive"), true, "the client sees its hero respawn")
	_expect(state.get("dying"), false, "the respawned hero is not dying")
	_expect(state.get("hp"), hero.max_hp, "the respawned hero has full HP")


func _check_messages(game: Node) -> void:
	var own := game.get_node("Players/1") as PlayerCharacter
	own.server_add_item(&"sending_stones", "Камни посланий", 1)
	for instance in own.inventory.slots:
		if instance.def_id == &"sending_stones":
			own.request_sending_message(instance.uid, "Привет")
			break
	var state := await _ask()
	_expect(state.get("messages"), ["Хост: Привет"], "the client receives the sending once")


## Attacks are resolved on the server; every peer has to see them.
func _check_animations(game: Node, hero: PlayerCharacter) -> void:
	var own := game.get_node("Players/1") as PlayerCharacter
	var master := get_tree().get_first_node_in_group("world_master")
	master.run("spawn goblin 20 0")
	var monster := master.find_creature("Master1") as Creature
	if monster == null:
		_fail("the goblin did not spawn")
		return
	await _settle()
	own.play_swing.rpc(Vector3.ZERO)
	hero.play_swing.rpc(Vector3.ZERO)
	monster.show_action(&"scimitar", Vector3.ZERO)
	var state := await _ask()
	var acted: Array = state.get("acted", [])
	_expect("1:swing" in acted, true, "the client sees the host's hero swing")
	_expect("%d:swing" % _client_id in acted, true, "the client sees its own hero swing")
	_expect("%s:scimitar" % monster.name in acted, true, "the client sees a monster attack")
	monster.queue_free()


## Loading on the host has to rebuild the ground items on the client too.
func _check_session(game: Node) -> void:
	game.save_session("net")
	var potion := ItemInstance.create(ItemDatabase.find(&"potion_of_healing"), 1)
	game.spawn_dropped_item(potion, Vector3(3.0, 0.1, 3.0))
	(game.get_node("PickupArmor") as ItemPickup)._set_taken.rpc(true)
	var state := await _ask()
	_expect(state.get("drops"), 1, "the client sees the dropped item")
	_expect(state.get("armor"), false, "the client sees the armor taken")
	game.load_session("net")
	state = await _ask()
	_expect(state.get("drops"), 0, "loading removes the later drop on the client")
	_expect(state.get("armor"), true, "loading brings the armor back on the client")


# --- shared -----------------------------------------------------------------

@rpc("authority", "reliable")
func _ask_state() -> void:
	var game := get_tree().current_scene
	var hero := game.get_node_or_null("Players/%d" % multiplayer.get_unique_id()) \
		as PlayerCharacter
	if hero == null:
		_answer.rpc_id(1, {"missing": true})
		return
	_answer.rpc_id(1, {
		"hp": hero.current_hp,
		"alive": hero.is_alive,
		"dying": hero.is_dying(),
		"poisoned": hero.is_poisoned(),
		"temp_hp": hero.temp_hp,
		"messages": _messages,
		"acted": _acted,
		"drops": game.get_node("DroppedItems").get_child_count(),
		"armor": (game.get_node("PickupArmor") as ItemPickup).visible,
	})


@rpc("any_peer", "reliable")
func _answer(state: Dictionary) -> void:
	_report = state


func _process(_delta: float) -> void:
	if not _is_client or not multiplayer.has_multiplayer_peer():
		return
	var game := get_tree().current_scene
	if game == null:
		return
	var hero := game.get_node_or_null("Players/%d" % multiplayer.get_unique_id()) \
		as PlayerCharacter
	if hero != null and not hero.sending_message_received.is_connected(_on_sending):
		hero.sending_message_received.connect(_on_sending)
	for node in get_tree().get_nodes_in_group("creatures"):
		var creature := node as Creature
		if creature != null and not creature.has_meta("watched"):
			creature.set_meta("watched", true)
			creature.acted.connect(func(action: StringName, _aim: Vector3) -> void:
				_acted.append("%s:%s" % [creature.name, action]))


func _on_sending(sender: String, text: String) -> void:
	_messages.append("%s: %s" % [sender, text])


func _ask() -> Dictionary:
	await _settle()
	_report = {}
	_ask_state.rpc_id(_client_id)
	await _until(func() -> bool: return not _report.is_empty(), 5.0)
	return _report


func _settle() -> void:
	await get_tree().create_timer(0.3).timeout


func _until(condition: Callable, limit: float = WAIT_LIMIT) -> bool:
	var deadline := Time.get_ticks_msec() + int(limit * 1000.0)
	while Time.get_ticks_msec() < deadline:
		if condition.call():
			return true
		await get_tree().process_frame
	return false


func _heroes() -> Array[PlayerCharacter]:
	var out: Array[PlayerCharacter] = []
	for node in get_tree().get_nodes_in_group("players"):
		if node is PlayerCharacter:
			out.append(node)
	return out


func _draft(class_id: StringName) -> CharacterDraft:
	var draft := CharacterDraft.new()
	draft.character_name = "Клиент" if _is_client else "Хост"
	draft.class_data = ClassRepository.find(class_id)
	draft.background = BackgroundRepository.find(&"soldier")
	draft.species = SpeciesRepository.find(&"human")
	draft.chosen_size = &"medium"
	draft.apply_standard_array({
		&"strength": 15, &"dexterity": 13, &"constitution": 14,
		&"intelligence": 8, &"wisdom": 12, &"charisma": 10,
	})
	draft.background_targets = [&"strength", &"constitution", &"dexterity"]
	draft.chosen_languages = []
	for _slot in draft.species.language_choices:
		draft.chosen_languages.append(&"elvish")
	for skill in draft.class_data.skill_pool:
		if draft.skill_choices.size() < draft.class_data.skill_choice_count \
				and skill not in draft.background.skill_proficiencies:
			draft.skill_choices.append(skill)
	for group in draft.class_data.choices:
		draft.select_option(group.id, group.options[0].id)
	for group in draft.species.choices:
		draft.select_option(group.id, group.options[0].id)
	for problem in draft.validate():
		printerr("Net smoke draft: %s" % problem)
	return draft


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("Net smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	# Closing the host makes the client quit on its own.
	NetworkManager._shutdown_network()
	await get_tree().create_timer(1.0).timeout
	if _client_pid > 0 and OS.is_process_running(_client_pid):
		OS.kill(_client_pid)
	if _failures == 0:
		print("Net smoke OK — the town: road, hour, lift and shop reach the client" if "town" in OS.get_cmdline_user_args()
			else "Net smoke OK — statuses, dying, respawn, messages and attacks reach the client")
	get_tree().quit(0 if _failures == 0 else 1)
