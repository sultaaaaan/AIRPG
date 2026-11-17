class_name MagicProfile
extends Resource
## Attunement, charges and passive bonuses for magic items.

const KNOWN_DAMAGE_TYPES := [
	&"acid", &"bludgeoning", &"cold", &"fire", &"force", &"lightning",
	&"necrotic", &"piercing", &"poison", &"psychic", &"radiant",
	&"slashing", &"thunder",
]

const KNOWN_TARGET_KINDS := [
	&"humanoid", &"undead", &"beast", &"construct", &"monstrosity",
	&"other", &"aberration", &"celestial", &"dragon", &"elemental",
	&"fey", &"fiend", &"giant", &"ooze", &"plant",
]

const KNOWN_CONDITIONS := [
	&"frightened", &"turned", &"invisible", &"charmed",
	&"poisoned", &"restrained", &"paralyzed", &"stunned",
]

const KNOWN_ON_HIT_TRIGGERS := [&"hit", &"crit"]

@export var requires_attunement: bool = false
@export var attunement_by: Array[StringName] = []
@export var charges_max: int = 0
@export var recharge: int = 0
@export var binds_on_pickup: bool = false
@export var cursed: bool = false
@export var bonuses: Array[BonusEntry] = []
## Damage types this item grants resistance to while equipped and attuned.
@export var resistances: Array[StringName] = []
## Damage types this item makes the wearer vulnerable to (double damage).
@export var vulnerabilities: Array[StringName] = []
## Adamantine armor: critical hits against the wearer become normal hits.
@export var crit_immunity: bool = false
## Extra on-hit damage dice, e.g. "2d6" for Flame Tongue.
@export var bonus_damage_dice: String = ""
## Empty means "same as the weapon's damage type".
@export var bonus_damage_type: StringName = &""
## Empty means "any target"; otherwise creature kind keys from Creature.KIND_KEYS.
@export var bonus_damage_vs: Array[StringName] = []
## Passive combat properties.
@export var immunities: Array[StringName] = []
@export var attacker_disadvantage: bool = false
@export var initiative_advantage: bool = false
@export var activated_effects: Array[Dictionary] = []
## Effects applied when an attack with this item hits. Use `apply_to: "self"`
## for effects that belong to the wielder (Sword of Life Stealing).
@export var on_hit_effects: Array[Dictionary] = []
## `hit` (default) or `crit`; `crit` means a natural 20 on the attack die.
@export var on_hit_trigger: StringName = &"hit"
## Charges spent on a successful hit. `on_hit_max_charges` allows spending
## several at once; each spent charge adds one `on_hit_charge_dice` roll.
@export var on_hit_charge_cost: int = 0
@export var on_hit_max_charges: int = 0
@export var on_hit_charge_dice: String = ""
@export var on_hit_charge_damage_type: StringName = &""
## Ring of Feather Falling and similar items: ignore fall damage.
@export var feather_fall: bool = false
## Movement and vision properties used by D4b items.
@export var climb_speed_ft: int = 0
@export var climb_speed_equal: bool = false
@export var swim_speed_ft: int = 0
@export var swim_speed_equal: bool = false
@export var water_walking: bool = false
@export var water_breathing: bool = false
@export var darkvision_bonus_ft: int = 0
@export var speed_floor_ft: int = 0
## Robe of the Archmagi: base AC while not wearing body armor, before Dex.
@export var unarmored_ac_base: int = 0
## Defensive reactions and attack-type properties.
@export var ac_vs_ranged: int = 0
@export var ranged_damage_resistance: bool = false
@export var spell_save_advantage: bool = false
@export var spell_turning: bool = false
@export var evasion: bool = false
## Ring of Regeneration: one `dice` roll every `interval` seconds while alive.
@export var regeneration_dice: String = ""
@export var regeneration_interval_sec: float = 0.0
## Gloves of Thievery and similar items: flat bonuses to active skill checks.
## Keys are skill ids from CharacterDraft.SKILL_ABILITY.
@export var skill_bonuses: Dictionary = {}
## Boots of Elvenkind: advantage on the listed skill checks.
@export var skill_advantages: Array[StringName] = []
## Periapt of Wound Closure: death saving throws below this value count as it.
## 0 means no floor; 10 matches the SRD item.
@export var death_save_floor: int = 0
## Ring of Mind Shielding / Amulet of Proof: divination cannot inspect the owner.
@export var divination_blocked: bool = false
## Helm of Comprehending Languages: understands every language in dialogue.
@export var comprehend_languages: bool = false
## Hat of Disguise: hides the wearer's name from others.
@export var disguise_self: bool = false
## Talisman of the Sphere: advantage on Arcana checks to control the sphere,
## and extra movement for a high check result.
@export var sphere_control_advantage: bool = false
## Rod of Absorption: total spell levels the item can store.
@export var absorption_capacity: int = 0
## Ammunition of Slaying: extra dice, damage type and save against chosen kinds.
@export var slaying_dice: String = ""
@export var slaying_damage_type: StringName = &""
@export var slaying_vs: Array[StringName] = []
@export var slaying_save_ability: StringName = &"constitution"
@export var slaying_save_dc: int = 0


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if charges_max < 0:
		problems.append("magic.charges_max cannot be negative")
	if recharge < 0 or recharge > ItemTypes.Recharge.LONG_REST:
		problems.append("magic.recharge is invalid")
	for bonus in bonuses:
		if bonus == null or bonus.stat == &"":
			problems.append("every magic bonus needs a stat")
			break
	for damage_type in resistances:
		if damage_type not in KNOWN_DAMAGE_TYPES:
			problems.append("magic.resistances has unknown damage type '%s'" % damage_type)
	for damage_type in vulnerabilities:
		if damage_type not in KNOWN_DAMAGE_TYPES:
			problems.append("magic.vulnerabilities has unknown damage type '%s'" % damage_type)
	if not bonus_damage_dice.is_empty():
		var parts := bonus_damage_dice.split("d", false, 1)
		if parts.size() != 2 or int(parts[0]) <= 0 or int(parts[1]) <= 0:
			problems.append("magic.bonus_damage.dice must look like 2d6")
	if bonus_damage_type != &"" and bonus_damage_type not in KNOWN_DAMAGE_TYPES:
		problems.append("magic.bonus_damage.type is unknown")
	for kind in bonus_damage_vs:
		if kind not in KNOWN_TARGET_KINDS:
			problems.append("magic.bonus_damage.vs has unknown creature kind '%s'" % kind)
	for condition in immunities:
		if condition not in KNOWN_CONDITIONS:
			problems.append("magic.immunities has unknown condition '%s'" % condition)
	if on_hit_trigger not in KNOWN_ON_HIT_TRIGGERS:
		problems.append("magic.on_hit_trigger must be 'hit' or 'crit'")
	if climb_speed_ft < 0:
		problems.append("magic.climb_speed_ft cannot be negative")
	if swim_speed_ft < 0:
		problems.append("magic.swim_speed_ft cannot be negative")
	if darkvision_bonus_ft < 0:
		problems.append("magic.darkvision_bonus_ft cannot be negative")
	if speed_floor_ft < 0:
		problems.append("magic.speed_floor_ft cannot be negative")
	if unarmored_ac_base < 0:
		problems.append("magic.unarmored_ac_base cannot be negative")
	if ac_vs_ranged < 0:
		problems.append("magic.ac_vs_ranged cannot be negative")
	if regeneration_interval_sec < 0.0:
		problems.append("magic.regeneration_interval_sec cannot be negative")
	if not regeneration_dice.is_empty():
		var regen_parts := regeneration_dice.split("d", false, 1)
		if regen_parts.size() != 2 or int(regen_parts[0]) <= 0 or int(regen_parts[1]) <= 0:
			problems.append("magic.regeneration_dice must look like 1d6")
	if on_hit_charge_cost < 0:
		problems.append("magic.on_hit_charge_cost cannot be negative")
	if on_hit_max_charges < 0:
		problems.append("magic.on_hit_max_charges cannot be negative")
	if on_hit_charge_cost > 0 and on_hit_max_charges > 0 \
			and on_hit_max_charges < on_hit_charge_cost:
		problems.append("magic.on_hit_max_charges must be at least the charge cost")
	if not on_hit_charge_dice.is_empty():
		var on_hit_parts := on_hit_charge_dice.split("d", false, 1)
		if on_hit_parts.size() != 2 or int(on_hit_parts[0]) <= 0 or int(on_hit_parts[1]) <= 0:
			problems.append("magic.on_hit_charge_dice must look like 1d6")
	if on_hit_charge_damage_type != &"" \
			and on_hit_charge_damage_type not in KNOWN_DAMAGE_TYPES:
		problems.append("magic.on_hit_charge_damage_type is unknown")
	for effect in on_hit_effects:
		if not (effect is Dictionary) or str(effect.get("type", "")).is_empty():
			problems.append("every on-hit effect needs a type")
			break
		var apply_to := str(effect.get("apply_to", ""))
		if not apply_to.is_empty() and apply_to != "self":
			problems.append("on-hit effect apply_to must be 'self' or empty")
	for skill in skill_bonuses:
		if not CharacterDraft.SKILL_ABILITY.has(StringName(str(skill))):
			problems.append("magic.skill_bonuses has unknown skill '%s'" % skill)
		elif int(skill_bonuses[skill]) == 0:
			problems.append("magic.skill_bonuses entry '%s' has no bonus" % skill)
	for skill in skill_advantages:
		if not CharacterDraft.SKILL_ABILITY.has(skill):
			problems.append("magic.skill_advantages has unknown skill '%s'" % skill)
	if death_save_floor < 0 or death_save_floor > 20:
		problems.append("magic.death_save_floor must be between 0 and 20")
	if absorption_capacity < 0:
		problems.append("magic.absorption_capacity cannot be negative")
	if not slaying_dice.is_empty():
		var slaying_parts := slaying_dice.split("d", false, 1)
		if slaying_parts.size() != 2 or int(slaying_parts[0]) <= 0 \
				or int(slaying_parts[1]) <= 0:
			problems.append("magic.slaying_dice must look like 6d10")
	if slaying_damage_type != &"" and slaying_damage_type not in KNOWN_DAMAGE_TYPES:
		problems.append("magic.slaying_damage_type is unknown")
	for kind in slaying_vs:
		if kind not in KNOWN_TARGET_KINDS:
			problems.append("magic.slaying_vs has unknown creature kind '%s'" % kind)
	if slaying_save_dc < 0 or slaying_save_dc > 30:
		problems.append("magic.slaying_save_dc must be between 0 and 30")
	return problems
