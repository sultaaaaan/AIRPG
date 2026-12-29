shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, skip_vertex_transform;
// Without blending: only such creatures tell TAA where they fly, others are wiped away by it.
#define SOLID
#include "res://assets/castle/swarm.gdshaderinc"
