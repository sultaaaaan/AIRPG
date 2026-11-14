class_name SpellDefinition
extends Resource
## One SRD spell as read-only data.
##
## D1 implements attack and auto-hit damage spells. Saves, healing, conditions
## and areas have fields reserved here but are added in D2/D3; the validator
## rejects effects that are not implemented yet, so the data never promises a
## mechanic the game does not run.

enum Effect {
	ATTACK,
	AUTO_DAMAGE,
	SAVE_DAMAGE,
	HEAL,
	CONDITION,
	UTILITY,
}

enum CastTime {
	ACTION,
	BONUS,
	REACTION,
}

enum AreaShape {
	NONE,
	SPHERE,
	CONE,
	LINE,
	CUBE,
}

const SCHOOLS := [
	&"abjuration", &"conjuration", &"divination", &"enchantment",
	&"evocation", &"illusion", &"necromancy", &"transmutation",
]

const COMPONENTS := [&"verbal", &"somatic", &"material"]

const SCHOOL_NAMES := {
	&"abjuration": "ограждение",
	&"conjuration": "вызов",
	&"divination": "прорицание",
	&"enchantment": "очарование",
	&"evocation": "воплощение",
	&"illusion": "иллюзия",
	&"necromancy": "некромантия",
	&"transmutation": "преобразование",
}

const COMPONENT_NAMES := {
	&"verbal": "В",
	&"somatic": "С",
	&"material": "М",
}

@export_group("Identity")
@export var id: StringName = &""
@export var display_name: String = ""
@export var display_name_en: String = ""
@export_multiline var description: String = ""
@export var school: StringName = &"evocation"
## 0 is a cantrip; D1 supports 0..3.
@export_range(0, 9, 1) var level: int = 0
## Classes whose list contains this spell.
@export var classes: Array[StringName] = []
## Bar ordering inside a level; lower comes first.
@export_range(0, 999, 1) var order: int = 10

@export_group("Casting")
@export var casting_time: CastTime = CastTime.ACTION
@export_range(0, 300, 5) var range_ft: int = 30
@export var components: Array[StringName] = []
@export var material: String = ""
@export_range(0.0, 600.0, 0.1) var duration_sec: float = 0.0
@export var concentration: bool = false
@export var ritual: bool = false

@export_group("Effect")
@export var effect: Effect = Effect.ATTACK
@export_range(0, 20, 1) var dice_count: int = 1
@export_range(1, 20, 1) var dice_faces: int = 6
@export_range(0, 50, 1) var flat_damage: int = 0
@export var damage_type: StringName = &"fire"
## Attack spells add the spellcasting modifier only when the SRD says so.
@export var add_spell_modifier: bool = false
## Extra damage dice when cast from a slot above the spell's own level.
@export_range(0, 10, 1) var upcast_dice: int = 0
## SAVE_DAMAGE only.
@export var save_ability: StringName = &""
@export var half_on_save: bool = true
## CONDITION only.
@export var condition: StringName = &""
@export_range(0.0, 600.0, 0.1) var condition_duration: float = 0.0

@export_group("Attack count")
## Scorching Ray and similar spells make several attack rolls per cast.
@export_range(1, 10, 1) var attack_count: int = 1
## Extra attacks per slot level above the spell's own.
@export_range(0, 10, 1) var upcast_attacks: int = 0

@export_group("Utility")
## Self-only utility effect: "invisible" or "flight".
@export var utility_kind: StringName = &""
## Flight speed for utility_kind = "flight".
@export_range(0, 120, 5) var utility_speed_ft: int = 0

@export_group("Area")
## NONE means a single-target spell. Range 0 means the area starts at the caster.
@export var area_shape: AreaShape = AreaShape.NONE
## Radius for a sphere, length for a cone/line, side for a cube.
@export_range(0, 120, 5) var area_size_ft: int = 0
## Width of a line; other shapes ignore it.
@export_range(5, 60, 5) var area_width_ft: int = 5


func is_area() -> bool:
	return area_shape != AreaShape.NONE


func is_cantrip() -> bool:
	return level == 0


func level_text() -> String:
	return "Заговор" if level == 0 else "%d круг" % level


func school_text() -> String:
	return str(SCHOOL_NAMES.get(school, school))


func components_text() -> String:
	var parts := PackedStringArray()
	for component in components:
		parts.append(str(COMPONENT_NAMES.get(component, component)))
	return "/".join(parts)


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if id == &"":
		problems.append("spell id is empty")
	if display_name.strip_edges().is_empty():
		problems.append("spell '%s' has an empty display_name" % id)
	if not (school in SCHOOLS):
		problems.append("spell '%s' school '%s' is unknown" % [id, school])
	if level < 0 or level > 3:
		problems.append("spell '%s' level must be 0..3 in the current slice" % id)
	if classes.is_empty():
		problems.append("spell '%s' has no classes" % id)
	for class_id in classes:
		if ClassRepository.find(class_id) == null:
			problems.append("spell '%s' class '%s' is unknown" % [id, class_id])
	for component in components:
		if not (component in COMPONENTS):
			problems.append("spell '%s' component '%s' is unknown" % [id, component])
	if range_ft < 0:
		problems.append("spell '%s' range cannot be negative" % id)
	if concentration and duration_sec <= 0.0:
		problems.append("spell '%s' concentrates without a duration" % id)
	if upcast_dice < 0:
		problems.append("spell '%s' upcast_dice cannot be negative" % id)
	if attack_count < 1:
		problems.append("spell '%s' attack_count must be at least 1" % id)
	if upcast_attacks < 0:
		problems.append("spell '%s' upcast_attacks cannot be negative" % id)
	if upcast_attacks > 0 and effect != Effect.ATTACK:
		problems.append("spell '%s' upcast_attacks only works on attack spells" % id)
	if is_area():
		if area_size_ft < 5:
			problems.append("spell '%s' area has no size" % id)
		if effect != Effect.SAVE_DAMAGE:
			problems.append("spell '%s' area effects are only implemented for save spells" % id)
		if area_shape == AreaShape.LINE and area_width_ft < 5:
			problems.append("spell '%s' line has no width" % id)

	match effect:
		Effect.ATTACK, Effect.AUTO_DAMAGE:
			if dice_count < 1 or dice_faces < 1:
				problems.append("spell '%s' needs damage dice" % id)
			if damage_type == &"":
				problems.append("spell '%s' needs a damage type" % id)
			if effect == Effect.ATTACK and range_ft <= 0:
				problems.append("spell '%s' attack needs a positive range" % id)
		Effect.SAVE_DAMAGE:
			if save_ability == &"":
				problems.append("spell '%s' save has no ability" % id)
			if dice_count < 1 or dice_faces < 1:
				problems.append("spell '%s' save spell needs damage dice" % id)
		Effect.HEAL:
			if dice_count < 1 or dice_faces < 1:
				problems.append("spell '%s' heal needs dice" % id)
		Effect.CONDITION:
			if condition == &"" or condition_duration <= 0.0:
				problems.append("spell '%s' condition is incomplete" % id)
			if save_ability == &"":
				problems.append("spell '%s' condition has no save" % id)
			if concentration and duration_sec <= 0.0:
				problems.append("spell '%s' condition concentration has no duration" % id)
		Effect.UTILITY:
			pass
	return problems
