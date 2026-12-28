shader_type spatial;
render_mode cull_back, specular_schlick_ggx;
#include "res://assets/castle/castle.gdshaderinc"
// Standing water of the gothic style: peat-dark, slow ripples, fallen leaves on top.

uniform sampler2D litter_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 deep : source_color = vec3(0.035, 0.055, 0.045);
uniform vec3 shallow : source_color = vec3(0.16, 0.17, 0.10);

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = NORMAL;
}

float swell(vec2 p) {
	return texture(noise_map, p * 0.09 + TIME * vec2(0.006, 0.004)).r + texture(noise_map, p * 0.17 - TIME * vec2(0.005, 0.009)).r;
}

void fragment() {
	vec2 p = world.xz;
	float e = 0.12;
	float here = swell(p);
	vec3 slope = normalize(vec3(here - swell(p + vec2(e, 0.0)), 1.7, here - swell(p + vec2(0.0, e))));
	if (world_normal.y > 0.5) {
		NORMAL = normalize((VIEW_MATRIX * vec4(slope, 0.0)).xyz);
	}
	vec4 litter = texture(litter_map, p / 6.5 + 0.2);
	float gather = smoothstep(0.56, 0.80, texture(noise_map, p * 0.045 + 0.4).r);
	float leaf = smoothstep(0.55, 0.75, litter.a) * gather;
	float glint = smoothstep(0.95, 1.35, here);
	ALBEDO = mix(mix(deep, shallow, glint * 0.7), litter.rgb * 0.9, leaf);
	ALPHA = mix(0.74, 1.0, leaf);
	ROUGHNESS = mix(0.32, 0.9, leaf);
	SPECULAR = 0.35;
}
