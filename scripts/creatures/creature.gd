class_name Creature
extends CharacterBody3D
## Base class for every combat-capable being in AIRPG.
##
## Owns the shared contract: identity, faction, hit points, armour class,
## saving throws, damage/death, the Turn Undead / Frightened status timers and
## the "nearest hostile" queries used by attacks and abilities.
##
## Subclasses keep their own concerns:
##   PlayerCharacter  -> input, movement, abilities, inventory, networking
##   UndeadSkeleton   -> server AI, steering, respawn
##
## The hierarchy is intentionally shallow. Prefer composition for new behaviour
## (components/child nodes) and only extend Creature for a new *kind of being*.

signal health_changed(current: int, maximum: int)
signal died(creature: Creature)
signal revived(creature: Creature)
signal status_changed
## Visual only: an attack, shot or spell begins. `aim` is the target point, or
## Vector3.INF when there is none. See CreatureVisual.play_action().
signal acted(action_id: StringName, aim: Vector3)

enum Kind {
	HUMANOID,
	UNDEAD,
	BEAST,
	CONSTRUCT,
	MONSTROSITY,
	OTHER,
	ABERRATION,
	CELESTIAL,
	DRAGON,
	ELEMENTAL,
	FEY,
	FIEND,
	GIANT,
	OOZE,
	PLANT,
}

const KIND_KEYS := {
	Kind.HUMANOID: &"humanoid",
	Kind.UNDEAD: &"undead",
	Kind.BEAST: &"beast",
	Kind.CONSTRUCT: &"construct",
	Kind.MONSTROSITY: &"monstrosity",
	Kind.OTHER: &"other",
	Kind.ABERRATION: &"aberration",
	Kind.CELESTIAL: &"celestial",
	Kind.DRAGON: &"dragon",
	Kind.ELEMENTAL: &"elemental",
	Kind.FEY: &"fey",
	Kind.FIEND: &"fiend",
	Kind.GIANT: &"giant",
	Kind.OOZE: &"ooze",
	Kind.PLANT: &"plant",
}

enum Faction {
	PLAYERS,
	MONSTERS,
	NEUTRAL,
}

const FRIGHTENED_ATTACK_PENALTY: int = 2
## Body height of a scale-1 creature in world units.
const BODY_HEIGHT: float = 1.8

@export_group("Identity")
@export var display_name: String = "Существо"
@export var nickname: String = "Существо"
@export var creature_kind: Kind = Kind.HUMANOID
@export var faction: Faction = Faction.NEUTRAL

@export_group("Combat")
@export var max_hp: int = 1
@export var armor_class: int = 10
## Initiative modifier added to the d20 roll at combat start.
@export var initiative_bonus: int = 0
## Character/monster level shown in the overhead vitals line.
@export var level: int = 1
## Movement speed in feet; 1 foot = 0.2 world units in this project.
@export var speed_ft: int = 30
## Saving throw bonuses by ability id, e.g. {"wisdom": 3, "constitution": 1}.
@export var saves: Dictionary = {}
## Whether attacks and abilities may pick this creature as a target.
@export var combat_target: bool = true
## A training target: it can be hit at any time, but never starts, joins or
## prolongs a turn-based fight.
@export var practice_target: bool = false

var current_hp: int = 1
var is_alive: bool = true
var _alive_collision_layer: int = 0

## Turn Undead status (only meaningful for undead creatures).
var turned_time: float = 0.0
var turn_source: Vector3 = Vector3.ZERO
## Frightened status (Abjure Foes and future fear effects).
var frightened_time: float = 0.0
var fright_source: Vector3 = Vector3.ZERO
## Invisibility status. The break flags mirror the source item: a potion ends
## when its drinker attacks or takes damage, while a ring or cloak persists.
var invisible_time: float = 0.0
var invisible_break_on_attack: bool = false
var invisible_break_on_damage: bool = false
## Flight status: gravity is suspended and the player can ascend/descend.
var flying_time: float = 0.0
var fly_speed_ft: int = 0
## Innate fly speed for winged or hovering creatures (griffons, owls, air
## elementals). Unlike `flying_time`, this is a statblock property and does not
## expire; it arrives with the spawn payload on every peer.
var innate_fly_speed_ft: int = 0
## Charmed status. The source is only used server-side for targeting.
var charmed_time: float = 0.0
var charm_source: Creature = null
## Poisoned imposes disadvantage on attack rolls.
var poisoned_time: float = 0.0
## Restrained blocks movement; attackers gain advantage against the target.
var restrained_time: float = 0.0
## Paralyzed and stunned deny actions, bonus actions and movement.
var paralyzed_time: float = 0.0
var stunned_time: float = 0.0
## Temporary hit points absorb damage before HP and expire with their timer.
var temp_hp: int = 0
var temp_hp_time: float = 0.0
## Invulnerability halves all incoming damage; haste doubles speed and adds AC.
var invulnerable_time: float = 0.0
var haste_time: float = 0.0
## Timed Strength override from Potions of Giant Strength.
var strength_override_value: int = 0
var strength_override_time: float = 0.0
## Timed damage resistances and condition immunities from potions/oils.
## Keys are damage types or condition names; values are seconds left.
var timed_resistances: Dictionary = {}
var timed_immunities: Dictionary = {}
## Timed weapon bonus from Oil of Sharpness.
var timed_weapon_attack_bonus: int = 0
var timed_weapon_damage_bonus: int = 0
var timed_weapon_bonus_time: float = 0.0
## Timed jump multiplier from Ring of Jumping.
var jump_multiplier_value: float = 1.0
var jump_boost_time: float = 0.0
## Timed climb speed and water breathing from potions.
var timed_climb_speed_ft: int = 0
var climb_speed_time: float = 0.0
var water_breathing_time: float = 0.0
## Animated Shield and similar timed AC buffs.
var timed_ac_bonus_value: int = 0
var timed_ac_bonus_time: float = 0.0
## Timed transformation state. The profile itself is resolved by id from
## TransformationCatalog on every peer; only id + time travel over the network.
var transform_id: StringName = &""
## Beast id for a full Polymorph; empty for modifier-only transformations.
var transform_beast: StringName = &""
var transform_time: float = 0.0
## Original statblock saved while Polymorph replaces it.
var _transform_snapshot: Dictionary = {}

## Turn-based combat state, driven by CombatManager.
var in_combat: bool = false:
	set(value):
		in_combat = value
		_refresh_health_label()
var is_current_turn: bool = false
var action_available: bool = true
var bonus_available: bool = true
var reaction_available: bool = true
var movement_left: float = 0.0
var turn_start_position: Vector3 = Vector3.ZERO
## Extra movement granted this turn by Dash; clients use it to top up their budget.
var dash_movement: float = 0.0
## Server-only: attacked someone this turn, so this is not running away.
var attacked_this_turn: bool = false
## The creature gave up and is running from the fight. Synced by CombatManager.
var fleeing: bool = false
var selected_action: StringName = &""
## When true, CombatManager does not run this creature's AI turn: the world
## master plays it manually. Server-only state; clients do not need it in M1.
var master_controlled: bool = false
## Server-only: type of the last damage that reached this creature. Used by
## regeneration and by later damage-type rules.
var last_damage_type: StringName = &""
## Explicit enemies created by a PvP attack. Monsters are hostile by faction.
var combat_enemies: Array[Creature] = []
## Untyped to avoid a cyclic class reference with CombatManager.
var combat_manager: Node = null


func _ready() -> void:
	current_hp = max_hp
	_refresh_health_label()
	add_to_group("creatures")
	if combat_target:
		add_to_group("combat_targets")
	if is_undead():
		add_to_group("undead")
	if faction == Faction.PLAYERS:
		add_to_group("players")
	if faction == Faction.MONSTERS:
		add_to_group("monsters")


func _process(delta: float) -> void:
	# In turn-based combat statuses advance once per round instead of per frame.
	if in_combat:
		return
	_tick_statuses(delta)


func _tick_statuses(amount: float) -> void:
	var changed := false
	var transform_expired := false
	if turned_time > 0.0:
		turned_time = maxf(0.0, turned_time - amount)
		changed = true
	if frightened_time > 0.0:
		frightened_time = maxf(0.0, frightened_time - amount)
		changed = true
	if invisible_time > 0.0:
		invisible_time = maxf(0.0, invisible_time - amount)
		changed = true
	if flying_time > 0.0:
		flying_time = maxf(0.0, flying_time - amount)
		changed = true
	if charmed_time > 0.0:
		charmed_time = maxf(0.0, charmed_time - amount)
		changed = true
	if poisoned_time > 0.0:
		poisoned_time = maxf(0.0, poisoned_time - amount)
		changed = true
	if restrained_time > 0.0:
		restrained_time = maxf(0.0, restrained_time - amount)
		changed = true
	if paralyzed_time > 0.0:
		paralyzed_time = maxf(0.0, paralyzed_time - amount)
		changed = true
	if stunned_time > 0.0:
		stunned_time = maxf(0.0, stunned_time - amount)
		changed = true
	if temp_hp_time > 0.0:
		temp_hp_time = maxf(0.0, temp_hp_time - amount)
		if temp_hp_time <= 0.0:
			temp_hp = 0
		changed = true
	if invulnerable_time > 0.0:
		invulnerable_time = maxf(0.0, invulnerable_time - amount)
		changed = true
	if haste_time > 0.0:
		haste_time = maxf(0.0, haste_time - amount)
		changed = true
	if strength_override_time > 0.0:
		strength_override_time = maxf(0.0, strength_override_time - amount)
		if strength_override_time <= 0.0:
			strength_override_value = 0
		changed = true
	for key in timed_resistances.keys():
		timed_resistances[key] = maxf(0.0, float(timed_resistances[key]) - amount)
		if float(timed_resistances[key]) <= 0.0:
			timed_resistances.erase(key)
		changed = true
	for key in timed_immunities.keys():
		timed_immunities[key] = maxf(0.0, float(timed_immunities[key]) - amount)
		if float(timed_immunities[key]) <= 0.0:
			timed_immunities.erase(key)
		changed = true
	if timed_weapon_bonus_time > 0.0:
		timed_weapon_bonus_time = maxf(0.0, timed_weapon_bonus_time - amount)
		if timed_weapon_bonus_time <= 0.0:
			timed_weapon_attack_bonus = 0
			timed_weapon_damage_bonus = 0
		changed = true
	if jump_boost_time > 0.0:
		jump_boost_time = maxf(0.0, jump_boost_time - amount)
		if jump_boost_time <= 0.0:
			jump_multiplier_value = 1.0
		changed = true
	if climb_speed_time > 0.0:
		climb_speed_time = maxf(0.0, climb_speed_time - amount)
		if climb_speed_time <= 0.0:
			timed_climb_speed_ft = 0
		changed = true
	if water_breathing_time > 0.0:
		water_breathing_time = maxf(0.0, water_breathing_time - amount)
		changed = true
	if timed_ac_bonus_time > 0.0:
		timed_ac_bonus_time = maxf(0.0, timed_ac_bonus_time - amount)
		if timed_ac_bonus_time <= 0.0:
			timed_ac_bonus_value = 0
		changed = true
	if transform_time > 0.0:
		transform_time = maxf(0.0, transform_time - amount)
		if transform_time <= 0.0:
			transform_id = &""
			transform_beast = &""
			restore_polymorph(true)
			transform_expired = true
		changed = true
	if changed:
		status_changed.emit()
	if transform_expired:
		_broadcast_status()


## One D&D round is six seconds. CombatManager calls this at round start.
func tick_combat_round() -> void:
	_tick_statuses(6.0)


func broadcast_status() -> void:
	_broadcast_status()


# --- identity ---------------------------------------------------------------

func is_undead() -> bool:
	return creature_kind == Kind.UNDEAD


func kind_key() -> StringName:
	return KIND_KEYS.get(creature_kind, &"other")


func get_display_name() -> String:
	return display_name if not display_name.is_empty() else nickname


func is_hostile_to(other: Creature) -> bool:
	if other == null or other == self:
		return false
	if faction != Faction.NEUTRAL and other.faction != Faction.NEUTRAL and faction != other.faction:
		return true
	return other in combat_enemies or self in other.combat_enemies


## Ring of Mind Shielding / Amulet of Proof; players override from equipment.
func is_divination_blocked() -> bool:
	return false


func add_combat_enemy(other: Creature) -> void:
	if other == null or other == self:
		return
	if other not in combat_enemies:
		combat_enemies.append(other)
	if self not in other.combat_enemies:
		other.combat_enemies.append(self)


func clear_combat_enemies() -> void:
	combat_enemies.clear()


func get_save_bonus(ability: StringName) -> int:
	return int(saves.get(String(ability), 0))


## Overhead hit points: the same short line for every creature.
func vitals_line() -> String:
	var bonus := " (+%d)" % temp_hp if temp_hp > 0 else ""
	return "HP %d/%d%s" % [current_hp, max_hp, bonus]


## Hit points stay hidden until the creature is in a fight.
func shows_vitals() -> bool:
	return is_alive and in_combat and not is_invisible()


func _refresh_health_label() -> void:
	var label := get_node_or_null("HealthLabel") as Label3D
	if label != null:
		label.visible = shows_vitals()


# --- turn-based combat state ------------------------------------------------

func get_combat_manager() -> Node:
	if combat_manager == null or not is_instance_valid(combat_manager):
		combat_manager = get_tree().get_first_node_in_group("combat_manager")
	return combat_manager


## Movement budget for one turn, in world units.
func movement_budget_units() -> float:
	return float(speed_ft) * 0.2


func is_fleeing() -> bool:
	return fleeing


## Dash: one more movement budget for the rest of this turn.
func grant_dash() -> float:
	var extra := 0.0 if is_restrained() else movement_budget_units()
	dash_movement += extra
	movement_left += extra
	return extra


func begin_combat_turn() -> void:
	in_combat = true
	is_current_turn = true
	dash_movement = 0.0
	attacked_this_turn = false
	var incapacitated := is_incapacitated()
	action_available = not incapacitated
	bonus_available = not incapacitated
	reaction_available = not incapacitated
	movement_left = 0.0 if (incapacitated or is_restrained()) else movement_budget_units()
	turn_start_position = global_position


func end_combat_turn() -> void:
	is_current_turn = false
	movement_left = 0.0


func enter_combat() -> void:
	in_combat = true
	is_current_turn = false
	action_available = false
	bonus_available = false
	reaction_available = false
	movement_left = 0.0
	dash_movement = 0.0
	fleeing = false


## Outside combat there is no turn to consume, so reactions are always allowed.
func consume_reaction() -> bool:
	if not in_combat:
		return true
	if not reaction_available:
		return false
	reaction_available = false
	return true


func leave_combat() -> void:
	in_combat = false
	is_current_turn = false
	action_available = true
	bonus_available = true
	movement_left = 0.0
	dash_movement = 0.0
	fleeing = false
	selected_action = &""


func can_move_in_combat() -> bool:
	return not is_restrained() and not is_incapacitated() \
		and (not in_combat or (is_current_turn and movement_left > 0.001))


func spend_action() -> bool:
	if in_combat and not action_available:
		return false
	if in_combat:
		action_available = false
	return true


func spend_bonus() -> bool:
	if in_combat and not bonus_available:
		return false
	if in_combat:
		bonus_available = false
	return true


func spend_movement(distance: float) -> void:
	if not in_combat or distance <= 0.0:
		return
	movement_left = maxf(0.0, movement_left - distance)


# --- targeting --------------------------------------------------------------

func find_nearest_hostile(
	max_distance: float, include_invisible: bool = false
) -> Creature:
	var best: Creature = null
	var best_distance := INF
	for node in get_tree().get_nodes_in_group("creatures"):
		if node == self or not (node is Creature):
			continue
		var other := node as Creature
		if not other.is_alive or (other.is_invisible() and not include_invisible) \
				or is_charmed_by(other) or not is_hostile_to(other):
			continue
		var distance := _flat_distance_to(other.global_position)
		if distance <= max_distance and distance < best_distance:
			best = other
			best_distance = distance
	return best


## Like find_nearest_hostile, but only among creatures still in this fight, so
## nobody keeps chasing someone who already got away.
func find_combat_target(max_distance: float) -> Creature:
	var best: Creature = null
	for other in find_hostiles_in_range(max_distance):
		if other.in_combat and (best == null
				or _flat_distance_to(other.global_position) < _flat_distance_to(best.global_position)):
			best = other
	return best


func find_hostiles_in_range(max_distance: float) -> Array[Creature]:
	var out: Array[Creature] = []
	for node in get_tree().get_nodes_in_group("creatures"):
		if node == self or not (node is Creature):
			continue
		var other := node as Creature
		if not other.is_alive or other.is_invisible() or is_charmed_by(other) \
				or not is_hostile_to(other):
			continue
		if _flat_distance_to(other.global_position) <= max_distance:
			out.append(other)
	return out


func find_undead_in_range(max_distance: float) -> Array[Creature]:
	var out: Array[Creature] = []
	for node in get_tree().get_nodes_in_group("creatures"):
		if node == self or not (node is Creature):
			continue
		var other := node as Creature
		if not other.is_alive or other.is_invisible() or not other.is_undead():
			continue
		if _flat_distance_to(other.global_position) <= max_distance:
			out.append(other)
	return out


## The point other creatures look at, and this one looks from.
func sight_point() -> Vector3:
	return global_position + Vector3(0.0, 1.0, 0.0)


func _flat_distance_to(point: Vector3) -> float:
	return Vector2(global_position.x, global_position.z).distance_to(Vector2(point.x, point.z))


## Straight-line distance for shots: height counts, unlike movement distances.
func shot_distance_to(target: Creature) -> float:
	return global_position.distance_to(target.global_position)


## Melee reach along the ground, plus height: the gap between the head of the
## lower creature and the feet of the upper one must also be within reach. A
## hovering flyer or a hero on a crate can be hit, one on a cliff cannot.
func in_melee_reach(target: Creature, reach: float) -> bool:
	if _flat_distance_to(target.global_position) > reach + 0.2:
		return false
	var lower := self if global_position.y <= target.global_position.y else target
	var gap := absf(global_position.y - target.global_position.y) \
		- BODY_HEIGHT * lower.scale.y
	return gap <= reach


## Farthest distance (world units) at which this creature can attack right now.
func max_attack_range_units() -> float:
	return 2.2


static func units_to_feet(units: float) -> int:
	return roundi(units * 5.0)


## Where this creature comes back after combat. Override in subclasses.
func get_respawn_position() -> Vector3:
	return global_position


# --- damage, death, revival -------------------------------------------------

func set_hp_local(value: int) -> void:
	current_hp = clampi(value, 0, max_hp)
	health_changed.emit(current_hp, max_hp)
	_on_vitals_changed()
	if current_hp == 0:
		_handle_zero_hp()


func heal(amount: int) -> void:
	if amount > 0 and is_alive:
		set_hp_local(current_hp + amount)


## Override when a creature reduces incoming damage (e.g. Rage or item
## resistance). `damage_type` is empty for untyped damage. `ranged` lets
## shields distinguish ranged weapon attacks from melee ones.
func modify_incoming_damage(
	amount: int, _damage_type: StringName = &"", _ranged: bool = false
) -> int:
	return maxi(0, amount)


func armor_class_against(_ranged: bool) -> int:
	return armor_class


## Generic saving throw used by item effects and future spells. PlayerCharacter
## overrides it with equipment bonuses, advantage and Evasion.
func roll_saving_throw(
	ability: StringName, dc: int, rng: RandomNumberGenerator, _is_spell: bool = false
) -> Dictionary:
	var natural := rng.randi_range(1, 20)
	var total := natural + get_save_bonus(ability)
	var success := natural == 20 or (natural != 1 and total >= dc)
	return {
		"natural": natural,
		"total": total,
		"success": success,
		"advantage": false,
		"evaded": false,
		"turned": false,
		"absorbed": false,
	}


## Server -> everyone. Subclasses normally do not override this; use the
## _on_damaged/_on_death hooks instead.
@rpc("any_peer", "call_local", "reliable")
func receive_damage(amount: int) -> void:
	if not _rpc_from_server() or amount <= 0 or not is_alive:
		return
	var remaining := amount
	if temp_hp > 0:
		var absorbed := mini(temp_hp, remaining)
		temp_hp -= absorbed
		remaining -= absorbed
		if absorbed > 0:
			_broadcast_status()
	if remaining <= 0:
		return
	current_hp = maxi(0, current_hp - remaining)
	if invisible_time > 0.0 and invisible_break_on_damage:
		break_invisibility()
	clear_statuses()
	_on_damaged(remaining)
	if is_transformed():
		var profile := TransformationCatalog.find(transform_id)
		if profile != null and profile.end_on_damage:
			clear_transformation()
	health_changed.emit(current_hp, max_hp)
	_on_vitals_changed()
	if current_hp == 0:
		_handle_zero_hp()


## Server -> everyone. Used by healing abilities and Second Wind.
@rpc("any_peer", "call_local", "reliable")
func receive_heal(amount: int) -> void:
	if not _rpc_from_server() or amount <= 0 or not is_alive:
		return
	heal(amount)


## Called when HP reaches zero. Monsters die immediately; PlayerCharacter
## overrides this to enter the dying state and roll death saving throws.
func _handle_zero_hp() -> void:
	_kill()


func _kill() -> void:
	if not is_alive:
		return
	is_alive = false
	_refresh_body_collision()
	clear_statuses()
	clear_invisibility()
	clear_flight()
	clear_poisoned()
	clear_restrained()
	clear_paralyzed()
	clear_stunned()
	clear_temp_hp()
	clear_invulnerability()
	clear_haste()
	clear_strength_override()
	clear_timed_buffs()
	clear_transformation(false)
	_on_alive_changed(false)
	died.emit(self)
	_broadcast_alive()
	if _is_server_context():
		_on_death()


func revive_at(position: Vector3, hp: int) -> void:
	global_position = position
	current_hp = clampi(hp, 1, max_hp)
	is_alive = true
	_refresh_body_collision()
	clear_statuses()
	clear_invisibility()
	clear_flight()
	clear_poisoned()
	clear_restrained()
	clear_paralyzed()
	clear_stunned()
	clear_temp_hp()
	clear_invulnerability()
	clear_haste()
	clear_strength_override()
	clear_timed_buffs()
	_on_alive_changed(true)
	health_changed.emit(current_hp, max_hp)
	_on_vitals_changed()
	revived.emit(self)
	_broadcast_alive()
	if _is_server_context():
		_on_revived()


## A dead body is hidden, so it must not block movement or mouse targeting. The
## mask stays: the body still stands on the floor and can be revived there.
func _refresh_body_collision() -> void:
	if not is_alive:
		if collision_layer != 0:
			_alive_collision_layer = collision_layer
		collision_layer = 0
	elif _alive_collision_layer != 0:
		collision_layer = _alive_collision_layer


func _broadcast_alive() -> void:
	if not _is_server_context():
		return
	var peer := multiplayer
	if peer == null or not peer.has_multiplayer_peer() or peer.get_peers().is_empty():
		return
	_alive_sync.rpc(is_alive)


## `any_peer` because a client owns its hero's node: an "authority" RPC sent by
## the server on that node would be rejected. The sender is checked instead.
@rpc("any_peer", "call_local", "reliable")
func _alive_sync(alive: bool) -> void:
	if _is_server_context() or not _rpc_from_server() or is_alive == alive:
		return
	is_alive = alive
	_refresh_body_collision()
	if is_alive and current_hp <= 0:
		current_hp = 1
	_on_alive_changed(alive)
	_on_vitals_changed()


# --- visuals ----------------------------------------------------------------

## Server -> everyone: play the animation of an action. Creatures owned by the
## server only; PlayerCharacter reports through its own play_* calls.
func show_action(action_id: StringName, aim: Vector3) -> void:
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		_show_action.rpc(action_id, aim)
	else:
		_show_action(action_id, aim)


@rpc("authority", "call_local", "unreliable")
func _show_action(action_id: StringName, aim: Vector3) -> void:
	acted.emit(action_id, aim)


## Server: shows a spell aimed at a creature. Returns the seconds until its
## projectile lands, or zero when the effect appears at once.
func launch_spell_fx(
	fx_id: StringName, damage_type: StringName, target: Creature,
	hit: bool = true, count: int = 1, delay: float = 0.0
) -> float:
	if not FxCatalog.has_shot(fx_id):
		show_fx(fx_id, damage_type, ArrowProjectile.chest_of(self),
			ArrowProjectile.chest_of(target), 0.0, not hit)
		return 0.0
	var shot := ArrowProjectile.plan(self, target, hit)
	var from: Vector3 = shot["from"]
	var impact := FxCatalog.shot_seconds(
		fx_id, from.distance_to(ArrowProjectile.chest_of(target))
	)
	# A miss flies on past the target, so its whole flight is longer.
	var flight := impact * float(shot["seconds"]) / float(shot["impact"])
	show_fx(fx_id, damage_type, from, shot["to"], flight, not hit, count, delay)
	return delay + impact + FxCatalog.VOLLEY_GAP * maxi(0, count - 1)


## Server -> everyone: an effect of assets/vfx between two points.
func show_fx(
	fx_id: StringName, damage_type: StringName, from: Vector3, to: Vector3,
	seconds: float = 0.0, missed: bool = false, count: int = 1, delay: float = 0.0
) -> void:
	if FxCatalog.recipe_id(fx_id) == &"":
		return
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		_show_fx.rpc(fx_id, damage_type, from, to, seconds, missed, count, delay)
	else:
		_show_fx(fx_id, damage_type, from, to, seconds, missed, count, delay)


@rpc("any_peer", "call_local", "reliable")
func _show_fx(
	fx_id: StringName, damage_type: StringName, from: Vector3, to: Vector3,
	seconds: float, missed: bool, count: int, delay: float
) -> void:
	if not _rpc_from_server():
		return
	FxCatalog.play(
		get_tree().current_scene, fx_id, damage_type, from, to,
		seconds, missed, count, delay
	)


## Server -> everyone: an effect that stays with this creature.
func show_fx_here(fx_id: StringName, damage_type: StringName = &"") -> void:
	if FxCatalog.recipe_id(fx_id) == &"":
		return
	if multiplayer.has_multiplayer_peer() and not multiplayer.get_peers().is_empty():
		_show_fx_here.rpc(fx_id, damage_type)
	else:
		_show_fx_here(fx_id, damage_type)


@rpc("any_peer", "call_local", "reliable")
func _show_fx_here(fx_id: StringName, damage_type: StringName) -> void:
	if not _rpc_from_server():
		return
	var chest := ArrowProjectile.chest_of(self)
	FxCatalog.play(
		get_tree().current_scene, fx_id, damage_type, chest, chest,
		0.0, false, 1, 0.0, self
	)


# --- statuses ---------------------------------------------------------------

## Turn Undead. Only undead creatures are affected.
func apply_turned(duration: float, source_position: Vector3 = Vector3.ZERO) -> void:
	if not _is_server_context() or not is_alive or duration <= 0.0 or not is_undead():
		return
	if has_status_immunity(&"turned"):
		return
	turned_time = maxf(turned_time, duration)
	turn_source = source_position
	_on_status_applied(true)
	_broadcast_status()


## Abjure Foes and future fear effects.
func apply_frightened(duration: float, source_position: Vector3 = Vector3.ZERO) -> void:
	if not _is_server_context() or not is_alive or duration <= 0.0:
		return
	if has_status_immunity(&"frightened"):
		return
	frightened_time = maxf(frightened_time, duration)
	fright_source = source_position
	_on_status_applied(false)
	_broadcast_status()


## Ring/Cloak/Potion of Invisibility. `break_on_attack` and `break_on_damage`
## describe the source: a potion ends on either, a worn item only on removal.
func apply_invisible(
	duration: float,
	break_on_attack: bool = false,
	break_on_damage: bool = false
) -> void:
	if not _is_server_context() or not is_alive or duration <= 0.0:
		return
	invisible_time = maxf(invisible_time, duration)
	invisible_break_on_attack = break_on_attack
	invisible_break_on_damage = break_on_damage
	status_changed.emit()
	_broadcast_status()


func break_invisibility() -> void:
	if invisible_time <= 0.0:
		return
	invisible_time = 0.0
	invisible_break_on_attack = false
	invisible_break_on_damage = false
	status_changed.emit()
	_broadcast_status()


func clear_invisibility() -> void:
	if invisible_time <= 0.0:
		return
	invisible_time = 0.0
	invisible_break_on_attack = false
	invisible_break_on_damage = false
	status_changed.emit()


## Potion of Flying, Winged Boots, Wings of Flying and Broom of Flying.
func apply_flight(duration: float, speed_ft: int = 0) -> void:
	if not _is_server_context() or not is_alive or duration <= 0.0:
		return
	flying_time = maxf(flying_time, duration)
	fly_speed_ft = maxi(0, speed_ft)
	status_changed.emit()
	_broadcast_status()


func clear_flight() -> void:
	if flying_time <= 0.0:
		return
	flying_time = 0.0
	fly_speed_ft = 0
	status_changed.emit()


## Charm effects: the target will not choose the charmer as a hostile target.
func apply_charmed(duration: float, source: Creature) -> void:
	if not _is_server_context() or not is_alive or duration <= 0.0 or source == null:
		return
	if has_status_immunity(&"charmed"):
		return
	charmed_time = maxf(charmed_time, duration)
	charm_source = source
	status_changed.emit()
	_broadcast_status()


func is_turned() -> bool:
	return turned_time > 0.0


func is_frightened() -> bool:
	return frightened_time > 0.0


func is_invisible() -> bool:
	return invisible_time > 0.0


func is_flying() -> bool:
	return flying_time > 0.0


## True for both timed flight (spells, potions) and innate flight.
func has_flight() -> bool:
	return is_flying() or innate_fly_speed_ft > 0


## Best fly speed the creature currently has; 0 when it cannot fly.
func flight_speed_ft() -> int:
	if is_flying():
		return fly_speed_ft if fly_speed_ft > 0 else speed_ft
	return innate_fly_speed_ft


func is_transformed() -> bool:
	return transform_id != &"" and transform_time > 0.0


func polymorph_beast() -> BeastProfile:
	if not is_transformed() or transform_beast == &"":
		return null
	return BeastCatalog.find(transform_beast)


func is_charmed() -> bool:
	return charmed_time > 0.0


func is_charmed_by(source: Creature) -> bool:
	return charmed_time > 0.0 \
		and charm_source == source \
		and is_instance_valid(charm_source) \
		and charm_source.is_alive


## Poisoned: disadvantage on attack rolls.
func apply_poisoned(duration: float) -> void:
	if not _is_server_context() or not is_alive or duration <= 0.0:
		return
	if has_status_immunity(&"poisoned"):
		return
	poisoned_time = maxf(poisoned_time, duration)
	status_changed.emit()
	_broadcast_status()


func clear_poisoned() -> void:
	if poisoned_time <= 0.0:
		return
	poisoned_time = 0.0
	status_changed.emit()


## Restrained: speed 0; attacks against the creature have advantage.
func apply_restrained(duration: float) -> void:
	if not _is_server_context() or not is_alive or duration <= 0.0:
		return
	if has_status_immunity(&"restrained"):
		return
	restrained_time = maxf(restrained_time, duration)
	status_changed.emit()
	_broadcast_status()


func clear_restrained() -> void:
	if restrained_time <= 0.0:
		return
	restrained_time = 0.0
	status_changed.emit()


func is_poisoned() -> bool:
	return poisoned_time > 0.0


func is_restrained() -> bool:
	return restrained_time > 0.0


func apply_paralyzed(duration: float) -> void:
	if not _is_server_context() or not is_alive or duration <= 0.0:
		return
	if has_status_immunity(&"paralyzed"):
		return
	paralyzed_time = maxf(paralyzed_time, duration)
	status_changed.emit()
	_broadcast_status()


func clear_paralyzed() -> void:
	if paralyzed_time <= 0.0:
		return
	paralyzed_time = 0.0
	status_changed.emit()


func apply_stunned(duration: float) -> void:
	if not _is_server_context() or not is_alive or duration <= 0.0:
		return
	if has_status_immunity(&"stunned"):
		return
	stunned_time = maxf(stunned_time, duration)
	status_changed.emit()
	_broadcast_status()


func clear_stunned() -> void:
	if stunned_time <= 0.0:
		return
	stunned_time = 0.0
	status_changed.emit()


func is_paralyzed() -> bool:
	return paralyzed_time > 0.0


func is_stunned() -> bool:
	return stunned_time > 0.0


func is_incapacitated() -> bool:
	return is_paralyzed() or is_stunned()


func apply_temp_hp(amount: int, duration: float) -> void:
	if not _is_server_context() or not is_alive or amount <= 0 or duration <= 0.0:
		return
	temp_hp = maxi(temp_hp, amount)
	temp_hp_time = maxf(temp_hp_time, duration)
	status_changed.emit()
	_broadcast_status()


func clear_temp_hp() -> void:
	if temp_hp <= 0 and temp_hp_time <= 0.0:
		return
	temp_hp = 0
	temp_hp_time = 0.0
	status_changed.emit()


func is_invulnerable() -> bool:
	return invulnerable_time > 0.0


func apply_invulnerability(duration: float) -> void:
	if not _is_server_context() or not is_alive or duration <= 0.0:
		return
	invulnerable_time = maxf(invulnerable_time, duration)
	status_changed.emit()
	_broadcast_status()


func clear_invulnerability() -> void:
	if invulnerable_time <= 0.0:
		return
	invulnerable_time = 0.0
	status_changed.emit()


func is_hasted() -> bool:
	return haste_time > 0.0


func apply_haste(duration: float) -> void:
	if not _is_server_context() or not is_alive or duration <= 0.0:
		return
	haste_time = maxf(haste_time, duration)
	status_changed.emit()
	_broadcast_status()


func clear_haste() -> void:
	if haste_time <= 0.0:
		return
	haste_time = 0.0
	status_changed.emit()


func strength_override() -> int:
	return strength_override_value if strength_override_time > 0.0 else 0


func apply_strength_override(value: int, duration: float) -> void:
	if not _is_server_context() or not is_alive or value <= 0 or duration <= 0.0:
		return
	strength_override_value = maxi(strength_override_value, value)
	strength_override_time = maxf(strength_override_time, duration)
	status_changed.emit()
	_broadcast_status()


func clear_strength_override() -> void:
	if strength_override_time <= 0.0:
		return
	strength_override_time = 0.0
	strength_override_value = 0
	status_changed.emit()


## Potion of Resistance. Multiple types can run at once; the longest timer wins.
func apply_resistance(damage_type: StringName, duration: float) -> void:
	if not _is_server_context() or not is_alive or damage_type == &"" or duration <= 0.0:
		return
	timed_resistances[damage_type] = maxf(
		float(timed_resistances.get(damage_type, 0.0)),
		duration
	)
	status_changed.emit()
	_broadcast_status()


func has_timed_resistance(damage_type: StringName) -> bool:
	return float(timed_resistances.get(damage_type, 0.0)) > 0.0


func clear_timed_resistances() -> void:
	if timed_resistances.is_empty():
		return
	timed_resistances.clear()
	status_changed.emit()


## Oil of Slipperiness-style protection. Only conditions that use
## `has_status_immunity` are covered.
func apply_status_immunity(condition: StringName, duration: float) -> void:
	if not _is_server_context() or not is_alive or condition == &"" or duration <= 0.0:
		return
	timed_immunities[condition] = maxf(
		float(timed_immunities.get(condition, 0.0)),
		duration
	)
	# Gaining immunity immediately ends a matching condition already in effect.
	match condition:
		&"restrained":
			clear_restrained()
		&"paralyzed":
			clear_paralyzed()
		&"poisoned":
			clear_poisoned()
		&"stunned":
			clear_stunned()
	status_changed.emit()
	_broadcast_status()


func has_timed_status_immunity(condition: StringName) -> bool:
	return float(timed_immunities.get(condition, 0.0)) > 0.0


func clear_timed_immunities() -> void:
	if timed_immunities.is_empty():
		return
	timed_immunities.clear()
	status_changed.emit()


## Oil of Sharpness. Stacks with the item's own magic bonuses by design.
func apply_weapon_bonus(attack: int, damage: int, duration: float) -> void:
	if not _is_server_context() or not is_alive or duration <= 0.0:
		return
	if attack <= 0 and damage <= 0:
		return
	timed_weapon_attack_bonus = maxi(timed_weapon_attack_bonus, attack)
	timed_weapon_damage_bonus = maxi(timed_weapon_damage_bonus, damage)
	timed_weapon_bonus_time = maxf(timed_weapon_bonus_time, duration)
	status_changed.emit()
	_broadcast_status()


func weapon_attack_bonus() -> int:
	return timed_weapon_attack_bonus if timed_weapon_bonus_time > 0.0 else 0


func weapon_damage_bonus() -> int:
	return timed_weapon_damage_bonus if timed_weapon_bonus_time > 0.0 else 0


func clear_weapon_bonus() -> void:
	if timed_weapon_bonus_time <= 0.0 \
			and timed_weapon_attack_bonus == 0 \
			and timed_weapon_damage_bonus == 0:
		return
	timed_weapon_attack_bonus = 0
	timed_weapon_damage_bonus = 0
	timed_weapon_bonus_time = 0.0
	status_changed.emit()


func apply_jump_boost(multiplier: float, duration: float) -> void:
	if not _is_server_context() or not is_alive or multiplier <= 1.0 or duration <= 0.0:
		return
	jump_multiplier_value = maxf(jump_multiplier_value, multiplier)
	jump_boost_time = maxf(jump_boost_time, duration)
	status_changed.emit()
	_broadcast_status()


func jump_multiplier() -> float:
	return jump_multiplier_value if jump_boost_time > 0.0 else 1.0


func clear_jump_boost() -> void:
	if jump_boost_time <= 0.0:
		return
	jump_boost_time = 0.0
	jump_multiplier_value = 1.0
	status_changed.emit()


func apply_climb_speed(speed_ft: int, duration: float) -> void:
	if not _is_server_context() or not is_alive or speed_ft <= 0 or duration <= 0.0:
		return
	timed_climb_speed_ft = maxi(timed_climb_speed_ft, speed_ft)
	climb_speed_time = maxf(climb_speed_time, duration)
	status_changed.emit()
	_broadcast_status()


func climb_speed_boost() -> int:
	return timed_climb_speed_ft if climb_speed_time > 0.0 else 0


func clear_climb_speed() -> void:
	if climb_speed_time <= 0.0:
		return
	timed_climb_speed_ft = 0
	climb_speed_time = 0.0
	status_changed.emit()


func apply_water_breathing(duration: float) -> void:
	if not _is_server_context() or not is_alive or duration <= 0.0:
		return
	water_breathing_time = maxf(water_breathing_time, duration)
	status_changed.emit()
	_broadcast_status()


func has_timed_water_breathing() -> bool:
	return water_breathing_time > 0.0


func clear_water_breathing() -> void:
	if water_breathing_time <= 0.0:
		return
	water_breathing_time = 0.0
	status_changed.emit()


func apply_timed_ac_bonus(value: int, duration: float) -> void:
	if not _is_server_context() or not is_alive or value <= 0 or duration <= 0.0:
		return
	timed_ac_bonus_value = maxi(timed_ac_bonus_value, value)
	timed_ac_bonus_time = maxf(timed_ac_bonus_time, duration)
	status_changed.emit()
	_broadcast_status()


func timed_ac_bonus() -> int:
	return timed_ac_bonus_value if timed_ac_bonus_time > 0.0 else 0


func clear_timed_ac_bonus() -> void:
	if timed_ac_bonus_time <= 0.0 and timed_ac_bonus_value == 0:
		return
	timed_ac_bonus_time = 0.0
	timed_ac_bonus_value = 0
	status_changed.emit()


func clear_timed_buffs() -> void:
	clear_timed_resistances()
	clear_timed_immunities()
	clear_weapon_bonus()
	clear_jump_boost()
	clear_climb_speed()
	clear_water_breathing()
	clear_timed_ac_bonus()


func clear_transformation(restore_hp: bool = true) -> void:
	if transform_id == &"" and transform_time <= 0.0 and _transform_snapshot.is_empty():
		return
	restore_polymorph(restore_hp)
	transform_id = &""
	transform_beast = &""
	transform_time = 0.0
	status_changed.emit()


## Replaces the base statblock with a beast's. The original values are kept
## locally on every peer and restored by `restore_polymorph()`.
func begin_polymorph(beast: BeastProfile) -> void:
	if beast == null:
		return
	if not _transform_snapshot.is_empty():
		restore_polymorph(true)
	_transform_snapshot = {
		"max_hp": max_hp,
		"current_hp": current_hp,
		"armor_class": armor_class,
		"speed_ft": speed_ft,
		"initiative_bonus": initiative_bonus,
		"level": level,
		"creature_kind": creature_kind,
	}
	max_hp = beast.max_hp
	current_hp = beast.max_hp
	armor_class = beast.armor_class
	speed_ft = beast.speed_ft
	initiative_bonus = beast.initiative_bonus
	level = beast.level
	creature_kind = beast.creature_kind
	health_changed.emit(current_hp, max_hp)
	_on_vitals_changed()


## Restores the original statblock. `restore_hp` is false on death so the
## creature stays at 0 HP with its normal maximum.
func restore_polymorph(restore_hp: bool = true) -> void:
	if _transform_snapshot.is_empty():
		return
	max_hp = maxi(1, int(_transform_snapshot.get("max_hp", max_hp)))
	var hp := int(_transform_snapshot.get("current_hp", current_hp)) if restore_hp else current_hp
	current_hp = clampi(hp, 0, max_hp)
	armor_class = int(_transform_snapshot.get("armor_class", armor_class))
	speed_ft = int(_transform_snapshot.get("speed_ft", speed_ft))
	initiative_bonus = int(_transform_snapshot.get("initiative_bonus", initiative_bonus))
	level = maxi(1, int(_transform_snapshot.get("level", level)))
	creature_kind = int(_transform_snapshot.get("creature_kind", creature_kind))
	_transform_snapshot.clear()
	health_changed.emit(current_hp, max_hp)
	_on_vitals_changed()


func clear_statuses() -> void:
	if turned_time <= 0.0 and frightened_time <= 0.0 and charmed_time <= 0.0:
		return
	turned_time = 0.0
	frightened_time = 0.0
	charmed_time = 0.0
	turn_source = Vector3.ZERO
	fright_source = Vector3.ZERO
	charm_source = null
	status_changed.emit()


func _broadcast_status() -> void:
	if not _is_server_context():
		return
	var peer := multiplayer
	if peer == null or not peer.has_multiplayer_peer() or peer.get_peers().is_empty():
		return
	_status_sync.rpc({
		"turned": turned_time,
		"turn_source": turn_source,
		"frightened": frightened_time,
		"fright_source": fright_source,
		"invisible": invisible_time,
		"invisible_break_on_attack": invisible_break_on_attack,
		"invisible_break_on_damage": invisible_break_on_damage,
		"flying": flying_time,
		"fly_speed_ft": fly_speed_ft,
		"charmed": charmed_time,
		"poisoned": poisoned_time,
		"restrained": restrained_time,
		"paralyzed": paralyzed_time,
		"stunned": stunned_time,
		"temp_hp": temp_hp,
		"temp_hp_time": temp_hp_time,
		"invulnerable": invulnerable_time,
		"haste": haste_time,
		"strength_override": strength_override_value,
		"strength_override_time": strength_override_time,
		"resistances": timed_resistances.duplicate(),
		"immunities": timed_immunities.duplicate(),
		"weapon_bonus_attack": timed_weapon_attack_bonus,
		"weapon_bonus_damage": timed_weapon_damage_bonus,
		"weapon_bonus_time": timed_weapon_bonus_time,
		"jump_multiplier": jump_multiplier_value,
		"jump_boost_time": jump_boost_time,
		"climb_speed_ft": timed_climb_speed_ft,
		"climb_speed_time": climb_speed_time,
		"water_breathing_time": water_breathing_time,
		"timed_ac_bonus": timed_ac_bonus_value,
		"timed_ac_bonus_time": timed_ac_bonus_time,
		"transform_id": transform_id,
		"transform_beast": transform_beast,
		"transform_time": transform_time,
	})


@rpc("any_peer", "call_local", "reliable")
func _status_sync(state: Dictionary) -> void:
	if _is_server_context() or not _rpc_from_server():
		return
	turned_time = maxf(0.0, float(state.get("turned", 0.0)))
	turn_source = state.get("turn_source", Vector3.ZERO)
	frightened_time = maxf(0.0, float(state.get("frightened", 0.0)))
	fright_source = state.get("fright_source", Vector3.ZERO)
	invisible_time = maxf(0.0, float(state.get("invisible", 0.0)))
	invisible_break_on_attack = bool(state.get("invisible_break_on_attack", false))
	invisible_break_on_damage = bool(state.get("invisible_break_on_damage", false))
	flying_time = maxf(0.0, float(state.get("flying", 0.0)))
	fly_speed_ft = int(state.get("fly_speed_ft", 0))
	charmed_time = maxf(0.0, float(state.get("charmed", 0.0)))
	poisoned_time = maxf(0.0, float(state.get("poisoned", 0.0)))
	restrained_time = maxf(0.0, float(state.get("restrained", 0.0)))
	paralyzed_time = maxf(0.0, float(state.get("paralyzed", 0.0)))
	stunned_time = maxf(0.0, float(state.get("stunned", 0.0)))
	temp_hp = int(state.get("temp_hp", 0))
	temp_hp_time = maxf(0.0, float(state.get("temp_hp_time", 0.0)))
	invulnerable_time = maxf(0.0, float(state.get("invulnerable", 0.0)))
	haste_time = maxf(0.0, float(state.get("haste", 0.0)))
	strength_override_value = int(state.get("strength_override", 0))
	strength_override_time = maxf(0.0, float(state.get("strength_override_time", 0.0)))
	timed_resistances.clear()
	var raw_resistances: Variant = state.get("resistances", {})
	if raw_resistances is Dictionary:
		for key in raw_resistances:
			timed_resistances[StringName(str(key))] = maxf(
				0.0, float(raw_resistances[key])
			)
	timed_immunities.clear()
	var raw_immunities: Variant = state.get("immunities", {})
	if raw_immunities is Dictionary:
		for key in raw_immunities:
			timed_immunities[StringName(str(key))] = maxf(
				0.0, float(raw_immunities[key])
			)
	timed_weapon_attack_bonus = int(state.get("weapon_bonus_attack", 0))
	timed_weapon_damage_bonus = int(state.get("weapon_bonus_damage", 0))
	timed_weapon_bonus_time = maxf(0.0, float(state.get("weapon_bonus_time", 0.0)))
	jump_multiplier_value = maxf(1.0, float(state.get("jump_multiplier", 1.0)))
	jump_boost_time = maxf(0.0, float(state.get("jump_boost_time", 0.0)))
	timed_climb_speed_ft = maxi(0, int(state.get("climb_speed_ft", 0)))
	climb_speed_time = maxf(0.0, float(state.get("climb_speed_time", 0.0)))
	water_breathing_time = maxf(0.0, float(state.get("water_breathing_time", 0.0)))
	timed_ac_bonus_value = maxi(0, int(state.get("timed_ac_bonus", 0)))
	timed_ac_bonus_time = maxf(0.0, float(state.get("timed_ac_bonus_time", 0.0)))
	var previous_id := transform_id
	var previous_beast := transform_beast
	transform_id = StringName(str(state.get("transform_id", "")))
	transform_beast = StringName(str(state.get("transform_beast", "")))
	transform_time = maxf(0.0, float(state.get("transform_time", 0.0)))
	_sync_transformation(previous_id, previous_beast)
	status_changed.emit()


## Clients mirror the server's polymorph statblock. Only a change of id/beast
## touches game statistics; ordinary timer refreshes do not.
func _sync_transformation(previous_id: StringName, previous_beast: StringName) -> void:
	var changed := previous_id != transform_id or previous_beast != transform_beast
	if not changed:
		return
	if previous_id != &"":
		restore_polymorph(true)
	if transform_id != &"":
		var profile := TransformationCatalog.find(transform_id)
		if profile != null and profile.polymorph:
			var beast := BeastCatalog.find(transform_beast)
			if beast != null:
				begin_polymorph(beast)


# --- networking helpers -----------------------------------------------------

## True on the real server, and also in a standalone run with no ENet peer.
func _is_server_context() -> bool:
	var peer := multiplayer
	if peer == null or not peer.has_multiplayer_peer():
		return true
	return peer.is_server()


## True when the RPC came from the server (or was called locally on the host).
func _rpc_from_server() -> bool:
	var peer := multiplayer
	if peer == null or not peer.has_multiplayer_peer():
		return true
	var sender := peer.get_remote_sender_id()
	if peer.is_server():
		return sender == 0 or sender == peer.get_unique_id()
	return sender == 1


## Server-side hook for combat messages to this creature's owner.
func notify_combat(_text: String, _hit: bool) -> void:
	pass


## Server-only AI turn hook. Player-controlled creatures do nothing here.
func take_combat_turn(_combat: Node) -> void:
	await get_tree().process_frame


## Server-only: a master-played attack for a possessed creature. Creatures with
## a real attack override this and return true once the action was spent.
func master_attack(_target: Creature) -> bool:
	return false


## Server-only: instant move used by the world master. Subclasses that stream
## their position override this to broadcast the new point to clients.
func master_teleport(position: Vector3) -> void:
	global_position = position
	velocity = Vector3.ZERO


## Server-only: forced horizontal movement used by Telekinesis and similar
## effects. `move_and_collide` stops at walls; the return value is the distance
## actually covered in world units. Subclasses that stream their position
## override this to broadcast the move to clients.
func force_move(direction: Vector3, distance_units: float) -> float:
	var horizontal := Vector3(direction.x, 0.0, direction.z)
	if horizontal.length_squared() < 0.0001 or distance_units <= 0.0:
		return 0.0
	var start := global_position
	move_and_collide(horizontal.normalized() * distance_units)
	return Vector2(
		global_position.x - start.x,
		global_position.z - start.z
	).length()


## Server-only: records the damage type for regeneration and future rules.
func note_damage_type(damage_type: StringName) -> void:
	if _is_server_context():
		last_damage_type = damage_type


# --- subclass hooks ---------------------------------------------------------

## Called after HP changed, on every peer. Refresh labels/bars here.
func _on_vitals_changed() -> void:
	pass


## Called on every peer when the creature dies or is revived.
func _on_alive_changed(_alive: bool) -> void:
	pass


## Called after a status is applied on the server.
func _on_status_applied(_turned: bool) -> void:
	status_changed.emit()


## Passive equipment hooks. PlayerCharacter overrides these from EquipmentState.
func has_status_immunity(condition: StringName) -> bool:
	return has_timed_status_immunity(condition)


## Adamantine armor and similar effects.
func is_crit_immune() -> bool:
	return false


func has_attacker_disadvantage() -> bool:
	return false


func has_initiative_advantage() -> bool:
	return false


## Server-only: schedule respawn / clean up AI here.
func _on_death() -> void:
	pass


## Server-only: restore resources on revival here.
func _on_revived() -> void:
	pass


## Server-only: hook after damage was applied (before death is resolved).
func _on_damaged(_amount: int) -> void:
	pass
