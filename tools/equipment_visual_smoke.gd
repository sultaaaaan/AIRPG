extends Node
## godot --headless --path . res://tools/EquipmentVisualSmoke.tscn
const KEYS := ["", "head", "cloak", "armor", "gloves", "boots", "neck", "ring1", "ring2", "clothing", "", "", "belt"]
var failures := 0

func check(ok: bool, message: String) -> void:
	if not ok:
		failures += 1
		push_error(message)

func _ready() -> void:
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	var hero := preload("res://scenes/Player.tscn").instantiate() as PlayerCharacter
	add_child(hero)
	hero.set_physics_process(false)
	var visual := hero.get_node("Visual") as CreatureVisual
	var count := 0
	hero.inventory = Inventory.new()
	hero.inventory.capacity = 1000
	var items := {}
	for definition in ItemDatabase.load_all():
		if definition.equip_slots.is_empty():
			continue
		var instance := ItemInstance.create(definition, 1)
		hero.inventory.slots.append(instance)
		items[definition.id] = instance.uid
	for gender in ["male", "female"]:
		hero.character = {"gender": gender}
		for id: StringName in items:
			var slot := ItemDatabase.find(id).equip_slots[0]
			var key := ItemTypes.slot_key(slot)
			hero._apply_equipment_payload({"version": 2, "slots": {key: items[id]}})
			check(visual.look.model == ("hero" if gender == "male" else "heroine"), gender)
			if slot in [ItemTypes.Slot.MAIN_HAND, ItemTypes.Slot.OFF_HAND]:
				check(id in visual._held_ids.values(), str(id))
				for bone: String in visual._held_ids:
					if visual._held_ids[bone] == String(id):
						var anchor: Node3D = visual._attachments[bone]
						check(anchor.get_child_count() > 0 and anchor.find_children("*", "MeshInstance3D", true, false).size() > 0, str(id))
			else:
				var part: Dictionary = visual._worn.get(KEYS[slot], {})
				check(part.get("id") == id and not part.nodes.is_empty(), str(id))
			count += 1
			if count % 25 == 0:
				await get_tree().process_frame
		var outfit := {"ring_1": items.ring, "ring_2": items.ring_of_protection,
			"necklace": items.amulet, "main_hand": items.longsword, "off_hand": items.shield,
			"armor": items.plate_armor, "clothing": items.fine_clothes,
			"cloak": items.cloak_of_protection, "gloves": items.gloves,
			"head": items.helm, "boots": items.boots, "belt": items.belt_of_giant_strength_hill}
		hero._apply_equipment_payload({"version": 2, "slots": outfit})
		check(visual._worn.size() == 10, "layering")
		for clip in [&"walk", &"attack_slash", &"climb", &"swim", &"idle"]:
			check(visual._play(clip, 0.0), str(clip))
			visual.player.advance(0.15)
			visual._update_hands()
			check(visual._attachments["Prop.R"].visible == (clip not in [&"swim", &"climb"]), str(clip))
			for part: Dictionary in visual._worn.values():
				for node: BoneAttachment3D in part.nodes:
					check(node.bone_idx >= 0 and node.global_transform.is_finite(), str(part.id))
		visual._copy_effects(0.25)
		visual._copy_effects(1.0)
		var sword: Node = visual._attachments["Prop.R"].get_child(0)
		outfit.main_hand = items.longsword_plus_1
		hero._apply_equipment_payload({"version": 2, "slots": outfit})
		check(visual._attachments["Prop.R"].get_child(0) != sword, "same base model swap")
		visual._switch_weapon("longbow")
		visual._restore_hands()
		check(visual._held_ids["Prop.R"] == "longsword_plus_1", "restore")
		hero._apply_equipment_payload({"version": 2, "slots": {}})
		check(visual._worn.is_empty(), "remove wearables")
		for anchor: Node in visual._attachments.values():
			check(anchor.get_child_count() == 0, "remove weapons")
		# Exercise the same requests as the inventory, including the equipment_changed signal.
		hero.request_equip(items.boots)
		check(visual._worn.get("boots", {}).get("id") == &"boots", gender + " equip boots")
		hero.request_unequip(ItemTypes.Slot.BOOTS)
		check(visual._worn.is_empty(), gender + " unequip boots")
	check(count > 0, "empty catalog")
	print("Equipment visuals: %d builds, %d failures" % [count, failures])
	get_tree().quit(1 if failures else 0)
