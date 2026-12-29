extends Node3D
## Smoke over the roofs and sparks of the smithies. The chimneys are the smoke_* marks in the models of the houses.
## All plumes are one draw call, the sparks are one set of emitters that moves to the nearest smithy.
const STEPS := 16
const CHECK := .4
const SPARK_FAR := 30.0
## Hot iron on the anvil and the coals of the hearth, above the foot of the thing.
const ANVIL := .93
const COALS := .95
## Foundry, smithy, anchor smithy: they burn thickest and throw sparks.
const SMITHIES := [19,28,127]
## Workshops with a fire all day long, then kitchens that stay open late.
const WORKS := [16,34,42,58,74,91,96,113,129]
const TAVERNS := [40,77,115,122]
## Share of hearths that burn and how thick they smoke, by the hour.
const HEARTHS := [[0,.25,.6],[5,.25,.6],[6.5,.8,1.],[8.5,.8,1.],[10,.5,.75],[16,.5,.75],[17.5,.85,1.],[21.5,.85,1.],[23,.25,.6],[24,.25,.6]]
var city: Node3D
var air: Node3D
## {house, at, luck, thick}
var chimneys := []
var plumes := MultiMesh.new()
var material := ShaderMaterial.new()
var wait := 0.0
var last := -99.0
## {forge, anvils, top} of every smithy in the world.
var smithies := []
var working := -1
var anvils: Array[GPUParticles3D] = []
var blows: Array[float] = []
var forge: GPUParticles3D
var embers: GPUParticles3D

func build() -> void:
	var rng := RandomNumberGenerator.new()
	for b: Dictionary in city.data.buildings:
		var number := int(b.id)
		var node: Node3D=city.town_wall.get_node_or_null("House%03d"%number)
		if not node:continue
		for mark: Node3D in node.find_children("smoke_*","Node3D",true,false):
			# A little down in the pots, so that no gap shows.
			rng.seed=number*31+chimneys.size()*7919
			chimneys.append({"house":number,"at":mark.global_position-Vector3.UP*.35,"luck":rng.randf(),"phase":rng.randf(),"size":rng.randf_range(.8,1.15)*(1.25 if number in SMITHIES else 1.0),"thick":0.0})
		if number in SMITHIES:smithy(number,node)
	if chimneys:plume_mesh()
	for i in 2:
		anvils.append(sparks(16,.55,Vector3(0,.8,0),68,Vector2(1.6,4.2)))
		anvils[i].one_shot=true
		anvils[i].explosiveness=.95
		blows.append(0.0)
	forge=sparks(8,1.1,Vector3.UP,24,Vector2(.5,1.5),-.6)
	embers=sparks(8,2.6,Vector3.UP,18,Vector2(.8,2.0),-.1)

func smithy(number: int,node: Node3D) -> void:
	var found := {"anvils":[],"forge":node.global_position,"top":chimneys[-1].at,"middle":node.global_position}
	for mark in chimneys:
		if mark.house==number:
			found.top=mark.at
			break
	for thing: Array in city.houses.ROOMS.data[str(number)].things:
		var at := node.to_global(Vector3(thing[1],thing[2],thing[3]))
		if thing[0]=="anvil":found.anvils.append(at+Vector3.UP*ANVIL)
		elif thing[0]=="forge":found.forge=at+Vector3.UP*COALS
	smithies.append(found)

func plume_mesh() -> void:
	var tool := SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	# Shorter steps at the pot, where the plume bends and opens.
	for i in STEPS+1:
		var t := pow(float(i)/STEPS,1.7)
		for x in 2:
			tool.set_uv(Vector2(x,t))
			tool.add_vertex(Vector3(x-.5,t,0))
	plumes.transform_format=MultiMesh.TRANSFORM_3D
	plumes.use_custom_data=true
	plumes.mesh=tool.commit()
	plumes.instance_count=chimneys.size()
	var area := AABB(chimneys[0].at,Vector3.ZERO)
	for i in chimneys.size():
		area=area.expand(chimneys[i].at)
		plumes.set_instance_transform(i,Transform3D(Basis(),chimneys[i].at))
		write(i)
	var noise := FastNoiseLite.new()
	noise.frequency=.035
	noise.fractal_octaves=3
	var picture := noise.get_seamless_image(128,128)
	picture.generate_mipmaps()
	material.shader=load("res://assets/castle/smoke.gdshader")
	material.set_shader_parameter("noise_map",ImageTexture.create_from_image(picture))
	material.set_shader_parameter("wind",air.WIND)
	# After the water of the bay, which is transparent too.
	material.render_priority=1
	var drawn := MultiMeshInstance3D.new()
	drawn.multimesh=plumes
	drawn.material_override=material
	drawn.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	drawn.gi_mode=GeometryInstance3D.GI_MODE_DISABLED
	drawn.custom_aabb=area.grow(18)
	add_child(drawn)

func write(i: int) -> void:
	var c: Dictionary=chimneys[i]
	plumes.set_instance_custom_data(i,Color(c.phase,c.thick,c.size))

## How thick a chimney smokes at this hour.
func wanted(c: Dictionary) -> float:
	var hour: float=air.hour
	if c.house in SMITHIES and hour>6.5 and hour<18.5:return 1.0
	if c.house in WORKS and hour>5.5 and hour<19.0:return .95
	if c.house in TAVERNS and hour>8.0 and hour<23.5:return .95
	for i in HEARTHS.size()-1:
		var a: Array=HEARTHS[i]
		var b: Array=HEARTHS[i+1]
		if hour<=b[0]:
			var k: float=(hour-a[0])/(b[0]-a[0])
			return clampf((lerpf(a[1],b[1],k)-c.luck)/.08,0,1)*lerpf(a[2],b[2],k)*lerpf(.65,.9,c.phase)
	return 0.0

func tick(delta: float) -> void:
	hammer(delta)
	if not chimneys:return
	material.set_shader_parameter("hero",air.eye)
	wait-=delta
	if wait>0:return
	wait=CHECK
	# Unshaded, so the night has to darken it.
	material.set_shader_parameter("tint",Color("#5e5a54").lerp(Color("#12141a"),air.dark))
	# A fire takes a while to catch, but sleep and the master skip hours.
	var step := 1.0 if absf(air.hour-last)>.3 else CHECK*.12
	last=air.hour
	for i in chimneys.size():
		var thick: float=move_toward(chimneys[i].thick,wanted(chimneys[i]),step)
		if thick==chimneys[i].thick:continue
		chimneys[i].thick=thick
		write(i)
	nearest()

## The sparks belong to the closest smithy at work.
func nearest() -> void:
	var best := -1
	var reach := SPARK_FAR
	if air.hour>7.0 and air.hour<18.0:
		for i in smithies.size():
			var away: float=air.eye.distance_to(smithies[i].middle)
			if away<reach:
				reach=away
				best=i
	if best==working:return
	working=best
	forge.emitting=best>=0
	embers.emitting=best>=0
	if best<0:return
	forge.global_position=smithies[best].forge
	embers.global_position=smithies[best].top
	for i in anvils.size():
		if i<smithies[best].anvils.size():anvils[i].global_position=smithies[best].anvils[i]
		blows[i]=randf_range(.2,1.2)

## Every blow throws a sheaf. Now and then the smith turns the iron in the coals.
func hammer(delta: float) -> void:
	if working<0:return
	for i in mini(anvils.size(),smithies[working].anvils.size()):
		blows[i]-=delta
		if blows[i]>0:continue
		blows[i]=randf_range(3.0,5.0) if randf()<.15 else randf_range(1.0,1.5)
		anvils[i].amount_ratio=randf_range(.5,1.0)
		anvils[i].restart()

func sparks(count: int,life: float,way: Vector3,spread: float,speed: Vector2,gravity: float=-7.0) -> GPUParticles3D:
	var made := GPUParticles3D.new()
	made.emitting=false
	made.amount=count
	made.lifetime=life
	made.visibility_aabb=AABB(Vector3(-3,-2,-3),Vector3(6,7,6))
	made.visibility_range_end=SPARK_FAR+12
	made.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	made.transform_align=GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	var process := ParticleProcessMaterial.new()
	process.emission_shape=ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	process.emission_sphere_radius=.05 if gravity<-2 else .16
	process.direction=way
	process.spread=spread
	process.initial_velocity_min=speed.x
	process.initial_velocity_max=speed.y
	process.gravity=Vector3(0,gravity,0)+(air.WIND if gravity>-.5 else Vector3.ZERO)
	process.lifetime_randomness=.5
	process.scale_min=.5
	process.scale_max=1.1
	var ramp := Gradient.new()
	ramp.offsets=PackedFloat32Array([0,.35,.8,1])
	ramp.colors=PackedColorArray([Color(1,.52,.2),Color(1,.34,.08),Color(.7,.16,.03),Color(.2,.03,0,0)])
	var strip := GradientTexture1D.new()
	strip.gradient=ramp
	strip.width=32
	process.color_ramp=strip
	made.process_material=process
	var quad := QuadMesh.new()
	quad.size=Vector2(.011,.095)
	var look := StandardMaterial3D.new()
	look.shading_mode=BaseMaterial3D.SHADING_MODE_UNSHADED
	look.vertex_color_use_as_albedo=true
	look.vertex_color_is_srgb=true
	look.albedo_color=Color(1.6,1.6,1.6)
	look.transparency=BaseMaterial3D.TRANSPARENCY_ALPHA
	look.disable_fog=true
	look.cull_mode=BaseMaterial3D.CULL_DISABLED
	quad.material=look
	made.draw_pass_1=quad
	add_child(made)
	return made
