shader_type spatial;
render_mode cull_disabled;
#include "res://assets/castle/castle.gdshaderinc"

uniform sampler2D albedo_map : source_color, filter_linear_mipmap, repeat_disable;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = NORMAL;
	float sway = sin(TIME * 1.3 + world.x * 0.7 + world.z * 0.5) + 0.5 * sin(TIME * 2.9 + world.x * 2.1);
	VERTEX += vec3(0.018, 0.006, 0.012) * sway;
}

void fragment() {
	cut_window(FRAGCOORD, VIEW_MATRIX, VERTEX, IN_SHADOW_PASS);
	vec4 c = texture(albedo_map, UV);
	NORMAL = normalize((VIEW_MATRIX * vec4(world_normal, 0.0)).xyz);
	ALBEDO = c.rgb * COLOR.rgb * 2.0;
	ALPHA = c.a;
	ALPHA_SCISSOR_THRESHOLD = 0.42;
	ROUGHNESS = 0.8;
	SPECULAR = 0.1;
	AO = mix(0.35, 1.0, daylight(world));
}

void light() {
	float shade = LIGHT_IS_DIRECTIONAL ? daylight(world) : 1.0;
	float wrap = clamp(dot(NORMAL, LIGHT) * 0.75 + 0.25, 0.0, 1.0);
	DIFFUSE_LIGHT += wrap * ATTENUATION * LIGHT_COLOR * shade / PI;
}
