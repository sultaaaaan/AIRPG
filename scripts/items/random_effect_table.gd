class_name RandomEffectTable
extends Resource
## Data-driven d100-style outcome table for items such as Bag of Beans.
##
## The table is embedded in ItemDefinition when the item is generated, so it
## needs no runtime catalog. ItemEffectResolver handles the structured effects;
## the player resolves optional summons because they need the scene tree.

@export var dice: String = "1d100"
@export_multiline var fallback_text: String = "Эффект пока не механизирован."
@export var entries: Array[RandomEffectEntry] = []


func faces() -> int:
	var parts := dice.split("d", false, 1)
	if parts.size() != 2 or int(parts[0]) <= 0 or int(parts[1]) <= 0:
		return 100
	return int(parts[1])


## Rolls the die and returns {"roll": int, "entry": RandomEffectEntry|null}.
func resolve(rng: RandomNumberGenerator) -> Dictionary:
	var value := rng.randi_range(1, faces())
	return {"roll": value, "entry": find_entry(value)}


func find_entry(roll: int) -> RandomEffectEntry:
	for entry in entries:
		if entry != null and entry.matches(roll):
			return entry
	return null


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	var parts := dice.split("d", false, 1)
	if parts.size() != 2 or int(parts[0]) <= 0 or int(parts[1]) <= 0:
		problems.append("random_effect.dice must look like 1d100")
	var rolls := faces()
	if entries.is_empty():
		problems.append("random_effect has no entries")
	if fallback_text.strip_edges().is_empty():
		problems.append("random_effect fallback_text is empty")
	for index in entries.size():
		var entry := entries[index]
		if entry == null:
			problems.append("random_effect entry %d is null" % index)
			continue
		for problem in entry.validate(rolls):
			problems.append("random_effect entry %d: %s" % [index, problem])
		for other in range(index + 1, entries.size()):
			var later := entries[other]
			if later == null:
				continue
			if entry.min_roll <= later.max_roll and later.min_roll <= entry.max_roll:
				problems.append("random_effect entries %d and %d overlap" % [index, other])
	return problems
