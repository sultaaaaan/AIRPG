class_name HintPlate
extends PanelContainer
## Transient controls hint under the top-right menu. Fades after one minute.

@export var lifetime: float = 60.0
@export var fade_duration: float = 0.6


func _ready() -> void:
	await get_tree().create_timer(lifetime).timeout
	if not is_inside_tree():
		return
	var tween := create_tween()
	tween.tween_property(self, "modulate:a", 0.0, fade_duration)
	tween.tween_callback(hide)
