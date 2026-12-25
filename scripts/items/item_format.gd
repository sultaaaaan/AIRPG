class_name ItemFormat
extends RefCounted
## Shared display helpers for item weight and money.

## Class and background data keep starting money in rulebook gold pieces.
const DINARS_PER_GOLD: int = 100


static func gold_to_dinars(gold: int) -> int:
	return maxi(0, gold) * DINARS_PER_GOLD


## "1 динар", "3 динара", "1 500 динаров".
static func money(dinars: int) -> String:
	var value := maxi(0, dinars)
	var word := "динаров"
	if value % 100 < 11 or value % 100 > 14:
		if value % 10 == 1:
			word = "динар"
		elif value % 10 in [2, 3, 4]:
			word = "динара"
	var digits := str(value)
	for index in range(digits.length() - 3, 0, -3):
		digits = digits.insert(index, " ")
	return "%s %s" % [digits, word]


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
	if definition.value_cp <= 0:
		return 0
	return maxi(1, int(floor(float(definition.value_cp) * multiplier)))
