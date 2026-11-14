class_name EncounterDefinition
extends Resource
## A prepared encounter: a spawn group plus a party-entry trigger.
##
## Encounters are data, not scenes: the master can place them in JSON and the
## server spawns the creatures through `WorldMasterService`. `master` encounters
## ignore the trigger and wait for a manual start.

const TRIGGER_PARTY := &"party_entry"
const TRIGGER_MASTER := &"master"

@export_group("Identity")
@export var id: StringName = &""
@export var display_name: String = ""
@export_multiline var description: String = ""

@export_group("Trigger")
@export var position: Vector3 = Vector3.ZERO
@export_range(5, 200, 5) var radius_ft: int = 30
@export var trigger: StringName = TRIGGER_PARTY
@export var one_shot: bool = true
## Start combat with the first spawned creature when the encounter fires.
@export var auto_combat: bool = false

@export_group("Spawns")
@export var spawns: Array[EncounterSpawn] = []


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if id == &"":
		problems.append("encounter id is empty")
	if display_name.strip_edges().is_empty():
		problems.append("encounter '%s' has an empty display_name" % id)
	if radius_ft < 5:
		problems.append("encounter '%s' radius is too small" % id)
	if trigger != TRIGGER_PARTY and trigger != TRIGGER_MASTER:
		problems.append("encounter '%s' has unknown trigger '%s'" % [id, trigger])
	if spawns.is_empty():
		problems.append("encounter '%s' has no spawns" % id)
	for spawn in spawns:
		if spawn == null:
			problems.append("encounter '%s' has a null spawn" % id)
		else:
			problems.append_array(spawn.validate())
	return problems
