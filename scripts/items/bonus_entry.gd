class_name BonusEntry
extends Resource
## One conditional numeric bonus granted by an equipped item.

@export var stat: StringName = &""
@export var value: int = 0
@export var condition: StringName = &"always"
@export var source: StringName = &""
