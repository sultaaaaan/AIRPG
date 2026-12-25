class_name FxLight
extends OmniLight3D
## Light of an effect in assets/vfx/. The effect's animation drives light_mult.

@export var light_mult: float = 1.0:
	set(value):
		light_mult = value
		light_energy = vfx_light_energy * light_mult

@export var vfx_light_energy: float = 5.0:
	set(value):
		vfx_light_energy = value
		light_energy = vfx_light_energy * light_mult
