extends "res://scripts/world/city_prototype.gd"

const Quarter = preload("res://scripts/world/weavers_map.gd")
var view := Camera3D.new()
var selected := 19
var angle := -.46
var zoom := 1.0
var elevation := .43
var dragging := false
var quarter: Quarter

func _init() -> void:
	# The base controller constructs a map with detached nodes before _ready.
	for node in [city.shop,city.arena,city.surface,city.sky,city.bones]:
		node.free()
	city.free()
	quarter = Quarter.new()
	city = quarter

func _ready() -> void:
	super()
	add_child(view)
	view.fov = 38
	for i in 4:
		var h: Dictionary = quarter.houses[Quarter.IDS[i]]
		places[i] = h.root.to_global(Vector3(0,.12,h.d+2.16))
	# Alt + 5 to Alt + 8 replace the sights of the prototype.
	for i in 4:
		if quarter.later.has(Quarter.LATER[i]):
			var h: Dictionary = quarter.houses[Quarter.LATER[i]]
			places[4+i] = h.root.to_global(Vector3(0,.12,h.d+2.16))
	places[8] = quarter.shop.to_global(Vector3(0,10.68,0))
	$DayNight.cycle_seconds = 1800
	$DayNight.set_hour(10)
	var env: Environment = $WorldEnvironment.environment
	env.ssao_enabled = RenderingServer.get_current_rendering_method()=="forward_plus"
	env.ssao_radius = 1.6
	env.ssao_intensity = 2.9
	env.ssao_light_affect = .55
	status.position.y = 43
	for flag in flags:
		if flag.begins_with("house-check"):
			var check := preload("res://tools/house_check.gd").new()
			add_child(check)
			check.run.call_deferred(self)
	if "weavers-bench" in flags:
		var bench := preload("res://tools/weavers_bench.gd").new()
		add_child(bench)
		bench.run.call_deferred(self)
	if "weavers-test" in flags or "weavers-frames" in flags:
		var test := preload("res://tools/weavers_smoke.gd").new()
		add_child(test)
		test.run.call_deferred(self)

func _process(delta: float) -> void:
	quarter.survey = view.current
	# The rear wall of the shop stands between the orbit camera and the house.
	quarter.houses[19].root.visible = not (view.current and selected==20 and cos(angle)>.12)
	# The armoury and the pottery face each other across a narrow lane.
	for pair in [[14,24],[24,14]]:
		if quarter.later.has(pair[0]) and quarter.later.has(pair[1]):
			quarter.houses[pair[1]].root.visible = not (view.current and selected==pair[0] and cos(angle)>.12)
	if $ArenaCamera/PixelOutline.material_override:
		$ArenaCamera/PixelOutline.visible = not view.current
	quarter.camera_arm = camera_arm()
	super(delta)
	# Keep the prototype pedestrians in the lane south of the working yards.
	for i in quarter.actors.size():
		quarter.actors[i].position.z = 324.0+(i%6)*.72
	if not is_instance_valid(_local_player) or overview.current or walking:
		return
	var night: float = $DayNight.night_amount()
	if quarter.shop_glass:
		quarter.shop_glass.albedo_color = Color(1,1,1,lerpf(.16,.10,night))
	if quarter.warehouse_glass:
		quarter.warehouse_glass.albedo_color = Color(1,1,1,lerpf(.16,.10,night))
	if quarter.workshop_glass:
		quarter.workshop_glass.albedo_color = Color(1,1,1,lerpf(.16,.10,night))
	for pane in quarter.panes:
		if pane:
			pane.albedo_color = Color(1,1,1,lerpf(.16,.10,night))
	if quarter.home_glass:
		quarter.home_glass.albedo_color = Color(1,1,1,lerpf(.16,.10,night))
	for lamp in quarter.lamps:
		lamp.visible = $DayNight.is_dark()
	if view.current:
		status.text = "Осмотр  ·  %s     ЛКМ вращать   Колесо масштаб   F4 вернуться"%quarter.houses[selected].title
		return
	var place := "Ткацкий квартал"
	if quarter.current_house:
		place = "%s  ·  этаж %d"%[quarter.houses[quarter.current_house].title,quarter.current_floor+1]
	status.text = place+"   •   Alt + 1 Лавка   2 Дом   3 Склад   4 Мастерская   5 Посуда   6 Столярная   7 Красильня   8 Кузница\nCtrl + 1 Дом с квартирами   2 Оружейная кузница   3 Гончарная   4 Тележники   5 Скрипичный мастер   6 Ковровщики   7 Резчик   8 Конюшня   9 Колокольный мастер\nCtrl + Shift + 1 Кукольный театр   2 Таверна   3 Стеклодув   4 Лучник   5 Алхимик   6 Шляпник   7 Портные\nCtrl + Shift + 8 Пекарня   9 Книжная лавка   0 Чайный склад\nCtrl + Alt + 1 Ювелир\nF2 День / ночь    F4 Осмотр    F6 Дверь лавки    F9 План    F10 Подсказки"

func focus() -> void:
	var h: Dictionary = quarter.houses[selected]
	var center: Vector3 = h.root.global_position + Vector3.UP*h.levels.size()*1.43
	var orbit := Vector3(sin(angle),elevation,cos(angle)).normalized()
	if selected==1:
		center.y = h.root.global_position.y+lerpf(2.6,3.9,smoothstep(.4,1.0,zoom))
	elif selected==21:
		center.y = h.root.global_position.y+lerpf(2.58,2.88,smoothstep(.5,1.0,zoom))
	elif selected==20:
		center.y = h.root.global_position.y+lerpf(2.2,6.07,smoothstep(.5,1.0,zoom))
	elif selected==19:
		center.y = h.root.global_position.y+lerpf(1.94,4.0,smoothstep(.48,1.0,zoom))
	var distance: float = 31.2 if selected in [19,20] else 44.0
	if selected==21:
		distance = 23.8
	if quarter.later.has(selected):
		center.y = h.root.global_position.y+lerpf(2.2,quarter.later[selected].focus_height,smoothstep(.5,1.0,zoom))
		distance = quarter.later[selected].orbit
	view.position = center+h.root.global_basis*orbit*distance*zoom
	view.look_at(center)
	view.current = true

func _input(event: InputEvent) -> void:
	if not is_instance_valid(_local_player) or get_tree().paused:
		return
	if event is InputEventKey and event.pressed and not event.echo and not master_mode and not _local_player.in_combat:
		if event.keycode==KEY_F4 and not event.alt_pressed and not overview.current:
			if view.current:
				dragging = false
				arena_camera.current = true
			else:
				walk(0)
				var dist := INF
				for id in quarter.houses:
					var a: Node3D = quarter.houses[id].root
					var r := a.global_position.distance_to(_local_player.position)
					if r<dist:
						dist = r
						selected = id
				focus()
			get_viewport().set_input_as_handled()
			return
		# Ctrl + 1 to Ctrl + 9 lead to the houses that have no place among the Alt keys, with Shift to the next ten, with Alt to those after.
		if event.ctrl_pressed and ((event.physical_keycode>=KEY_1 and event.physical_keycode<=KEY_9) or (event.shift_pressed and event.physical_keycode==KEY_0)):
			var place: int = 4+(9 if event.physical_keycode==KEY_0 else event.physical_keycode-KEY_1)+(19 if event.alt_pressed else 9 if event.shift_pressed else 0)
			var id: int = Quarter.LATER[place] if place<Quarter.LATER.size() else 0
			if quarter.later.has(id):
				var h: Dictionary = quarter.houses[id]
				view.current = false
				arena_camera.current = true
				walk(0)
				jump_to(h.root.to_global(Vector3(0,.12,h.d+2.16)))
			get_viewport().set_input_as_handled()
			return
		if event.keycode==KEY_F2:
			$DayNight.set_hour(10 if $DayNight.is_dark() else 23)
			get_viewport().set_input_as_handled()
			return
	if view.current:
		if event is InputEventMouseButton:
			if event.button_index==MOUSE_BUTTON_LEFT:
				dragging = event.pressed
			elif event.pressed and event.button_index in [MOUSE_BUTTON_WHEEL_UP,MOUSE_BUTTON_WHEEL_DOWN]:
				zoom = clampf(zoom*(.91 if event.button_index==MOUSE_BUTTON_WHEEL_UP else 1.1),.5,1.6)
				focus()
			get_viewport().set_input_as_handled()
			return
		if event is InputEventMouseMotion and dragging:
			angle -= event.relative.x*.007
			elevation = clampf(elevation+event.relative.y*.005,-.06,1.7)
			focus()
			return
	super(event)
