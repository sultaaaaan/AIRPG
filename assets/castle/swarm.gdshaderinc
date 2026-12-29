// Swarms of Valroche: flies over the fish, moths at the lamps, fireflies in the grass.
// Nothing is counted on the processor. INSTANCE_CUSTOM: number of the swarm, phase, size 0..1, temper 0..1.

// 0 flies, 1 moths, 2 fireflies.
uniform int kind = 0;
// Middle of every swarm and how much of it is there, 0..1.
uniform vec4 spots[12];
// The least half width on the screen, pixels.
uniform float least = 1.4;
// More light for fireflies, TAA takes most of it away.
uniform float boost = 1.0;

varying flat vec3 tint;
varying flat float power;
varying flat float beat;

vec3 dice(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973));
	q += dot(q, q.yxz + 33.33);
	return fract((q.xxy + q.yzz) * q.zyx) * 2.0 - 1.0;
}

// Hangs in the air, then darts to the next place. Some of the places are the fish itself.
vec3 fly(float t, float seed) {
	float i = floor(t);
	float f = smoothstep(0.35, 1.0, fract(t));
	vec3 a = dice(vec2(i, seed));
	vec3 b = dice(vec2(i + 1.0, seed));
	vec3 p = mix(a, b, f) + 0.07 * vec3(sin(t * 9.0 + seed), sin(t * 13.0), cos(t * 11.0 + seed));
	return vec3(p.x * 0.7, max(p.y * 0.45, -0.22), p.z * 0.55);
}

// Uneven rings around the flame, now and then right through it.
vec3 moth(float t, float seed, float temper) {
	float a = t * mix(1.6, 3.4, temper) * (temper > 0.5 ? 1.0 : -1.0) + seed;
	float r = mix(0.30, 0.95, fract(seed * 1.7)) * (0.72 + 0.28 * sin(t * 1.3 + seed)) + 0.07 * sin(t * 7.0 + seed);
	return vec3(cos(a) * r, 0.24 * sin(a * 1.4 + seed) + 0.10 * sin(t * 5.3 + seed) - 0.05, sin(a) * r);
}

vec3 firefly(float t, float seed) {
	vec3 home = dice(vec2(seed, 7.0)) * vec3(2.1, 0.55, 2.1);
	return home + vec3(sin(t * 0.31 + seed) + 0.4 * sin(t * 0.83), 0.45 * sin(t * 0.47 + seed * 2.0), cos(t * 0.27 + seed * 1.3) + 0.4 * cos(t * 0.71)) * 0.55;
}

vec3 path(float t, float seed, float temper) {
	return kind == 0 ? fly(t * mix(1.6, 2.8, temper), seed) : kind == 1 ? moth(t, seed, temper) : firefly(t, seed);
}

void vertex() {
	vec4 spot = spots[int(INSTANCE_CUSTOM.x + 0.5)];
	float seed = INSTANCE_CUSTOM.y * 61.0;
	float temper = INSTANCE_CUSTOM.w;
	float t = TIME + INSTANCE_CUSTOM.y * 100.0;
	vec3 offset = path(t, seed, temper);
	vec3 from = (VIEW_MATRIX * vec4(spot.xyz + offset, 1.0)).xyz;
	vec3 pace = (VIEW_MATRIX * vec4((path(t + 0.02, seed, temper) - offset) / 0.02, 0.0)).xyz;
	// Half the length of the creature, metres.
	float size;
	if (kind == 0) {
		size = mix(0.013, 0.018, INSTANCE_CUSTOM.z);
		tint = vec3(0.012, 0.010, 0.008);
		power = 0.92;
	} else if (kind == 1) {
		// A few moths among midges, lit by the lamp they circle.
		size = INSTANCE_CUSTOM.z > 0.62 ? 0.026 : 0.010;
		tint = vec3(0.85, 0.52, 0.22) * clamp(0.24 / (0.06 + dot(offset, offset)), 0.10, 0.9);
		power = INSTANCE_CUSTOM.z > 0.62 ? 0.95 : 0.7;
	} else {
		size = mix(0.05, 0.065, INSTANCE_CUSTOM.z);
		tint = vec3(0.62, 0.72, 0.20);
		float glow = smoothstep(0.05, 1.0, sin(t * mix(0.7, 1.3, temper) + seed));
		power = 0.95 * glow;
	}
	beat = kind == 1 ? 0.35 + 0.65 * abs(sin(t * 34.0)) : 1.0;
	power *= spot.w;
	float pixel = 2.0 * (PROJECTION_MATRIX[3][3] > 0.5 ? 1.0 : -from.z) / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	float wide = max(size, pixel * least * (kind == 2 ? 2.7 : kind == 0 ? 1.8 : 1.4));
	vec2 along = length(pace.xy) > 0.001 ? normalize(pace.xy) : vec2(1.0, 0.0);
	float stretch = kind == 0 ? 1.0 + min(length(pace.xy) * 0.35, 1.3) : 1.0;
	vec2 corner = VERTEX.xy * wide * vec2(stretch, 1.0);
	if (power < 0.004 || from.z > -0.25) {
		corner = vec2(0.0);
	}
	VERTEX = from + vec3(along * corner.x + vec2(-along.y, along.x) * corner.y, 0.0);
	NORMAL = vec3(0.0, 0.0, 1.0);
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float a;
	float cover = 1.0;
	vec3 shade = tint;
	if (kind == 2) {
		float d = length(p);
		a = exp(-d * d * 60.0) + 0.30 * pow(max(0.0, 1.0 - d), 2.2);
		cover = 0.0;
	} else {
		// A body and two wings, those of a moth widen to the back.
		float wings = kind == 1 ? beat : 0.75;
		float body = 1.0 - smoothstep(0.7, 1.0, length(p * vec2(1.05, kind == 1 ? 5.0 : 2.0)));
		float back = kind == 1 ? 0.55 - 0.45 * p.x : 0.6;
		float wing = (1.0 - smoothstep(0.75, 1.0, abs(p.y) / (wings * back))) * (1.0 - smoothstep(0.5, 0.7, abs(p.x + 0.15)));
		a = max(body, wing * (kind == 1 ? 0.75 : 0.5));
		if (kind == 0) {
			// Grey glass of the wings, or black flies are lost on black mud.
			shade = mix(vec3(0.11, 0.09, 0.07), tint, body);
		}
	}
	a *= power;
	ALBEDO = shade;
#ifdef SOLID
	if (a < 0.3) {
		discard;
	}
#else
	a *= boost;
	ALPHA = min(a, 1.0) * cover;
	PREMUL_ALPHA_FACTOR = a;
#endif
}
