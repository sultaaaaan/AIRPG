class_name AIProfile
extends RefCounted
## Built-in monster behaviours used by `MonsterCreature`.
##
## A profile is a small dictionary rather than a Resource: it has no content of
## its own, only a behaviour switch and a few ranges. `MonsterDefinition`
## references a profile by id, and the generator validates that id.
##
## `flee_hp_ratio` is the share of health below which the creature may lose heart
## and run; fearless kinds ignore it (see FleeBehavior).

enum Behavior {
	MELEE,
	RANGED,
	PACK,
	COWARD,
}

const PROFILES := {
	&"melee": {
		"behavior": Behavior.MELEE,
		"aggro_range_ft": 30,
		"leash_range_ft": 120,
		"min_range_ft": 0,
		"preferred_range_ft": 5,
		"flee_hp_ratio": 0.25,
	},
	&"pack": {
		"behavior": Behavior.PACK,
		"aggro_range_ft": 30,
		"leash_range_ft": 120,
		"min_range_ft": 0,
		"preferred_range_ft": 5,
		"flee_hp_ratio": 0.25,
	},
	&"ranged": {
		"behavior": Behavior.RANGED,
		"aggro_range_ft": 60,
		"leash_range_ft": 120,
		"min_range_ft": 15,
		"preferred_range_ft": 30,
		"flee_hp_ratio": 0.35,
	},
	&"coward": {
		"behavior": Behavior.COWARD,
		"aggro_range_ft": 30,
		"leash_range_ft": 120,
		"min_range_ft": 0,
		"preferred_range_ft": 5,
		"flee_hp_ratio": 0.5,
	},
}


static func has(profile_id: StringName) -> bool:
	return PROFILES.has(profile_id)


static func get_profile(profile_id: StringName) -> Dictionary:
	return PROFILES.get(profile_id, PROFILES[&"melee"])
