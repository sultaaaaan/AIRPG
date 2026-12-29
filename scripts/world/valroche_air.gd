extends Node3D
## What moves in the air of Valroche: fire, smoke and sparks, volumetric fog, spray and small creatures.
## Both the town by itself and the game map own one. Every part draws only what is near the eye.
## A part: `city` and `air` are set, then build() is called once, tick(delta) every frame.
const PARTS := ["fire","smoke","fog","life"]
var city: Node3D
var env: Environment
## Hour of the town 0..24, how dark it is 0..1 and from where the town is seen.
var hour := 11.0
var dark := 0.0
var eye := Vector3.ZERO
## Steady wind over the bay, metres per second.
const WIND := Vector3(.55,0,-.2)
var parts := {}

func build() -> void:
	for key: String in PARTS:
		var path := "res://scripts/world/valroche_%s.gd"%key
		if not ResourceLoader.exists(path):continue
		var part: Node3D=load(path).new()
		part.name=key.capitalize()
		part.city=city
		part.air=self
		add_child(part)
		part.build()
		parts[key]=part
	GraphicsSettings.changed.connect(func() -> void:
		refresh()
		# The menu pauses the game, the fog shall come back at once.
		if parts.has("fog"):parts.fog.tick(0.0))
	refresh()

## What the player wants to see. Fire always burns: the lamps hang on it.
func refresh() -> void:
	for key: String in ["smoke","life"]:
		if parts.has(key):parts[key].visible=GraphicsSettings.values[key]
	if parts.has("fog"):parts.fog.quality(mini(parts.fog.most,GraphicsSettings.values.fog))

func tick(delta: float,now: float,night: float,from: Vector3) -> void:
	hour=now
	dark=night
	eye=from
	for part: Node3D in parts.values():
		if part.visible:part.tick(delta)
