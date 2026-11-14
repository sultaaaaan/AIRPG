class_name AbilityData
extends Resource
## One usable class ability.
##
## Pure data: cooldowns, uses and buff timers live in AbilityComponent. The
## player reads these resources to decide which buttons to show and the server
## uses the same resources to validate activation.

enum ActionCost {
	FREE,
	ACTION,
	BONUS,
}

enum EffectKind {
	## Instantly restores hit points to the caster.
	SELF_HEAL,
	## Applies a timed buff to the caster (damage bonus / resistance).
	SELF_BUFF,
	## Grants extra attacks that ignore the normal attack cooldown.
	SELF_ATTACK_SURGE,
	## Empowers the next melee hit with extra radiant damage, at a spell slot cost.
	SELF_SMITE,
	## Channel Divinity: heals the caster or damages a nearby enemy.
	DIVINE_SPARK,
	## Channel Divinity: forces nearby undead to make a Wisdom save.
	TURN_UNDEAD,
	## Channel Divinity: frightens nearby enemies, weakening their attacks.
	ABJURE_FOES,
	## Ranged spell attack: d20 + spell attack bonus against AC, then damage.
	SPELL_ATTACK,
	## Ranged spell that hits automatically (Magic Missile).
	AUTO_DAMAGE,
	## Spell with a saving throw instead of an attack roll.
	SPELL_SAVE_DAMAGE,
	## Spell that restores hit points to a target.
	SPELL_HEAL,
	## Spell that applies a condition on a failed save.
	SPELL_CONDITION,
	## Spell with a non-damage effect (Guidance, utility).
	SPELL_UTILITY,
	## Druid Wild Shape: applies a TransformationProfile.
	WILD_SHAPE,
}

## Stable machine id, e.g. &"second_wind". Never localise this.
@export var id: StringName = &""
## Localised name shown on the HUD.
@export var display_name: String = ""
## Localised rules text shown as a tooltip and in the character sheet.
@export_multiline var description: String = ""
## Class that grants the ability.
@export var class_id: StringName = &""
## Character level at which the ability is unlocked.
@export_range(1, 20, 1) var min_level: int = 1
## Ordering inside the ability bar; lower comes first.
@export_range(0, 99, 1) var order: int = 10

@export_group("Activation")
@export var effect_kind: EffectKind = EffectKind.SELF_HEAL
## Turn-based action economy cost.
@export var action_cost: ActionCost = ActionCost.ACTION
## True when the action needs an explicit LMB target.
@export var requires_target: bool = false
## How many times the ability can be used before the uses are restored.
## Ignored when spell_slot_level is set; the spell slots are the resource then.
@export_range(0, 20, 1) var max_uses: int = 1
## Cantrips: no per-rest counter and no spell slot, usable every turn.
@export var at_will: bool = false
## Seconds before the ability can be used again. The use is still consumed.
@export_range(0.0, 600.0, 0.1) var cooldown: float = 1.0
## Required spell slot level (1..9). Zero means the ability uses max_uses.
@export_range(0, 9, 1) var spell_slot_level: int = 0
## Shared charge pool, e.g. &"channel_divinity". Empty means this ability's id.
@export var resource_id: StringName = &""
## Maximum distance in feet. Zero means touch/self.
@export_range(0, 300, 5) var range_ft: int = 0
## Ability used for the caster's save DC (Wisdom for clerics, Charisma for paladins).
@export var dc_ability: StringName = &"wisdom"

@export_group("Self heal")
@export_range(0, 20, 1) var heal_dice_count: int = 1
@export_range(1, 20, 1) var heal_dice_faces: int = 10
## Extra healing per character level, e.g. 1 for Second Wind.
@export_range(0, 20, 1) var heal_flat_per_level: int = 0

@export_group("Self buff")
## Buff duration in seconds.
@export_range(0.0, 600.0, 0.1) var duration: float = 0.0
## Extra damage added to melee attacks while the buff is active.
@export_range(0, 20, 1) var damage_bonus: int = 0
## Extra attack rolls while the buff is active (Bardic Inspiration stand-in).
@export_range(0, 20, 1) var attack_bonus: int = 0
## Applies the haste status for the buff duration (Cunning Action stand-in).
@export var self_haste: bool = false
## Halves incoming weapon damage while the buff is active.
@export var damage_resistance: bool = false

@export_group("Extra attacks")
## How many attacks ignore the normal cooldown after activation.
@export_range(0, 5, 1) var extra_attacks: int = 0
## How long the extra attacks stay available, in seconds.
@export_range(0.0, 600.0, 0.1) var charge_duration: float = 0.0

@export_group("Smite")
## Extra radiant damage dice on the next melee hit.
@export_range(0, 20, 1) var smite_dice_count: int = 2
@export_range(1, 20, 1) var smite_dice_faces: int = 8

@export_group("Divine Spark")
## Dice added to the Spark roll, before the ability modifier.
@export_range(0, 20, 1) var spark_dice_count: int = 1
@export_range(1, 20, 1) var spark_dice_faces: int = 8
## Ability whose modifier is added to the Spark roll.
@export var spark_ability: StringName = &"wisdom"

@export_group("Turn Undead")
## How long an undead stays turned, in seconds.
@export_range(0.0, 600.0, 0.1) var turn_duration: float = 10.0
## Saving throw used to resist Turn Undead.
@export var save_ability: StringName = &"wisdom"

@export_group("Abjure Foes")
## How long the frightened condition lasts, in seconds.
@export_range(0.0, 600.0, 0.1) var fear_duration: float = 10.0

@export_group("Wild Shape")
## TransformationCatalog id applied by a WILD_SHAPE ability.
@export var transform_id: StringName = &""

@export_group("Ranged spell")
## Spellcasting ability used for the spell attack roll or damage modifier.
@export var spell_ability: StringName = &"intelligence"
@export_range(0, 20, 1) var spell_dice_count: int = 1
@export_range(1, 20, 1) var spell_dice_faces: int = 10
## Flat damage added after the dice, e.g. Magic Missile's +3.
@export_range(0, 50, 1) var spell_flat_damage: int = 0
## Empty means force for AUTO_DAMAGE and fire for SPELL_ATTACK.
@export var spell_damage_type: StringName = &""
## Fire Bolt adds the spellcasting modifier; Magic Missile does not.
@export var add_spell_modifier: bool = true
## Extra damage dice per slot level above the spell's base level.
@export_range(0, 10, 1) var spell_upcast_dice: int = 0

@export_group("Spell metadata")
## True for abilities adapted from the spell catalogue.
@export var is_spell: bool = false
## Save used by SAVE_DAMAGE / CONDITION spells.
@export var spell_save_ability: StringName = &""
@export var spell_half_on_save: bool = true
@export var spell_condition: StringName = &""
@export_range(0.0, 600.0, 0.1) var spell_condition_duration: float = 0.0
@export var spell_concentration: bool = false
@export_range(0.0, 600.0, 0.1) var spell_duration_sec: float = 0.0
## Flat healing added before the dice (rare).
@export_range(0, 50, 1) var spell_heal_flat: int = 0
## SpellDefinition.AreaShape mirror; 0 means single-target.
@export var spell_area_shape: int = 0
@export_range(0, 120, 5) var spell_area_size_ft: int = 0
@export_range(5, 60, 5) var spell_area_width_ft: int = 5
## Attack spells that roll several rays per cast.
@export_range(1, 10, 1) var spell_attack_count: int = 1
@export_range(0, 10, 1) var spell_upcast_attacks: int = 0
## Self-only utility effect: "invisible" or "flight".
@export var spell_utility_kind: StringName = &""
@export_range(0, 120, 5) var spell_utility_speed_ft: int = 0


## Cheap sanity check used by the content validator.
func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if id == &"":
		problems.append("id is empty")
	if display_name.is_empty():
		problems.append("display_name is empty")
	if class_id == &"":
		problems.append("class_id is empty")
	if spell_slot_level == 0 and max_uses < 1 and not at_will:
		problems.append("max_uses must be at least 1 without a spell slot cost")
	if at_will and spell_slot_level > 0:
		problems.append("at_will cannot be combined with a spell slot cost")
	if cooldown < 0.0:
		problems.append("cooldown must be non-negative")
	if effect_kind == EffectKind.SELF_HEAL:
		if heal_dice_count < 1:
			problems.append("heal_dice_count must be at least 1")
		if heal_dice_faces < 1:
			problems.append("heal_dice_faces must be at least 1")
	elif effect_kind == EffectKind.SELF_BUFF:
		if duration <= 0.0:
			problems.append("duration must be positive for a buff")
		if damage_bonus <= 0 and not damage_resistance and attack_bonus <= 0 and not self_haste:
			problems.append("buff has no effect")
	elif effect_kind == EffectKind.SELF_ATTACK_SURGE:
		if extra_attacks < 1:
			problems.append("extra_attacks must be at least 1")
		if charge_duration <= 0.0:
			problems.append("charge_duration must be positive")
	elif effect_kind == EffectKind.SELF_SMITE:
		if spell_slot_level < 1:
			problems.append("smite must cost a spell slot")
		if smite_dice_count < 1:
			problems.append("smite_dice_count must be at least 1")
		if smite_dice_faces < 1:
			problems.append("smite_dice_faces must be at least 1")
		if charge_duration <= 0.0:
			problems.append("charge_duration must be positive")
	elif effect_kind == EffectKind.DIVINE_SPARK:
		if spark_dice_count < 1:
			problems.append("spark_dice_count must be at least 1")
		if spark_dice_faces < 1:
			problems.append("spark_dice_faces must be at least 1")
		if spark_ability == &"":
			problems.append("spark_ability is empty")
		if range_ft <= 0:
			problems.append("range_ft must be positive")
	elif effect_kind == EffectKind.TURN_UNDEAD:
		if range_ft <= 0:
			problems.append("range_ft must be positive")
		if turn_duration <= 0.0:
			problems.append("turn_duration must be positive")
		if save_ability == &"":
			problems.append("save_ability is empty")
	elif effect_kind == EffectKind.ABJURE_FOES:
		if range_ft <= 0:
			problems.append("range_ft must be positive")
		if fear_duration <= 0.0:
			problems.append("fear_duration must be positive")
		if save_ability == &"":
			problems.append("save_ability is empty")
		if dc_ability == &"":
			problems.append("dc_ability is empty")
	elif effect_kind == EffectKind.SPELL_ATTACK or effect_kind == EffectKind.AUTO_DAMAGE:
		if range_ft <= 0:
			problems.append("ranged spell needs a positive range_ft")
		if spell_dice_count < 1 or spell_dice_faces < 1:
			problems.append("ranged spell needs damage dice")
		if spell_ability == &"":
			problems.append("spell_ability is empty")
		var damage_type := spell_damage_type
		if damage_type == &"":
			damage_type = &"fire" if effect_kind == EffectKind.SPELL_ATTACK else &"force"
		if damage_type not in MagicProfile.KNOWN_DAMAGE_TYPES:
			problems.append("spell_damage_type is unknown")
	elif effect_kind == EffectKind.WILD_SHAPE:
		if transform_id == &"":
			problems.append("wild shape has no transform_id")
		if duration <= 0.0:
			problems.append("wild shape has no duration")
	return problems
