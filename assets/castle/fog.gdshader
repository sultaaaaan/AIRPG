shader_type fog;
// Mist of the gothic towns: lies on the ground and the water in slow torn shreds.

// Height of the ground, how damp the place is, how deep the mist lies there. One texel is about five metres.
uniform sampler2D land : filter_linear, repeat_disable;
uniform sampler3D shreds : filter_linear, repeat_enable;
uniform float reach = 340.0;
uniform float thick = 0.06;
uniform float mist = 0.5;
uniform float sea = 0.5;
uniform vec3 tint : source_color = vec3(0.6, 0.66, 0.74);
// Light of the sky in the mist.
uniform vec3 glow : source_color = vec3(0.2, 0.22, 0.25);
uniform vec3 wind = vec3(0.55, 0.0, -0.2);
uniform bool fine = true;
uniform float shine = 1.0;
// It thins out around the hero: from, to, what is left.
uniform vec3 clearing = vec3(6.0, 26.0, 0.4);
uniform vec3 hero = vec3(0.0);
// The house next to the hero stays dry: middle and floor, direction of its side, half sizes and height.
uniform vec3 house = vec3(0.0);
uniform vec2 house_axis = vec2(1.0, 0.0);
uniform vec3 house_half = vec3(0.0);
uniform float base = 0.0;

void fog() {
	vec3 p = WORLD_POSITION;
	vec4 here = textureLod(land, p.xz / (reach * 2.0) + 0.5, 0.0);
	float high = p.y - here.r;
	float lie = exp(-max(high, 0.0) / here.b) * smoothstep(-3.0, -0.5, high);
	float amount = here.g * mix(mist, sea, here.a) * lie;
	if (amount > 0.004) {
		vec3 q = p - wind * TIME;
		float torn = textureLod(shreds, q * vec3(0.021, 0.05, 0.021), 0.0).r;
		if (fine) {
			torn = mix(torn, textureLod(shreds, q * vec3(0.067, 0.12, 0.067) + vec3(0.0, -TIME * 0.006, 0.3), 0.0).r, 0.35);
		}
		// The higher, the more gaps.
		amount *= smoothstep(0.36, 0.66, torn + 0.12 * lie) * 1.7;
	}
	amount *= mix(clearing.z, 1.0, smoothstep(clearing.x, clearing.y, distance(p, hero)));
	vec3 q = p - house;
	vec2 side = abs(vec2(dot(q.xz, house_axis), dot(q.xz, vec2(-house_axis.y, house_axis.x)))) - house_half.xz;
	float dry = step(max(side.x, side.y), 0.0) * step(-0.5, q.y) * step(q.y, house_half.y);
	DENSITY = mix(amount * thick, -base, dry);
	ALBEDO = tint;
	// The engine stores density times emission in steps of 1/511 and 1/255 and cuts off the rest, thin mist
	// would turn green. A random part of a step evens that out from frame to frame.
	float chance = fract(sin(dot(p + fract(TIME) * 7.3, vec3(12.99, 78.23, 37.72))) * 43758.55);
	EMISSION = glow * shine + chance * vec3(1.0 / 511.0, 1.0 / 511.0, 1.0 / 255.0) / max(DENSITY, 0.001);
}
