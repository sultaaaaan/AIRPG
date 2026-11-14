class_name TransformationService
extends RefCounted
## Server-only application and removal of timed transformations.
##
## Runtime state lives on `Creature` (`transform_id`, `transform_beast`,
## `transform_time`), so the service only validates the request, picks a beast
## for Polymorph, stamps the timer and broadcasts. Every peer resolves the
## profile and beast from their catalogs by id.

static func apply(
	creature: Creature,
	profile: TransformationProfile,
	duration_override: float = 0.0,
	beast_id_override: StringName = &""
) -> Dictionary:
	if creature == null or profile == null:
		return _failure("Превращение недоступно.")
	if not creature._is_server_context():
		return _failure("Превращение применяется только на сервере.")
	if not creature.is_alive:
		return _failure("Нельзя превратить мёртвое существо.")

	var duration := duration_override if duration_override > 0.0 else profile.duration_sec
	if duration <= 0.0:
		return _failure("У превращения нет длительности.")

	var beast: BeastProfile = null
	if profile.polymorph:
		var wanted := beast_id_override if beast_id_override != &"" else profile.beast_id
		if wanted != &"":
			beast = BeastCatalog.find(wanted)
		else:
			beast = BeastCatalog.random(_rng())
		if beast == null:
			return _failure("В каталоге нет подходящего зверя.")

	# A new form replaces the old one; restore the original statblock first.
	if creature.is_transformed():
		creature.clear_transformation()

	creature.transform_id = profile.id
	creature.transform_beast = beast.id if beast != null else &""
	creature.transform_time = duration
	if beast != null:
		creature.begin_polymorph(beast)
	creature.status_changed.emit()
	creature.broadcast_status()

	var text := "«%s» на %.0f с." % [profile.display_name, duration]
	if beast != null:
		text = "«%s: %s» на %.0f с." % [profile.display_name, beast.display_name, duration]
	return {
		"ok": true,
		"text": text,
		"profile": profile,
		"beast": beast,
		"duration": duration,
	}


static func remove(creature: Creature) -> void:
	if creature == null or not creature.is_transformed():
		return
	if not creature._is_server_context():
		return
	creature.clear_transformation()
	creature.broadcast_status()


static func _rng() -> RandomNumberGenerator:
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	return rng


static func _failure(text: String) -> Dictionary:
	return {"ok": false, "text": text}
