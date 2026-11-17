class_name RestController
extends RefCounted
## Server-owned rest timer. The Player drives it and applies the effects; this
## class only tracks state, duration and the queued attunements.

enum State {
	NONE,
	SHORT,
	LONG,
}

const SHORT_SECONDS: float = 60.0
const LONG_SECONDS: float = 180.0

const REASON_NAMES_RU := {
	&"dead": "персонаж мёртв",
	&"dying": "персонаж при смерти",
	&"in_combat": "нельзя отдыхать в бою",
	&"enemies_near": "рядом враги",
	&"already_resting": "отдых уже идёт",
	&"long_used": "длинный отдых уже использован",
	&"not_in_camp": "длинный отдых доступен только в лагере",
	&"no_food": "нужна еда: длинный отдых тратит 1 день провизии",
	&"damaged": "отдых прерван уроном",
	&"moved": "отдых прерван движением",
	&"action": "отдых прерван действием",
	&"not_short_rest": "настройка доступна только во время короткого отдыха",
	&"attunement_full": "уже настроено три предмета",
	&"already_attuned": "предмет уже настроен",
	&"not_attunable": "предмет не требует настройки",
	&"not_owned": "предмет не найден в рюкзаке",
}

var state: int = State.NONE
var ends_at_ms: int = 0
var long_rest_used: bool = false
var pending_attunements: Array[int] = []


static func reason_text(reason: StringName) -> String:
	return str(REASON_NAMES_RU.get(reason, "отдых недоступен"))


static func duration_seconds(kind: int) -> float:
	match kind:
		State.SHORT:
			return SHORT_SECONDS
		State.LONG:
			return LONG_SECONDS
		_:
			return 0.0


func is_resting() -> bool:
	return state != State.NONE


func start(kind: int, now_ms: int) -> bool:
	if state != State.NONE:
		return false
	if kind != State.SHORT and kind != State.LONG:
		return false
	if kind == State.LONG and long_rest_used:
		return false
	state = kind
	ends_at_ms = now_ms + int(duration_seconds(kind) * 1000.0)
	pending_attunements.clear()
	return true


func cancel() -> void:
	state = State.NONE
	ends_at_ms = 0
	pending_attunements.clear()


## Returns the completed kind, or State.NONE while the rest is still running.
func tick(now_ms: int) -> int:
	if state == State.NONE or now_ms < ends_at_ms:
		return State.NONE
	var completed := state
	if completed == State.LONG:
		long_rest_used = true
	state = State.NONE
	ends_at_ms = 0
	return completed


func remaining_ms(now_ms: int) -> int:
	if state == State.NONE:
		return 0
	return maxi(0, ends_at_ms - now_ms)


func remaining_seconds(now_ms: int) -> float:
	return float(remaining_ms(now_ms)) / 1000.0


func to_payload(now_ms: int) -> Dictionary:
	return {
		"state": state,
		"remaining_ms": remaining_ms(now_ms),
		"long_rest_used": long_rest_used,
		"pending": pending_attunements.duplicate(),
	}


func apply_payload(data: Dictionary, now_ms: int) -> void:
	state = int(data.get("state", State.NONE))
	if state != State.SHORT and state != State.LONG:
		state = State.NONE
	ends_at_ms = now_ms + maxi(0, int(data.get("remaining_ms", 0))) if state != State.NONE else 0
	long_rest_used = bool(data.get("long_rest_used", false))
	pending_attunements.clear()
	var raw: Variant = data.get("pending", [])
	if raw is Array:
		for uid in raw:
			pending_attunements.append(int(uid))


func queue_attunement(uid: int) -> void:
	if uid > 0 and uid not in pending_attunements:
		pending_attunements.append(uid)


func clear_pending() -> void:
	pending_attunements.clear()
