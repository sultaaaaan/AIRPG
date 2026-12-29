shader_type spatial;
render_mode unshaded, world_vertex_coords, cull_disabled, depth_draw_never, shadows_disabled;
// A lazy plume from a chimney, a ribbon turned to the camera. All plumes of the town are one MultiMesh.
// Instance: r phase, g thickness 0..1, b size.

uniform sampler2D noise_map : hint_default_white, filter_linear_mipmap, repeat_enable;
uniform vec3 wind = vec3(0.55, 0.0, -0.2);
uniform vec3 tint : source_color = vec3(0.3);
// Whose eyes the town is seen with: smoke between the camera and the hero thins out.
uniform vec3 hero = vec3(0.0, -1000.0, 0.0);
const float LIFE = 14.0;
varying flat vec3 plume;
varying vec3 world;

vec3 path(float t, float phase, float size) {
	vec3 across = normalize(vec3(-wind.z, 0.0, wind.x) + vec3(0.0001));
	float sway = sin(t * 5.0 - TIME * 0.45 + phase * 40.0) * 0.55 + sin(t * 11.0 - TIME * 0.8 + phase * 17.0) * 0.2;
	return vec3(0.0, 11.0 * size * pow(t, 0.8), 0.0) + wind * LIFE * pow(t, 1.35) + across * sway * t * size * 1.4;
}

void vertex() {
	plume = INSTANCE_CUSTOM.rgb;
	float t = UV.y;
	vec3 p = MODEL_MATRIX[3].xyz + path(t, plume.r, plume.b);
	vec3 along = path(t + 0.03, plume.r, plume.b) - path(max(t - 0.03, 0.0), plume.r, plume.b);
	vec3 side = normalize(cross(along, CAMERA_POSITION_WORLD - p) + vec3(0.0001));
	float wide = mix(0.2, 3.0, pow(t, 0.75)) * plume.b;
	world = p + side * (UV.x * 2.0 - 1.0) * wide;
	// A cold chimney costs no pixels.
	VERTEX = plume.g > 0.01 ? world : MODEL_MATRIX[3].xyz;
	NORMAL = vec3(0.0, 1.0, 0.0);
}

void fragment() {
	float t = UV.y;
	float flow = pow(t, 0.8) * 1.3 - TIME * 1.1 / LIFE;
	float slow = texture(noise_map, vec2(UV.x * 0.22 + plume.r * 7.0, flow * 0.8)).r;
	float fine = texture(noise_map, vec2(UV.x * 0.6 + plume.r * 3.0 + slow * 0.25, flow * 1.9 - TIME * 0.02)).r;
	float x = (UV.x * 2.0 - 1.0) + (slow - 0.5) * 1.5 * smoothstep(0.0, 0.35, t);
	float edge = max(0.0, 1.0 - x * x * 1.6) * smoothstep(1.0, 0.7, abs(UV.x * 2.0 - 1.0));
	float body = mix(1.0, smoothstep(0.18, 0.68, slow * 0.55 + fine * 0.45), smoothstep(0.0, 0.3, t));
	float fade = smoothstep(0.0, 0.006, t) * pow(1.0 - t, 0.9);
	// Clear air around the hero and on the way to the camera.
	vec3 way = hero - CAMERA_POSITION_WORLD;
	float k = clamp(dot(world - CAMERA_POSITION_WORLD, way) / max(dot(way, way), 0.0001), 0.0, 1.0);
	float open = smoothstep(1.5, 5.0, distance(world, CAMERA_POSITION_WORLD + way * k));
	ALBEDO = tint * mix(0.85, 1.15, t) * mix(0.8, 1.2, fine);
	ALPHA = clamp(edge * body * fade * open * plume.g * 0.95, 0.0, 1.0);
}
