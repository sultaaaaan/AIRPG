// Body of atlas.gdshader and atlas_solid.gdshader.
#include "res://assets/castle/castle.gdshaderinc"

// The castle look of stone.gdshader from one atlas: a whole building is one surface.
// UV2.x holds the number of the look, see atlas.json.

// CastleAtlas.MOST_KINDS
const int KINDS = 64;
uniform sampler2DArray albedo_atlas : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normal_atlas : filter_linear_mipmap_anisotropic, repeat_enable;
// tint, metres per tile
uniform vec4 look_tint[KINDS];
// relief, moss, stains, glow
uniform vec4 look_wear[KINDS];
uniform float look_layer[KINDS];
uniform float detail = 0.62;
varying flat int kind;

void vertex() {
	world = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	world_normal = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
	kind = clamp(int(round(UV2.x)), 0, KINDS - 1);
}

void fragment() {
#ifndef SOLID
	cut_window(FRAGCOORD, VIEW_MATRIX, VERTEX, IN_SHADOW_PASS);
#endif
	vec4 tint = look_tint[kind];
	vec4 wear = look_wear[kind];
	vec3 uv = vec3(UV / tint.w, look_layer[kind]);
	vec4 base = texture(albedo_atlas, uv);
	vec3 calm = textureLod(albedo_atlas, uv, 7.0).rgb;
	base.rgb = mix(calm, base.rgb, detail);
	vec4 bump = texture(normal_atlas, uv);
	vec3 colour = base.rgb * tint.rgb * COLOR.rgb * 2.0;
	float broad = texture(noise_map, world.xz * 0.021 + world.y * vec2(0.013, 0.031)).r;
	float fine = texture(noise_map, vec2(world.x + world.z, world.y * 0.9 + world.x * 0.4) * 0.11).r;
	colour *= mix(0.74, 1.26, broad) * mix(0.86, 1.14, fine);
	float side = 1.0 - abs(world_normal.y);
	float streak = texture(noise_map, vec2((world.x - world.z) * 0.12 + world.x * 0.05, world.y * 0.012)).r;
	colour *= 1.0 - wear.z * side * smoothstep(0.50, 0.78, streak);
	float green = smoothstep(0.56, 0.80, streak * 0.55 + fine * 0.5) * side + smoothstep(0.55, 0.8, broad * 0.5 + fine * 0.5) * max(world_normal.y, 0.0);
	colour = mix(colour, dot(colour, vec3(0.4, 0.45, 0.15)) * vec3(1.35, 1.12, 0.42), clamp(green, 0.0, 1.0) * wear.y);
	ALBEDO = colour;
	NORMAL_MAP = bump.rgb;
	NORMAL_MAP_DEPTH = wear.x;
	ROUGHNESS = bump.a;
	SPECULAR = 0.25;
	AO = mix(0.45, 1.0, base.a) * mix(0.35, 1.0, daylight(world));
	EMISSION = colour * wear.w;
}

void light() {
	float shade = LIGHT_IS_DIRECTIONAL ? daylight(world) : 1.0;
	float d = clamp(dot(NORMAL, LIGHT), 0.0, 1.0);
	DIFFUSE_LIGHT += d * ATTENUATION * LIGHT_COLOR * shade / PI;
	float h = pow(clamp(dot(NORMAL, normalize(LIGHT + VIEW)), 0.0, 1.0), 14.0);
	SPECULAR_LIGHT += h * d * ATTENUATION * LIGHT_COLOR * shade * 0.018 * SPECULAR_AMOUNT;
}
