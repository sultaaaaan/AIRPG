shader_type spatial;
render_mode cull_disabled;
// Generated models carry the colour slot in UV.x, the baked shade in UV.y and
// their default colour in COLOR. recolor[slot].a replaces the default colour.
#include "creature_body.gdshaderinc"

void fragment() {
	ALBEDO = body_color(UV, COLOR.rgb);
	ROUGHNESS = slot_roughness(UV);
	METALLIC = slot_metallic(UV);
	EMISSION = body_emission(UV, ALBEDO, NORMAL, VIEW);
}
