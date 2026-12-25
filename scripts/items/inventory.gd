class_name Inventory
extends RefCounted
## Runtime inventory for one player, chest or container.
##
## Slots hold ItemInstance objects: the definition id alone is no longer enough
## because two copies can differ by charges, durability or identification.
## `add_item` keeps the old string-id contract and returns the leftover.

signal changed

const MAX_SLOTS: int = 40

var slots: Array[ItemInstance] = []
## Base 40 plus container bonuses. Chests stay at the base value.
var capacity: int = MAX_SLOTS
## Single wallet in dinars, the only currency (1 dinar = 1 rulebook copper).
## Every change notifies the UI, also in a solo game where no RPC is sent.
var balance_cp: int = 0:
	set(value):
		if value == balance_cp:
			return
		balance_cp = value
		changed.emit()


## Replaces the contents with the starting equipment from the spawn payload.
## `starting_gold` is in rulebook gold pieces; the wallet holds dinars.
## `uid_base` makes starting-inventory UIDs deterministic on every peer.
func setup(entries: Array, starting_gold: int, uid_base: int = 0) -> void:
	slots.clear()
	capacity = MAX_SLOTS
	var next_uid := uid_base
	for entry in entries:
		if not (entry is Dictionary):
			continue
		var item_id := StringName(str(entry.get("item_id", "")))
		if item_id == &"":
			continue
		var instance := ItemInstance.from_legacy(
			item_id,
			str(entry.get("display_name", item_id)),
			int(entry.get("quantity", 1)),
			next_uid
		)
		if uid_base > 0:
			next_uid += 1
		_add_instance_silent(instance)
	balance_cp = ItemFormat.gold_to_dinars(starting_gold)
	changed.emit()


## Adds up to `quantity`; returns how many did NOT fit.
func add_item(item_id: StringName, display_name: String, quantity: int) -> int:
	if item_id == &"" or quantity <= 0:
		return quantity

	var remaining := quantity
	var max_stack := ItemCatalog.stack_size(item_id)
	var definition := ItemDatabase.find(item_id)
	while remaining > 0 and slots.size() < capacity:
		var take := mini(max_stack, remaining)
		var instance: ItemInstance
		if definition != null:
			instance = ItemInstance.create(definition, take)
		else:
			instance = ItemInstance.from_legacy(item_id, display_name, take)
		var leftover := _add_instance_silent(instance)
		var added := take - leftover
		remaining -= added
		if added <= 0:
			break

	if remaining < quantity:
		changed.emit()
	return remaining


## Adds a concrete instance, merging only with stacks in an identical state.
## Returns the quantity that did not fit; `instance.quantity` becomes that
## leftover so the caller can return it to a chest or the ground.
func add_instance(instance: ItemInstance) -> int:
	if instance == null or instance.quantity <= 0:
		return 0
	var original := instance.quantity
	var leftover := _add_instance_silent(instance)
	if leftover < original:
		changed.emit()
	return leftover


## Removes up to `quantity`; returns how many were actually removed.
func remove_item(item_id: StringName, quantity: int) -> int:
	if quantity <= 0:
		return 0
	var removed := 0
	for index in range(slots.size() - 1, -1, -1):
		var slot := slots[index]
		if slot.def_id != item_id:
			continue
		var take := mini(quantity - removed, slot.quantity)
		slot.quantity -= take
		removed += take
		if slot.quantity <= 0:
			slots.remove_at(index)
		if removed >= quantity:
			break
	if removed > 0:
		changed.emit()
	return removed


## Removes a specific instance (or part of it) and returns it. Splitting a stack
## gives the removed part a new uid; removing the whole stack keeps its uid.
func take_uid(uid: int, quantity: int) -> ItemInstance:
	if quantity <= 0:
		return null
	for index in slots.size():
		var slot := slots[index]
		if slot.uid != uid:
			continue
		var take := mini(quantity, slot.quantity)
		if take <= 0:
			return null
		if take == slot.quantity:
			slots.remove_at(index)
			slot.quantity = take
			changed.emit()
			return slot
		slot.quantity -= take
		changed.emit()
		return slot.duplicate_with_new_uid(take)
	return null


func remove_uid(uid: int, quantity: int) -> int:
	var taken := take_uid(uid, quantity)
	return taken.quantity if taken != null else 0


func get_item_count(item_id: StringName) -> int:
	var total := 0
	for slot in slots:
		if slot.def_id == item_id:
			total += slot.quantity
	return total


func has_item(item_id: StringName, quantity: int = 1) -> bool:
	return get_item_count(item_id) >= quantity


func is_empty() -> bool:
	return slots.is_empty() and balance_cp <= 0


func total_weight() -> float:
	var total := 0.0
	for slot in slots:
		total += slot.total_weight()
	return total


func total_value_cp() -> int:
	var total := 0
	for slot in slots:
		total += slot.total_value_cp()
	return total


func container_bonus() -> int:
	var bonus := 0
	for slot in slots:
		var definition := ItemDatabase.find(slot.def_id)
		if definition != null and definition.container != null:
			bonus += maxi(0, definition.container.slots_bonus)
	return bonus


func set_capacity(value: int) -> void:
	capacity = maxi(MAX_SLOTS, value)


## True when `quantity` of `item_id` fits into existing stacks or free slots.
func can_add_item(item_id: StringName, quantity: int) -> bool:
	if quantity <= 0:
		return true
	var max_stack := ItemCatalog.stack_size(item_id)
	var remaining := quantity
	for slot in slots:
		if slot.def_id != item_id or slot.quantity >= max_stack:
			continue
		var space := max_stack - slot.quantity
		remaining -= mini(space, remaining)
		if remaining <= 0:
			return true
	var needed := int(ceil(float(remaining) / float(max_stack)))
	return slots.size() + needed <= capacity


func find_slot(item_id: StringName) -> int:
	for index in slots.size():
		if slots[index].def_id == item_id:
			return index
	return -1


func find_uid(uid: int) -> ItemInstance:
	for slot in slots:
		if slot.uid == uid:
			return slot
	return null


func get_display_name(item_id: StringName) -> String:
	var definition := ItemDatabase.find(item_id)
	if definition != null:
		return definition.display_name
	var index := find_slot(item_id)
	if index >= 0 and not slots[index].custom_name.is_empty():
		return slots[index].custom_name
	return String(item_id)


## Plain-data snapshot for RPC and saves.
func to_payload() -> Dictionary:
	var out_slots: Array = []
	for slot in slots:
		out_slots.append(slot.to_dict())
	return {
		"version": 2,
		"balance_cp": balance_cp,
		"slots": out_slots,
	}


## Replaces the contents from a payload. Version 1 (id/display_name/quantity)
## is still accepted and converted into instances.
func apply_payload(data: Dictionary) -> void:
	slots.clear()
	var version := int(data.get("version", 1))
	var raw: Variant = data.get("slots", [])
	if raw is Array:
		for entry in raw:
			if not (entry is Dictionary):
				continue
			if version >= 2:
				var instance := ItemInstance.from_dict(entry)
				if instance.def_id == &"":
					continue
				slots.append(instance)
			else:
				var item_id := StringName(str(entry.get("id", "")))
				if item_id == &"":
					continue
				var legacy := ItemInstance.from_legacy(
					item_id,
					str(entry.get("display_name", item_id)),
					int(entry.get("quantity", 1))
				)
				_add_instance_silent(legacy)
	# Set last: the wallet notifies listeners, who must see the new slots.
	if data.has("balance_cp"):
		balance_cp = maxi(0, int(data.get("balance_cp", 0)))
	else:
		# Version-1 payloads stored gold pieces.
		balance_cp = ItemFormat.gold_to_dinars(int(data.get("gold", 0)))
	changed.emit()


## Adds without emitting; returns the leftover and leaves it on `instance`.
func _add_instance_silent(instance: ItemInstance) -> int:
	if instance == null or instance.quantity <= 0:
		return 0

	var remaining := instance.quantity
	var max_stack := instance.stack_limit()

	# Fill compatible stacks first.
	for slot in slots:
		if remaining <= 0:
			break
		if not slot.can_stack_with(instance):
			continue
		var space := max_stack - slot.quantity
		if space <= 0:
			continue
		var take := mini(space, remaining)
		slot.quantity += take
		remaining -= take

	# Then open new slots.
	if remaining > 0 and slots.size() < capacity:
		var take := mini(max_stack, remaining)
		if take == remaining:
			instance.quantity = remaining
			slots.append(instance)
			return 0
		slots.append(instance.duplicate_with_new_uid(take))
		remaining -= take

	instance.quantity = remaining
	return remaining
