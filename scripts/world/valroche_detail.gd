extends Node3D
## What Valroche leaves out where nobody can see it: shadows of small things far away, the shader with the
## window around the hero on everything that is not close to them, streets behind the camera.
## Arguments after -- for comparisons: no-detail, no-casters.
const PIECE := 64.0
## A thing casts a shadow as far as it is high, times this, but at least so many metres.
const SHADOW_PER_METRE := 70.0
const SHADOW_LEAST := 80.0
## Metres to come closer again before the shadow returns: no flicker at the edge.
const SLACK := 6.0
## Heavier models cast their shadow through a copy with coarser levels: an outline is enough for it.
const HEAVY := 400
const COARSE := .35
## Room around the line from the hero to the camera in which walls may open.
const WINDOW := 9.0
## All nodes are looked through within so many frames.
const FRAMES := 10
var city: Node3D
## The hero of the game. Without one no wall opens.
var hero: Node3D
var nodes: Array[GeometryInstance3D] = []
var boxes: Array[AABB] = []
var reach := PackedFloat32Array()
## May take the material with the window.
var solid := PackedByteArray()
## Things that end somewhere, and where they end at the best quality.
var ends := {}
## How far small things and their shadows are drawn, by the choice of the player.
const SHARES := [.55,.78,1.0]
var share := 1.0
var next := 0
var idle := false

## Cuts one surface of the whole town into squares.
func pieces(from: SurfaceTool,material: Material,shadow: bool) -> void:
	var all := from.commit_to_arrays()
	var points: PackedVector3Array=all[Mesh.ARRAY_VERTEX]
	var runs := {}
	var last := Vector2i.MAX
	var begun := 0
	for i in range(0,points.size()+1,3):
		var key := Vector2i.MAX
		if i<points.size():
			var p := (points[i]+points[i+1]+points[i+2])/3.0
			key=Vector2i(floori(p.x/PIECE),floori(p.z/PIECE))
		if key==last:continue
		if i>0:
			if not runs.has(last):runs[last]=[]
			runs[last].append(Vector2i(begun,i))
		last=key
		begun=i
	for key: Vector2i in runs:
		var part := []
		part.resize(Mesh.ARRAY_MAX)
		for kind in Mesh.ARRAY_MAX:
			if all[kind]==null:continue
			var step: int=all[kind].size()/points.size()
			var some: Variant=all[kind].slice(0,0)
			for run: Vector2i in runs[key]:some.append_array(all[kind].slice(run.x*step,run.y*step))
			part[kind]=some
		var tool := SurfaceTool.new()
		tool.create_from_arrays(part)
		tool.index()
		var node := MeshInstance3D.new()
		node.mesh=tool.commit()
		node.mesh.surface_set_material(0,material)
		if not shadow:node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(node)

## Reads the finished town once.
func survey() -> void:
	idle="no-detail" in OS.get_cmdline_user_args()
	var copies := not "no-casters" in OS.get_cmdline_user_args()
	var plain: Material=city.town_wall.plain("castle_atlas")
	for node: GeometryInstance3D in city.find_children("*","GeometryInstance3D",true,false):
		var mesh: Mesh
		var high := 1.0
		if node is MeshInstance3D:mesh=node.mesh
		elif node is MultiMeshInstance3D and node.multimesh:
			mesh=node.multimesh.mesh
			if node.multimesh.instance_count:high=node.multimesh.get_instance_transform(0).basis.y.length()
		if not mesh or not mesh.get_surface_count():continue
		# Glowing panes stand in walls that cast the shadow already.
		if node.name.begins_with("Daylight"):node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var material: Material=node.material_override
		if not material and node is MeshInstance3D:material=node.get_active_material(0)
		if not material:material=mesh.surface_get_material(0)
		var cuts := material==plain
		var casts := node.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if not cuts and not casts:continue
		var box := node.global_transform*node.get_aabb()
		var far := INF if not casts or node.get_parent()==self else maxf(SHADOW_LEAST,mesh.get_aabb().size.y*high*SHADOW_PER_METRE)
		# Doors turn and rooms are hidden, they keep their own shadow.
		if casts and copies and node.get_parent()!=self and not node.name.begins_with("Door") and not node.name.begins_with("inside") \
				and mesh is ArrayMesh and mesh.surface_get_array_index_len(0)>HEAVY*3:
			watch(caster(node),box,cuts,far)
			node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if not cuts:continue
			far=INF
		watch(node,box,cuts,far)
	for node: GeometryInstance3D in city.find_children("*","GeometryInstance3D",true,false):
		if node.visibility_range_end>0:ends[node]=node.visibility_range_end
	GraphicsSettings.changed.connect(refresh)
	refresh()

func watch(node: GeometryInstance3D,box: AABB,cuts: bool,far: float) -> void:
	nodes.append(node)
	boxes.append(box)
	solid.append(1 if cuts else 0)
	reach.append(far)

func refresh() -> void:
	share=SHARES[GraphicsSettings.values.distance]
	for node: Variant in ends:
		if is_instance_valid(node):node.visibility_range_end=ends[node]*share

## A copy that is seen by the sun alone.
func caster(node: GeometryInstance3D) -> GeometryInstance3D:
	var made: GeometryInstance3D
	if node is MultiMeshInstance3D:
		made=MultiMeshInstance3D.new()
		made.multimesh=node.multimesh
	else:
		made=MeshInstance3D.new()
		made.mesh=node.mesh
		for surface in node.mesh.get_surface_count():made.set_surface_override_material(surface,node.get_active_material(surface))
	made.material_override=node.material_override
	made.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	made.lod_bias=COARSE
	made.visibility_range_end=node.visibility_range_end
	add_child(made)
	made.global_transform=node.global_transform
	return made

func _process(_delta: float) -> void:
	if idle or nodes.is_empty():return
	var camera := get_viewport().get_camera_3d()
	if not camera:return
	var eye := camera.global_position
	var near := AABB(eye,Vector3.ZERO)
	var opens := is_instance_valid(hero)
	if opens:near=near.expand(hero.global_position).grow(WINDOW)
	var window: Material=city.town_wall.look("castle_atlas")
	for k in ceili(nodes.size()/float(FRAMES)):
		next=(next+1)%nodes.size()
		var node := nodes[next]
		var box := boxes[next]
		var far := reach[next]*share
		if far!=INF:
			var alone := node.cast_shadow==GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
			var casts := node.visible if alone else node.cast_shadow!=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var away := eye.distance_to(eye.clamp(box.position,box.end))
			if casts!=(away<(far if casts else far-SLACK)):
				if alone:node.visible=not casts
				else:node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if casts else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if solid[next] and opens:
			var want: Material=window if box.intersects(near) else null
			if node.material_override!=want:node.material_override=want
