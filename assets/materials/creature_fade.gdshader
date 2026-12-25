shader_type spatial;
render_mode depth_prepass_alpha, cull_disabled;
// Same look as creature.gdshader with transparency (ghosts, gas, corpses).
#include "creature_body.gdshaderinc"

uniform float alpha : hint_range(0.0, 1.0) = 1.0;

void fragment() {
	ALBEDO = body_color(UV, COLOR.rgb);
	ROUGHNESS = slot_roughness(UV);
	METALLIC = slot_metallic(UV);
	EMISSION = body_emission(UV, ALBEDO, NORMAL, VIEW);
	ALPHA = alpha;
}
