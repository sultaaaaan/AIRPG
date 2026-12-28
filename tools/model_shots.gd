extends Node3D
## Pictures of characters and weapons in the light of the arena, no game running:
##   godot --path . res://tools/ModelShots.tscn -- <folder> <sheet>...
## A sheet is `name=a,b,c` with ids of VisualCatalog: monsters, npcs, summons,
## `merchant`, `class:fighter[:female][:species]`, `weapon:sword`, `item:<id>`,
## `model:<file>`. Append `@clip` or `@clip:seconds` for a pose, `/angle` to turn it.
## `hero:<class>:<gender>:item+item` wears the items.
## `name!night=...` lights the sheet as at night, `name!near=...` comes closer.
## Needs a window (or xvfb-run).

const COLUMNS := 7
const STEP := 2.1

var _camera: Camera3D
var _sun: DirectionalLight3D
var _environment: Environment


func _ready() -> void:
	PlayerProfile.persistence_enabled = false
	InventoryPersistence.enabled = false
	_stage()
	var asked := OS.get_cmdline_user_args()
	for sheet in asked.slice(1):
		await _shoot(asked[0], sheet)
	get_tree().quit()


func _stage() -> void:
	var game := (load("res://scenes/Game.tscn") as PackedScene).instantiate()
	_environment = (game.get_node("WorldEnvironment") as WorldEnvironment).environment
	var world := WorldEnvironment.new()
	world.environment = _environment
	add_child(world)
	_sun = game.get_node("Sun").duplicate()
	add_child(_sun)
	game.free()
	var floor_mesh := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(80, 80)
	floor_mesh.mesh = plane
	floor_mesh.material_override = StandardMaterial3D.new()
	floor_mesh.material_override.albedo_color = Color("3a3226")
	floor_mesh.material_override.roughness = 1.0
	add_child(floor_mesh)
	_camera = Camera3D.new()
	_camera.fov = 24.0
	add_child(_camera)
	_camera.make_current()


func _shoot(folder: String, sheet: String) -> void:
	var title := sheet.get_slice("=", 0)
	var night := title.contains("!night")
	var near := title.contains("!near")
	_environment.ambient_light_color = DayNightCycle.NIGHT_AMBIENT if night else DayNightCycle.DAY_AMBIENT
	_environment.ambient_light_energy = DayNightCycle.NIGHT_AMBIENT_ENERGY if night else DayNightCycle.DAY_AMBIENT_ENERGY
	_sun.light_color = DayNightCycle.MOON_LIGHT if night else DayNightCycle.DAY_LIGHT
	_sun.light_energy = DayNightCycle.MOON_ENERGY if night else DayNightCycle.SUN_ENERGY
	_sun.rotation_degrees = Vector3(-50, 30, 0)
	var names := sheet.get_slice("=", 1).split(",")
	var columns := 4 if near else COLUMNS
	var rows := ceili(names.size() / float(columns))
	var row := Node3D.new()
	add_child(row)
	for i in names.size():
		var host := Node3D.new()
		row.add_child(host)
		host.position = Vector3(
			(i % columns - (mini(columns, names.size()) - 1) * 0.5) * STEP, 0, (i / columns) * 3.0)
		_place(host, names[i])
	var width := mini(columns, names.size()) * STEP
	var middle := Vector3(0, 0.95, (rows - 1) * 1.5)
	var reach := maxf(width * 0.29, 0.55 + rows * 0.9) / tan(deg_to_rad(12.0))
	_camera.position = middle + Vector3(0, sin(0.42), cos(0.42)) * (reach + 0.5)
	_camera.look_at(middle)
	for _i in 6:
		await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [folder, title.replace("!", "-")])
	row.queue_free()


func _place(host: Node3D, spec: String) -> void:
	var angle := 180.0 + float(spec.get_slice("/", 1)) if spec.contains("/") else 205.0
	spec = spec.get_slice("/", 0)
	var pose := spec.get_slice("@", 1) if spec.contains("@") else "idle"
	spec = spec.get_slice("@", 0)
	if spec.begins_with("weapon:") or spec.begins_with("item:"):
		_weapon(host, spec)
		return
	var visual := CreatureVisual.new()
	visual.name = "Visual"
	host.add_child(visual)
	visual.set_process(false)
	visual._apply_look(_look(spec))
	visual._copy_proxy()
	host.rotation_degrees.y = angle
	if visual.player != null:
		visual._play(StringName(pose.get_slice(":", 0)), 0.0)
		visual.player.seek(float(pose.get_slice(":", 1)) if pose.contains(":") else 0.0, true)
		visual.player.pause()


func _look(spec: String) -> Dictionary:
	if spec.begins_with("model:"):
		return {"model": spec.trim_prefix("model:")}
	if spec.begins_with("class:") or spec.begins_with("hero:"):
		var parts := spec.split(":")
		var hero := (load("res://scenes/Player.tscn") as PackedScene).instantiate() as PlayerCharacter
		hero.character = {"class": parts[1], "gender": "female" if parts.has("female") else "male"}
		if spec.begins_with("class:"):
			for part in parts.slice(2):
				if VisualCatalog.SPECIES.has(StringName(part)):
					hero.character["species"] = part
		else:
			for id in parts[3].split("+"):
				_wear(hero, StringName(id))
		var look := VisualCatalog._player_look(hero)
		hero.free()
		return look
	var id := StringName(spec)
	if spec == "merchant":
		return VisualCatalog.MERCHANT
	for table: Dictionary in [VisualCatalog.MONSTERS, VisualCatalog.NPCS, VisualCatalog.SUMMONS]:
		if table.has(id):
			return table[id]
	return {"model": spec}


func _wear(hero: PlayerCharacter, id: StringName) -> void:
	var names := {
		ItemTypes.Slot.MAIN_HAND: "weapon_id", ItemTypes.Slot.OFF_HAND: "off_hand_id",
		ItemTypes.Slot.HEAD: "head_id", ItemTypes.Slot.CLOAK: "cloak_id",
		ItemTypes.Slot.ARMOR: "armor_id", ItemTypes.Slot.GLOVES: "gloves_id",
		ItemTypes.Slot.BOOTS: "boots_id", ItemTypes.Slot.NECKLACE: "necklace_id",
		ItemTypes.Slot.CLOTHING: "clothing_id", ItemTypes.Slot.BELT: "belt_id",
	}
	var slot: int = ItemDatabase.find(id).equip_slots[0]
	hero.set(names.get(slot, "ring1_id"), id)


func _weapon(host: Node3D, spec: String) -> void:
	var id := spec.get_slice(":", 1)
	var model := VisualCatalog.weapon_model(StringName(id)) if spec.begins_with("item:") else id
	var prop := (load(VisualCatalog.model_path("weapon:" + model)) as PackedScene).instantiate() as Node3D
	var visual := CreatureVisual.new()
	visual._use_material(prop, visual._new_material())
	visual.free()
	if spec.begins_with("item:"):
		CreatureVisual.Weapons.decorate(prop, id, model)
	host.add_child(prop)
	prop.rotation_degrees = Vector3(0, 90 if model != "shield" else 180, 0)
	host.position.y = 1.0
	host.scale = Vector3.ONE * 1.4
