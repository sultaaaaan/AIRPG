shader_type spatial;
render_mode depth_prepass_alpha, cull_disabled;
// Same look as creature.gdshader with transparency (ghosts, gas, corpses).
#include "creature_body.gdshaderinc"

uniform float alpha : hint_range(0.0, 1.0) = 1.0;

void fragment() {
	ALBEDO = body_color(UV, UV2, COLOR.rgb);
	NORMAL = body_normal(UV, UV2, NORMAL, VERTEX);
	ROUGHNESS = body_roughness(UV, UV2);
	METALLIC = body_metallic(UV);
	EMISSION = body_emission(UV, ALBEDO, NORMAL, VIEW);
	ALPHA = alpha;
}
