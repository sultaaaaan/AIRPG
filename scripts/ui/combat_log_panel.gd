class_name CombatLogPanel
extends PanelContainer
## Scrollable combat log pinned to the top-left quarter of the screen.

const MAX_ENTRIES: int = 200

@onready var log: RichTextLabel = $Margin/VBox/Log

var _entries: int = 0


func _ready() -> void:
	log.bbcode_enabled = true
	log.scroll_following = true
	log.scroll_active = true


func add_message(text: String, positive: bool) -> void:
	if text.strip_edges().is_empty():
		return
	var color := "#8ef0a8" if positive else "#f2b07a"
	log.append_text("[color=%s]%s[/color]\n" % [color, text])
	_entries += 1
	if _entries > MAX_ENTRIES:
		# RichTextLabel has no cheap remove-first-line API; trimming by rebuilding
		# is fine for a 200-line buffer and only happens once per entry.
		var raw := log.get_parsed_text()
		var lines := raw.split("\n")
		var keep := PackedStringArray()
		for index in range(maxi(0, lines.size() - MAX_ENTRIES), lines.size()):
			keep.append(lines[index])
		log.clear()
		log.append_text("\n".join(keep))
		_entries = MAX_ENTRIES


func clear() -> void:
	log.clear()
	_entries = 0
