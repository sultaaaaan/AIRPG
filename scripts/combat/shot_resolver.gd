class_name ShotResolver
extends Node
## Server-side queue of shots that are still in the air.
##
## An attack is rolled when it is launched; the damage and its text land when
## the projectile arrives. CombatManager flushes the queue before a turn ends,
## so a creature can never act (or the fight continue) on hit points that a
## flying arrow has already decided.

signal settled

var _pending: Array[Dictionary] = []


func _process(delta: float) -> void:
	if _pending.is_empty():
		return
	var landed: Array[Callable] = []
	for shot in _pending.duplicate():
		shot["time"] = float(shot["time"]) - delta
		if float(shot["time"]) <= 0.0:
			_pending.erase(shot)
			landed.append(shot["impact"])
	_land(landed)


func schedule(seconds: float, impact: Callable) -> void:
	_pending.append({"time": seconds, "impact": impact})


func is_busy() -> bool:
	return not _pending.is_empty()


## Lands every shot now, in launch order.
func flush() -> void:
	if _pending.is_empty():
		return
	var landed: Array[Callable] = []
	for shot in _pending:
		landed.append(shot["impact"])
	_pending.clear()
	_land(landed)


func wait_until_settled() -> void:
	if is_busy():
		await settled


func _land(impacts: Array[Callable]) -> void:
	if impacts.is_empty():
		return
	for impact in impacts:
		# The shooter may have left the game while the arrow was flying.
		if impact.is_valid():
			impact.call()
	if _pending.is_empty():
		settled.emit()
