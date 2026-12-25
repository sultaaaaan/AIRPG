class_name WorldMasterService
extends Node
## Server-authoritative world-master API (M1).
##
## The master is the host (peer 1) and is an invisible director: this node owns
## every operation that changes the world on the master's behalf. Clients can
## only send `request_command` and are rejected unless they are peer 1; all
## validation and every mutation happen here on the server.
##
## M1 scope: spawn / despawn, possess / release, manual attacks, teleport,
## giving items, starting and ending combat, and master-only notes. Encounter
## and trigger authoring is a later stage.

signal command_executed(result: Dictionary)
signal creature_spawned(creature: Creature)
signal creature_despawned(creature: Creature)

const SERVICE_GROUP: StringName = &"world_master"

## Non-catalog spawnables kept for scenes that are not data-driven yet.
## Monsters resolve through `MonsterCatalog` first.
const SPAWNABLE := {}

@export var spawner_path: NodePath = ^"../MasterSpawner"
@export var spawns_path: NodePath = ^"../MasterSpawns"

var _spawner: MultiplayerSpawner = null
var _spawns_root: Node3D = null
var _next_spawn_id: int = 1
var _notes: Dictionary = {}


func _ready() -> void:
	add_to_group(SERVICE_GROUP)
	_spawner = get_node_or_null(spawner_path) as MultiplayerSpawner
	_spawns_root = get_node_or_null(spawns_path) as Node3D
	if _spawner == null or _spawns_root == null:
		push_error("WorldMasterService: MasterSpawner or MasterSpawns is missing")
		return
	_spawner.spawn_path = _spawns_root.get_path()
	# The spawn function runs on every peer, so clients build identical nodes.
	_spawner.spawn_function = _spawn_master_node


# --- command entry points ---------------------------------------------------

## Parses and runs one console line. Returns `{ok, text, ...}`.
func run(line: String) -> Dictionary:
	var parsed := MasterCommand.parse(line)
	if not bool(parsed.get("ok", false)):
		return _failure(str(parsed.get("error", "Не удалось разобрать команду.")))
	var result := run_parsed(parsed)
	command_executed.emit(result)
	return result


## Runs an already parsed command. Always server-only.
func run_parsed(command: Dictionary) -> Dictionary:
	if not _is_server_context():
		return _failure("Мастерские команды выполняет только сервер.")

	match str(command.get("command", "")):
		"spawn":
			return spawn_creature(
				str(command.get("type", "")),
				command.get("position", Vector3.ZERO),
				str(command.get("display_name", ""))
			)
		"despawn":
			return despawn_creature(find_creature(str(command.get("target", ""))))
		"possess":
			return possess(find_creature(str(command.get("target", ""))))
		"release":
			return release(find_creature(str(command.get("target", ""))))
		"attack":
			return attack(
				find_creature(str(command.get("attacker", ""))),
				find_creature(str(command.get("target", "")))
			)
		"teleport":
			return teleport(
				find_creature(str(command.get("target", ""))),
				command.get("position", Vector3.ZERO)
			)
		"give":
			return give_item(
				find_player(str(command.get("player", ""))),
				StringName(str(command.get("item", ""))),
				int(command.get("quantity", 1))
			)
		"fight":
			return start_combat(
				find_creature(str(command.get("initiator", ""))),
				find_creature(str(command.get("target", "")))
			)
		"endfight":
			return end_combat()
		"note":
			return set_note(
				find_creature(str(command.get("target", ""))),
				str(command.get("text", ""))
			)
		"reveal":
			return set_visibility(find_creature(str(command.get("target", ""))), true)
		"hide":
			return set_visibility(find_creature(str(command.get("target", ""))), false)
		"list":
			return {"ok": true, "text": format_creature_list(), "creatures": list_creatures()}
		"help":
			return {"ok": true, "text": MasterCommand.help_text()}
		_:
			return _failure("Неизвестная команда.")


## Client -> server console transport. Only peer 1 (the master) is accepted.
@rpc("any_peer", "reliable")
func request_command(line: String) -> void:
	if not _is_server_context():
		return
	if not is_master_peer(multiplayer.get_remote_sender_id()):
		return
	run(line)


## Peer 1 is the master; 0 means a local call on the server.
func is_master_peer(peer_id: int) -> bool:
	return peer_id == 0 or peer_id == 1


# --- world operations -------------------------------------------------------

## Server-only. `position` is used as-is; y is expected to be near the ground.
func spawn_creature(type_id: String, position: Variant, display_name: String = "") -> Dictionary:
	if not _is_server_context():
		return _failure("Спавн выполняет только сервер.")
	if not (position is Vector3):
		return _failure("Некорректная позиция спавна.")
	var spawn := _resolve_spawn(type_id)
	if spawn.is_empty():
		var ids := MonsterCatalog.ids()
		var sample := PackedStringArray()
		for index in mini(8, ids.size()):
			sample.append(ids[index])
		return _failure(
			"Неизвестный тип «%s». В каталоге %d видов, например: %s." % [
				type_id, ids.size(), ", ".join(sample),
			]
		)
	if _spawner == null or _spawns_root == null:
		return _failure("Спавн недоступен в этой сцене.")

	var spawn_id := _next_spawn_id
	_next_spawn_id += 1
	var node_name := "Master%d" % spawn_id
	while _spawns_root.get_node_or_null(node_name) != null:
		spawn_id = _next_spawn_id
		_next_spawn_id += 1
		node_name = "Master%d" % spawn_id

	var label := display_name.strip_edges()
	if label.is_empty():
		label = str(spawn.get("default_name", type_id.capitalize()))
	var point := position as Vector3
	var payload := {
		"id": spawn_id,
		"name": node_name,
		"scene": str(spawn.get("scene", "")),
		"definition_id": str(spawn.get("definition_id", "")),
		"display_name": label,
		"position": point,
	}

	var creature: Creature = null
	# OfflineMultiplayerPeer counts as a peer but cannot replicate; instantiate
	# directly in that case (headless tests, single-player).
	if _can_replicate():
		creature = _spawner.spawn(payload) as Creature
	if creature == null:
		creature = _spawn_master_node(payload) as Creature
		if creature != null:
			_spawns_root.add_child(creature)
	if creature == null:
		return _failure("Не удалось создать существо.")

	creature.global_position = point
	creature_spawned.emit(creature)
	return _success(
		"Создано существо «%s» (%s) в %.1f, %.1f." % [
			creature.get_display_name(), node_name, point.x, point.z,
		],
		{"creature": creature}
	)


## Server-only. Players cannot be removed: a session owns its characters.
func despawn_creature(creature: Creature) -> Dictionary:
	if not _is_server_context():
		return _failure("Удаление выполняет только сервер.")
	if creature == null or not is_instance_valid(creature):
		return _failure("Существо не найдено.")
	if creature is PlayerCharacter:
		return _failure("Игроков нельзя убрать командой мастера.")
	var label := creature.get_display_name()
	var combat := _combat_manager()
	if combat != null and combat.active and combat.current_creature() == creature:
		combat.end_turn(creature)
	if combat != null and combat.active:
		_drop_from_order(combat, creature)
	creature_despawned.emit(creature)
	creature.queue_free()
	return _success("Существо «%s» убрано." % label)


## The turn order must not keep a creature that is about to be freed.
func _drop_from_order(combat: Node, creature: Creature) -> void:
	var index: int = combat.order.find(creature)
	if index < 0:
		return
	combat.order.remove_at(index)
	if index <= combat.turn_index:
		combat.turn_index -= 1
	creature.leave_combat()
	if combat._should_end_combat():
		combat.end_combat()
	else:
		combat.refresh_state()


## Server-only. The creature's combat turn stops being played by AI.
func possess(creature: Creature) -> Dictionary:
	if not _is_server_context():
		return _failure("Вселение выполняет только сервер.")
	if creature == null or not is_instance_valid(creature):
		return _failure("Существо не найдено.")
	if creature is PlayerCharacter:
		return _failure("Игроком управляет игрок, а не мастер.")
	if creature.master_controlled:
		return _failure("Мастер уже управляет «%s»." % creature.get_display_name())
	creature.master_controlled = true
	return _success("Мастер управляет «%s»." % creature.get_display_name())


## Server-only. Returns control to AI; if it is the creature's turn, the AI
## continues from here.
func release(creature: Creature) -> Dictionary:
	if not _is_server_context():
		return _failure("Освобождение выполняет только сервер.")
	if creature == null or not is_instance_valid(creature):
		return _failure("Существо не найдено.")
	if not creature.master_controlled:
		return _failure("Мастер и так не управляет «%s»." % creature.get_display_name())
	creature.master_controlled = false
	var combat := _combat_manager()
	if combat != null and combat.active and combat.current_creature() == creature:
		combat.resume_ai_for(creature)
	return _success("«%s» снова под управлением AI." % creature.get_display_name())


## Server-only. A master-played attack for a possessed creature.
func attack(attacker: Creature, target: Creature) -> Dictionary:
	if not _is_server_context():
		return _failure("Атаку мастера выполняет только сервер.")
	if attacker == null or not is_instance_valid(attacker):
		return _failure("Атакующий не найден.")
	if target == null or not is_instance_valid(target):
		return _failure("Цель не найдена.")
	if attacker is PlayerCharacter:
		return _failure("За игрока атакует игрок.")
	if not attacker.master_controlled:
		return _failure("Сначала вселитесь в «%s»." % attacker.get_display_name())
	var combat := _combat_manager()
	if combat == null or not combat.active:
		return _failure("Бой не идёт.")
	if combat.current_creature() != attacker:
		return _failure("Сейчас не ход «%s»." % attacker.get_display_name())
	if not attacker.master_attack(target):
		return _failure("Атака невозможна: цель вне дистанции или действие потрачено.")
	combat.refresh_state()
	return _success(
		"«%s» атакует «%s»." % [attacker.get_display_name(), target.get_display_name()],
		{"attacker": attacker, "target": target}
	)


## Server-only. Moves a creature instantly; players get it through an RPC so
## their own peer does not snap it back.
func teleport(creature: Creature, position: Variant) -> Dictionary:
	if not _is_server_context():
		return _failure("Телепорт выполняет только сервер.")
	if creature == null or not is_instance_valid(creature):
		return _failure("Существо не найдено.")
	if not (position is Vector3):
		return _failure("Некорректная позиция.")
	var point := position as Vector3
	if creature is PlayerCharacter:
		var player := creature as PlayerCharacter
		if _can_replicate():
			player.master_teleport_at.rpc(point)
		else:
			player.master_teleport_at(point)
	else:
		creature.master_teleport(point)
	return _success(
		"«%s» перемещён в %.1f, %.1f." % [creature.get_display_name(), point.x, point.z]
	)


## Server-only. Gives an item to a player and reports a full inventory.
func give_item(player: PlayerCharacter, item_id: StringName, quantity: int = 1) -> Dictionary:
	if not _is_server_context():
		return _failure("Выдачу предметов выполняет только сервер.")
	if player == null or not is_instance_valid(player):
		return _failure("Игрок не найден.")
	if item_id == &"":
		return _failure("Не указан предмет.")
	if quantity < 1:
		return _failure("Количество должно быть положительным.")
	var definition := ItemDatabase.find(item_id)
	if definition == null:
		return _failure("Предмет «%s» не найден." % item_id)
	var leftover := player.server_add_item(item_id, definition.display_name, quantity)
	if leftover > 0:
		return _failure("Инвентарь полон: не поместилось %d." % leftover)
	return _success(
		"«%s» получает «%s» ×%d." % [player.get_display_name(), definition.display_name, quantity],
		{"item": definition}
	)


## Server-only. Starts combat around `initiator`; `target` is optional.
func start_combat(initiator: Creature, target: Creature = null) -> Dictionary:
	if not _is_server_context():
		return _failure("Бой начинает только сервер.")
	if initiator == null or not is_instance_valid(initiator):
		return _failure("Инициатор не найден.")
	var combat := _combat_manager()
	if combat == null:
		return _failure("В этой сцене нет боевого менеджера.")
	if combat.active:
		return _failure("Бой уже идёт.")
	if not combat.start_combat(initiator, target):
		return _failure("Не удалось начать бой: рядом нет врагов.")
	return _success(
		"Бой начат вокруг «%s»." % initiator.get_display_name(),
		{"initiator": initiator}
	)


func end_combat() -> Dictionary:
	if not _is_server_context():
		return _failure("Бой завершает только сервер.")
	var combat := _combat_manager()
	if combat == null or not combat.active:
		return _failure("Бой не идёт.")
	combat.end_combat()
	return _success("Бой завершён.")


## Master-only note attached to a creature's node name. Players never see it.
func set_note(creature: Creature, text: String) -> Dictionary:
	if not _is_server_context():
		return _failure("Заметки пишет только сервер.")
	if creature == null or not is_instance_valid(creature):
		return _failure("Существо не найдено.")
	_notes[str(creature.name)] = text.strip_edges()
	return _success("Заметка для «%s» сохранена." % creature.get_display_name())


func note_for(creature: Creature) -> String:
	if creature == null or not is_instance_valid(creature):
		return ""
	return str(_notes.get(str(creature.name), ""))


## Master override: force a creature visible or hidden for every player.
func set_visibility(creature: Creature, visible: bool) -> Dictionary:
	if not _is_server_context():
		return _failure("Видимость меняет только сервер.")
	if creature == null or not is_instance_valid(creature):
		return _failure("Существо не найдено.")
	var service = get_tree().get_first_node_in_group("visibility_service")
	if service == null or not service.has_method("force_visible"):
		return _failure("Сервис видимости недоступен.")
	service.force_visible(creature, visible)
	return _success(
		"«%s» %s для игроков." % [
			creature.get_display_name(), "показан" if visible else "скрыт",
		]
	)


# --- session snapshot -------------------------------------------------------

func export_spawned() -> Array:
	var out: Array = []
	if _spawns_root == null:
		return out
	for child in _spawns_root.get_children():
		if not (child is MonsterCreature):
			continue
		var creature := child as MonsterCreature
		# A dead body stays in the scene hidden; saving it would revive it.
		if not creature.is_alive or creature.is_queued_for_deletion():
			continue
		out.append({
			"name": str(creature.name),
			"definition_id": String(creature.definition_id),
			"display_name": creature.get_display_name(),
			"position": [
				creature.global_position.x,
				creature.global_position.y,
				creature.global_position.z,
			],
			"hp": creature.current_hp,
			"master_controlled": creature.master_controlled,
			"note": note_for(creature),
		})
	return out


func clear_spawned() -> void:
	if _spawns_root == null:
		return
	for child in _spawns_root.get_children():
		child.queue_free()
	_notes.clear()
	_next_spawn_id = 1


## Returns the saved node name -> restored creature.
func restore_spawned(records: Array) -> Dictionary:
	var restored := {}
	for record in records:
		if not (record is Dictionary):
			continue
		var position := Vector3.ZERO
		var raw_position: Variant = record.get("position", null)
		if raw_position is Array and raw_position.size() == 3:
			position = Vector3(
				float(raw_position[0]), float(raw_position[1]), float(raw_position[2])
			)
		var result := spawn_creature(
			str(record.get("definition_id", "")),
			position,
			str(record.get("display_name", ""))
		)
		if not bool(result.get("ok", false)):
			continue
		var creature: Variant = result.get("creature")
		if not (creature is MonsterCreature):
			continue
		var monster := creature as MonsterCreature
		monster.master_controlled = bool(record.get("master_controlled", false))
		monster.restore_hp(int(record.get("hp", monster.max_hp)))
		set_note(monster, str(record.get("note", "")))
		restored[str(record.get("name", ""))] = monster
	return restored


# --- lookup and listing -----------------------------------------------------

## Finds a creature by node name first, then display name / nickname.
func find_creature(handle: String) -> Creature:
	if handle.is_empty():
		return null
	var needle := handle.to_lower()
	var creatures := get_tree().get_nodes_in_group("creatures")
	for node in creatures:
		if node is Creature and str(node.name).to_lower() == needle:
			return node as Creature
	for node in creatures:
		if node is Creature:
			var creature := node as Creature
			if creature.get_display_name().to_lower() == needle \
					or creature.nickname.to_lower() == needle:
				return creature
	return null


func find_player(handle: String) -> PlayerCharacter:
	if handle.is_empty():
		return null
	var needle := handle.to_lower()
	var players := get_tree().get_nodes_in_group("players")
	for node in players:
		if node is PlayerCharacter and str(node.name).to_lower() == needle:
			return node as PlayerCharacter
	for node in players:
		if node is PlayerCharacter:
			var player := node as PlayerCharacter
			if player.get_display_name().to_lower() == needle \
					or player.nickname.to_lower() == needle:
				return player
	return null


func list_creatures() -> Array[Dictionary]:
	var rows: Array[Dictionary] = []
	for node in get_tree().get_nodes_in_group("creatures"):
		if not (node is Creature):
			continue
		var creature := node as Creature
		rows.append({
			"name": str(creature.name),
			"display": creature.get_display_name(),
			"hp": creature.current_hp,
			"max_hp": creature.max_hp,
			"faction": "player" if creature is PlayerCharacter else "monster",
			"controlled": creature.master_controlled,
			"in_combat": creature.in_combat,
			"note": note_for(creature),
		})
	return rows


func format_creature_list() -> String:
	var lines := PackedStringArray()
	for row in list_creatures():
		lines.append("%s · %s · %d/%d · %s%s" % [
			row["name"],
			row["display"],
			row["hp"],
			row["max_hp"],
			row["faction"],
			" · мастер" if bool(row["controlled"]) else "",
		])
	return "\n".join(lines) if not lines.is_empty() else "В сцене нет существ."


# --- spawner ----------------------------------------------------------------

func _can_replicate() -> bool:
	return multiplayer.has_multiplayer_peer() \
		and not (multiplayer.multiplayer_peer is OfflineMultiplayerPeer)


## Runs on every peer. Sets identity before the node enters the tree so the
## creature's `_ready()` builds its labels with the final name.
func _spawn_master_node(data: Dictionary) -> Node:
	var scene_path := str(data.get("scene", ""))
	var packed := load(scene_path) as PackedScene
	if packed == null:
		push_error("WorldMasterService: cannot load '%s'" % scene_path)
		return null
	var node := packed.instantiate()
	var creature := node as Creature
	if creature == null:
		push_error("WorldMasterService: '%s' is not a Creature" % scene_path)
		node.queue_free()
		return null
	node.name = str(data.get("name", "Master"))
	var point: Variant = data.get("position", Vector3.ZERO)
	if creature is MonsterCreature:
		(creature as MonsterCreature).setup_from_payload(data)
	else:
		creature.display_name = str(data.get("display_name", "Существо"))
		creature.nickname = creature.display_name
	if point is Vector3:
		node.position = point
	return creature


## Resolves a spawn id to a scene and optional definition id.
func _resolve_spawn(type_id: String) -> Dictionary:
	var monster := MonsterCatalog.find(StringName(type_id))
	if monster != null:
		return {
			"scene": monster.scene_path,
			"definition_id": String(type_id),
			"default_name": monster.display_name,
		}
	if SPAWNABLE.has(type_id):
		return {
			"scene": str(SPAWNABLE[type_id]),
			"definition_id": "",
			"default_name": type_id.capitalize(),
		}
	return {}


# --- helpers ----------------------------------------------------------------

func _combat_manager() -> Node:
	return get_tree().get_first_node_in_group("combat_manager")


func _success(text: String, data: Dictionary = {}) -> Dictionary:
	var result := {"ok": true, "text": text}
	result.merge(data, true)
	return result


func _failure(text: String) -> Dictionary:
	return {"ok": false, "text": text}


func _is_server_context() -> bool:
	if not multiplayer.has_multiplayer_peer():
		return true
	return multiplayer.is_server()
