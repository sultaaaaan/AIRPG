class_name MasterCommand
extends RefCounted
## Pure parser for world-master console commands. No nodes, no networking.
##
## `parse()` only validates syntax and shapes the arguments; the world state is
## validated by `WorldMasterService`. Keeping the parser pure means the command
## grammar can be tested without a scene or a server.

const ORDER := [
	"spawn", "despawn", "possess", "release", "attack", "teleport",
	"give", "fight", "endfight", "note", "reveal", "hide", "list", "help",
]

const USAGE := {
	"spawn": "spawn <тип> <x> <z> [имя]",
	"despawn": "despawn <существо>",
	"possess": "possess <существо>",
	"release": "release <существо>",
	"attack": "attack <существо> <цель>",
	"teleport": "teleport <существо> <x> <z>",
	"give": "give <игрок> <предмет> [количество]",
	"fight": "fight <инициатор> [цель]",
	"endfight": "endfight",
	"note": "note <существо> <текст>",
	"reveal": "reveal <существо>",
	"hide": "hide <существо>",
	"list": "list",
	"help": "help",
}


## Returns `{ok: true, command: "...", ...}` or `{ok: false, error: "..."}`.
static func parse(line: String) -> Dictionary:
	var text := line.strip_edges()
	if text.is_empty():
		return _error("Пустая команда. Введите help.")

	var space := text.find(" ")
	var command := (text if space < 0 else text.substr(0, space)).to_lower()
	var rest := "" if space < 0 else text.substr(space + 1).strip_edges()

	match command:
		"spawn":
			return _parse_spawn(rest)
		"despawn", "possess", "release", "reveal", "hide":
			return _parse_single_creature(command, rest)
		"attack":
			return _parse_attack(rest)
		"teleport":
			return _parse_teleport(rest)
		"give":
			return _parse_give(rest)
		"fight":
			return _parse_fight(rest)
		"endfight", "list", "help":
			return {"ok": true, "command": command}
		"note":
			return _parse_note(rest)
		_:
			return _error("Неизвестная команда «%s»." % command)


static func help_text() -> String:
	var lines := PackedStringArray(["Команды мастера:"])
	for command in ORDER:
		lines.append("  " + str(USAGE[command]))
	return "\n".join(lines)


# --- per-command parsers ----------------------------------------------------

static func _parse_spawn(rest: String) -> Dictionary:
	var tokens := rest.split(" ", false)
	if tokens.size() < 3:
		return _usage("spawn")
	if not tokens[1].is_valid_float() or not tokens[2].is_valid_float():
		return _error("Координаты x и z должны быть числами.")
	var display_name := ""
	if tokens.size() > 3:
		display_name = " ".join(tokens.slice(3))
	return {
		"ok": true,
		"command": "spawn",
		"type": tokens[0].to_lower(),
		"position": Vector3(tokens[1].to_float(), 0.05, tokens[2].to_float()),
		"display_name": display_name,
	}


static func _parse_single_creature(command: String, rest: String) -> Dictionary:
	var tokens := rest.split(" ", false)
	if tokens.size() != 1:
		return _usage(command)
	return {"ok": true, "command": command, "target": tokens[0]}


static func _parse_attack(rest: String) -> Dictionary:
	var tokens := rest.split(" ", false)
	if tokens.size() != 2:
		return _usage("attack")
	return {
		"ok": true,
		"command": "attack",
		"attacker": tokens[0],
		"target": tokens[1],
	}


static func _parse_teleport(rest: String) -> Dictionary:
	var tokens := rest.split(" ", false)
	if tokens.size() != 3:
		return _usage("teleport")
	if not tokens[1].is_valid_float() or not tokens[2].is_valid_float():
		return _error("Координаты x и z должны быть числами.")
	return {
		"ok": true,
		"command": "teleport",
		"target": tokens[0],
		"position": Vector3(tokens[1].to_float(), 0.05, tokens[2].to_float()),
	}


static func _parse_give(rest: String) -> Dictionary:
	var tokens := rest.split(" ", false)
	if tokens.size() < 2 or tokens.size() > 3:
		return _usage("give")
	var quantity := 1
	if tokens.size() == 3:
		if not tokens[2].is_valid_int():
			return _error("Количество должно быть целым числом.")
		quantity = tokens[2].to_int()
		if quantity < 1 or quantity > 999:
			return _error("Количество должно быть от 1 до 999.")
	return {
		"ok": true,
		"command": "give",
		"player": tokens[0],
		"item": tokens[1],
		"quantity": quantity,
	}


static func _parse_fight(rest: String) -> Dictionary:
	var tokens := rest.split(" ", false)
	if tokens.size() < 1 or tokens.size() > 2:
		return _usage("fight")
	return {
		"ok": true,
		"command": "fight",
		"initiator": tokens[0],
		"target": tokens[1] if tokens.size() == 2 else "",
	}


static func _parse_note(rest: String) -> Dictionary:
	var parts := rest.split(" ", false, 1)
	if parts.size() < 2:
		return _usage("note")
	return {
		"ok": true,
		"command": "note",
		"target": parts[0],
		"text": parts[1].strip_edges(),
	}


# --- result helpers ---------------------------------------------------------

static func _usage(command: String) -> Dictionary:
	return _error("Использование: %s" % str(USAGE.get(command, command)))


static func _error(message: String) -> Dictionary:
	return {"ok": false, "error": message}
