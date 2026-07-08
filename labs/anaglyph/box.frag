#version 330 core

in vec3 color;
in vec2 uv;
uniform sampler2D textureSampler;

out vec3 finalColor;

void main()
{
	finalColor = color * texture(textureSampler, uv).rgb;
	//finalColor = vec3(0.0,1.0, 0.0);
}
