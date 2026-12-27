shader_type spatial;
render_mode cull_disabled;
#include "res://assets/castle/castle.gdshaderinc"
// Vertex colour: r grass, g fallen leaves.

uniform sampler2D grass_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D litter_map : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grass_bump : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D litter_bump : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	NORMAL = normalize(NORMAL);
	TANGENT = vec3(1.0, 0.0, 0.0);
	BINORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 p = world.xz;
	float big = texture(noise_map, p * 0.017).r;
	float mid = texture(noise_map, p * 0.053 + 0.37).r;
	float small = texture(noise_map, p * 0.19 + 0.71).r;
	vec4 grass = texture(grass_map, p / 5.0);
	vec4 litter = texture(litter_map, p / 6.5);
	float leaf = smoothstep(0.25, 0.45, litter.a);
	vec2 mix_in = COLOR.rg * 2.0;
	vec3 hue = mix(vec3(0.62, 0.70, 0.20), vec3(1.45, 1.12, 0.30), smoothstep(0.38, 0.66, mid));
	hue = mix(hue, vec3(1.75, 0.72, 0.16), smoothstep(0.58, 0.76, big * 0.55 + small * 0.45) * 0.85);
	hue *= mix(0.45, 1.3, smoothstep(0.25, 0.75, small * 0.5 + big * 0.5));
	vec3 green = grass.rgb * hue * 1.5;
	vec3 soil = texture(litter_map, p / 6.5 + 0.5).rgb;
	float fallen = smoothstep(0.75, 0.25, mix_in.g) ;
	float patch_leaf = smoothstep(fallen - 0.12, fallen + 0.25, mid * 0.6 + small * 0.5);
	vec3 earth = mix(mix(soil * vec3(0.95, 0.90, 0.88), vec3(0.030, 0.021, 0.015) * (0.6 + small), 0.65), litter.rgb * vec3(1.15, 1.05, 0.9), patch_leaf);
	float turf = smoothstep(0.35, 0.6, mix_in.r + (small - 0.5) * 0.9 + (grass.g - 0.2) * 0.6);
	ALBEDO = mix(earth, green, turf);
	NORMAL_MAP = mix(texture(litter_bump, p / 6.5).rgb, texture(grass_bump, p / 5.0).rgb, turf);
	NORMAL_MAP_DEPTH = 1.1;
	ROUGHNESS = 0.95;
	SPECULAR = 0.15;
	AO = mix(0.35, 1.0, daylight(world));
}

void light() {
	float shade = LIGHT_IS_DIRECTIONAL ? daylight(world) : 1.0;
	DIFFUSE_LIGHT += clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * ATTENUATION * LIGHT_COLOR * shade / PI;
}
