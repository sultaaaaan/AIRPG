shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, skip_vertex_transform;
// Every flame is one quad that turns to the eye, made by scripts/world/valroche_fire.gd.
// VERTEX is the foot of the flame for all four corners, UV the corner (-1..1, 0..1), UV2 the size in metres,
// COLOR.r what it is: 0 fire, 1/4 candle, 2/4 halo, 3/4 spark. COLOR.g tells quads of one fire apart.
#include "res://assets/castle/castle.gdshaderinc"

uniform float strength = 1.0;

varying flat vec2 kind_seed;

float hash(float n) {
	return fract(sin(n * 78.233) * 43758.5453);
}

void vertex() {
	int kind = int(COLOR.r * 4.0 + 0.5);
	vec3 foot = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float seed = hash(dot(foot, vec3(0.317, 0.713, 0.531)) + COLOR.g * 3.7);
	vec3 to = CAMERA_POSITION_WORLD - foot;
	float away = length(to);
	to /= max(away, 0.001);
	vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), to + vec3(0.0001, 0.0, 0.0)));
	vec3 facing = cross(to, side);
	// Seen from above a flame leans back a little, or nothing of it would be left.
	vec3 up = normalize(mix(vec3(0.0, 1.0, 0.0), facing, 0.45));
	vec2 size = UV2;
	if (kind == 2) {
		foot += (facing * (UV.y - 0.5) * size.y);
		foot += side * UV.x * size.x * 0.5;
	} else if (kind == 3) {
		// A spark now and then, the rest of the time its quad has no area.
		float turn = TIME * (0.42 + 0.2 * seed) + seed * 9.0;
		float life = fract(turn);
		float cast = hash(floor(turn) + seed * 31.0);
		float grain = (cast > 0.45 && away < 18.0) ? 0.011 * (1.0 - life * 0.6) : 0.0;
		vec3 drift = side * (cast - 0.7) * 2.0 + side * sin(life * 9.0 + seed * 40.0) * 0.12;
		foot += vec3(0.0, size.y * (0.35 + 1.5 * life), 0.0) + drift * size.x * (0.35 + life * 0.6);
		foot += (side * UV.x + facing * (UV.y * 2.0 - 1.0) * 1.5) * grain;
		seed = life;
	} else {
		foot += side * UV.x * size.x * 0.5 + up * UV.y * size.y;
	}
	// Clear of the logs and coals it stands on.
	foot += to * size.x * (kind == 0 ? 0.22 : (kind == 2 && size.x < 0.6 ? 0.35 : 0.0));
	kind_seed = vec2(float(kind), seed);
	world = foot;
	world_normal = to;
	VERTEX = (VIEW_MATRIX * vec4(foot, 1.0)).xyz;
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	cut_storeys();
	if (window_size > 0.0) {
		// The window towards the hero opens for flames as for the wall behind them, without dither.
		vec3 h = (VIEW_MATRIX * vec4(hero, 1.0)).xyz;
		vec2 axis = perspective ? h.xy * (VERTEX.z / h.z) : h.xy;
		if (VERTEX.z - h.z > 1.5 && world.y > hero.y - 0.4 && length((VERTEX.xy - axis) * vec2(1.0, 0.85)) < window_size * 0.8) {
			discard;
		}
	}
	int kind = int(kind_seed.x + 0.5);
	float seed = kind_seed.y;
	float x = UV.x;
	float y = UV.y;
	vec3 colour;
	float alpha;
	if (kind == 0) {
		float t = TIME * (0.9 + 0.25 * seed);
		// Slow tongues, quick ragged edges, both rise.
		float slow = texture(noise_map, vec2(x * 0.13 + seed * 7.3, y * 0.15 - t * 0.21)).r - 0.52;
		float quick = texture(noise_map, vec2(x * 0.30 + seed * 3.1, y * 0.24 - t * 0.47)).r - 0.52;
		float bent = x + slow * 1.5 * y + 0.07 * y * sin(TIME * 3.1 + seed * 40.0);
		float wide = mix(0.80, 0.30, smoothstep(0.05, 0.95, y)) * smoothstep(-0.10, 0.14, y);
		float heat = 1.0 - abs(bent) / wide;
		heat += (slow * 1.7 + quick * 1.5) * (0.30 + 1.1 * y) - 0.95 * y * y;
		heat *= smoothstep(1.0, 0.82, y) * smoothstep(1.0, 0.8, abs(x));
		alpha = smoothstep(0.02, 0.34, heat) * smoothstep(0.0, 0.10, y);
		// Darker veins run up through the body of the fire.
		float core = clamp(heat * 0.95 - y * 0.42 + quick * 1.5 + slow * 0.7, 0.0, 1.0);
		colour = mix(vec3(0.50, 0.055, 0.006), vec3(1.05, 0.25, 0.025), smoothstep(0.0, 0.36, core));
		colour = mix(colour, vec3(1.65, 0.82, 0.20), smoothstep(0.34, 0.95, core));
		alpha *= mix(0.84, 0.97, core);
	} else if (kind == 1) {
		float beat = TIME * 2.3 + seed * 50.0;
		float sway = sin(beat) * 0.10 + sin(beat * 2.7) * 0.05;
		float tall = y / (0.90 + 0.07 * sin(beat * 1.9 + 1.0));
		float wide = 0.62 * sqrt(clamp(tall * 1.9, 0.0, 1.0)) * pow(clamp(1.0 - tall, 0.0, 1.0), 0.72);
		float body = 1.0 - abs(x - sway * y * y * 2.2) / max(wide, 0.001);
		alpha = smoothstep(0.0, 0.45, body);
		colour = mix(vec3(1.2, 0.40, 0.05), vec3(1.9, 1.25, 0.55), smoothstep(0.1, 0.75, body) * smoothstep(1.05, 0.45, tall));
		// Dark around the wick, a breath of blue below.
		alpha *= mix(0.45, 1.0, smoothstep(0.03, 0.30, tall));
		colour = mix(vec3(0.30, 0.34, 0.62), colour, smoothstep(0.02, 0.22, tall));
	} else if (kind == 2) {
		float r = length(vec2(x, y * 2.0 - 1.0));
		float glow = clamp(1.0 - r, 0.0, 1.0);
		glow *= glow * sqrt(glow);
		alpha = glow * (0.55 + 0.03 * sin(TIME * 5.3 + seed * 40.0) + 0.03 * sin(TIME * 8.9 + seed * 9.0));
		colour = vec3(1.15, 0.52, 0.15);
	} else {
		alpha = 1.0 - smoothstep(0.5, 1.0, seed);
		colour = mix(vec3(1.9, 0.85, 0.22), vec3(0.9, 0.16, 0.02), seed);
	}
	ALBEDO = colour * strength;
	ALPHA = alpha;
}
