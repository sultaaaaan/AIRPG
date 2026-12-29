extends Node3D
## Standalone scale study. No network, combat, inventory or save files.
const Layout = preload("res://scripts/world/valroche_map.gd")
const SPEED := 2.0
var lift := preload("res://scripts/world/valroche_lift.gd").new()
var city := Layout.new()
var people := preload("res://scripts/world/valroche_people.gd").new()
var air := preload("res://scripts/world/valroche_air.gd").new()
var actor := CharacterBody3D.new()
var camera := Camera3D.new()
var label := Label.new()
var free := true
var elapsed := 0.0
var distance := 0.0
var auto_path := PackedVector3Array()
var index := 0
var cases := []
var testing := false
var failures := 0
var current := ""
var frames := 0
var sun := DirectionalLight3D.new()
var env := Environment.new()
var graphics := MapGraphics.new()
var night := false
var lit := false
var stops := []
var shooting := false

func _ready() -> void:
	add_child(city)
	city.build()
	add_child(lift)
	lift.build(city)
	people.city=city
	add_child(people)
	people.build()
	add_child(actor)
	var col := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius=.4
	capsule.height=1.8
	col.shape=capsule
	actor.add_child(col)
	col.position.y=.9
	actor.floor_snap_length=.42
	actor.floor_constant_speed=true
	add_child(camera)
	camera.far=1700
	camera.near=.1
	camera.fov=62
	add_child(sun)
	# Low autumn sun over the bay: long shadows, the western gate half in light.
	sun.rotation_degrees=Vector3(-27,-48,0)
	sun.shadow_enabled=true
	sun.directional_shadow_max_distance=640
	env.background_mode=Environment.BG_COLOR
	env.ambient_light_source=Environment.AMBIENT_SOURCE_COLOR
	env.tonemap_mode=Environment.TONE_MAPPER_FILMIC
	env.fog_enabled=true
	graphics.sun_size=MapGraphics.TOWN_SUN
	graphics.shadow_filter=RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM
	graphics.read_arguments()
	graphics.apply(get_viewport(),env,sun)
	camera.environment=env
	air.city=city
	air.env=env
	add_child(air)
	air.build()
	lighting()
	var hud := CanvasLayer.new()
	add_child(hud)
	hud.add_child(label)
	label.position=Vector2(18,16)
	label.add_theme_font_size_override("font_size",16)
	label.add_theme_constant_override("outline_size",6)
	label.add_theme_color_override("font_outline_color",Color("#141310"))
	# Players come to life on the road outside the gate and walk in by themselves.
	stops=[city.at([64,565]),city.at([750,865]),city.at([750,715]),city.at([725,1250]),city.at([1430,407])]
	stops.append(lift.position+Vector3(4.8,0,7.6))
	stops.append(city.at([764,1083]))
	stops.append(city.town_wall.walks[0][0])
	spawn(stops[0])
	overview()
	var args := OS.get_cmdline_user_args()
	# valroche-check=wall,signal walks only the ways whose names begin so.
	var chosen := PackedStringArray()
	for arg in args:
		if arg.begins_with("valroche-check="):chosen=arg.get_slice("=",1).split(",")
	if "valroche-check" in args or chosen:
		testing=true
		check_quay()
		check_lift()
		cases=[["gates",city.path_points(city.data.route)]]
		for j in 2:
			var path := city.stair_path(city.data.stairs[j])
			path.insert(0,city.polar(510,deg_to_rad(120 if j==0 else 60)))
			cases.append(["descent%d"%j,path.duplicate()])
			path.reverse()
			cases.append(["ascent%d"%j,path])
		for i in city.town_wall.walks.size():cases.append(["wall walk %d"%i,city.town_wall.walks[i]])
		var tower: Dictionary=city.houses.homes[120]
		var climb := PackedVector3Array()
		for p in tower.plan.climb:climb.append(tower.node.to_global(Vector3(p[0],p[1],p[2])))
		cases.append(["signal tower",climb])
		var back := Array(city.data.roads[18][0]).filter(func(p): return p[0]<1360 and p[0]>150)
		back.reverse()
		cases.append(["bridges",city.path_points(Array(city.data.roads[17][0]).filter(func(p): return p[0]<1360 and p[0]>150)+[[1365,1250],[1365,1368]]+back)])
		cases.append(["lower dock",PackedVector3Array([city.at([788,1250]),city.at([788,1148]),stops[5]])])
		cases.append(["upper dock",PackedVector3Array([city.at([750,986]),city.at([750,1067]),stops[6]])])
		if chosen:cases=cases.filter(func(c: Array) -> bool: return Array(chosen).any(func(k: String) -> bool: return c[0].begins_with(k)))
		next_case()
	for arg in args:
		# Through every door, across the hall and up all the stairs. valroche-rooms=28,77 takes these houses only.
		if arg.begins_with("valroche-rooms"):
			testing=true
			var asked := arg.get_slice("=",1).split(",") if "=" in arg else PackedStringArray()
			for number: int in city.houses.homes:
				if asked and not str(number) in asked:continue
				var home: Dictionary=city.houses.homes[number]
				var path := PackedVector3Array()
				for p in home.plan.walk:path.append(home.node.to_global(Vector3(p[0],p[1],p[2])))
				cases.append(["house %d"%number,path])
			next_case()
		if arg.begins_with("valroche-solid"):
			testing=true
			audit(arg.get_slice("=",1).split(",") if "=" in arg else PackedStringArray())
		if arg=="valroche-people":
			testing=true
			failures+=people.check()
			print("VALROCHE failures=",failures)
			get_tree().quit(1 if failures else 0)
		# valroche-fps=23 measures at night.
		if arg.begins_with("valroche-fps"):
			shooting=true
			measure()
		if arg.begins_with("valroche-shot="):
			shooting=true
			capture(arg.get_slice("=",1))

## Does what is seen inside agree with what stops the hero? Every free place of every floor is tried
## twice: "ghost" is a place inside a visible thing, "wall of air" is a place nothing visible takes.
func audit(asked: PackedStringArray) -> void:
	const STEP := .3
	var wide := CapsuleShape3D.new()
	wide.radius=.4
	wide.height=1.8
	var slim := CapsuleShape3D.new()
	slim.radius=.3
	slim.height=1.7
	var thin := CapsuleShape3D.new()
	thin.radius=.22
	thin.height=1.3
	var ghosts := {}
	var airs := {}
	for number: int in city.houses.homes:
		if asked and not str(number) in asked:continue
		var home: Dictionary=city.houses.homes[number]
		city.houses.show_now(number,home.node.global_position)
		# The visible meshes on a layer of their own.
		var seen: Array[RID]=[]
		var names := {}
		for mesh: MeshInstance3D in home.node.find_children("*","MeshInstance3D",true,false):
			if not mesh.mesh or str(mesh.name).begins_with("Door") or str(mesh.name).begins_with("Flame") or str(mesh.name).begins_with("Daylight") or str(mesh.name).begins_with("leaves"):continue
			var shape := mesh.mesh.create_trimesh_shape()
			if not shape:continue
			shape.backface_collision=true
			var body := StaticBody3D.new()
			body.collision_layer=1<<9
			body.collision_mask=0
			var part := CollisionShape3D.new()
			part.shape=shape
			body.add_child(part)
			mesh.add_child(body)
			seen.append(body.get_rid())
			names[body.get_rid()]=str(mesh.get_parent().get_meta(&"kind","?")) if home.things and home.things.is_ancestor_of(mesh) else str(mesh.name)
		await get_tree().physics_frame
		await get_tree().physics_frame
		var space := get_world_3d().direct_space_state
		var tried := 0
		var ghost := 0
		var air := 0
		for room: Array in home.plan.rooms+[["yard",-home.half.x-3.2,home.half.x+3.2,-home.half.y-3.2,home.half.y+3.2,0.0]]:
			var yard: bool=room[0]=="yard"
			var x: float=room[1]+.2
			while x<room[2]-.2:
				var z: float=room[3]+.2
				while z<room[4]-.2:
					if yard and absf(x)<home.half.x+.5 and absf(z)<home.half.y+.5:
						z+=STEP
						continue
					var foot: Vector3=home.node.to_global(Vector3(x,room[5],z))
					if yard:foot.y=city.ground(foot.x,foot.z)
					var floor_ray := PhysicsRayQueryParameters3D.create(foot+Vector3.UP*.6,foot+Vector3.DOWN*.3,1)
					if space.intersect_ray(floor_ray):
						tried+=1
						var query := PhysicsShapeQueryParameters3D.new()
						query.shape=wide
						query.collision_mask=1
						query.transform=Transform3D(Basis(),foot+Vector3.UP*1.0)
						var hit := space.intersect_shape(query,1)
						if hit:
							# A brush in passing does not count.
							query.shape=slim
							hit=space.intersect_shape(query,1)
							if not hit:
								z+=STEP
								continue
						query.collision_mask=1<<9
						if hit and not yard:
							# Blocked: is there anything to see?
							query.shape=wide
							query.transform.origin=foot+Vector3.UP*1.05
							if not space.intersect_shape(query,1):
								air+=1
								var key := str(hit[0].collider.get_parent().get_meta(&"kind",hit[0].collider.get_parent().name))
								airs[key]=airs.get(key,0)+1
								if asked:print("AIR ",number," ",room[0]," ",Vector3(x,room[5],z)," ",key)
						elif not hit:
							query.shape=thin
							query.transform.origin=foot+Vector3.UP*1.0
							var ghosts_here := space.intersect_shape(query,1)
							if ghosts_here:
								ghost+=1
								var key: String=names.get(ghosts_here[0].rid,"?")
								if yard:key="outside "+key
								ghosts[key]=ghosts.get(key,0)+1
								if asked:print("GHOST ",number," ",room[0]," ",Vector3(x,room[5],z)," ",key)
					z+=STEP
				x+=STEP
		if ghost+air:print("VALROCHE solid house ",number," tried ",tried," ghosts ",ghost," walls of air ",air)
		if home.things:
			home.things.free()
			home.things=null
			home.lights=null
	print("VALROCHE ghosts ",ghosts)
	print("VALROCHE walls of air ",airs)
	get_tree().quit(1 if ghosts or airs else 0)

## Paving must stay at harbour level even where the grid extends under the town.
func check_quay() -> void:
	var misplaced := 0
	for row: PackedVector3Array in city.quays:
		for p in row:
			if p.z<=city.rim_line(p.x) and not is_equal_approx(p.y,city.port_level(p.x,p.z)):
				misplaced+=1
	print("VALROCHE misplaced quay vertices under cliff=",misplaced)
	if misplaced:failures+=1

func check_lift() -> void:
	var ok := not lift.operate(stops[0])
	for i in 2:
		ok=lift.operate(stops[5]) and not lift.operate(stops[5]) and ok
		for frame in 1080:
			lift.tick(1.0/60)
			if lift.phase==lift.Phase.RAISING:
				ok=ok and absf(lift.cargo.position.y-lift.deck.position.y-.13)<.01
		ok=ok and lift.delivered==i+1 and lift.cargo.position.z< -5 and lift.cargo.position.y>21
		ok=lift.operate(stops[6]) and ok
		for frame in 750:lift.tick(1.0/60)
		ok=ok and lift.phase==lift.Phase.READY and lift.cargo.position.z>5
	print("VALROCHE cargo cycles ",lift.delivered," success=",ok)
	if not ok:failures+=1

func _exit_tree() -> void:
	graphics.restore()

## 0 in the dead of night, 1 in full day.
func daylight() -> float:
	return smoothstep(5.0,7.5,people.hour)*(1.0-smoothstep(18.0,20.5,people.hour))

func lighting() -> void:
	var day := daylight()
	if night!=(day<.4) or not lit:
		night=day<.4
		city.town_wall.night(night)
		city.houses.night(night)
	lit=true
	# The sun reddens towards the evening, then the moon takes over from the same side.
	var low := 1.0-absf(day*2.0-1.0)
	sun.light_color=Color("#86aeef").lerp(Color("#ffdcae").lerp(Color("#ff9a5c"),low*.7),smoothstep(.0,.35,day))
	sun.light_energy=lerpf(.24,1.45,day)
	env.ambient_light_color=Color("#7a93cb").lerp(Color("#aab8d6"),day)
	env.ambient_light_energy=lerpf(.23,.30,day)
	env.background_color=Color("#1f2734").lerp(Color("#6f7780"),day).lerp(Color("#7a5a4c"),low*.35)
	env.fog_light_color=env.background_color
	env.fog_density=lerpf(.0009,.0003,day)

func _process(delta: float) -> void:
	air.tick(delta,people.hour,1.0-daylight(),camera.global_position)

func overview() -> void:
	free=true
	camera.position=Vector3(0,357,386)
	camera.look_at(Vector3(0,18,91))

func spawn(p: Vector3) -> void:
	actor.position=p+Vector3.UP*.24
	actor.velocity=Vector3.ZERO
	elapsed=0
	distance=0
	frames=0
	index=1
	free=false
	camera.rotation=Vector3(-.08,-PI/2,0)
	camera.position=actor.position+Vector3.UP*1.65

func next_case() -> void:
	if cases.is_empty():
		print("VALROCHE failures=",failures)
		get_tree().quit(1 if failures else 0)
		testing=false
		return
	var task: Array=cases.pop_front()
	current=task[0]
	auto_path=task[1]
	spawn(auto_path[0])
	if current.begins_with("house"):city.houses.show_now(int(current.get_slice(" ",1)),actor.position)

func finish_walk(ok: bool) -> void:
	print("VALROCHE ",current,"  ",ok,"  seconds=%.2f metres=%.2f "%[elapsed,distance],actor.position," waypoint ",index)
	if not ok and actor.get_slide_collision_count():
		var bump := actor.get_last_slide_collision()
		print("VALROCHE stopped by ",(bump.get_collider() as Node).get_path()," at ",bump.get_position()-actor.position," short of the point by ",auto_path[index]-actor.position," normal ",bump.get_normal())
	auto_path.clear()
	if testing and current=="gates":
		if elapsed<180 or elapsed>300:failures+=1
	if not ok:failures+=1
	if testing:next_case()

func _unhandled_input(event: InputEvent) -> void:
	if testing or shooting:return
	if event is InputEventKey and event.pressed and not event.echo:
		var key: int = event.keycode
		if key==KEY_F2:
			people.hour=23.0 if daylight()>.5 else 11.0
			lighting()
		if key==KEY_T:
			people.hour=fposmod(people.hour+1.0,24.0)
			lighting()
		if key==KEY_F4:
			if free:
				free=false
				camera.rotation=Vector3(-.09,-PI/2,0)
			else:overview()
		if key==KEY_F and not free:lift.operate(actor.position)
		if key>=KEY_1 and key<=KEY_8:
			auto_path.clear()
			spawn(stops[key-KEY_1])
			if key!=KEY_1:camera.rotation.y=0
		if key==KEY_6 or key==KEY_7:
				camera.look_at(lift.position+Vector3(0,2 if key==KEY_6 else 22,0))
		if key==KEY_R:
			if auto_path.size():auto_path.clear()
			else:
				current="gates"
				auto_path=city.path_points(city.data.route)
				spawn(auto_path[0])
	if event is InputEventMouseMotion and event.button_mask&MOUSE_BUTTON_MASK_RIGHT:
		camera.rotation.y-=event.relative.x*.004
		camera.rotation.x=clampf(camera.rotation.x-event.relative.y*.004,-1.54,1.45)

func _physics_process(delta: float) -> void:
	if shooting:return
	lift.tick(delta)
	if Engine.get_physics_frames()%20==0:lighting()
	var input := Vector3(float(Input.is_physical_key_pressed(KEY_D))-float(Input.is_physical_key_pressed(KEY_A)),0,float(Input.is_physical_key_pressed(KEY_S))-float(Input.is_physical_key_pressed(KEY_W)))
	var fast := Input.is_key_pressed(KEY_SHIFT)
	var dir := input.rotated(Vector3.UP,camera.rotation.y).normalized()
	if free and not testing:
		dir.y=float(Input.is_physical_key_pressed(KEY_E))-float(Input.is_physical_key_pressed(KEY_Q))
		camera.position+=dir*delta*(100 if fast else 38)
	if not free or testing or auto_path.size():
		frames+=1
		if auto_path.size():
			dir=Vector3.ZERO
			if frames>15:
				while index<auto_path.size() and city.flat(actor.position-auto_path[index]).length()<.08:
					index+=1
				if index==auto_path.size():
					finish_walk(actor.is_on_floor() and absf(actor.position.y-auto_path[-1].y)<.28)
					return
				dir=city.flat(auto_path[index]-actor.position).normalized()
				if not free:camera.rotation.y=atan2(-dir.x,-dir.z)
				if elapsed>(60 if current.begins_with("house") else 500) or absf(actor.position.y-auto_path[index].y)>14:
					finish_walk(false)
					return
		var speed := 6.0 if fast and auto_path.is_empty() else SPEED
		actor.velocity=dir*speed+Vector3.UP*minf(0,actor.velocity.y-20*delta)
		var origin := actor.position
		actor.move_and_slide()
		if dir!=Vector3.ZERO:
			elapsed+=delta
			distance+=actor.position.distance_to(origin)
		if actor.position.y<-.5 and not testing:spawn(stops[0])
		if not free:camera.position=actor.position+Vector3.UP*1.65
	if not testing:
		var state := "Обзор  ·  WASD, Q/E высота" if free else "Пешком  ·  WASD, Shift бег"
		label.text="ВАЛЬРОШ   %02d:%02d   /   %s    ·    ПКМ обзор    ·    F4 режим    ·    F2 день/ночь    ·    T час вперёд\n1 Ворота    2 Рынок    3 Венец    4 Порт    5 Стрельбище    6/7 Подъёмник ↓/↑    8 Лестница на стену    R Маршрут\n%.1f м   ·   %.1f с   ·   отметка %+.1f м"%[int(people.hour),int(fmod(people.hour,1.0)*60),state,distance,elapsed,actor.position.y]

		if not free:
			if lift.station(actor.position):label.text+="\n"+lift.status()
			var nearest := 17.0
			var place := ""
			for b in city.data.buildings:
				var d := actor.position.distance_to(city.at(b.entry))
				if d<nearest:
					nearest=d
					place="№ %03d · %s · %.0f м до входа"%[b.id,b.name,d]
			if place:label.text+="\n"+place
			var who: String=people.nearest(actor.position)
			if who:label.text+="    ·    "+who

## Frame time at places players stand and look from. Needs a real graphics card.
func measure() -> void:
	var at_hour := 11.0
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("valroche-fps="):at_hour=float(arg.get_slice("=",1))
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	label.hide()
	RenderingServer.viewport_set_measure_render_time(get_viewport().get_viewport_rid(),true)
	print("VALROCHE fps on ",RenderingServer.get_video_adapter_name()," at ",get_viewport().size)
	var tavern: Node3D=city.houses.homes[77].node
	var views := [["road",stops[0],Vector3(0,40,0)],["gate",city.polar(505,PI),Vector3(0,42,0)],["ring",city.polar(330,1.32),city.polar(326,1.9)],
		["market",stops[1],Vector3(0,50,0)],["crown",city.polar(240,2.2),Vector3(-15,50,0)],["dock",stops[3],Vector3(0,40,0)],
		["tavern",tavern.to_global(Vector3(-1,.2,4)),tavern.to_global(Vector3(-6,1.5,-5))],["overview",Vector3(0,355,386),Vector3(0,18,91)]]
	for view in views:
		camera.position=view[1]+Vector3.UP*1.7
		camera.look_at(view[2])
		people.hour=17.0 if view[0]=="tavern" else at_hour
		lighting()
		await get_tree().create_timer(2.5).timeout
		var begun := Time.get_ticks_usec()
		var count := 0
		var worst := 0.0
		var last := begun
		var gpu := 0.0
		while last-begun<2000000:
			await get_tree().process_frame
			var now := Time.get_ticks_usec()
			worst=maxf(worst,(now-last)/1000.0)
			last=now
			count+=1
			gpu+=RenderingServer.viewport_get_measured_render_time_gpu(get_viewport().get_viewport_rid())
		print("VALROCHE fps %-9s people %2d  %4d   worst frame %.1f ms   gpu %.1f ms   draws %d   triangles %.2f M"%[view[0],people.shown.size(),count*1000000/(last-begun),worst,gpu/count,
			RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)/1000000.0])
	print("VALROCHE video memory %.0f MB"%(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_VIDEO_MEM_USED)/1048576.0))
	get_tree().quit()

## The height of a grown man's eyes above the ground.
func eye(x: float,z: float,high: float=1.7) -> Vector3:
	return Vector3(x,city.ground(x,z)+high,z)

func capture(folder: String) -> void:
	label.hide()
	var gate: Vector3=city.polar(530,PI)
	var crown: Vector3=city.polar(198,PI)
	var only := PackedStringArray()
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("only="):only=arg.get_slice("=",1).split(",")
	var shots := [
		["overview",Vector3(0,357,386),Vector3(0,18,91)],
		["harbour",Vector3(0,135,355),Vector3(0,10,174)],
		["stairs",Vector3(112,31,214),Vector3(86,12,188)],
		["dock",lift.position+Vector3(8,5,13),lift.position+Vector3(0,2,1)],
		["market",Vector3(30,62,132),Vector3(0,36,79)],
		["walk",eye(-17,104),eye(1,81,3)],
		["lift",lift.position+Vector3(16,19,30),lift.position+Vector3(0,15,0)],
		["landing",lift.position+Vector3(-3,28,-13),lift.position+Vector3(0,23,-3)],
		["gate",gate+Vector3(-27,9.5,15),gate+Vector3(0,5.5,0)],
		["gate-night",gate+Vector3(-24,3.2,7),gate+Vector3(0,5,0)],
		["gate-town",gate+Vector3(15,6.2,-3.4),gate+Vector3(0,3.6,1.6)],
		["forest-gate",city.polar(530,0)+Vector3(27,8,15),city.polar(530,0)+Vector3(0,6.5,0)],
		["forest-gate-town",city.polar(530,0)+Vector3(-17,6.2,-5),city.polar(530,0)+Vector3(0,4.6,1)],
		["wall-stairs",city.town_wall.walks[0][1].lerp(city.town_wall.walks[0][3],.4)*Vector3(.90,1,.90)+Vector3.UP*4,city.town_wall.walks[0][1].lerp(city.town_wall.walks[0][3],.55)],
		["wall-walk",city.town_wall.walks[0][3]+Vector3.UP*1.7,city.town_wall.walks[0][5]+Vector3.UP*1.2],
		["wall-tower",city.town_wall.walks[0][5].lerp(city.town_wall.walks[0][6],.3)+Vector3.UP*1.7,city.town_wall.walks[0][6].lerp(city.town_wall.walks[0][5],.3)+Vector3.UP*1.5],
		["crown",crown+Vector3(-17,4.2,7),crown+Vector3(0,4.6,0)],
		["crown-wall",city.polar(216,-2.45)+Vector3.UP*2.5,city.polar(198,-2.75)+Vector3(0,2.5,0)],
		["cathedral",eye(-52,1),Vector3(-20,57,0)],
		["cathedral-south",eye(8,29),Vector3(-8,55,0)],
		["park",city.polar(300,-.6)+Vector3.UP*5,city.polar(244,-.8)+Vector3.UP],
		["arena",city.at([870,870])+Vector3.UP*6,city.at([832,914])],
		["cliff",Vector3(-60,30,250),Vector3(-40,12,165)],
		["cliff-yard",eye(-112,202.5,3),eye(-150,192,3)],
		["cliff-lane",eye(150,200),eye(185,193,3)],
		["stairs-foot",eye(-62,199),eye(-92,190,5)],
		["cliff-foot",eye(58,193),eye(30,172,8)],
		["cliff-cape",Vector3(205,26,260),Vector3(275,10,165)],
		["range",city.at([1385,440],33),city.at([1425,310],25)],
		["forest",city.at([1490,610],28),city.at([1640,440],28)],
		["well",city.at([764,980])+Vector3.UP*2,city.at([749,958])+Vector3.UP],
		["street-night",city.polar(330,1.32)+Vector3.UP*2.2,city.polar(326,1.7)+Vector3.UP*2.4],
		["street-ring",city.polar(292,2.05)+Vector3.UP*2,city.polar(300,2.45)+Vector3.UP*1.4],
		["street-forge",city.polar(425,-2.2)+Vector3.UP*2,city.polar(418,-1.95)+Vector3.UP*1.2],
		["street-radial",city.at([540,235])+Vector3.UP*1.8,city.at([590,320])+Vector3.UP*3],
		["street-market",city.at([660,866])+Vector3.UP*2,city.at([780,872])+Vector3.UP*1.2],
		["street-quay",city.at([600,1372],5),city.at([740,1392],3.4)],
		["street-port",city.at([486,1403],10),city.at([410,1352],3)],
		["street-high",city.polar(300,.98)+Vector3(-4,13,6),city.polar(300,.72)],
		["street-graves",city.at([462,716])+Vector3.UP*6,city.at([506,696])+Vector3.UP],
		["harbour-night",Vector3(100,20,300),Vector3(150,10,235)],
		["market-hall",eye(17,113,2.5),eye(0,84,2)],
		["signal-stairs",city.houses.homes[120].node.to_global(Vector3(-27,9,9)),city.houses.homes[120].node.to_global(Vector3(-6,12,0))],
		["signal-top",city.houses.homes[120].node.to_global(Vector3(-7.9,26.2,-1.2)),city.houses.homes[120].node.to_global(Vector3(30,16,-60))],
		["signal",Vector3(160,8,277),Vector3(177,14,248)],
		["wall",city.polar(530,2.62)+Vector3(-34,15,30),city.polar(530,2.7)+Vector3(0,3,0)],
		["port-market",city.at([704,1364],6.4),city.at([775,1328],3.6)],
		["port-wynd",city.at([692,1377],4.9),city.at([690,1290],5.6)],
		["port-pier",city.at([562,1376],7.2),city.at([556,1440],3.2)],
		["port-quay",city.at([388,1379],4.8),city.at([290,1384],4.2)],
		["port-yard",city.at([330,1171])+Vector3.UP*2,city.at([385,1149])+Vector3.UP],
		["spoke-up",city.polar(396,1.047)+Vector3.UP*1.8,city.polar(320,1.047)+Vector3.UP*2],
		["spoke-down",city.polar(222,-2.094)+Vector3.UP*1.8,city.polar(330,-2.094)+Vector3.UP],
		["terrace",city.polar(424,2.6)+Vector3.UP*1.8,city.polar(395,2.9)+Vector3.UP*2],
		["roofs",city.polar(520,2.3)+Vector3.UP*26,city.polar(250,2.1)],
		["port-wynd-up",eye(-141.8,224),eye(-143,204,2)],
		["hills",city.polar(600,2.75)+Vector3.UP*14,city.polar(560,3.4)+Vector3.UP*2]]
	var sentry: Node3D=city.town_wall.rooms[0].room
	shots.append(["sentry",sentry.to_global(Vector3(-2.6,8.95,-.5)),sentry.to_global(Vector3(.6,8.1,.6))])
	# watch-<n> stands on the outer wall behind one of the watchmen.
	for name in only:
		if name.begins_with("watch-"):
			people.hour=11.0
			people.budget=1000000
			var at: Dictionary=people.state(people.folk.filter(func(one):return one.has("high"))[int(name.get_slice("-",1))])
			var ahead := Basis(Vector3.UP,at.yaw)*Vector3.FORWARD
			shots.append([name,at.p-ahead*4+Vector3.UP*2.2,at.p+ahead*3+Vector3.UP])
	# house-<number> looks at one building from the street, plain or with the light of the night.
	for name in only:
		if not name.begins_with("house-"):continue
		var b: Dictionary=city.data.buildings.filter(func(k):return int(k.id)==int(name.get_slice("-",1).get_slice("@",0)))[0]
		var centre: Vector3=city.at([b.x,b.y])
		var out: Vector3=city.flat(city.at(b.entry)-centre).normalized()
		var side := out.cross(Vector3.UP)*(-1 if name.ends_with("-left") else 1)
		shots.append([name,city.at(b.entry)+out*12+side*11+Vector3.UP*5.5,centre+Vector3.UP*4.2])
	# inside-<number>-<room> looks through a room from one corner to the other, -b from the next corner, -f towards the street.
	for name in only:
		if not name.begins_with("inside-"):continue
		var home: Dictionary=city.houses.homes[int(name.get_slice("-",1))]
		var room: Array=home.plan.rooms[int(name.get_slice("-",2).get_slice("@",0))]
		var turn := name.ends_with("-b")
		var from := Vector3(room[1]+.5 if turn else room[2]-.5,room[5]+1.9,room[4]-.5)
		var to := Vector3(room[2]-.5 if turn else room[1]+.5,room[5]+.7,room[3]+.5)
		# Under a roof the corners are too low to look from.
		if str(room[0]).begins_with("loft"):
			var long: bool=room[2]-room[1]>room[4]-room[3]
			var middle := Vector3((room[1]+room[2])*.5,room[5]+1.9,(room[3]+room[4])*.5)
			var along := Vector3((room[2]-room[1])*.5-.4,0,0) if long else Vector3(0,0,(room[4]-room[3])*.5-.4)
			from=middle+along*(1 if turn else -1)
			to=middle-along*(1 if turn else -1)+Vector3.DOWN*.9
		if name.ends_with("-f"):
			from=Vector3((room[1]+room[2])*.5-1.5,room[5]+1.7,room[3]+.6)
			to=Vector3((room[1]+room[2])*.5,room[5]+1.3,room[4])
		shots.append([name,home.node.to_global(from),home.node.to_global(to)])
	for name in only:
		if "@" in name and not name.begins_with("inside-"):
			for shot in shots.duplicate():
				if shot[0]==name.get_slice("@",0):shots.append([name,shot[1],shot[2]])
	people.set_process(false)
	# view=<name>:x,y,z,x,y,z looks from one point to another. settle=<frames> gives fog and particles time.
	var pause := 3
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("settle="):pause=int(arg.get_slice("=",1))
		if arg.begins_with("view="):
			var n := arg.get_slice(":",1).split_floats(",")
			var called := arg.get_slice("=",1).get_slice(":",0)
			shots.append([called,Vector3(n[0],n[1],n[2]),Vector3(n[3],n[4],n[5])])
			if only:only.append(called)
	for shot in shots:
		if only and not shot[0] in only:continue
		if shot[0]=="lift":
			lift.operate(stops[5])
			lift.tick(lift.TRANSFER)
			lift.tick(lift.TRAVEL*.5)
		if shot[0]=="landing":
			lift.tick(lift.TRAVEL*.5)
			lift.tick(lift.TRANSFER)
		# A shot may name its hour: crown@8
		people.hour=float(shot[0].get_slice("@",1).get_slice("-",0)) if "@" in shot[0] else (23.0 if shot[0].ends_with("night") else 11.0)
		lighting()
		camera.position=shot[1]
		camera.look_at(shot[2])
		if shot[0].begins_with("inside-") or shot[0].begins_with("house-"):city.houses.show_now(int(shot[0].get_slice("-",1).get_slice("@",0)),shot[1])
		camera.fov=78 if shot[0].begins_with("inside-") else 62
		people.tick(.016,true)
		people.tick(.016,true)
		for i in pause:await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var file := folder.path_join("valroche-"+shot[0]+".png")
		if get_viewport().get_texture().get_image().save_png(file)!=OK:failures+=1
	get_tree().quit(1 if failures else 0)
