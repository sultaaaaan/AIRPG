class_name ContainerProfile
extends Resource
## Optional container behaviour for gear items. The simple prototype model adds
## inventory slots while the container is carried.

@export_range(0, 100, 1) var slots_bonus: int = 0
@export var capacity_lb: float = 0.0


func validate() -> PackedStringArray:
	var problems := PackedStringArray()
	if slots_bonus < 0:
		problems.append("container.slots_bonus cannot be negative")
	if capacity_lb < 0.0:
		problems.append("container.capacity_lb cannot be negative")
	return problems
