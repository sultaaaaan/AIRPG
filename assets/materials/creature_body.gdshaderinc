// Shared by the solid and the see-through shader of characters and weapons.
// tools/blender/kit.py packs UV.x = (slot + (look + 0.5) / 64) / 16, keeps the
// baked shade * 0.8 in UV.y and the surface in metres in UV2. Looks are the kinds
// of the common atlas, assets/castle/atlas/atlas.json; the colour comes from the slot.

// Linear colours; the script converts them.
uniform vec4 recolor[16];
// Status colour (turned, charmed, ...); alpha is the strength.
uniform vec4 tint : source_color = vec4(1.0, 1.0, 1.0, 0.0);
uniform float flash : hint_range(0.0, 1.0) = 0.0;

uniform sampler2DArray albedo_atlas : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray normal_atlas : filter_linear_mipmap_anisotropic, repeat_enable;
// layer, metres per tile, relief, metal
uniform vec4 look[64];
uniform float detail = 1.0;

const int SLOT_GLOW = 11;

int slot_of(vec2 uv) {
	return clamp(int(uv.x * 16.0), 0, 15);
}

int look_of(vec2 uv) {
	return clamp(int(fract(uv.x * 16.0) * 64.0), 0, 63);
}

vec3 body_color(vec2 uv, vec2 metres, vec3 base) {
	float shade = uv.y * 1.25;
	vec4 custom = recolor[slot_of(uv)];
	vec3 color = mix(base, custom.rgb * shade, custom.a);
	vec4 kind = look[look_of(uv)];
	vec3 at = vec3(metres / kind.y, kind.x);
	vec4 texel = texture(albedo_atlas, at);
	// The atlas gives the pattern, the slot gives the colour.
	vec3 calm = textureLod(albedo_atlas, at, 9.0).rgb;
	vec3 pattern = texel.rgb / max(calm, vec3(0.02));
	// Rust and scratches stay quieter on steel than weave and pores elsewhere.
	pattern = mix(vec3(1.0), pattern, mix(0.9, 0.55, kind.w));
	color *= mix(vec3(1.0), pattern * mix(0.7, 1.12, texel.a), detail);
	// Old dirt gathers where little light comes.
	color = mix(color, color * vec3(0.80, 0.70, 0.58), 1.0 - smoothstep(0.35, 0.85, shade));
	return mix(color, tint.rgb * (0.35 + 0.65 * shade), tint.a);
}

// The models have no tangents: the slope of UV2 on the screen gives them.
vec3 body_normal(vec2 uv, vec2 metres, vec3 normal, vec3 vertex) {
	vec4 kind = look[look_of(uv)];
	vec2 bump = texture(normal_atlas, vec3(metres / kind.y, kind.x)).rg * 2.0 - 1.0;
	vec3 px = dFdx(vertex);
	vec3 py = dFdy(vertex);
	vec2 ux = dFdx(metres);
	vec2 uy = dFdy(metres);
	vec3 qx = cross(py, normal);
	vec3 qy = cross(normal, px);
	vec3 along = qx * ux.x + qy * uy.x;
	vec3 across = qx * ux.y + qy * uy.y;
	float size = max(dot(along, along), dot(across, across));
	if (size < 1e-20) {
		return normal;
	}
	float turn = dot(px, qx) < 0.0 ? -1.0 : 1.0;
	return normalize(normal + (along * bump.x + across * -bump.y) * inversesqrt(size) * kind.z * turn * detail);
}

float body_roughness(vec2 uv, vec2 metres) {
	vec4 kind = look[look_of(uv)];
	float rough = texture(normal_atlas, vec3(metres / kind.y, kind.x)).a;
	return mix(max(rough, 0.72), rough * 0.72, kind.w);
}

float body_metallic(vec2 uv) {
	return look[look_of(uv)].w * 0.35;
}

vec3 body_emission(vec2 uv, vec3 albedo, vec3 normal, vec3 view) {
	// A thin edge of light keeps figures apart from the dark ground.
	float rim = pow(1.0 - clamp(dot(normal, view), 0.0, 1.0), 3.0);
	vec3 light = albedo * rim * 0.30;
	if (slot_of(uv) == SLOT_GLOW) {
		light += albedo * 1.6;
	}
	light += tint.rgb * tint.a * 0.25;
	return mix(light, vec3(0.95, 0.35, 0.25), flash * 0.7);
}
