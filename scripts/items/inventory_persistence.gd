class_name InventoryPersistence
extends RefCounted
## Server-side runtime inventory snapshot. Each player gets one file keyed by a
## hash of the nickname, so peer ids can change between sessions.

const VERSION := 1
const DIR := "user://inventories"

## Tests set this to false so no files touch the real user:// folder.
static var enabled: bool = true


static func path_for(player_name: String) -> String:
	var key := player_name.strip_edges().to_lower()
	if key.is_empty():
		key = "unknown"
	return "%s/%s.json" % [DIR, key.md5_text()]


static func save(
	path: String,
	player_name: String,
	inventory: Inventory,
	equipment: EquipmentState
) -> bool:
	if inventory == null or equipment == null:
		return false
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(DIR))
	var file := FileAccess.open(path, FileAccess.WRITE)
	if file == null:
		push_error("InventoryPersistence: cannot write %s" % path)
		return false
	file.store_string(JSON.stringify({
		"version": VERSION,
		"name": player_name,
		"inventory": inventory.to_payload(),
		"equipment": equipment.to_payload(),
	}, "\t"))
	return true


static func load(path: String, inventory: Inventory, equipment: EquipmentState) -> bool:
	if inventory == null or equipment == null or not FileAccess.file_exists(path):
		return false
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
	if not (parsed is Dictionary):
		return false
	var raw_inventory: Variant = parsed.get("inventory", null)
	if not (raw_inventory is Dictionary):
		return false
	inventory.apply_payload(raw_inventory)
	var raw_equipment: Variant = parsed.get("equipment", null)
	if raw_equipment is Dictionary:
		equipment.apply_payload(raw_equipment, inventory)
	ItemInstance.renumber(inventory, equipment)
	return true


static func clear(path: String) -> void:
	if FileAccess.file_exists(path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
