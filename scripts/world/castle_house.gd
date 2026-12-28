extends "res://scripts/world/castle.gd"
## Launch target for the small house in the castle style. Light, camera and hero
## are those of the castle map.


class HouseSession extends SessionSaveService:
	func path_for(slot: String) -> String:
		return super("castle_house_" + slot.get_file().validate_filename())


func _enter_tree() -> void:
	super()
	$SessionSaveService.set_script(HouseSession)
	overview_name = "весь двор"
	picture_height = 19.0
	# On the road in front of the gate.
	start = Vector3(-6.2, 0.4, 7.2)


func _light() -> void:
	super()
	# On this small map the soft penumbra lets specks of light through the shadows.
	$Sun.light_angular_distance = 0.0


func _make_map() -> CastleMap:
	return CastleHouseMap.new()


func _ready() -> void:
	super()
	for flag in flags:
		if flag.begins_with("house-"):
			var test: Node = load("res://tools/castle_house_smoke.gd").new()
			add_child(test)
			test.run.call_deferred(self)
			break
