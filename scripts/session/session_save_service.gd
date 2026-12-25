class_name SessionSaveService
extends Node
## Server-authoritative session snapshot: characters (including learned
## abilities and spells), inventories, master-spawned creatures, dropped items,
## static pickups, chests and master notes.
##
## The file is JSON with an explicit version. Loading rebuilds the current scene
## instead of changing scenes, so the host can save and continue in the same
## arena. Clients never write world state; the host owns the file.

signal session_saved(slot: String, ok: bool, text: String)
signal session_loaded(slot: String, ok: bool, text: String)

const VERSION: int = 1
const DEFAULT_SLOT: String = "default"

## Tests point this at a temporary folder.
static var save_dir: String = "user://sessions"


func save_session(slot: String = DEFAULT_SLOT) -> Dictionary:
	if not _is_server_context():
		return _fail("Сохранять сессию может только сервер.")
	var game := get_parent()
	if game == null:
		return _fail("Сервис сохранения вне игры.")
	var data := _build_snapshot(game)
	var path := path_for(slot)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(save_dir))
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		return _fail("Не удалось записать %s." % path)
	file.store_string(JSON.stringify(data, "\t"))
	file.close()
	var result := _ok("Сессия сохранена: %s." % slot)
	session_saved.emit(slot, true, result["text"])
	return result


func load_session(slot: String = DEFAULT_SLOT) -> Dictionary:
	if not _is_server_context():
		return _fail("Загружать сессию может только сервер.")
	var path := path_for(slot)
	if not FileAccess.file_exists(path):
		return _fail("Сохранение «%s» не найдено." % slot)
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not (parsed is Dictionary):
		return _fail("Файл сохранения повреждён.")
	var data := parsed as Dictionary
	var version := int(data.get("version", 0))
	if version != VERSION:
		return _fail("Несовместимая версия сохранения: %d (нужна %d)." % [version, VERSION])
	var game := get_parent()
	if game == null:
		return _fail("Сервис сохранения вне игры.")
	var applied := _apply_snapshot(game, data)
	if not bool(applied.get("ok", false)):
		return applied
	var result := _ok("Сессия загружена: %s." % slot)
	session_loaded.emit(slot, true, result["text"])
	return result


func has_session(slot: String = DEFAULT_SLOT) -> bool:
	return FileAccess.file_exists(path_for(slot))


func path_for(slot: String) -> String:
	var key := slot.strip_edges().to_lower()
	if key.is_empty():
		key = DEFAULT_SLOT
	return "%s/%s.json" % [save_dir, key]


# --- snapshot ---------------------------------------------------------------

func _build_snapshot(game: Node) -> Dictionary:
	var players: Array = []
	var players_root := game.get_node_or_null("Players")
	if players_root != null:
		for child in players_root.get_children():
			if child is PlayerCharacter:
				players.append((child as PlayerCharacter).export_session_state())

	var world := {
		"spawned": [],
		"dropped_items": [],
		"static_pickups": [],
		"chests": {},
	}
	if game.world_master != null:
		world["spawned"] = game.world_master.export_spawned()
	if game.has_method("export_dropped_items"):
		world["dropped_items"] = game.export_dropped_items()
	if game.has_method("export_static_pickups"):
		world["static_pickups"] = game.export_static_pickups()
	if game.encounter_service != null:
		world["encounters"] = game.encounter_service.export_state()
	for node in get_tree().get_nodes_in_group("loot_chests"):
		if node is LootChest:
			world["chests"][str(node.name)] = node.export_state()

	return {
		"version": VERSION,
		"saved_at": Time.get_unix_time_from_system(),
		"players": players,
		"world": world,
		"progress": {},
	}


func _apply_snapshot(game: Node, data: Dictionary) -> Dictionary:
	var world: Variant = data.get("world", {})
	if not (world is Dictionary):
		return _fail("В сохранении нет состояния мира.")
	var world_data := world as Dictionary

	# A running fight would keep turns for creatures that are about to vanish.
	if game.combat_manager != null and game.combat_manager.active:
		game.combat_manager.end_combat()
	if game.world_master != null:
		game.world_master.clear_spawned()
	if game.has_method("clear_dropped_items"):
		game.clear_dropped_items()
	if game.has_method("restore_static_pickups"):
		game.restore_static_pickups(world_data.get("static_pickups", []))

	var chests: Variant = world_data.get("chests", {})
	if chests is Dictionary:
		for node in get_tree().get_nodes_in_group("loot_chests"):
			if node is LootChest:
				var payload: Variant = chests.get(str(node.name), null)
				if payload is Dictionary:
					node.restore_state(payload)

	var spawned: Variant = world_data.get("spawned", [])
	var spawned_names := {}
	if game.world_master != null and spawned is Array:
		spawned_names = game.world_master.restore_spawned(spawned)

	if game.encounter_service != null:
		var encounter_state: Variant = world_data.get("encounters", {})
		if encounter_state is Dictionary:
			game.encounter_service.restore_state(encounter_state, spawned_names)

	var drops: Variant = world_data.get("dropped_items", [])
	if game.has_method("restore_dropped_items") and drops is Array:
		game.restore_dropped_items(drops)

	var players: Variant = data.get("players", [])
	var applied_players := 0
	if players is Array:
		for record in players:
			if not (record is Dictionary):
				continue
			var nickname := str(record.get("nickname", ""))
			if game.has_method("find_player_by_nickname"):
				var candidate: Variant = game.find_player_by_nickname(nickname)
				if candidate is PlayerCharacter:
					if (candidate as PlayerCharacter).apply_session_state(record):
						applied_players += 1
					else:
						push_warning("SessionSave: cannot apply player '%s'" % nickname)

	return _ok("Сессия применена (%d игроков)." % applied_players)


# --- helpers ----------------------------------------------------------------

func _is_server_context() -> bool:
	if not multiplayer.has_multiplayer_peer():
		return true
	return multiplayer.is_server()


func _ok(text: String) -> Dictionary:
	return {"ok": true, "text": text}


func _fail(text: String) -> Dictionary:
	return {"ok": false, "text": text}
