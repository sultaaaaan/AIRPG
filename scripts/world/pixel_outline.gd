extends MeshInstance3D

# Keep the HUD and camera picking in window coordinates.
@export_range(1, 8) var pixel_size: int = 2

func _ready() -> void:
	visible = false
	if RenderingServer.get_current_rendering_method() != "forward_plus" or DisplayServer.get_name() == "headless":
		return

	var outline := ShaderMaterial.new()
	outline.shader = load("res://assets/materials/pixel_outline.gdshader")
	outline.render_priority = -128
	material_override = outline
	outline.set_shader_parameter("pixel_size", pixel_size)
	visible = true
