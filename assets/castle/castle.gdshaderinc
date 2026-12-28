// Shared by every castle material: painted daylight and the window around the hero.
// Vertex colours are stored at half strength, so 0.5 is neutral.

uniform vec3 hero = vec3(0.0, -1000.0, 0.0);
uniform float window_size = 0.0;
// The map cameras are orthogonal, the camera of Game is not.
uniform bool perspective = false;
uniform sampler2D light_map : hint_default_white, filter_linear, repeat_disable;
uniform sampler2D noise_map : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 world;
varying vec3 world_normal;

// Pixel of the reference picture this point falls on, 0..1 over the light map.
float daylight(vec3 p) {
	vec2 pixel = vec2(960.0 + 20.0 * p.x, 540.0 + 11.547 * p.z - 16.33 * p.y);
	return texture(light_map, (pixel + vec2(960.0, 540.0)) / vec2(3840.0, 2160.0)).r;
}

// Opens the walls between the camera and the hero, dithered.
void cut_window(vec4 frag, mat4 view, vec3 vertex) {
	if (window_size > 0.0) {
		vec3 h = (view * vec4(hero, 1.0)).xyz;
		float near = vertex.z - h.z;
		vec2 axis = perspective ? h.xy * (vertex.z / h.z) : h.xy;
		float d = length((vertex.xy - axis) * vec2(1.0, 0.85));
		if (near > 1.5 && world.y > hero.y - 0.4 && d < window_size) {
			float keep = smoothstep(window_size * 0.55, window_size, d);
			float dither = fract(52.9829189 * fract(dot(floor(frag.xy), vec2(0.06711056, 0.00583715))));
			if (keep <= dither) {
				discard;
			}
		}
	}
}
