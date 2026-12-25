extends ColorRect

const Art := preload("res://scripts/ui/gothic_art.gd")

var serif := SystemFont.new()


func _ready() -> void:
	serif.font_names = PackedStringArray(["Georgia", "Times New Roman", "serif"])


func _draw() -> void:
	var scale_factor := minf(size.x / 1280.0, size.y / 720.0)
	draw_set_transform(Vector2(size.x * 0.235, size.y * 0.5), 0, Vector2.ONE * scale_factor)
	var cathedral := Art.tile(Art.PORTRAITS, 15)
	draw_texture_rect(cathedral, Rect2(-370, -390, 740, 740), false)
	for i in 180:
		var shade := Color("100f14", float(i) / 180.0)
		draw_rect(Rect2(-370, 95 + i, 740, 1.2), shade)
		draw_rect(Rect2(190 + i, -390, 1.2, 740), shade)
		draw_rect(Rect2(-191 - i, -390, 1.2, 740), shade)
	draw_rect(Rect2(-370, 275, 740, 80), Color("100f14"))
	var gold := Color("efcb91")
	draw_string(serif, Vector2(-250, 240), "A I R P G", HORIZONTAL_ALIGNMENT_CENTER, 500, 64, gold)
	for side in [-1, 1]:
		draw_line(Vector2(12 * side, 268), Vector2(150 * side, 268), Color("ac8255"))
	draw_colored_polygon(PackedVector2Array([Vector2(-5,268), Vector2(0,260), Vector2(5,268), Vector2(0,276)]), gold)
