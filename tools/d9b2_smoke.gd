extends Node
## Headless check of D9b2: rations/bead food days, the long-rest food gate and
## typed Sending Stones messages.
##
##   godot --headless --path . res://tools/D9b2Smoke.tscn

var _failures := 0


func _ready() -> void:
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	var draft := _fighter_draft()
	PlayerProfile.draft = draft
	NetworkManager.players = {1: "Тест"}
	NetworkManager.characters = {1: draft.to_payload()}

	var game: Node = (load("res://scenes/Game.tscn") as PackedScene).instantiate()
	add_child(game)
	await get_tree().process_frame
	await get_tree().physics_frame
	await get_tree().physics_frame

	var local: PlayerCharacter = game._local_player
	if local == null:
		_fail("Game did not spawn the local player")
		_finish()
		return

	await _check_food(local, game)
	await _check_messages(local, game)

	_finish()


# --- food -------------------------------------------------------------------

func _check_food(local: PlayerCharacter, game: Node) -> void:
	_expect(local.food_days, 1, "character starts with one day of food")

	local.server_add_item(&"rations", "Рационы", 1)
	var ration_uid := _uid_for(local, &"rations")
	_expect(local.use_item(ration_uid, null), true, "rations are usable")
	_expect(local.food_days, 2, "rations add a day of food")
	_expect(_uid_for(local, &"rations"), 0, "rations are consumed")

	local.server_add_item(&"bead_of_nourishment", "Бусина питания", 1)
	var bead_uid := _uid_for(local, &"bead_of_nourishment")
	_expect(local.use_item(bead_uid, null), true, "bead of nourishment is usable")
	_expect(local.food_days, 3, "bead adds a day of food")
	_expect(_uid_for(local, &"bead_of_nourishment"), 0, "bead is consumed")

	# Long rest needs food: stand in the camp with zero days.
	local.global_position = game.CAMP_POSITION + Vector3(0.0, 1.0, 0.0)
	local.food_days = 0
	await get_tree().physics_frame
	var check := local.can_start_rest(RestController.State.LONG)
	_expect(bool(check.get("ok", true)), false, "long rest is blocked without food")
	_expect(
		StringName(str(check.get("reason", &""))),
		&"no_food",
		"long rest reports the food reason"
	)

	local.server_add_item(&"rations", "Рационы", 1)
	var second_uid := _uid_for(local, &"rations")
	_expect(local.use_item(second_uid, null), true, "second ration is usable")
	_expect(local.food_days, 1, "second ration restores food")
	check = local.can_start_rest(RestController.State.LONG)
	_expect(bool(check.get("ok", false)), true, "long rest is allowed with food")

	# Completing a long rest spends the day.
	local._complete_rest(RestController.State.LONG)
	await get_tree().process_frame
	_expect(local.food_days, 0, "long rest spends a day of food")


# --- sending stones ---------------------------------------------------------

func _check_messages(local: PlayerCharacter, game: Node) -> void:
	local.server_add_item(&"sending_stones", "Камни посланий", 1)
	var stone_uid := _uid_for(local, &"sending_stones")
	var stone := local.inventory.find_uid(stone_uid)
	_expect(stone.charges if stone != null else -1, 1, "sending stones start charged")

	var received: Array = []
	local.sending_message_received.connect(
		func(sender_name: String, text: String) -> void:
			received.append([sender_name, text])
	)

	# The inventory "Использовать" path opens the message box.
	local.request_use(stone_uid)
	await get_tree().process_frame
	_expect(game.sending_stone_panel.visible, true, "sending stones open the message box")

	local.request_sending_message(stone_uid, "Привет, отряд!")
	await get_tree().process_frame
	_expect(received.size(), 1, "a message is delivered once")
	if received.size() == 1:
		_expect(str(received[0][0]), "Боец", "message carries the sender name")
		_expect(str(received[0][1]), "Привет, отряд!", "message text survives the server")
	var used_stone := local.inventory.find_uid(stone_uid)
	_expect(used_stone.charges if used_stone != null else -1, 0, "sending spends the charge")

	local.request_sending_message(stone_uid, "Ещё раз!")
	await get_tree().process_frame
	_expect(received.size(), 1, "an empty stone cannot send")

	# The daily charge comes back on a long rest.
	local._restore_item_charges(false)
	await get_tree().process_frame
	var recharged := local.inventory.find_uid(stone_uid)
	_expect(
		recharged.charges if recharged != null else -1,
		1,
		"dawn recharge restores the sending stone"
	)
	local.server_remove_item(&"sending_stones", 1)


# --- helpers ----------------------------------------------------------------

func _fighter_draft() -> CharacterDraft:
	var draft := CharacterDraft.new()
	draft.character_name = "Боец"
	draft.class_data = ClassRepository.find(&"fighter")
	draft.background = BackgroundRepository.find(&"soldier")
	draft.species = SpeciesRepository.find(&"dwarf")
	draft.apply_standard_array({
		&"strength": 15, &"dexterity": 12, &"constitution": 14,
		&"intelligence": 8, &"wisdom": 10, &"charisma": 13,
	})
	draft.background_targets = [&"strength", &"dexterity", &"constitution"]
	draft.skill_choices = [&"athletics", &"perception"]
	draft.select_option(&"fighting_style", &"dueling")
	return draft


func _uid_for(player: PlayerCharacter, item_id: StringName) -> int:
	for instance in player.inventory.slots:
		if instance.def_id == item_id:
			return instance.uid
	return 0


func _expect(actual: Variant, expected: Variant, label: String) -> void:
	if actual != expected:
		_fail("%s (expected %s, got %s)" % [label, expected, actual])


func _fail(message: String) -> void:
	printerr("D9b2 smoke FAILED: %s" % message)
	_failures += 1


func _finish() -> void:
	if _failures == 0:
		print("D9b2 smoke OK — food days, long-rest gate and sending stones")
	get_tree().quit(0 if _failures == 0 else 1)
