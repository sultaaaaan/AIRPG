class_name SpellEffectCatalog
extends RefCounted
## Named spell aliases for item data. Each spell expands into the same
## structured effects ItemEffectResolver already understands, so items can say
## {"type": "spell", "spell": "fear"} instead of duplicating effect dictionaries.
##
## Spell parameters that vary by item (duration, speed_ft, break flags) are
## merged on top of the catalog entry by the resolver.

const SPELLS := {
	&"fear": [
		{ "type": "condition", "condition": "frightened", "duration": 60.0 },
	],
	&"invisibility": [
		{
			"type": "condition",
			"condition": "invisible",
			"duration": 3600.0,
			"break_on_attack": true,
			"break_on_damage": true,
		},
	],
	&"fly": [
		{ "type": "flight", "duration": 3600.0 },
	],
	&"charm_person": [
		{ "type": "condition", "condition": "charmed", "duration": 3600.0 },
	],
	&"charm_monster": [
		{ "type": "condition", "condition": "charmed", "duration": 3600.0 },
	],
	&"animal_friendship": [
		{ "type": "condition", "condition": "charmed", "duration": 86400.0 },
	],
	&"web": [
		{ "type": "condition", "condition": "restrained", "duration": 60.0 },
	],
	&"hold_person": [
		{ "type": "condition", "condition": "paralyzed", "duration": 60.0 },
	],
	&"hold_monster": [
		{ "type": "condition", "condition": "paralyzed", "duration": 60.0 },
	],
	&"cure_wounds": [
		{ "type": "heal", "dice": "1d8", "bonus": 2 },
	],
	&"healing_word": [
		{ "type": "heal", "dice": "2d4", "bonus": 2 },
	],
	&"mass_cure_wounds": [
		{ "type": "heal", "dice": "5d8", "bonus": 2 },
	],
	&"heal": [
		{ "type": "heal", "bonus": 70 },
	],
	&"magic_missile": [
		{ "type": "damage", "dice": "3d4", "bonus": 3, "damage_type": "force" },
	],
	&"guiding_bolt": [
		{ "type": "damage", "dice": "4d6", "damage_type": "radiant" },
	],
	&"burning_hands": [
		{ "type": "damage", "dice": "3d6", "damage_type": "fire" },
	],
	&"thunderwave": [
		{ "type": "damage", "dice": "2d8", "damage_type": "thunder" },
	],
	&"shatter": [
		{ "type": "damage", "dice": "3d8", "damage_type": "thunder" },
	],
	&"scorching_ray": [
		{ "type": "damage", "dice": "6d6", "damage_type": "fire" },
	],
	&"acid_arrow": [
		{ "type": "damage", "dice": "6d4", "damage_type": "acid" },
	],
	&"fireball": [
		{ "type": "damage", "dice": "8d6", "damage_type": "fire" },
	],
	&"lightning_bolt": [
		{ "type": "damage", "dice": "8d6", "damage_type": "lightning" },
	],
	&"cone_of_cold": [
		{ "type": "damage", "dice": "8d8", "damage_type": "cold" },
	],
}


static func effects_for(spell_id: StringName) -> Array:
	var out: Array = []
	for entry in SPELLS.get(spell_id, []):
		if entry is Dictionary:
			out.append(entry.duplicate(true))
	return out
