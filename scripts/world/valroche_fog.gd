extends Node3D
## Volumetric fog of Valroche: mist over the bay and the canals, under the rock, in hollows and between
## the hills, a thin haze in the streets. One box of fog holds all of it, the shader reads the lay of the
## land from a small map. Other renderers than Forward+ keep the plain fog of the environment.
enum {OFF,LOW,FULL}
## Arguments after --: low-fog, no-fog.
const DEFAULT := FULL
## Half the side of the map in metres and its size in texels.
const REACH := 340.0
const TEXELS := 128
const TOP := 66.0
## Hour, mist on land, mist over water. It is thickest at dawn and never leaves the water.
const HOURS := [[0,.80,.85],[4,.88,.95],[5.5,1.0,1.0],[7.5,.92,1.0],[9.5,.30,.50],[11.5,.07,.20],[16,.07,.20],[18.5,.30,.45],[21,.62,.70],[24,.80,.85]]
## Density of the mist where it lies thickest and of the air everywhere, per metre.
const THICK := .15
const BASE := .0016
## Light of flames in the fog: in the street and in the rooms.
const LAMP := 2.6
const ROOM := .0
const LOOK := .3
var city: Node3D
var air: Node3D
var level := OFF
## No more than this, whatever the player chose.
var most := DEFAULT
var volume: FogVolume
var stuff: ShaderMaterial
var sun: DirectionalLight3D
var wait := 0.0
var found := false
## Less fog for somebody under a roof.
var shelter := 1.0
var roofed := false
var shown := false

func build() -> void:
	var args := OS.get_cmdline_user_args()
	if "low-fog" in args:most=LOW
	if "no-fog" in args:most=OFF

## 0 without, 1 light, 2 full. May be called at any time.
func quality(to: int) -> void:
	if RenderingServer.get_current_rendering_method()!="forward_plus" or DisplayServer.get_name()=="headless" or not air.env:to=OFF
	level=to
	var env: Environment=air.env
	if volume:volume.visible=level!=OFF
	if level==OFF:
		if env:env.volumetric_fog_enabled=false
		return
	if not volume:make()
	var low := level==LOW
	RenderingServer.environment_set_volumetric_fog_volume_size(40 if low else 64,40 if low else 64)
	RenderingServer.environment_set_volumetric_fog_filter_active(not low)
	env.volumetric_fog_length=80 if low else 120
	env.volumetric_fog_detail_spread=2.0
	env.volumetric_fog_density=BASE
	env.volumetric_fog_anisotropy=.45
	env.volumetric_fog_gi_inject=0.0
	env.volumetric_fog_ambient_inject=0.0
	env.volumetric_fog_sky_affect=.7
	env.volumetric_fog_temporal_reprojection_enabled=true
	env.volumetric_fog_temporal_reprojection_amount=.9
	stuff.set_shader_parameter(&"fine",not low)
	wait=0

func _exit_tree() -> void:
	if level!=OFF and air.env:air.env.volumetric_fog_enabled=false

func make() -> void:
	stuff=ShaderMaterial.new()
	stuff.shader=load("res://assets/castle/fog.gdshader")
	var noise := FastNoiseLite.new()
	noise.seed=71
	noise.noise_type=FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.frequency=.055
	noise.fractal_octaves=3
	var cloud := NoiseTexture3D.new()
	cloud.width=32
	cloud.height=32
	cloud.depth=32
	cloud.seamless=true
	cloud.noise=noise
	stuff.set_shader_parameter(&"shreds",cloud)
	stuff.set_shader_parameter(&"land",survey())
	stuff.set_shader_parameter(&"reach",REACH)
	stuff.set_shader_parameter(&"thick",THICK)
	stuff.set_shader_parameter(&"base",BASE)
	stuff.set_shader_parameter(&"wind",air.WIND)
	volume=FogVolume.new()
	volume.shape=RenderingServer.FOG_VOLUME_SHAPE_BOX
	volume.size=Vector3(REACH*2,TOP+2,REACH*2)
	volume.position.y=TOP*.5-1
	volume.material=stuff
	add_child(volume)

func over_water(x: float,z: float) -> bool:
	var a := absf(x)
	return z>275 or (a>66 and a<85.8 and z>196.7) or (a>212 and z>city.rim_line(x)+3)

## Height of the ground, damp 0..1, depth of the mist in metres, water 0..1.
func survey() -> ImageTexture:
	var step := REACH*2/TEXELS
	var heights := PackedFloat32Array()
	var wet := PackedByteArray()
	for k in TEXELS:
		for i in TEXELS:
			var x := (i+.5)*step-REACH
			var z := (k+.5)*step-REACH
			var water := over_water(x,z)
			wet.append(1 if water else 0)
			heights.append(0.0 if water else city.ground(x,z))
	var image := Image.create(TEXELS,TEXELS,false,Image.FORMAT_RGBAH)
	for k in TEXELS:
		for i in TEXELS:
			var here := heights[k*TEXELS+i]
			if wet[k*TEXELS+i]:
				image.set_pixel(i,k,Color(here,1.0,3.2,1.0))
				continue
			var x := (i+.5)*step-REACH
			var z := (k+.5)*step-REACH
			# How far the place lies under what is around it, some twenty metres off.
			var around := 0.0
			for side: Vector2i in [Vector2i(4,0),Vector2i(-4,0),Vector2i(0,4),Vector2i(0,-4),Vector2i(3,3),Vector2i(-3,3),Vector2i(3,-3),Vector2i(-3,-3)]:
				around+=clampf(heights[clampi(k+side.y,0,TEXELS-1)*TEXELS+clampi(i+side.x,0,TEXELS-1)]-here,-6,6)/8
			var hollow := smoothstep(.3,3.0,around)
			var damp := .26+.4*hollow
			var deep := 4.0
			if z>city.rim_line(x)+.5 and absf(x)<=212:
				# The port, more under the rock where no wind comes.
				damp=lerpf(.95,.62,smoothstep(195,245,z))
				deep=3.4
			elif Vector2(x/1.14,z).length()>530*city.unit:
				damp=.5+.5*hollow
				deep=3.6
			image.set_pixel(i,k,Color(here,damp,deep,0.0))
	return ImageTexture.create_from_image(image)

func thickness(hour: float) -> Vector2:
	for i in range(1,HOURS.size()):
		if hour<=HOURS[i][0]:
			var a: Array=HOURS[i-1]
			var b: Array=HOURS[i]
			var t := smoothstep(a[0],b[0],hour)
			return Vector2(lerpf(a[1],b[1],t),lerpf(a[2],b[2],t))
	return Vector2(HOURS[0][1],HOURS[0][2])

func tick(delta: float) -> void:
	if level==OFF:return
	# Seen from far above the town there is nothing but the haze of the environment.
	var near: bool=air.eye.y<190
	if near!=shown or air.env.volumetric_fog_enabled!=near:
		shown=near
		air.env.volumetric_fog_enabled=near
		volume.visible=near
	if not near:return
	stuff.set_shader_parameter(&"hero",air.eye)
	shelter=move_toward(shelter,.45 if roofed else 1.0,delta*.8)
	wait-=delta
	if wait>0 and (shelter==1.0 or shelter==.45):return
	if wait<=0:
		wait=LOOK
		if not found:find_lights()
		look_around()
	var now := thickness(fposmod(air.hour,24.0))
	stuff.set_shader_parameter(&"mist",now.x*shelter)
	stuff.set_shader_parameter(&"sea",now.y*shelter)
	# The game map is lit brighter and seen from above, a few steps around the hero fill the picture.
	var camera := get_viewport().get_camera_3d()
	var above: bool=camera and camera.global_position.distance_to(air.eye)>4
	stuff.set_shader_parameter(&"clearing",Vector3(2,13,.5) if above else Vector3(6,26,.4))
	stuff.set_shader_parameter(&"shine",clampf(air.env.ambient_light_energy/.27,1.0,2.6))
	# The mist stays cold when the sun is low and red.
	var low := 1.0-absf(air.dark*2.0-1.0)
	var tint := Color("#a4adb6").lerp(Color("#9c9c9e"),air.dark).lerp(Color("#647fa3"),low)
	stuff.set_shader_parameter(&"tint",tint)
	air.env.volumetric_fog_albedo=tint
	# The light of the sky inside of the mist, the same on both maps.
	stuff.set_shader_parameter(&"glow",Color("#68737e").lerp(Color("#383e4b"),air.dark))
	# Shafts of light at dawn and in the evening, a clear moon at night.
	if is_instance_valid(sun):sun.light_volumetric_fog_energy=lerpf(.45+.15*now.x,2.2,air.dark)

func find_lights() -> void:
	found=true
	var world: Node=air.get_parent()
	for node in world.get_children():
		if node is DirectionalLight3D and not sun:sun=node
	for lamp: OmniLight3D in world.find_children("*","OmniLight3D",true,false):
		# Whoever set it on purpose keeps it.
		if lamp.light_volumetric_fog_energy==1.0:lamp.light_volumetric_fog_energy=LAMP

## The nearest house stays free of fog, its lamps make no halo.
func look_around() -> void:
	var best := 14.0
	var home := {}
	for one: Dictionary in city.houses.homes.values():
		if one.lights and not one.lights.has_meta(&"fog"):
			one.lights.set_meta(&"fog",true)
			for lamp: Node in one.lights.get_children():
				if lamp is Light3D:lamp.light_volumetric_fog_energy=ROOM
		if city.flat(one.node.global_position-air.eye).length_squared()>3600:continue
		var away: float=city.houses.gap(one,air.eye)
		if away<best:
			best=away
			home=one
	roofed=best<=0 and home.plan.door!=null
	if home.is_empty():
		stuff.set_shader_parameter(&"house_half",Vector3.ZERO)
		return
	var side: Vector3=home.node.global_basis.x.normalized()
	var top: float=city.houses.floors(home)[-1]+3.0
	stuff.set_shader_parameter(&"house",home.node.global_position)
	stuff.set_shader_parameter(&"house_axis",Vector2(side.x,side.z))
	stuff.set_shader_parameter(&"house_half",Vector3(home.half.x,top,home.half.y))
