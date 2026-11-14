extends SceneTree
## Generates res://data/transformations/*.tres from the JSON source.
##
##   godot --headless --path . --script res://tools/generate_transformation_data.gd
##
## JSON is the authoring source; the .tres files are loaded by
## TransformationCatalog. Regenerating overwrites manual .tres edits.

const SOURCE := "res://data/transformations/source/transformations.json"
const OUT_DIR := "res://data/transformations"

var _errors := 0
var _seen_ids := {}


func _initialize() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))

	var text := FileAccess.get_file_as_string(SOURCE)
	if text.is_empty():
		_error("cannot read %s" % SOURCE)
		quit(1)
		return
	var parsed: Variant = JSON.parse_string(text)
	if not (parsed is Array):
		_error("%s must contain a JSON array" % SOURCE)
		quit(1)
		return

	var saved := 0
	for entry in parsed:
		if not (entry is Dictionary):
			_error("non-object entry in %s" % SOURCE)
			continue
		var profile := _build(entry)
		if profile == null:
			continue
		var problems := profile.validate()
		if not problems.is_empty():
			for problem in problems:
				_error("[%s] %s" % [profile.id, problem])
			continue
		var path := "%s/%s.tres" % [OUT_DIR, profile.id]
		var error := ResourceSaver.save(profile, path)
		if error != OK:
			_error("failed to save %s: %s" % [path, error_string(error)])
		else:
			saved += 1

	print("done: %d saved, %d error(s)" % [saved, _errors])
	quit(0 if _errors == 0 and saved == parsed.size() else 1)


func _build(data: Dictionary) -> TransformationProfile:
	var profile_id := str(data.get("id", ""))
	if profile_id.is_empty():
		_error("transformation without id")
		return null
	if _seen_ids.has(profile_id):
		_error("duplicate transformation id '%s'" % profile_id)
		return null
	_seen_ids[profile_id] = true

	var out := TransformationProfile.new()
	out.id = StringName(profile_id)
	out.display_name = str(data.get("display_name", ""))
	out.duration_sec = maxf(0.0, float(data.get("duration_sec", 3600.0)))
	out.polymorph = bool(data.get("polymorph", false))
	out.beast_id = StringName(str(data.get("beast_id", "")))
	out.size = StringName(str(data.get("size", "medium")))
	out.scale = maxf(0.01, float(data.get("scale", 1.0)))
	out.speed_ft = maxi(0, int(data.get("speed_ft", 0)))
	out.fly_speed_ft = maxi(0, int(data.get("fly_speed_ft", 0)))
	out.can_attack = bool(data.get("can_attack", true))
	out.can_use_abilities = bool(data.get("can_use_abilities", true))
	out.ac_bonus = int(data.get("ac_bonus", 0))
	out.damage_multiplier = maxf(0.0, float(data.get("damage_multiplier", 1.0)))
	out.damage_bonus_dice = str(data.get("damage_bonus_dice", "")).strip_edges()
	out.visual_alpha = clampf(float(data.get("visual_alpha", 1.0)), 0.0, 1.0)
	out.end_on_damage = bool(data.get("end_on_damage", false))
	return out


func _error(message: String) -> void:
	printerr(message)
	_errors += 1
