extends Node
## Autoload: picture settings of this computer. A preset fills every quality setting,
## changing one of them by hand makes the choice "custom". Maps read them through MapGraphics,
## Valroche also through its air and detail. Nothing here goes over the network.
##
## Argument after -- for comparisons, never saved: graphics=low, graphics=medium, graphics=high.

signal changed

const SAVE_PATH := "user://graphics.cfg"
const CUSTOM := "custom"
const PRESET_NAMES := {"low": "Низкие", "medium": "Средние", "high": "Высокие"}
const PRESETS := {
	"low": {
		"scale": 0.77, "msaa": 0, "taa": false, "fxaa": true, "shadows": 1, "soft": false, "ssao": 0,
		"glow": true, "fog": 0, "smoke": false, "life": false, "distance": 0,
	},
	"medium": {
		"scale": 1.0, "msaa": 0, "taa": true, "fxaa": false, "shadows": 2, "soft": true, "ssao": 1,
		"glow": true, "fog": 1, "smoke": true, "life": true, "distance": 1,
	},
	"high": {
		"scale": 1.0, "msaa": 4, "taa": true, "fxaa": false, "shadows": 3, "soft": true, "ssao": 2,
		"glow": true, "fog": 2, "smoke": true, "life": true, "distance": 2,
	},
}
## Allowed values. A file edited by hand cannot bring others in.
const CHOICES := {
	"scale": [1.0, 0.85, 0.77, 0.67, 0.5], "msaa": [0, 2, 4], "shadows": [0, 1, 2, 3], "ssao": [0, 1, 2],
	"fog": [0, 1, 2], "distance": [0, 1, 2], "fps": [0, 30, 60, 90, 120, 144],
}
## Belong to the screen, not to a preset.
const SCREEN := {"fullscreen": false, "vsync": true, "fps": 0}

var values: Dictionary = PRESETS["high"].merged(SCREEN)
## Tests can point this at a temporary file, or disable disk writes entirely.
var save_path := SAVE_PATH
var persistence_enabled := DisplayServer.get_name() != "headless"


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	if persistence_enabled:
		values["fullscreen"] = _is_fullscreen()
		load_from_disk()
	for argument in OS.get_cmdline_user_args():
		if argument.begins_with("graphics=") and PRESETS.has(argument.trim_prefix("graphics=")):
			persistence_enabled = false
			values.merge(PRESETS[argument.trim_prefix("graphics=")], true)
	_apply_screen()


## Name of the preset that matches every setting, or "custom".
func preset() -> String:
	for key: String in PRESETS:
		var same := true
		for setting: String in PRESETS[key]:
			same = same and values[setting] == PRESETS[key][setting]
		if same:
			return key
	return CUSTOM


func use_preset(key: String) -> void:
	values.merge(PRESETS[key], true)
	_store()


func change(setting: String, value: Variant) -> void:
	if not _fits(setting, value) or values[setting] == value:
		return
	values[setting] = value
	if SCREEN.has(setting):
		_apply_screen()
	_store()


func load_from_disk() -> void:
	var file := ConfigFile.new()
	if file.load(save_path) != OK:
		return
	for setting: String in values:
		var value: Variant = file.get_value("graphics", setting, values[setting])
		if _fits(setting, value):
			values[setting] = value


func _store() -> void:
	if persistence_enabled:
		var file := ConfigFile.new()
		for setting: String in values:
			file.set_value("graphics", setting, values[setting])
		var error := file.save(save_path)
		if error != OK:
			push_warning("Graphics settings were not saved: %s" % error_string(error))
	changed.emit()


func _fits(setting: String, value: Variant) -> bool:
	if not values.has(setting) or typeof(value) != typeof(values[setting]):
		return false
	return not CHOICES.has(setting) or value in CHOICES[setting]


func _is_fullscreen() -> bool:
	return DisplayServer.window_get_mode() in [
		DisplayServer.WINDOW_MODE_FULLSCREEN, DisplayServer.WINDOW_MODE_EXCLUSIVE_FULLSCREEN,
	]


func _apply_screen() -> void:
	Engine.max_fps = values["fps"]
	if DisplayServer.get_name() == "headless":
		return
	DisplayServer.window_set_vsync_mode(
		DisplayServer.VSYNC_ENABLED if values["vsync"] else DisplayServer.VSYNC_DISABLED
	)
	# The window inside of the editor cannot fill the screen.
	if not Engine.is_embedded_in_editor() and values["fullscreen"] != _is_fullscreen():
		DisplayServer.window_set_mode(
			DisplayServer.WINDOW_MODE_FULLSCREEN if values["fullscreen"] else DisplayServer.WINDOW_MODE_WINDOWED
		)
