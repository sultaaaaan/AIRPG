class_name AbilityCatalog
extends RefCounted
## Loads every AbilityData under res://data/abilities/.
##
## Abilities are bound to a class and a character level. The same catalog is
## used by the client (to build the HUD) and by the server (to validate an
## activation request), so both sides always agree on what is granted.

const ABILITY_DIR := "res://data/abilities"

static var _cache: Array[AbilityData] = []


## All abilities, sorted by order then id. Cached after the first call.
static func load_all() -> Array[AbilityData]:
	if not _cache.is_empty():
		return _cache

	var dir := DirAccess.open(ABILITY_DIR)
	if dir == null:
		push_error("AbilityCatalog: cannot open %s" % ABILITY_DIR)
		return _cache

	var files := dir.get_files()
	files.sort()
	for file_name in files:
		if not file_name.ends_with(".tres"):
			continue
		var resource: Resource = load("%s/%s" % [ABILITY_DIR, file_name])
		if resource is AbilityData:
			_cache.append(resource)
		else:
			push_error("AbilityCatalog: %s is not an AbilityData" % file_name)
	_cache.sort_custom(_sort_before)
	return _cache


static func _sort_before(a: AbilityData, b: AbilityData) -> bool:
	if a.order != b.order:
		return a.order < b.order
	return String(a.id) < String(b.id)


## Fetch one ability by id, or null when unknown.
static func find(ability_id: StringName) -> AbilityData:
	for ability in load_all():
		if ability.id == ability_id:
			return ability
	return null


## Abilities granted to a validated character payload, in bar order.
static func for_character(character: Dictionary) -> Array[AbilityData]:
	var out: Array[AbilityData] = []
	if character.is_empty():
		return out

	var derived: Variant = character.get("derived", {})
	var derived_class := ""
	if derived is Dictionary:
		derived_class = str(derived.get("class_id", ""))
	var class_id := StringName(str(character.get("class", derived_class)))
	var level := maxi(1, int(character.get("level", 1)))

	for ability in load_all():
		if ability.class_id == class_id and ability.min_level <= level:
			out.append(ability)

	# Spells ride the same runtime as class features: AbilityComponent already
	# owns slots, action economy and the network state. Class features keep
	# their original order; spells are appended after them.
	var known := {}
	for ability in out:
		known[ability.id] = true
	for spell in SpellCatalog.for_character(character):
		if known.has(spell.id):
			continue
		var adapted := SpellAdapter.to_ability(spell, class_id)
		if adapted != null:
			out.append(adapted)
			known[adapted.id] = true
	out.sort_custom(_sort_before)
	return out


## Drop the cache, e.g. after regenerating the .tres files in the editor.
static func clear_cache() -> void:
	_cache.clear()
