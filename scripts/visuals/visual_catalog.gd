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
		"model": "raven", "colors": {Slot.SKIN: Color("7c838d"), Slot.SKIN2: Color("9ba2aa")},
	},
	&"mysterious_deck": {"model": "knight", "right": "greatsword"},
	&"ring_of_djinni_summoning": {"model": "djinni"},
	&"staff_of_swarming_insects": {"model": "fire_beetle"},
	&"staff_of_the_python": {"model": "python"},
}
const SUMMON_NAMES := {
	"крыса": {"model": "rat"},
	"ласка": {"model": "rat", "scale": 0.7, "colors": {Slot.SKIN: Color("6b4c36")}},
	"барсук": {"model": "bear", "scale": 0.55, "colors": {Slot.SKIN: Color("6d6a68")}},
	"кабан": {"model": "boar"},
	"пантера": {"model": "lion", "scale": 0.9, "colors": {
		Slot.SKIN: Color("26242c"), Slot.SKIN2: Color("322f3a"), Slot.HAIR: Color("1f1d24"),
	}},
	"волк": {"model": "wolf"},
	"лось": {"model": "goat", "scale": 1.25, "colors": {Slot.SKIN: Color("6b4a30")}},
	"воздушн": {"model": "djinni", "colors": {Slot.SKIN: Color("9fb4c0")}, "alpha": 0.75},
	"водян": {"model": "djinni", "colors": {Slot.SKIN: Color("3a668c")}, "alpha": 0.8},
	"огненн": {"model": "djinni", "colors": {Slot.SKIN: Color("b8541f")}},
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

## `wear` names the groups of hero.glb a class puts over the common coat, `second`
## is the colour of hood, stole, surcoat and trousers.
const CLASS_LOOK := {
	"barbarian": {"shirt": "5a3a2c", "second": "4a3f34", "hair": "4c3328", "scale": Vector3(1.16, 1.05, 1.12),
		"beard": "BeardLong", "wear": ["Mantle", "Harness"]},
	"bard": {"shirt": "5c2f36", "second": "6a5a3e", "hair": "33211a", "wear": ["Cowl", "Harness"]},
	"cleric": {"shirt": "8a7d68", "second": "4c2d2b", "hair": "241b18", "skin": "8f7864", "beard": "Beard",
		"wear": ["Robe"]},
	"druid": {"shirt": "4a4c34", "second": "54432f", "hair": "4d392b", "beard": "BeardLong",
		"wear": ["Robe", "Mantle"]},
	"fighter": {"shirt": "50555a", "second": "3a3430", "hair": "42302a", "scale": Vector3(1.07, 1.02, 1.05),
		"wear": ["Vest", "Shoulders"]},
	"monk": {"shirt": "62503c", "second": "5e3a2a", "hair": "2c1f1a", "skin": "a89078", "wear": ["Beads"]},
	"paladin": {"shirt": "5b564c", "second": "8c8068", "hair": "80735e", "scale": Vector3(1.08, 1.03, 1.06),
		"wear": ["Tabard", "Shoulders"]},
	"ranger": {"shirt": "46493a", "second": "39402e", "hair": "3e2b22", "beard": "Beard",
		"wear": ["Vest", "Cowl"]},
	"rogue": {"shirt": "35333a", "second": "2a272c", "hair": "241b1a", "scale": Vector3(.94, .98, .95),
		"wear": ["Cowl", "Harness", "Vest"]},
	"sorcerer": {"shirt": "4c2d2b", "second": "33282c", "hair": "52382c", "wear": ["Robe", "Harness"]},
	"warlock": {"shirt": "3a2c3e", "second": "4a2230", "hair": "221c24", "wear": ["Robe", "Cowl"]},
	"wizard": {"shirt": "343c52", "second": "6f6449", "hair": "a09a8c", "beard": "BeardLong",
		"wear": ["Robe", "Cowl"]},
}
## Clothes of the class make room for what the hero puts on.
const UNDER_ARMOR := ["Vest", "Robe", "Tabard", "Shoulders", "Harness", "Beads"]
const UNDER_CLOAK := ["Cowl", "Mantle"]

const SPECIES := {
	&"human": {"show": ["Hair"]},
	&"aasimar": {"show": ["Hair"], "colors": {
		Slot.SKIN: Color("c9b09a"), Slot.HAIR: Color("b5a884"),
	}},
	&"dragonborn": {"scale": Vector3(1.08, 1.05, 1.08), "show": ["Snout"], "colors": {
		Slot.SKIN: Color("70503f"),
	}},
	&"dwarf": {"scale": Vector3(1.0, 0.78, 1.0), "show": ["Hair", "BeardLong"], "colors": {
		Slot.HAIR: Color("523a2d"),
	}},
	&"elf": {"show": ["Hair", "Ears"], "colors": {
		Slot.SKIN: Color("c2a48c"), Slot.HAIR: Color("9a8258"),
	}},
	&"gnome": {"scale": Vector3(0.74, 0.66, 0.74), "show": ["Hair", "Beard", "Ears"],
		"colors": {Slot.HAIR: Color("96918a")}},
	&"goliath": {"scale": Vector3(1.16, 1.12, 1.16), "show": [], "colors": {
		Slot.SKIN: Color("84848a"),
	}},
	&"halfling": {"scale": Vector3(0.74, 0.66, 0.74), "show": ["Hair"]},
	&"orc": {"scale": Vector3(1.1, 1.04, 1.1), "show": ["Hair", "Tusks", "Ears"], "colors": {
		Slot.SKIN: Color("5f6c48"), Slot.HAIR: Color("1d1a1c"),
	}},
	&"tiefling": {"show": ["Hair", "Horns", "Ears"], "colors": {
		Slot.SKIN: Color("7a4a47"), Slot.HAIR: Color("231a2a"), Slot.BONE: Color("3a2c34"),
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
	# Townsfolk of Valroche carry their looks with them.
	if host.has_meta(&"look"):
		return host.get_meta(&"look")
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
	var female := str(player.character.get("gender", "male")) == "female"
	var class_id := str(player.character.get("class", ""))
	var style: Dictionary = CLASS_LOOK.get(class_id, {})
	var look := {"model": "heroine" if female else "hero"}
	var base_scale: Vector3 = species.get("scale", Vector3.ONE)
	look["scale"] = base_scale * Vector3(style.get("scale", Vector3.ONE))
	var colors: Dictionary = (species.get("colors", {}) as Dictionary).duplicate()
	colors[Slot.CLOTH] = Color(style.get("shirt", "6e6250"))
	colors[Slot.CLOTH2] = Color(style.get("second", "4a4038"))
	if not colors.has(Slot.HAIR):
		colors[Slot.HAIR] = Color(style.get("hair", "33251d"))
	if style.has("skin") and not colors.has(Slot.SKIN):
		colors[Slot.SKIN] = Color(style.skin)
	# The belt carries the player's multiplayer colour.
	var hue := fposmod(float(player.get_multiplayer_authority()) * PlayerCharacter.HUE_STEP, 1.0)
	colors[Slot.ACCENT] = Color.from_hsv(hue, 0.5, 0.42)
	look["colors"] = colors
	var shown: Array = (species.get("show", []) as Array).duplicate()
	if female:
		shown.erase("Beard")
		shown.erase("BeardLong")
	elif class_id == "monk":
		shown.erase("Hair")
	elif style.has("beard") and shown.has("Hair") and not shown.has("Tusks"):
		if not shown.has("Beard") and not shown.has("BeardLong"):
			shown.append(style.beard)
	shown.append("Body")
	if class_id == "fighter":
		shown.append("Scar")
	for part: String in style.get("wear", []):
		var covered := part in UNDER_ARMOR and not (player.armor_id.is_empty() and player.clothing_id.is_empty()) \
			or part in UNDER_CLOAK and not player.cloak_id.is_empty()
		if not covered:
			shown.append(part)
	look["wear"] = {
		"head": player.head_id, "cloak": player.cloak_id, "armor": player.armor_id,
		"gloves": player.gloves_id, "boots": player.boots_id, "neck": player.necklace_id,
		"ring1": player.ring1_id, "ring2": player.ring2_id,
		"clothing": player.clothing_id, "belt": player.belt_id,
	}
	if player.head_id in [&"helm", &"chain_helm", &"helm_of_comprehending_languages",
			&"leather_cap", &"hat_of_disguise"]:
		shown.erase("Hair")
	var props := {}
	look["props"] = props
	look["show"] = shown
	var main := weapon_model(player.weapon_id)
	if LEFT_HAND.has(main):
		look["left"] = main
		props["Prop.L"] = player.weapon_id
	elif not main.is_empty():
		look["right"] = main
		props["Prop.R"] = player.weapon_id
	if WEAPON_COLORS.has(player.weapon_id):
		look["weapon_color"] = WEAPON_COLORS[player.weapon_id]
	var other := weapon_model(player.off_hand_id)
	if other == "shield":
		look["shield"] = other
		props["Shield.L"] = player.off_hand_id
	elif not other.is_empty() and not look.has("left"):
		look["left"] = other
		props["Prop.L"] = player.off_hand_id
	return look


static func weapon_model(item_id: StringName) -> String:
	var id := String(item_id)
	if id.is_empty() or id == "unarmed":
		return ""
	var exact := preload("res://scripts/visuals/weapons.gd").model_for(id)
	if not exact.is_empty():
		return exact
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
