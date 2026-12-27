extends RefCounted
## Give the mixer time to drop its playback references before a headless test quits.
static func drain(tree: SceneTree) -> void:
	tree.paused = true
	for player in tree.root.find_children("*", "AudioStreamPlayer3D", true, false):
		player.stop()
	# --fixed-fps accelerates scene timers, but the mixer runs in real time.
	var deadline := Time.get_ticks_msec() + 350
	while Time.get_ticks_msec() < deadline:
		OS.delay_msec(5)
		await tree.process_frame
