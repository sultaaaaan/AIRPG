class_name SpellAdapter
extends RefCounted
## Bridges the spell catalogue into the existing ability pipeline.
##
## AbilityComponent already owns slots, action economy, cooldowns and network
## state. Mapping a SpellDefinition to an AbilityData lets D1 reuse that whole
## path; later batches add areas, saves and healing on top of the same runtime.

const SPELL_ORDER_OFFSET: int = 100


static func spellcasting_ability(class_id: StringName) -> StringName:
	var class_data := ClassRepository.find(class_id)
	if class_data != null and class_data.spellcasting != null:
		return class_data.spellcasting.ability
	return &"intelligence"


## Returns null only for effects the runtime cannot execute.
static func to_ability(spell: SpellDefinition, class_id: StringName) -> AbilityData:
	if spell == null:
		return null
	var effect_kind := AbilityData.EffectKind.SPELL_ATTACK
	match spell.effect:
		SpellDefinition.Effect.ATTACK:
			effect_kind = AbilityData.EffectKind.SPELL_ATTACK
		SpellDefinition.Effect.AUTO_DAMAGE:
			effect_kind = AbilityData.EffectKind.AUTO_DAMAGE
		SpellDefinition.Effect.SAVE_DAMAGE:
			effect_kind = AbilityData.EffectKind.SPELL_SAVE_DAMAGE
		SpellDefinition.Effect.HEAL:
			effect_kind = AbilityData.EffectKind.SPELL_HEAL
		SpellDefinition.Effect.CONDITION:
			effect_kind = AbilityData.EffectKind.SPELL_CONDITION
		SpellDefinition.Effect.UTILITY:
			effect_kind = AbilityData.EffectKind.SPELL_UTILITY
		_:
			return null

	var ability := AbilityData.new()
	ability.id = spell.id
	ability.display_name = spell.display_name
	ability.description = _tooltip(spell)
	ability.class_id = class_id
	ability.min_level = 1
	ability.order = spell.order + SPELL_ORDER_OFFSET
	ability.effect_kind = effect_kind
	ability.action_cost = _action_cost(spell.casting_time)
	ability.requires_target = spell.effect != SpellDefinition.Effect.UTILITY
	ability.max_uses = 1
	ability.at_will = spell.is_cantrip()
	ability.cooldown = 0.0
	ability.spell_slot_level = spell.level
	ability.range_ft = spell.range_ft
	ability.spell_ability = spellcasting_ability(class_id)
	ability.dc_ability = ability.spell_ability
	ability.spell_dice_count = spell.dice_count
	ability.spell_dice_faces = spell.dice_faces
	ability.spell_flat_damage = spell.flat_damage
	ability.spell_damage_type = spell.damage_type
	ability.add_spell_modifier = spell.add_spell_modifier
	ability.spell_upcast_dice = spell.upcast_dice
	ability.is_spell = true
	ability.spell_save_ability = spell.save_ability
	ability.spell_half_on_save = spell.half_on_save
	ability.spell_condition = spell.condition
	ability.spell_condition_duration = spell.condition_duration
	ability.spell_concentration = spell.concentration
	ability.spell_duration_sec = spell.duration_sec
	ability.spell_area_shape = spell.area_shape
	ability.spell_area_size_ft = spell.area_size_ft
	ability.spell_area_width_ft = spell.area_width_ft
	ability.spell_attack_count = spell.attack_count
	ability.spell_upcast_attacks = spell.upcast_attacks
	ability.spell_utility_kind = spell.utility_kind
	ability.spell_utility_speed_ft = spell.utility_speed_ft
	ability.requires_target = spell.effect != SpellDefinition.Effect.UTILITY and not spell.is_area()
	return ability


static func _action_cost(cast_time: SpellDefinition.CastTime) -> AbilityData.ActionCost:
	match cast_time:
		SpellDefinition.CastTime.BONUS:
			return AbilityData.ActionCost.BONUS
		SpellDefinition.CastTime.REACTION:
			return AbilityData.ActionCost.FREE
		_:
			return AbilityData.ActionCost.ACTION


static func _tooltip(spell: SpellDefinition) -> String:
	var parts := PackedStringArray()
	parts.append("%s, %s" % [spell.level_text(), spell.school_text()])
	if not spell.components.is_empty():
		parts.append("компоненты: %s" % spell.components_text())
	if not spell.material.strip_edges().is_empty():
		parts.append("материал: %s" % spell.material.strip_edges())
	var header := "; ".join(parts) + "."
	var body := spell.description.strip_edges()
	return "%s\n%s" % [header, body]
