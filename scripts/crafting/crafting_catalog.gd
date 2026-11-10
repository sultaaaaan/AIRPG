class_name CraftingCatalog
extends RefCounted
## Loads res://data/recipes/recipes.json and exposes recipe dictionaries.
## Recipes are plain data: inputs, optional tool and an output stack.

const PATH := "res://data/recipes/recipes.json"

const REASON_NAMES_RU := {
	&"dead": "персонаж мёртв",
	&"in_combat": "нельзя крафтить в бою",
	&"no_tool": "нужен инструмент",
	&"no_inputs": "не хватает материалов",
	&"no_space": "нет места в рюкзаке",
	&"overweight": "слишком тяжело",
	&"no_output": "рецепт недоступен",
}

static var _cache: Array = []
static var _loaded := false


static func load_all() -> Array:
	if _loaded:
		return _cache
	_loaded = true
	var text := FileAccess.get_file_as_string(PATH)
	if text.is_empty():
		push_error("CraftingCatalog: cannot read %s" % PATH)
		return _cache
	var parsed: Variant = JSON.parse_string(text)
	if not (parsed is Array):
		push_error("CraftingCatalog: %s is not a JSON array" % PATH)
		return _cache
	for entry in parsed:
		if entry is Dictionary and not str(entry.get("id", "")).is_empty():
			_cache.append(entry)
	return _cache


static func find(recipe_id: StringName) -> Dictionary:
	for recipe in load_all():
		if StringName(str(recipe.get("id", ""))) == recipe_id:
			return recipe
	return {}


static func reason_text(reason: StringName) -> String:
	return str(REASON_NAMES_RU.get(reason, "крафт недоступен"))
