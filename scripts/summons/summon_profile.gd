class_name SummonProfile
extends Resource
## Read-only description of a creature summoned by an item.
##
## The definition lives on the item (`ItemDefinition.summon`); the runtime state
## lives on the spawned `SummonedCreature`. A profile may also carry a random
## table of stat overrides, used later by Bag of Tricks.

const DEFAULT_SCENE: String = "res://scenes/summons/SummonedBeast.tscn"

## Faction values match Creature.Faction without importing the node script.
const FACTION_PLAYERS: int = 0
const FACTION_MONSTERS: int = 1
const FACTION_NEUTRAL: int = 2

const FACTION_KEYS := {
	&"players": FACTION_PLAYERS,
	&"monsters": FACTION_MONSTERS,
	&"neutral": FACTION_NEUTRAL,
}

const REQUIRED_STATS := ["max_hp", "armor_class"]
const DICE_STATS := ["damage_dice"]

@export_group("Identity")
## Scene instantiated on every peer by the summon spawner.
@export var scene_path: String = DEFAULT_SCENE
## Default overhead name; a random-table entry may override it.
@export var display_name: String = "Призванное существо"
## Server lifetime in seconds. <= 0 would be a permanent summon.
@export var duration_sec: float = 3600.0
## How many copies of this summon one owner may have at once.
@export_range(1, 20, 1) var max_active: int = 1
## How many creatures one item use creates. Golden Lions spawn a pair.
@export_range(1, 8, 1) var spawn_count: int = 1
## Creature.Faction value of the summoned ally.
@export var faction: int = FACTION_PLAYERS

@export_group("Behaviour")
@export var controllable: bool = false
@export var despawn_on_death: bool = true

@export_group("Stats")
## Base stat block. See SummonedCreature.STAT_DEFAULTS for recognised keys.
@export var stats: Dictionary = {}
## Optional variants merged over `stats`; one entry is rolled on spawn.
@export var random_table: Array[Dictionary] = []


func stat(key: StringName, fallback: Variant) -> Variant:
	var text_key := String(key)
	if stats.has(text_key):
		return stats[text_key]
	if stats.has(key):
		return stats[key]
	return fallback


func stat_int(key: StringName, fallback: int) -> int:
	return int(stat(key, fallback))


func stat_name(key: StringName, fallback: StringName) -> StringName:
	return StringName(str(stat(key, fallback)))


## Rolls one random-table entry, or returns an empty Dictionary when the
## profile has no table. The caller merges it over `stats`.
func roll_variant(rng: RandomNumberGenerator) -> Dictionary:
	if random_table.is_empty() or rng == null:
		return {}
	var index := rng.randi_range(0, random_table.size() - 1)
	var entry: Variant = random_table[index]
	return entry.duplicate(true) if entry is Dictionary else {}


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if scene_path.is_empty():
		problems.append("summon.scene is empty")
	elif not scene_path.ends_with(".tscn"):
		problems.append("summon.scene must be a .tscn path")
	elif not ResourceLoader.exists(scene_path):
		problems.append("summon.scene '%s' does not exist" % scene_path)
	if display_name.strip_edges().is_empty():
		problems.append("summon.display_name is empty")
	if duration_sec < 0.0:
		problems.append("summon.duration_sec cannot be negative")
	if max_active < 1:
		problems.append("summon.max_active must be at least 1")
	if spawn_count < 1:
		problems.append("summon.spawn_count must be at least 1")
	elif spawn_count > max_active:
		problems.append("summon.spawn_count cannot exceed max_active")
	if faction < FACTION_PLAYERS or faction > FACTION_NEUTRAL:
		problems.append("summon.faction is invalid")

	problems.append_array(_validate_stats(stats, "summon.stats", true))
	for index in random_table.size():
		var label := "summon.random_table[%d]" % index
		var entry: Variant = random_table[index]
		if not (entry is Dictionary) or entry.is_empty():
			problems.append("%s must be a non-empty object" % label)
			continue
		problems.append_array(_validate_stats(entry, label, false))
	return problems


func _validate_stats(source: Dictionary, label: String, require_core: bool) -> PackedStringArray:
	var problems := PackedStringArray()
	if require_core:
		for key in REQUIRED_STATS:
			if int(source.get(key, 0)) <= 0:
				problems.append("%s.%s must be positive" % [label, key])
	else:
		for key in REQUIRED_STATS:
			if source.has(key) and int(source[key]) <= 0:
				problems.append("%s.%s must be positive" % [label, key])
	for key in DICE_STATS:
		if not source.has(key):
			continue
		var dice := str(source[key])
		# Empty dice means flat damage from a manual attack (e.g. a weasel).
		if dice.is_empty():
			continue
		var parts := dice.split("d", false, 1)
		if parts.size() != 2 or int(parts[0]) <= 0 or int(parts[1]) <= 0:
			problems.append("%s.%s must look like 2d6" % [label, key])
	return problems
