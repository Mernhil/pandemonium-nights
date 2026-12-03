shader_type canvas_item;
// Living Sun charge: grey when empty (charge 0), the sprite's own colours when full (charge 1).
uniform float charge : hint_range(0.0, 1.0) = 0.0;

void fragment() {
	vec4 c = texture(TEXTURE, UV) * COLOR;
	float g = dot(c.rgb, vec3(0.299, 0.587, 0.114));
	COLOR = vec4(mix(vec3(g), c.rgb, charge), c.a);
}
