// Linear colours; the script converts them.
uniform vec4 recolor[16];
// Status colour (turned, charmed, ...); alpha is the strength.
uniform vec4 tint : source_color = vec4(1.0, 1.0, 1.0, 0.0);
uniform float flash : hint_range(0.0, 1.0) = 0.0;

const int SLOT_METAL = 5;
const int SLOT_GOLD = 6;
const int SLOT_GLOW = 11;
const int SLOT_DARK_METAL = 14;

int slot_of(vec2 uv) {
	return clamp(int(uv.x * 16.0), 0, 15);
}

vec3 body_color(vec2 uv, vec3 base) {
	vec4 custom = recolor[slot_of(uv)];
	vec3 color = mix(base, custom.rgb * uv.y, custom.a);
	color *= 1.12; // the filmic tonemapper darkens mid tones
	return mix(color, tint.rgb * (0.35 + 0.65 * uv.y), tint.a);
}

bool is_metal(vec2 uv) {
	int slot = slot_of(uv);
	return slot == SLOT_METAL || slot == SLOT_GOLD || slot == SLOT_DARK_METAL;
}

float slot_roughness(vec2 uv) {
	return is_metal(uv) ? 0.42 : 0.88;
}

float slot_metallic(vec2 uv) {
	return is_metal(uv) ? 0.3 : 0.0;
}

vec3 body_emission(vec2 uv, vec3 albedo, vec3 normal, vec3 view) {
	float rim = pow(1.0 - clamp(dot(normal, view), 0.0, 1.0), 3.0);
	vec3 light = albedo * rim * 0.35;
	if (slot_of(uv) == SLOT_GLOW) {
		light += albedo * 1.4;
	}
	light += tint.rgb * tint.a * 0.25;
	return mix(light, vec3(0.95, 0.35, 0.25), flash * 0.7);
}
