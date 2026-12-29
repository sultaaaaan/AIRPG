shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, skip_vertex_transform;
// Waves against the quay of Valroche. One material draws the bursts, the other the foam along the stones.
// INSTANCE_CUSTOM of a burst: number of the burst, what it is (0 drop, 0.5 spray, 1 foam), two dice.

// The strip of foam: UV.x metres along the stone, UV.y 0 at the stone, 1 at the open water.
uniform bool shore = false;
// Foot of every burst and its age in seconds, below zero there is none.
uniform vec4 bursts[4];
// Away from the stone (x, z), height in metres, a dice.
uniform vec4 looks[4];
uniform vec3 wind = vec3(0.55, 0.0, -0.2);
uniform vec3 tint : source_color = vec3(0.6);
uniform float least = 0.9;

varying flat int sort;
varying flat float power;
varying flat float seed;
varying vec2 place;

float dice(vec2 p) {
	vec3 q = fract(vec3(p.xyx) * 0.1031);
	q += dot(q, q.yzx + 33.33);
	return fract((q.x + q.y) * q.z);
}

float cloud(vec2 p) {
	vec2 i = floor(p);
	vec2 f = p - i;
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(dice(i), dice(i + vec2(1.0, 0.0)), f.x), mix(dice(i + vec2(0.0, 1.0)), dice(i + vec2(1.0, 1.0)), f.x), f.y);
}

void vertex() {
	NORMAL = vec3(0.0, 0.0, 1.0);
	if (shore) {
		sort = 3;
		power = 1.0;
		seed = 0.0;
		vec3 p = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
		place = p.xz;
		VERTEX = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
	} else {
		int n = int(INSTANCE_CUSTOM.x + 0.5);
		vec4 burst = bursts[n];
		vec4 look = looks[n];
		sort = int(INSTANCE_CUSTOM.y * 2.0 + 0.5);
		vec2 d = INSTANCE_CUSTOM.zw;
		seed = d.x * 37.0 + look.w * 11.0;
		vec3 out_ = vec3(look.x, 0.0, look.y);
		vec3 side = vec3(-look.y, 0.0, look.x);
		float high = look.z;
		float swing = fract(d.y * 7.31 + look.w) * 2.0 - 1.0;
		float t = burst.w;
		power = 0.0;
		vec2 corner = VERTEX.xy;
		if (sort == 2) {
			// Foam spreads over the water and melts.
			float grow = 0.35 + (1.0 - exp(-t * 1.6)) * (0.55 + 0.5 * high);
			power = t < 0.0 ? 0.0 : smoothstep(0.1, 0.5, t) * (1.0 - smoothstep(0.8, 3.8, t)) * 0.5;
			vec3 p = burst.xyz + out_ * (0.35 * grow + corner.y * grow * 1.1) + side * corner.x * grow * 1.9;
			p.y = 0.035;
			place = p.xz;
			VERTEX = (VIEW_MATRIX * vec4(power > 0.0 ? p : burst.xyz, 1.0)).xyz;
		} else {
			t -= 0.16 * d.y;
			// The middle of the burst goes the highest.
			float up = sqrt(19.6 * high * mix(0.25, 1.0, d.x) * (1.0 - 0.55 * swing * swing));
			vec3 speed = vec3(0.0, up, 0.0) + side * swing * (0.6 + 0.55 * high) + out_ * mix(0.15, 1.0, fract(d.x * 5.7));
			vec3 p = burst.xyz + side * swing * 0.45 + out_ * 0.08;
			float size;
			vec3 pace;
			if (sort == 0) {
				p += speed * t + vec3(0.0, -4.9, 0.0) * t * t + wind * 0.5 * t * t;
				pace = speed - vec3(0.0, 9.8 * t, 0.0);
				size = mix(0.009, 0.024, fract(d.y * 3.7));
				power = t > 0.0 && p.y > 0.0 ? 0.85 : 0.0;
			} else {
				// Torn spray hangs a little and goes with the wind.
				float slow = (1.0 - exp(-t * 3.2)) / 3.2;
				p += speed * 0.95 * slow + wind * t * 0.8 - vec3(0.0, 1.1 * t * t, 0.0);
				pace = vec3(0.0, 1.0, 0.0);
				size = mix(0.28, 0.5, d.y) * (0.45 + 1.2 * t) * (0.6 + 0.4 * high);
				power = t > 0.0 ? smoothstep(0.0, 0.10, t) * (1.0 - smoothstep(0.25, 1.15, t)) * 0.42 : 0.0;
			}
			vec3 from = (VIEW_MATRIX * vec4(p, 1.0)).xyz;
			vec3 v = (VIEW_MATRIX * vec4(pace, 0.0)).xyz;
			float pixel = 2.0 * (PROJECTION_MATRIX[3][3] > 0.5 ? 1.0 : -from.z) / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
			size = max(size, pixel * least);
			vec2 along = length(v.xy) > 0.001 ? normalize(v.xy) : vec2(0.0, 1.0);
			float stretch = sort == 0 ? 1.0 + min(length(v.xy) * 0.3, 1.6) : 1.25;
			corner *= power > 0.0 ? size * vec2(stretch, 1.0) : vec2(0.0);
			place = VERTEX.xy;
			VERTEX = from + vec3(along * corner.x + vec2(-along.y, along.x) * corner.y, 0.0);
		}
	}
}

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float a;
	if (sort == 3) {
		// Every few seconds the water climbs the stone and slides back.
		float breath = 0.5 + 0.5 * sin(TIME * 0.9 + cloud(place * 0.13) * 9.0);
		float reach = mix(0.35, 1.25, breath * cloud(place * 0.35 + TIME * 0.05));
		float lace = cloud(place * 3.2 + vec2(TIME * 0.16, 0.0)) * 0.6 + cloud(place * 8.0 - TIME * 0.21) * 0.4;
		a = smoothstep(reach, reach * 0.2, UV.y) * smoothstep(0.38, 0.75, lace) * 0.45;
	} else if (sort == 2) {
		float lace = cloud(place * 3.6 + seed) * 0.6 + cloud(place * 9.0 - seed) * 0.4;
		a = (1.0 - smoothstep(0.35, 1.0, length(p))) * smoothstep(0.36, 0.66, lace);
	} else if (sort == 1) {
		float d = length(p);
		a = pow(max(0.0, 1.0 - d), 1.3) * smoothstep(0.25, 0.75, cloud(p * 3.5 + seed) * 0.6 + cloud(p * 8.0 + seed) * 0.4) * 1.6;
	} else {
		a = 1.0 - smoothstep(0.5, 1.0, length(p));
	}
	ALBEDO = tint * (sort == 0 ? 1.15 : 1.0);
	ALPHA = clamp(a, 0.0, 1.0) * power;
}
