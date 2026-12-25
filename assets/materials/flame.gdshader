shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
// Stylised fire: hot at the bottom, orange at the tips, swaying in the wind.
// `sway` = 0 turns it into plain glowing glass (lanterns).

uniform vec3 core_color : source_color = vec3(1.0, 0.87, 0.45);
uniform vec3 tip_color : source_color = vec3(1.0, 0.36, 0.08);
uniform float base_height = 0.0;
uniform float flame_height = 1.0;
uniform float sway = 0.12;
uniform float phase = 0.0;
uniform float strength : hint_range(0.0, 1.0) = 1.0;

varying float rise;

void vertex() {
	rise = clamp((VERTEX.y - base_height) / flame_height, 0.0, 1.0);
	float t = TIME * 5.0 + phase;
	float bend = rise * rise * sway * flame_height;
	VERTEX.x += sin(t + VERTEX.y * 7.0) * bend;
	VERTEX.z += cos(t * 0.83 + VERTEX.y * 6.0) * bend;
	VERTEX.y += sin(t * 1.7 + VERTEX.x * 12.0) * bend * 0.8;
}

void fragment() {
	ALBEDO = mix(core_color, tip_color, smoothstep(0.15, 0.95, rise)) * mix(0.25, 1.0, strength);
}
