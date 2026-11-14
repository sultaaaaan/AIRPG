class_name DialogueCatalog
extends RefCounted
## Loads every DialogueDefinition under res://data/dialogues/.

const DIALOGUE_DIR := "res://data/dialogues"

static var _cache: Array[DialogueDefinition] = []
static var _by_id: Dictionary = {}
static var _loaded: bool = false


static func load_all() -> Array[DialogueDefinition]:
	if _loaded:
		return _cache
	_loaded = true
	var dir := DirAccess.open(DIALOGUE_DIR)
	if dir == null:
		push_error("DialogueCatalog: cannot open %s" % DIALOGUE_DIR)
		return _cache
	var files := dir.get_files()
	files.sort()
	for file_name in files:
		if not file_name.ends_with(".tres"):
			continue
		var path := "%s/%s" % [DIALOGUE_DIR, file_name]
		var resource: Resource = load(path)
		if not (resource is DialogueDefinition):
			push_error("DialogueCatalog: %s is not a DialogueDefinition" % path)
			continue
		var dialogue := resource as DialogueDefinition
		if dialogue.id == &"" or _by_id.has(dialogue.id):
			push_error("DialogueCatalog: bad or duplicate id in %s" % path)
			continue
		_by_id[dialogue.id] = dialogue
		_cache.append(dialogue)
	return _cache


static func find(dialogue_id: StringName) -> DialogueDefinition:
	load_all()
	return _by_id.get(dialogue_id, null) as DialogueDefinition


static func clear_cache() -> void:
	_cache.clear()
	_by_id.clear()
	_loaded = false
