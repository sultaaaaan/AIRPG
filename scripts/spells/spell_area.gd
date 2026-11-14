class_name SpellArea
extends RefCounted
## Flat-ground area tests for spells and monster breath-like effects.
##
## Shapes use the same ids as `SpellDefinition.AreaShape`. Distances are feet
## converted with the project scale (1 foot = 0.2 units). The test is 2D on the
## ground plane: the arena is open and spells are aimed at a ground point.

const CONE_HALF_ANGLE: float = 0.4625  # 26.5 degrees, a 53-degree cone
const CREATURE_RADIUS: float = 0.5


static func creatures_in_area(
	tree: SceneTree,
	origin: Vector3,
	point: Vector3,
	shape: int,
	size_ft: int,
	width_ft: int = 5,
	exclude: Creature = null,
	at_caster: bool = false
) -> Array[Creature]:
	var out: Array[Creature] = []
	if tree == null or shape == SpellDefinition.AreaShape.NONE or size_ft <= 0:
		return out

	var size := float(size_ft) * 0.2
	var direction := point - origin
	direction.y = 0.0
	if direction.length_squared() < 0.0001:
		direction = Vector3.FORWARD
	direction = direction.normalized()
	var width := maxf(0.5, float(width_ft) * 0.2)
	var half_angle_cos := cos(CONE_HALF_ANGLE)
	var cube_center := origin if at_caster else point
	var cube_half := size * 0.5

	for node in tree.get_nodes_in_group("creatures"):
		if not (node is Creature):
			continue
		var creature := node as Creature
		if not creature.is_alive or creature == exclude:
			continue
		var offset := creature.global_position - origin
		offset.y = 0.0
		var distance := offset.length()
		var inside := false
		match shape:
			SpellDefinition.AreaShape.SPHERE:
				inside = _flat_distance(creature.global_position, point) <= size + CREATURE_RADIUS
			SpellDefinition.AreaShape.CONE:
				if distance > 0.05 and distance <= size + CREATURE_RADIUS:
					var dot := direction.dot(offset.normalized())
					inside = dot >= half_angle_cos
			SpellDefinition.AreaShape.LINE:
				if distance > 0.05:
					var along := offset.dot(direction)
					if along >= 0.0 and along <= size:
						var perpendicular := (offset - direction * along).length()
						inside = perpendicular <= width * 0.5 + CREATURE_RADIUS
			SpellDefinition.AreaShape.CUBE:
				var local := creature.global_position - cube_center
				inside = absf(local.x) <= cube_half + CREATURE_RADIUS \
					and absf(local.z) <= cube_half + CREATURE_RADIUS
		if inside:
			out.append(creature)

	out.sort_custom(func(first: Creature, second: Creature) -> bool:
		return str(first.name) < str(second.name)
	)
	return out


static func _flat_distance(first: Vector3, second: Vector3) -> float:
	return Vector2(first.x, first.z).distance_to(Vector2(second.x, second.z))
