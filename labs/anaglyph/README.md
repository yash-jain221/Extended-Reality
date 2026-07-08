# Lab · Anaglyph Stereo Rendering

Stereoscopic **red/cyan anaglyph** 3D: the scene is rendered twice, once per eye, and the two
images are packed into opposite colour channels so a pair of red/cyan glasses fuses them into depth.
Part of [Extended Reality (CSP7GV7)](../../).

## Technique
- Two virtual eyes are offset horizontally by the interpupillary distance (`ipd`).
- The scene is drawn once per eye; `glColorMask` writes the left eye into red and the right eye into
  green/blue (cyan).
- Two stereo projections are compared: **toe-in** (both eyes look at a common point) and an
  **asymmetric (off-axis) frustum**, which avoids the vertical parallax artefacts of toe-in.

## Code highlight (`anaglyph.cpp`)
```cpp
glm::vec3 right    = normalize(cross(forward, up));
glm::vec3 leftEye  = eyeCenter - right * (ipd / 2.0f);
glm::vec3 rightEye = eyeCenter + right * (ipd / 2.0f);
glm::mat4 viewLeft  = glm::lookAt(leftEye,  lookat, up);
glm::mat4 viewRight = glm::lookAt(rightEye, lookat, up);
// then render each eye through glColorMask into red / cyan channels
```

## Files
`anaglyph.cpp`, `box.h/.vert/.frag`, `shader.cpp/.h`, `texture.cpp/.h`, `facade4.jpg`, `CMakeLists.txt`.

> Vendored libraries (GLAD, GLFW, GLM, stb) under the original `external/` folder are omitted; point
> CMake at your own copies or vcpkg to build.
