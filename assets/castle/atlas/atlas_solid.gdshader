shader_type spatial;
render_mode cull_disabled, specular_schlick_ggx;
// atlas.gdshader without the window around the hero. Without discard the depth and shadow passes
// draw positions alone, several times cheaper.
#define SOLID
#include "res://assets/castle/atlas/atlas.gdshaderinc"
