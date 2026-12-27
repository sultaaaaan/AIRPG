shader_type spatial;
render_mode cull_disabled;
// Things of the city library. UV.x says who owns the pigment:
// 1 the thing itself, 0 the first colour of the house, 0.5 the second one.
uniform vec3 first = vec3(1.0);
uniform vec3 second = vec3(1.0);

void vertex() {
	COLOR.rgb *= UV.x > 0.75 ? vec3(1.0) : (UV.x > 0.25 ? second : first);
}

void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = 0.86;
	SPECULAR = 0.5;
}
