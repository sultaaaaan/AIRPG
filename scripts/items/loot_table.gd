class_name LootTable
extends RefCounted
## Weighted loot roll. Entries are plain dictionaries:
##   {"id": "potion_of_healing", "weight": 45, "min": 1, "max": 1}
## The caller resolves the definition and creates an ItemInstance.

static func roll(entries: Array, rng: RandomNumberGenerator) -> Dictionary:
	if entries.is_empty() or rng == null:
		return {}
	var total := 0
	for entry in entries:
		if entry is Dictionary:
			total += maxi(0, int(entry.get("weight", 1)))
	if total <= 0:
		return {}

	var pick := rng.randi_range(1, total)
	var running := 0
	for entry in entries:
		if not (entry is Dictionary):
			continue
		running += maxi(0, int(entry.get("weight", 1)))
		if pick > running:
			continue
		var item_id := StringName(str(entry.get("id", "")))
		if item_id == &"":
			return {}
		var minimum := maxi(1, int(entry.get("min", 1)))
		var maximum := maxi(minimum, int(entry.get("max", minimum)))
		return {
			"id": item_id,
			"quantity": rng.randi_range(minimum, maximum),
		}
	return {}
