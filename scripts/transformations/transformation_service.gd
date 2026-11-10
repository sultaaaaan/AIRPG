class_name TransformationService
extends RefCounted
## Server-only application and removal of timed transformations.
##
## Runtime state lives on `Creature` (`transform_id`, `transform_time`), so the
## service only validates the request, stamps the timer and broadcasts. Every
## peer resolves the profile from `TransformationCatalog` by id.

static func apply(
	creature: Creature,
	profile: TransformationProfile,
	duration_override: float = 0.0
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

	creature.transform_id = profile.id
	creature.transform_time = duration
	creature.status_changed.emit()
	creature.broadcast_status()
	return {
		"ok": true,
		"text": "«%s» на %.0f с." % [profile.display_name, duration],
		"profile": profile,
		"duration": duration,
	}


static func remove(creature: Creature) -> void:
	if creature == null or not creature.is_transformed():
		return
	if not creature._is_server_context():
		return
	creature.clear_transformation()
	creature.broadcast_status()


static func _failure(text: String) -> Dictionary:
	return {"ok": false, "text": text}
