class_name ItemInstance
extends RefCounted
## One concrete item in an inventory, chest or on the ground.
##
## The definition (ItemDefinition) describes the type; this object carries the
## state that can differ between two copies: quantity, charges, durability,
## condition, identification and binding. On the wire it is a flat Dictionary.

## Starting inventories get a deterministic per-peer range; runtime items
## allocated by the server live in a separate, higher range. The high bits keep
## peer IDs (which ENet can make large) from colliding with runtime counters.
const PLAYER_UID_BASE: int = 1 << 40
const PLAYER_UID_STRIDE: int = 100
const RUNTIME_UID_BASE: int = 1 << 41

static var _next_uid: int = RUNTIME_UID_BASE

var uid: int = 0
var def_id: StringName = &""
var quantity: int = 1
var charges: int = -1
var durability: int = -1
var condition: int = ItemTypes.Condition.NORMAL
var identified: bool = true
var bound_to: int = 0
var custom_name: String = ""
## Ring of Spell Storing: `[{"id": "magic_missile", "level": 1}]`.
## Static item definitions cannot hold per-copy spells, so they live here and
## travel with the normal inventory payload.
var stored_spells: Array = []
## Rod of Absorption: spell levels currently stored inside this rod.
var absorbed_levels: int = 0


static func allocate_uid() -> int:
	if _next_uid < RUNTIME_UID_BASE:
		_next_uid = RUNTIME_UID_BASE
	var value := _next_uid
	_next_uid += 1
	return value


## Gives saved items fresh uids. The counter restarts every match, so uids from
## a file would clash with the ones chests, merchants and drops hand out.
static func renumber(inventory: Inventory, equipment: EquipmentState = null) -> void:
	var renamed := {}
	for item in inventory.slots:
		var fresh := allocate_uid()
		renamed[item.uid] = fresh
		item.uid = fresh
	if equipment == null:
		return
	for slot in equipment.slots.keys():
		if renamed.has(equipment.slots[slot]):
			equipment.slots[slot] = renamed[equipment.slots[slot]]
		else:
			equipment.slots.erase(slot)
	for index in range(equipment.attuned.size() - 1, -1, -1):
		if renamed.has(equipment.attuned[index]):
			equipment.attuned[index] = renamed[equipment.attuned[index]]
		else:
			equipment.attuned.remove_at(index)


static func reset_uid_counter() -> void:
	_next_uid = RUNTIME_UID_BASE


static func create(definition: ItemDefinition, count: int = 1) -> ItemInstance:
	var instance := ItemInstance.new()
	instance.uid = allocate_uid()
	instance.def_id = definition.id
	instance.quantity = maxi(1, count)
	if definition.durability_max > 0:
		instance.durability = definition.durability_max
	if definition.magic != null and definition.magic.charges_max > 0:
		instance.charges = definition.magic.charges_max
	return instance


## Builds an instance from the old string-id payload. Used for starting gear
## and for importing version-1 inventory snapshots.
static func from_legacy(
	item_id: StringName,
	display_name: String,
	count: int,
	uid_hint: int = 0
) -> ItemInstance:
	var instance := ItemInstance.new()
	instance.uid = uid_hint if uid_hint > 0 else allocate_uid()
	instance.def_id = item_id
	instance.quantity = maxi(1, count)
	var definition := ItemDatabase.find(item_id)
	if definition == null:
		if not display_name.is_empty():
			instance.custom_name = display_name
	else:
		if definition.durability_max > 0:
			instance.durability = definition.durability_max
		if definition.magic != null and definition.magic.charges_max > 0:
			instance.charges = definition.magic.charges_max
	return instance


static func from_dict(data: Dictionary) -> ItemInstance:
	var instance := ItemInstance.new()
	instance.uid = int(data.get("uid", 0))
	if instance.uid <= 0:
		instance.uid = allocate_uid()
	instance.def_id = StringName(str(data.get("def", data.get("id", ""))))
	instance.quantity = maxi(1, int(data.get("qty", data.get("quantity", 1))))
	instance.charges = int(data.get("charges", -1))
	instance.durability = int(data.get("dur", data.get("durability", -1)))
	instance.condition = int(data.get("cond", data.get("condition", ItemTypes.Condition.NORMAL)))
	instance.identified = bool(data.get("ident", data.get("identified", true)))
	instance.bound_to = int(data.get("bind", data.get("bound_to", 0)))
	instance.custom_name = str(data.get("name", data.get("custom_name", "")))
	instance.absorbed_levels = maxi(0, int(data.get("absorbed", 0)))
	var stored: Variant = data.get("stored", [])
	if stored is Array:
		for raw in stored:
			if raw is Dictionary:
				var spell_id := str(raw.get("id", ""))
				var level := int(raw.get("level", 0))
				if not spell_id.is_empty() and level > 0:
					instance.stored_spells.append({"id": spell_id, "level": level})
	var definition := ItemDatabase.find(instance.def_id)
	if definition != null and definition.durability_max > 0:
		if instance.durability < 0:
			instance.durability = definition.durability_max
		instance.set_durability(instance.durability)
	return instance


func to_dict() -> Dictionary:
	return {
		"uid": uid,
		"def": String(def_id),
		"qty": quantity,
		"charges": charges,
		"dur": durability,
		"cond": condition,
		"ident": identified,
		"bind": bound_to,
		"name": custom_name,
		"stored": stored_spells.duplicate(true),
		"absorbed": absorbed_levels,
	}


func display_name() -> String:
	if not custom_name.is_empty():
		return custom_name
	var definition := ItemDatabase.find(def_id)
	if definition != null:
		return definition.display_name
	return String(def_id)


func stack_limit() -> int:
	var definition := ItemDatabase.find(def_id)
	return maxi(1, definition.max_stack) if definition != null else 1


func total_weight() -> float:
	var definition := ItemDatabase.find(def_id)
	if definition == null:
		return 0.0
	return maxf(0.0, definition.weight_lb) * quantity


func total_value_cp() -> int:
	var definition := ItemDatabase.find(def_id)
	if definition == null:
		return 0
	return maxi(0, definition.value_cp) * quantity


func durability_max() -> int:
	var definition := ItemDatabase.find(def_id)
	return maxi(0, definition.durability_max) if definition != null else 0


func set_durability(value: int) -> void:
	var maximum := durability_max()
	if maximum <= 0:
		durability = -1
		condition = ItemTypes.Condition.NORMAL
		return
	durability = clampi(value, 0, maximum)
	if durability <= 0:
		condition = ItemTypes.Condition.BROKEN
	elif durability <= maximum / 2:
		condition = ItemTypes.Condition.DAMAGED
	else:
		condition = ItemTypes.Condition.NORMAL


func can_stack_with(other: ItemInstance) -> bool:
	if other == null or def_id != other.def_id:
		return false
	return condition == other.condition \
		and charges == other.charges \
		and durability == other.durability \
		and identified == other.identified \
		and bound_to == other.bound_to \
		and custom_name == other.custom_name \
		and stored_spells == other.stored_spells \
		and absorbed_levels == other.absorbed_levels


func duplicate_with_new_uid(count: int) -> ItemInstance:
	var copy := ItemInstance.new()
	copy.uid = allocate_uid()
	copy.def_id = def_id
	copy.quantity = maxi(1, count)
	copy.charges = charges
	copy.durability = durability
	copy.condition = condition
	copy.identified = identified
	copy.bound_to = bound_to
	copy.custom_name = custom_name
	copy.stored_spells = stored_spells.duplicate(true)
	copy.absorbed_levels = absorbed_levels
	return copy


func is_empty() -> bool:
	return quantity <= 0
