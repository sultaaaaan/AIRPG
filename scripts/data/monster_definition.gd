class_name MonsterDefinition
extends Resource
## Read-only SRD stat block for a generic monster.
##
## Runtime state lives on `MonsterCreature`: this resource only describes the
## creature. `MonsterCatalog` loads every `.tres` under `data/monsters/`, the
## world master spawns by id, and `MonsterCreature` applies these fields before
## the node enters the tree.

const KNOWN_SIZES := [
	&"tiny", &"small", &"medium", &"large", &"huge", &"gargantuan",
]
const ABILITY_KEYS := [
	&"strength", &"dexterity", &"constitution",
	&"intelligence", &"wisdom", &"charisma",
]
const DEFAULT_SCENE: String = "res://scenes/monsters/Monster.tscn"

@export_group("Identity")
@export var id: StringName = &""
@export var display_name: String = ""
@export var display_name_en: String = ""
@export var size: StringName = &"medium"
## Key from `Creature.KIND_KEYS`, e.g. "undead" or "humanoid".
@export var creature_kind: StringName = &"humanoid"
## Challenge rating as text so "1/8" stays exact.
@export var cr: String = "0"
@export var xp: int = 0
## Display level in the overhead vitals line.
@export var level: int = 1
@export var scene_path: String = DEFAULT_SCENE

@export_group("Combat")
@export var max_hp: int = 1
@export var armor_class: int = 10
@export var speed_ft: int = 30
@export var fly_speed_ft: int = 0
@export var swim_speed_ft: int = 0
@export var climb_speed_ft: int = 0
## Ability scores by key; see ABILITY_KEYS.
@export var abilities: Dictionary = {}
@export var saves: Dictionary = {}
@export var skills: Dictionary = {}
@export var senses: Dictionary = {}
@export var languages: Array[StringName] = []
@export var resistances: Array[StringName] = []
@export var immunities: Array[StringName] = []
@export var vulnerabilities: Array[StringName] = []
@export var condition_immunities: Array[StringName] = []

@export_group("Behaviour")
@export var traits: Array[MonsterTrait] = []
@export var actions: Array[MonsterAction] = []
## Id from `AIProfile.PROFILES`.
@export var ai_profile: StringName = &"melee"
## 0 means "use the AI profile's default".
@export var aggro_range_ft: int = 0
@export var leash_range_ft: int = 120

@export_group("Regeneration")
## Hit points restored at the start of the creature's turn. 0 disables it.
@export var regeneration_hp: int = 0
## Damage types that prevent regeneration for that turn.
@export var regeneration_blockers: Array[StringName] = []

@export_group("Spellcasting")
## Spell ids the creature can cast on its turn; first usable spell wins.
@export var spells: Array[StringName] = []
@export var spell_save_dc: int = 0
@export var spell_attack_bonus: int = 0


func ability_score(key: StringName) -> int:
	return int(abilities.get(String(key), abilities.get(key, 10)))


func ability_modifier(key: StringName) -> int:
	return floori((ability_score(key) - 10) / 2.0)


func initiative_bonus() -> int:
	return ability_modifier(&"dexterity")


func cr_value() -> float:
	var text := cr.strip_edges()
	var slash := text.find("/")
	if slash > 0:
		var numerator := text.substr(0, slash).to_float()
		var denominator := text.substr(slash + 1).to_float()
		return numerator / denominator if denominator > 0.0 else 0.0
	return text.to_float()


func size_scale() -> float:
	match size:
		&"tiny":
			return 0.55
		&"small":
			return 0.8
		&"large":
			return 1.35
		&"huge":
			return 1.8
		&"gargantuan":
			return 2.4
		_:
			return 1.0


func action(action_id: StringName) -> MonsterAction:
	for entry in actions:
		if entry != null and entry.id == action_id:
			return entry
	return null


func multiattack_action() -> MonsterAction:
	for entry in actions:
		if entry != null and entry.kind == MonsterAction.Kind.MULTIATTACK:
			return entry
	return null


func primary_melee() -> MonsterAction:
	for entry in actions:
		if entry != null and entry.kind == MonsterAction.Kind.MELEE:
			return entry
	return null


func primary_ranged() -> MonsterAction:
	for entry in actions:
		if entry != null and entry.kind == MonsterAction.Kind.RANGED:
			return entry
	return null


func has_trait(trait_id: StringName) -> bool:
	for entry in traits:
		if entry != null and entry.id == trait_id and entry.mechanical:
			return true
	return false


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if id == &"":
		problems.append("monster id is empty")
	if display_name.strip_edges().is_empty():
		problems.append("monster '%s' has an empty display_name" % id)
	if not (size in KNOWN_SIZES):
		problems.append("monster '%s' size '%s' is unknown" % [id, size])
	if not Creature.KIND_KEYS.values().has(creature_kind):
		problems.append("monster '%s' creature_kind '%s' is unknown" % [id, creature_kind])
	if not cr.strip_edges().is_valid_float() and not cr.contains("/"):
		problems.append("monster '%s' cr '%s' is not a number or fraction" % [id, cr])
	if cr_value() < 0.0:
		problems.append("monster '%s' cr cannot be negative" % id)
	if max_hp < 1:
		problems.append("monster '%s' max_hp must be positive" % id)
	if armor_class < 1:
		problems.append("monster '%s' armor_class must be positive" % id)
	if speed_ft < 0 or fly_speed_ft < 0 or swim_speed_ft < 0 or climb_speed_ft < 0:
		problems.append("monster '%s' has a negative speed" % id)
	for key in ABILITY_KEYS:
		var score := ability_score(key)
		if score < 1 or score > 30:
			problems.append("monster '%s' ability '%s' is out of range" % [id, key])
	for key in saves:
		if not ABILITY_KEYS.has(StringName(str(key))):
			problems.append("monster '%s' has an unknown save '%s'" % [id, key])
	for key in skills:
		if str(key).strip_edges().is_empty():
			problems.append("monster '%s' has an empty skill key" % id)
	if not AIProfile.has(ai_profile):
		problems.append("monster '%s' ai_profile '%s' is unknown" % [id, ai_profile])
	if aggro_range_ft < 0:
		problems.append("monster '%s' aggro_range_ft cannot be negative" % id)
	if leash_range_ft < aggro_range_ft:
		problems.append("monster '%s' leash is shorter than aggro" % id)
	if regeneration_hp < 0:
		problems.append("monster '%s' regeneration_hp cannot be negative" % id)
	if regeneration_hp > 0 and regeneration_blockers.is_empty():
		problems.append("monster '%s' regenerates without blockers" % id)
	if not spells.is_empty():
		if spell_save_dc < 8 or spell_save_dc > 30:
			problems.append("monster '%s' spell_save_dc is out of range" % id)
		if spell_attack_bonus < 0:
			problems.append("monster '%s' spell_attack_bonus cannot be negative" % id)
		for spell_id in spells:
			if SpellCatalog.find(spell_id) == null:
				problems.append("monster '%s' references unknown spell '%s'" % [id, spell_id])

	var seen := {}
	var melee := 0
	for entry in actions:
		if entry == null:
			problems.append("monster '%s' has a null action" % id)
			continue
		problems.append_array(entry.validate())
		if seen.has(entry.id):
			problems.append("monster '%s' repeats action id '%s'" % [id, entry.id])
		seen[entry.id] = true
		if entry.kind == MonsterAction.Kind.MELEE:
			melee += 1
	if actions.is_empty():
		problems.append("monster '%s' has no actions" % id)
	if melee == 0:
		problems.append("monster '%s' has no melee attack" % id)
	for entry in actions:
		if entry == null or entry.kind != MonsterAction.Kind.MULTIATTACK:
			continue
		for action_id in entry.multiattack:
			if not seen.has(action_id):
				problems.append("monster '%s' multiattack references unknown '%s'" % [id, action_id])
	for entry in traits:
		if entry == null:
			problems.append("monster '%s' has a null trait" % id)
		else:
			problems.append_array(entry.validate())
	return problems
