class_name VisualCatalog
extends RefCounted
## The one place that says which model, weapon and colours a character gets.
##
## To replace a model:
##   * drop `<name>.glb` into res://assets/models/custom/ (`<name>` is the model
##     name used below, e.g. `goblin.glb`); it wins over the generated one, or
##   * point an entry of the tables below at another model name.
## Clips are found by name (idle, walk, run, attack, hit, death, ...), see
## CreatureVisual.CLIP_FALLBACKS. A model looks along -Z, feet at the origin.

const CREATURES_DIR := "res://assets/models/creatures/"
const WEAPONS_DIR := "res://assets/models/weapons/"
const CUSTOM_DIR := "res://assets/models/custom/"

enum Slot {
	SKIN, HAIR, CLOTH, CLOTH2, LEATHER, METAL, GOLD, WHITE,
	DARK, BONE, SKIN2, GLOW, WOOD, ACCENT, DARK_METAL, LEATHER2,
}

## Entry keys: model, scale, right, left, shield (weapon models), alpha,
## colors {Slot: Color}, show [mesh names], lift (metres above the ground),
## weapons {action id: weapon model} overrides ACTION_WEAPONS.
const HERO := {"model": "hero"}

const MONSTERS := {
	&"bandit": {"model": "bandit", "right": "scimitar"},
	&"bandit_captain": {"model": "bandit_captain", "right": "scimitar", "left": "dagger"},
	&"bat": {"model": "bat"},
	&"berserker": {"model": "berserker", "right": "greataxe"},
	&"black_bear": {"model": "bear", "scale": 0.92, "colors": {
		Slot.SKIN: Color("2b2a2e"), Slot.SKIN2: Color("3b383a"), Slot.HAIR: Color("1e1d21"),
	}},
	&"black_dragon_wyrmling": {"model": "dragon_black"},
	&"boar": {"model": "boar"},
	&"brown_bear": {"model": "bear"},
	&"bugbear": {"model": "bugbear", "right": "mace"},
	&"bulette": {"model": "bulette"},
	&"cultist": {"model": "cultist", "right": "scimitar"},
	&"dire_wolf": {"model": "wolf", "colors": {Slot.SKIN: Color("4a4d57")}},
	&"ettin": {"model": "ettin", "right": "battleaxe", "left": "mace"},
	&"flesh_golem": {"model": "flesh_golem"},
	&"ghost": {"model": "ghost", "alpha": 0.62},
	&"ghoul": {"model": "ghoul"},
	&"giant_bat": {"model": "bat"},
	&"giant_fire_beetle": {"model": "fire_beetle"},
	&"giant_scorpion": {"model": "scorpion"},
	&"giant_spider": {"model": "spider"},
	&"goblin": {"model": "goblin", "right": "scimitar"},
	&"griffon": {"model": "griffon"},
	&"guard": {"model": "knight", "right": "spear", "shield": "shield"},
	&"harpy": {"model": "harpy", "right": "club"},
	&"hill_giant": {"model": "hill_giant", "right": "greatclub"},
	&"hobgoblin": {"model": "hobgoblin", "right": "sword"},
	&"hyena": {"model": "hyena"},
	&"knight": {"model": "knight", "right": "greatsword"},
	&"kobold": {"model": "kobold", "right": "dagger"},
	&"manticore": {"model": "manticore"},
	&"mimic": {"model": "mimic"},
	&"ogre": {"model": "ogre", "right": "greatclub"},
	&"orc": {"model": "orc", "right": "greataxe"},
	&"owlbear": {"model": "owlbear"},
	&"priest": {"model": "priest", "right": "mace"},
	&"rat": {"model": "rat"},
	&"red_dragon_wyrmling": {"model": "dragon_red"},
	&"scout": {"model": "scout", "left": "longbow"},
	&"shambling_mound": {"model": "shambling_mound"},
	&"skeleton": {
		"model": "skeleton", "right": "spiked_mace", "weapons": {&"shortsword": "spiked_mace"},
	},
	&"specter": {"model": "specter", "alpha": 0.68},
	&"spider": {"model": "spider"},
	&"stirge": {"model": "stirge"},
	&"troll": {"model": "troll"},
	&"vampire_spawn": {"model": "vampire_spawn"},
	&"wereboar": {"model": "wereboar", "right": "maul"},
	&"wererat": {"model": "wererat", "right": "scimitar"},
	&"werewolf": {"model": "werewolf"},
	&"wight": {"model": "wight", "right": "sword"},
	&"wolf": {"model": "wolf"},
	&"wraith": {"model": "wraith", "alpha": 0.8},
	&"zombie": {"model": "zombie"},
}

## UndeadSkeleton.tscn, Merchant.tscn and the dialogue NPCs.
const SKELETON := {"model": "skeleton", "right": "spiked_mace"}
const MERCHANT := {"model": "merchant"}
const NPCS := {
	&"elder": {"model": "elder", "right": "elder_staff"},
	&"elven_wanderer": {"model": "wanderer"},
}
const DEFAULT_NPC := {"model": "wanderer"}
const DUMMY := {"model": "res://assets/models/world/dummy.glb"}

## Summons by item id. Random tables are matched by the beast's name first.
const SUMMONS := {
	&"bag_of_beans": {"model": "shambling_mound"},
	&"bag_of_tricks": {"model": "wolf"},
	&"dancing_sword": {"model": "weapon:sword", "lift": 0.9},
	&"dragon_orb": {"model": "dragon_red"},
	&"elemental_gem": {"model": "djinni"},
	&"figurine_of_wondrous_power_bronze_griffon": {"model": "griffon"},
	&"figurine_of_wondrous_power_ebony_fly": {"model": "fly"},
	&"figurine_of_wondrous_power_golden_lions": {"model": "lion"},
	&"figurine_of_wondrous_power_ivory_goats": {"model": "goat"},
	&"figurine_of_wondrous_power_marble_elephant": {"model": "elephant"},
	&"figurine_of_wondrous_power_obsidian_steed": {"model": "horse"},
	&"figurine_of_wondrous_power_onyx_dog": {
		"model": "wolf", "colors": {Slot.SKIN: Color("25242b"), Slot.SKIN2: Color("35333c")},
	},
	&"figurine_of_wondrous_power_serpentine_owl": {"model": "owl"},
	&"figurine_of_wondrous_power_silver_raven": {
		"model": "raven", "colors": {Slot.SKIN: Color("9aa4b3"), Slot.SKIN2: Color("c3ccd8")},
	},
	&"mysterious_deck": {"model": "knight", "right": "greatsword"},
	&"ring_of_djinni_summoning": {"model": "djinni"},
	&"staff_of_swarming_insects": {"model": "fire_beetle"},
	&"staff_of_the_python": {"model": "python"},
}
const SUMMON_NAMES := {
	"крыса": {"model": "rat"},
	"ласка": {"model": "rat", "scale": 0.7, "colors": {Slot.SKIN: Color("8a5a35")}},
	"барсук": {"model": "bear", "scale": 0.55, "colors": {Slot.SKIN: Color("6d6a68")}},
	"кабан": {"model": "boar"},
	"пантера": {"model": "lion", "scale": 0.9, "colors": {
		Slot.SKIN: Color("26242c"), Slot.SKIN2: Color("322f3a"), Slot.HAIR: Color("1f1d24"),
	}},
	"волк": {"model": "wolf"},
	"лось": {"model": "goat", "scale": 1.25, "colors": {Slot.SKIN: Color("6b4a30")}},
	"воздушн": {"model": "djinni", "colors": {Slot.SKIN: Color("bcdcf0")}, "alpha": 0.75},
	"водян": {"model": "djinni", "colors": {Slot.SKIN: Color("2f7fd0")}, "alpha": 0.8},
	"огненн": {"model": "djinni", "colors": {Slot.SKIN: Color("ff7a1f")}},
	"землян": {"model": "shambling_mound", "colors": {
		Slot.SKIN: Color("7a6248"), Slot.SKIN2: Color("5d4a37"), Slot.HAIR: Color("6a5a48"),
	}},
}
const SUMMON_KINDS := {
	Creature.Kind.DRAGON: {"model": "dragon_red"},
	Creature.Kind.HUMANOID: {"model": "bandit", "right": "sword"},
	Creature.Kind.UNDEAD: SKELETON,
	Creature.Kind.ELEMENTAL: {"model": "djinni"},
	Creature.Kind.PLANT: {"model": "shambling_mound"},
}

## Polymorph and Wild Shape forms.
const BEASTS := {
	&"brown_bear": {"model": "bear"},
	&"giant_ape": {"model": "giant_ape"},
	&"tyrannosaurus_rex": {"model": "trex"},
	&"wolf": {"model": "wolf"},
}

const SPECIES := {
	&"human": {"show": ["Hood", "Scarf"]},
	&"aasimar": {"show": ["Hair", "Scarf"], "colors": {
		Slot.SKIN: Color("e6c3a0"), Slot.HAIR: Color("ead9a0"),
	}},
	&"dragonborn": {"scale": Vector3(1.08, 1.05, 1.08), "show": ["Snout", "Scarf"], "colors": {
		Slot.SKIN: Color("a8573a"),
	}},
	&"dwarf": {"scale": Vector3(1.0, 0.78, 1.0), "show": ["Hair", "BeardLong", "Scarf"], "colors": {
		Slot.HAIR: Color("8a4a22"),
	}},
	&"elf": {"show": ["Hair", "Ears", "Scarf"], "colors": {
		Slot.SKIN: Color("e2bd9b"), Slot.HAIR: Color("c9a662"),
	}},
	&"gnome": {"scale": Vector3(0.74, 0.66, 0.74), "show": ["Hair", "Beard", "Ears", "Scarf"],
		"colors": {Slot.HAIR: Color("b9b4ac")}},
	&"goliath": {"scale": Vector3(1.16, 1.12, 1.16), "show": ["Scarf"], "colors": {
		Slot.SKIN: Color("9a9aa0"),
	}},
	&"halfling": {"scale": Vector3(0.74, 0.66, 0.74), "show": ["Hood", "Scarf"]},
	&"orc": {"scale": Vector3(1.1, 1.04, 1.1), "show": ["Hair", "Tusks", "Ears", "Scarf"], "colors": {
		Slot.SKIN: Color("6f8c4e"), Slot.HAIR: Color("1d1a1c"),
	}},
	&"tiefling": {"show": ["Hair", "Horns", "Ears", "Scarf"], "colors": {
		Slot.SKIN: Color("b34a48"), Slot.HAIR: Color("231a2a"), Slot.BONE: Color("3a2c34"),
	}},
}

## First match wins, tested against the item or action id.
const WEAPON_KEYWORDS := [
	["hand_crossbow", "hand_crossbow"], ["crossbow", "crossbow"], ["shortbow", "shortbow"],
	["bow", "longbow"], ["greatsword", "greatsword"], ["shortsword", "shortsword"],
	["scimitar", "scimitar"], ["rapier", "rapier"], ["vorpal", "greatsword"], ["sword", "sword"],
	["defender", "sword"], ["avenger", "sword"], ["luck_blade", "sword"], ["nine_lives", "sword"],
	["dagger", "dagger"], ["dart", "dagger"], ["greataxe", "greataxe"], ["berserker", "greataxe"],
	["battleaxe", "battleaxe"], ["handaxe", "handaxe"], ["halberd", "halberd"], ["glaive", "halberd"],
	["maul", "maul"], ["warhammer", "maul"], ["thunderbolts", "maul"], ["hammer", "hammer"],
	["dwarven_thrower", "hammer"], ["war_pick", "hammer"], ["greatclub", "greatclub"],
	["club", "club"], ["morningstar", "mace"], ["mace", "mace"], ["flail", "flail"],
	["whip", "flail"], ["javelin", "javelin"], ["trident", "trident"], ["spear", "spear"],
	["pike", "spear"], ["lance", "spear"], ["sickle", "sickle"], ["quarterstaff", "quarterstaff"],
	["staff", "staff"], ["wand", "wand"], ["rod", "mace"], ["shield", "shield"], ["torch", "torch"],
]
const LEFT_HAND := ["longbow", "shortbow"]
const TWO_HANDED := ["greatsword", "greataxe", "halberd", "maul", "greatclub", "spiked_mace"]

## Weapon model -> melee clip.
const WEAPON_CLIPS := {
	"dagger": &"attack_stab", "shortsword": &"attack_stab", "rapier": &"attack_stab",
	"spear": &"attack_stab", "javelin": &"attack_stab", "trident": &"attack_stab",
	"greatsword": &"attack_heavy", "greataxe": &"attack_heavy", "halberd": &"attack_heavy",
	"maul": &"attack_heavy", "greatclub": &"attack_heavy", "spiked_mace": &"attack_heavy",
	"longbow": &"shoot_bow", "shortbow": &"shoot_bow",
	"crossbow": &"shoot_crossbow", "hand_crossbow": &"shoot_crossbow",
}
## Monster actions without a weapon.
const ACTION_CLIPS := {
	&"cast": &"cast", &"acid_breath": &"cast", &"fire_breath": &"cast", &"web": &"cast",
	&"tail_spike": &"cast", &"rock": &"throw", &"javelin": &"throw",
	&"claw": &"attack_claw", &"claws": &"attack_claw", &"pseudopod": &"attack_claw",
	&"life_drain": &"attack_claw", &"withering_touch": &"attack_claw", &"slam": &"attack_heavy",
}
## Glow or tint of magic blades.
const WEAPON_COLORS := {
	&"flame_tongue_longsword": Color("ff8a2a"),
	&"frost_brand_longsword": Color("9fe0ff"),
	&"sun_blade_longsword": Color("fff0a0"),
	&"dagger_of_venom": Color("7fc46a"),
	&"holy_avenger_longsword": Color("fff4cf"),
	&"vorpal_sword": Color("c58cff"),
}


static func look_for(host: Node) -> Dictionary:
	if host is PlayerCharacter:
		return _player_look(host as PlayerCharacter)
	if host is MonsterCreature:
		return MONSTERS.get((host as MonsterCreature).definition_id, HERO)
	if host is SummonedCreature:
		return _summon_look(host as SummonedCreature)
	if host is UndeadSkeleton:
		return SKELETON
	if host is TrainingDummy:
		return DUMMY
	if host is DialogueNpc:
		return NPCS.get((host as DialogueNpc).dialogue_id, DEFAULT_NPC)
	if host is Merchant:
		return MERCHANT
	return HERO


static func _summon_look(summon: SummonedCreature) -> Dictionary:
	var spoken := summon.display_name.to_lower()
	for fragment: String in SUMMON_NAMES:
		if spoken.contains(fragment):
			return SUMMON_NAMES[fragment]
	if SUMMONS.has(summon.summon_item_id):
		return SUMMONS[summon.summon_item_id]
	return SUMMON_KINDS.get(summon.creature_kind, {"model": "wolf"})


static func _player_look(player: PlayerCharacter) -> Dictionary:
	var beast := player.polymorph_beast()
	if beast != null:
		return BEASTS.get(beast.id, {"model": "wolf"})
	var species: Dictionary = SPECIES.get(
		StringName(str(player.character.get("species", "human"))), SPECIES[&"human"]
	)
	var look := HERO.duplicate()
	look["scale"] = species.get("scale", Vector3.ONE)
	var colors: Dictionary = (species.get("colors", {}) as Dictionary).duplicate()
	# Every player keeps an own colour: the scarf. The hood stays dark.
	var hue := fposmod(float(player.get_multiplayer_authority()) * PlayerCharacter.HUE_STEP, 1.0)
	colors[Slot.ACCENT] = Color.from_hsv(hue, 0.55, 0.55)
	look["colors"] = colors
	var shown: Array = (species.get("show", []) as Array).duplicate()
	shown.append("Body")
	var armor := ItemDatabase.find(player.armor_id) if player.armor_id != &"" else null
	if armor != null and armor.armor != null and armor.armor.armor_type == &"heavy":
		shown.append("Plate")
	look["show"] = shown
	var main := weapon_model(player.weapon_id)
	if LEFT_HAND.has(main):
		look["left"] = main
	elif not main.is_empty():
		look["right"] = main
	if WEAPON_COLORS.has(player.weapon_id):
		look["weapon_color"] = WEAPON_COLORS[player.weapon_id]
	var other := weapon_model(player.off_hand_id)
	if other == "shield":
		look["shield"] = other
	elif not other.is_empty() and not look.has("left"):
		look["left"] = other
	return look


static func weapon_model(item_id: StringName) -> String:
	var id := String(item_id)
	if id.is_empty() or id == "unarmed":
		return ""
	for pair in WEAPON_KEYWORDS:
		if id.contains(pair[0]):
			return pair[1]
	return ""


## Clip and weapon for an action reported by Creature.show_action().
static func action_for(look: Dictionary, action_id: StringName) -> Dictionary:
	if action_id == &"swing" or action_id == &"shoot" or action_id == &"throw":
		var held := str(look.get("right", look.get("left", "")))
		if action_id == &"shoot" and look.has("left") and LEFT_HAND.has(look["left"]):
			held = look["left"]
		var clip: StringName = WEAPON_CLIPS.get(
			held, &"attack_punch" if held.is_empty() else &"attack_slash"
		)
		if action_id == &"throw" or (action_id == &"shoot" and not String(clip).begins_with("shoot")):
			clip = &"throw"
		return {"clip": clip, "weapon": ""}
	var weapon := str((look.get("weapons", {}) as Dictionary).get(action_id, ""))
	if weapon.is_empty():
		weapon = weapon_model(action_id)
	if ACTION_CLIPS.has(action_id):
		return {"clip": ACTION_CLIPS[action_id], "weapon": weapon}
	if weapon.is_empty():
		return {"clip": &"attack", "weapon": ""}
	return {"clip": WEAPON_CLIPS.get(weapon, &"attack_slash"), "weapon": weapon}


## Full path of a model name; a file in assets/models/custom wins.
static func model_path(model: String) -> String:
	if model.begins_with("res://"):
		var custom_file := CUSTOM_DIR + model.get_file()
		return custom_file if ResourceLoader.exists(custom_file) else model
	var directory := CREATURES_DIR
	if model.begins_with("weapon:"):
		model = model.trim_prefix("weapon:")
		directory = WEAPONS_DIR
	var custom := CUSTOM_DIR + model + ".glb"
	return custom if ResourceLoader.exists(custom) else directory + model + ".glb"
