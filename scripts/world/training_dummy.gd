class_name TrainingDummy
extends Creature
## Stationary test-arena target.
##
## It is a monster for targeting only: hitting it never starts a turn-based
## fight, and a fight nearby never pulls it in. When defeated it comes back after
## a short delay so attacks and damage can be tested repeatedly.

const RESPAWN_DELAY: float = 3.0

var _home_position: Vector3 = Vector3.ZERO
var _respawn_pending: bool = false

@onready var body: MeshInstance3D = $Body
@onready var head: MeshInstance3D = $Head
@onready var name_label: Label3D = $NameLabel
@onready var health_label: Label3D = $HealthLabel
@onready var state_label: Label3D = $StateLabel


func _ready() -> void:
	creature_kind = Creature.Kind.CONSTRUCT
	faction = Creature.Faction.MONSTERS
	combat_target = true
	practice_target = true
	if display_name.is_empty():
		display_name = "Тренировочный манекен"
	if nickname.is_empty():
		nickname = display_name
	super._ready()
	_home_position = global_position
	name_label.text = display_name
	_refresh_labels()


func _on_vitals_changed() -> void:
	_refresh_labels()


func _on_alive_changed(alive: bool) -> void:
	if is_instance_valid(body):
		body.visible = alive
	if is_instance_valid(head):
		head.visible = alive
	if is_instance_valid(state_label):
		state_label.visible = not alive
		state_label.text = "" if alive else "ПОВЕРЖЕН"
	_refresh_labels()


func _on_death() -> void:
	if _respawn_pending:
		return
	_respawn_pending = true
	get_tree().create_timer(RESPAWN_DELAY).timeout.connect(_respawn)


func _respawn() -> void:
	_respawn_pending = false
	if not is_inside_tree():
		return
	revive_at(_home_position, max_hp)


func _on_revived() -> void:
	# revive_at() broadcasts the alive flag only; clients need the real HP too.
	if not multiplayer.has_multiplayer_peer() or multiplayer.get_peers().is_empty():
		return
	_sync_hp.rpc(current_hp)


@rpc("authority", "call_local", "reliable")
func _sync_hp(hp: int) -> void:
	current_hp = clampi(hp, 0, max_hp)
	health_changed.emit(current_hp, max_hp)
	_refresh_labels()


## The dummy never joins a fight, so its hit points show once it is damaged.
func shows_vitals() -> bool:
	return is_alive and current_hp < max_hp


func _refresh_labels() -> void:
	if not is_instance_valid(health_label):
		return
	health_label.text = vitals_line()
	_refresh_health_label()
