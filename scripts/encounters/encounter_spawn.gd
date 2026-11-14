class_name EncounterSpawn
extends Resource
## One creature in an encounter. Offsets are relative to the encounter point.

@export var monster_id: StringName = &""
@export var display_name: String = ""
@export var offset: Vector3 = Vector3.ZERO
## 0 keeps the stat block's hit points.
@export var hp: int = 0


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if monster_id == &"":
		problems.append("encounter spawn has no monster_id")
	elif MonsterCatalog.find(monster_id) == null:
		problems.append("encounter spawn references unknown monster '%s'" % monster_id)
	return problems
