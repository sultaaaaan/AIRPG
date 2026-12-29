// Shared by every castle material: painted daylight and the window around the hero.
// Vertex colours are stored at half strength, so 0.5 is neutral.

uniform vec3 hero = vec3(0.0, -1000.0, 0.0);
uniform float window_size = 0.0;
uniform float window_near = 1.5;
// The map cameras are orthogonal, the camera of Game is not.
uniform bool perspective = false;
// The test arena hides geometry for the viewer, not for light sources.
uniform bool preserve_window_shadows = false;
uniform sampler2D light_map : hint_default_white, filter_linear, repeat_disable;
uniform sampler2D noise_map : hint_default_white, filter_linear_mipmap_anisotropic, repeat_enable;
// The storey the hero is on, house_half is its inside. Everything above storey.y goes, so do the outer walls
// between the camera and the room: from storey.z inside of them, down to the height storey.x.
uniform vec3 house_middle = vec3(0.0);
uniform vec2 house_axis = vec2(1.0, 0.0);
uniform vec2 house_half = vec2(0.0);
uniform vec2 house_eye = vec2(0.0);
uniform vec3 storey = vec3(0.0);
varying vec3 world;
varying vec3 world_normal;

// Pixel of the reference picture this point falls on, 0..1 over the light map.
float daylight(vec3 p) {
	vec2 pixel = vec2(960.0 + 20.0 * p.x, 540.0 + 11.547 * p.z - 16.33 * p.y);
	return texture(light_map, (pixel + vec2(960.0, 540.0)) / vec2(3840.0, 2160.0)).r;
}

// Only the storey of the hero is left of the house.
void cut_storeys() {
	if (house_half.x > 0.0) {
		vec2 p = world.xz - house_middle.xz;
		p = vec2(dot(p, house_axis), dot(p, vec2(-house_axis.y, house_axis.x)));
		vec2 out_by = abs(p) - house_half;
		if (max(out_by.x, out_by.y) < 2.3 && world.y > storey.x) {
			// The sides that look at the camera.
			vec2 facing = step(vec2(0.22), sign(p) * house_eye);
			bool wall = (facing.x > 0.5 && out_by.x > -storey.z) || (facing.y > 0.5 && out_by.y > -storey.z);
			if (world.y > storey.y || wall) {
				discard;
			}
		}
	}
}

// Opens the walls between the camera and the hero, dithered.
void cut_window(vec4 frag, mat4 view, vec3 vertex, bool shadow_pass) {
	cut_storeys();
	if (shadow_pass && preserve_window_shadows) {
		return;
	}
	if (window_size > 0.0) {
		vec3 h = (view * vec4(hero, 1.0)).xyz;
		float near = vertex.z - h.z;
		vec2 axis = perspective ? h.xy * (vertex.z / h.z) : h.xy;
		float d = length((vertex.xy - axis) * vec2(1.0, 0.85));
		if (near > window_near && world.y > hero.y - 0.4 && d < window_size) {
			float keep = smoothstep(window_size * 0.55, window_size, d);
			float dither = fract(52.9829189 * fract(dot(floor(frag.xy), vec2(0.06711056, 0.00583715))));
			if (keep <= dither) {
				discard;
			}
		}
	}
}
