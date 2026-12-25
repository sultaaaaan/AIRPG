class_name NearbyPanel
extends PanelContainer
const Art := preload("res://scripts/ui/gothic_art.gd")

@onready var title: Label = $Content/Title
@onready var list: GridContainer = $Content/List

var _ids: Array = []


func _ready() -> void:
	visible = false
	reset_size()


## Called by the game every frame with the available pickups in range.
func set_pickups(pickups: Array) -> void:
	var ids: Array = []
	for pickup in pickups:
		ids.append([pickup.get_instance_id(), pickup.quantity])
	if ids == _ids:
		return
	_ids = ids
	_rebuild(pickups)


func _rebuild(pickups: Array) -> void:
	for child in list.get_children():
		list.remove_child(child)
		child.queue_free()

	visible = true
	var shown := 0
	for pickup in pickups:
		if not is_instance_valid(pickup) or not pickup.is_available():
			continue
		var button := Art.ItemButton.new()
		button.custom_minimum_size = Vector2(40, 40)
		Art.decorate_item(button, pickup.item_id, pickup.instance, pickup.quantity, 32)
		button.tooltip_text += "\nНажмите, чтобы взять"
		button.pressed.connect(_on_take_pressed.bind(pickup))
		list.add_child(button)
		shown += 1

	if shown == 0:
		visible = false
		return

	title.text = "РЯДОМ · %d" % shown
	reset_size()
	call_deferred("reset_size")


func _on_take_pressed(pickup: ItemPickup) -> void:
	pickup.request()
