shader_type spatial;
render_mode cull_disabled;
// Characters, weapons and worn armour. recolor[slot].a replaces the default colour.
#include "creature_body.gdshaderinc"

void fragment() {
	ALBEDO = body_color(UV, UV2, COLOR.rgb);
	NORMAL = body_normal(UV, UV2, NORMAL, VERTEX);
	ROUGHNESS = body_roughness(UV, UV2);
	METALLIC = body_metallic(UV);
	EMISSION = body_emission(UV, ALBEDO, NORMAL, VIEW);
}
