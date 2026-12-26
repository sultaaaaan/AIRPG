extends RefCounted
## Give the mixer time to drop its playback references before a headless test quits.
static func drain(tree: SceneTree) -> void:
	tree.paused = true
	for player in tree.root.find_children("*", "AudioStreamPlayer3D", true, false):
		player.stop()
	await tree.create_timer(0.35, true, false, true).timeout
