class_name TransformationProfile
extends Resource
## Read-only description of a timed transformation.
##
## The item effect names a profile by id (`{"type": "transform", "transform":
## "gaseous_form"}`); `TransformationCatalog` resolves it on every peer. Runtime
## state (remaining time, current id) lives on `Creature`, never here.

const KNOWN_SIZES := [
	&"tiny", &"small", &"medium", &"large", &"huge", &"gargantuan",
]

@export var id: StringName = &""
@export var display_name: String = ""
@export var duration_sec: float = 3600.0
## Full statblock replacement from BeastCatalog instead of a modifier.
@export var polymorph: bool = false
## Fixed beast id; empty means the service rolls a random eligible beast.
@export var beast_id: StringName = &""
@export var size: StringName = &"medium"
## Visual scale of the creature body while transformed.
@export var scale: float = 1.0
## Movement speed in feet. Zero keeps the creature's own speed.
@export var speed_ft: int = 0
## Fly speed in feet; > 0 also grants flight for the duration.
@export var fly_speed_ft: int = 0
@export var can_attack: bool = true
@export var can_use_abilities: bool = true
@export var ac_bonus: int = 0
## Outgoing damage multiplier; Gaseous Form uses 0 because attacks are blocked.
@export var damage_multiplier: float = 1.0
## Extra weapon damage dice, e.g. "1d4" for enlarge or "-1d4" for reduce.
@export var damage_bonus_dice: String = ""
## Body alpha; 1.0 keeps the normal material.
@export_range(0.0, 1.0, 0.01) var visual_alpha: float = 1.0
@export var end_on_damage: bool = false


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if id == &"":
		problems.append("transformation id is empty")
	if display_name.strip_edges().is_empty():
		problems.append("transformation display_name is empty")
	if duration_sec <= 0.0:
		problems.append("transformation duration_sec must be positive")
	if not (size in KNOWN_SIZES):
		problems.append("transformation size '%s' is unknown" % size)
	if scale <= 0.0:
		problems.append("transformation scale must be positive")
	if speed_ft < 0:
		problems.append("transformation speed_ft cannot be negative")
	if fly_speed_ft < 0:
		problems.append("transformation fly_speed_ft cannot be negative")
	if damage_multiplier < 0.0:
		problems.append("transformation damage_multiplier cannot be negative")
	if not damage_bonus_dice.strip_edges().is_empty():
		var dice := damage_bonus_dice.strip_edges()
		if dice.begins_with("-"):
			dice = dice.substr(1)
		var parts := dice.split("d", false, 1)
		if parts.size() != 2 or int(parts[0]) <= 0 or int(parts[1]) <= 0:
			problems.append("transformation damage_bonus_dice must look like 1d4 or -1d4")
	if visual_alpha < 0.0 or visual_alpha > 1.0:
		problems.append("transformation visual_alpha must be in 0..1")
	if polymorph and beast_id != &"" and not BeastCatalog.has(beast_id):
		problems.append("transformation beast_id '%s' is unknown" % beast_id)
	return problems
