class_name ItemFormat
extends RefCounted
## Shared display helpers for item weight and money.

static func money(cp: int) -> String:
	var value := maxi(0, cp)
	var gp := value / 100
	var sp := (value % 100) / 10
	var copper := value % 10
	var parts := PackedStringArray()
	if gp > 0:
		parts.append("%d ГП" % gp)
	if sp > 0:
		parts.append("%d СП" % sp)
	if copper > 0:
		parts.append("%d МП" % copper)
	if parts.is_empty():
		return "0 МП"
	return " ".join(parts)


static func weight(lb: float) -> String:
	if lb <= 0.0:
		return "—"
	return "%.1f lb" % lb


static func buy_price(definition: ItemDefinition, multiplier: float = 1.0) -> int:
	if definition == null:
		return 0
	return maxi(1, int(ceil(float(definition.value_cp) * multiplier)))


static func sell_price(definition: ItemDefinition, multiplier: float = 0.5) -> int:
	if definition == null:
		return 0
	return maxi(0, int(floor(float(definition.value_cp) * multiplier)))
