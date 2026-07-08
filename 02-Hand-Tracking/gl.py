import moderngl
import moderngl_window as mglw
from pyrr import Matrix44

import cv2
import numpy as np
import os
from array import array

from prediction import predict, get_camera_matrix, get_fov_y, solvepnp


class CameraAR(mglw.WindowConfig):
    gl_version = (3, 3)
    title = "CameraAR"
    resource_dir = os.path.normpath(os.path.join(__file__, '../data'))
    previousTime = 0
    currentTime = 0
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Shader for rendering 3D objects
        self.prog3d = self.ctx.program(
            vertex_shader='''
                #version 330

                uniform mat4 Mvp;

                in vec3 in_position;
                in vec3 in_normal;
                in vec2 in_texcoord_0;

                out vec3 v_vert;
                out vec3 v_norm;
                out vec2 v_text;

                void main() {
                    gl_Position = Mvp * vec4(in_position, 1.0);
                    v_vert = in_position;
                    v_norm = in_normal;
                    v_text = in_texcoord_0;
                }
            ''',
            fragment_shader='''
                #version 330

                uniform vec3 Color;
                uniform vec3 Light;
                uniform sampler2D Texture;
                uniform bool withTexture;

                in vec3 v_vert;
                in vec3 v_norm;
                in vec2 v_text;

                out vec4 f_color;

                void main() {
                    float lum = clamp(dot(normalize(Light - v_vert), normalize(v_norm)), 0.0, 1.0) * 0.8 + 0.2;
                    if (withTexture) {
                        f_color = vec4(Color * texture(Texture, v_text).rgb * lum, 1.0);
                    } else {
                        f_color = vec4(Color * lum, 1.0);
                    }
                }
            ''',
        )
        self.mvp = self.prog3d['Mvp']
        self.light = self.prog3d['Light']
        self.color = self.prog3d['Color']
        self.withTexture = self.prog3d['withTexture']

        # Load the 3D virtual object, and the marker for hand landmarks
        self.scene_cube = self.load_scene('crate.obj')
        self.scene_marker = self.load_scene('marker.obj')

        # Extract the VAOs from the scene
        self.vao_cube = self.scene_cube.root_nodes[0].mesh.vao.instance(self.prog3d)
        self.vao_marker = self.scene_marker.root_nodes[0].mesh.vao.instance(self.prog3d)

        # Texture of the cube
        self.texture = self.load_texture_2d('crate.png')
        
        # Define the initial position of the virtual object
        # The OpenGL camera is position at the origin, and look at the negative Z axis. The object is at 30 centimeters in front of the camera. 
        self.object_pos = np.array([0.0, 0.0, -30.0])
        
        
        """
        --------------------------------------------------------------------
        TODO: Task 3. 
        Add support to render a rectangle of window size. 
        --------------------------------------------------------------------
        """

        # Simple passthrough shader for the background texture
        self.prog_bg = self.ctx.program(
            vertex_shader='''
                #version 330
                in vec2 in_vert;
                in vec2 in_texcoord;
                out vec2 v_texcoord;
                void main() {
                    gl_Position = vec4(in_vert, 0.0, 1.0);
                    v_texcoord = in_texcoord;
                }
            ''',
            fragment_shader='''
                #version 330
                uniform sampler2D bg_texture;
                in vec2 v_texcoord;
                out vec4 f_color;
                void main() {
                    f_color = texture(bg_texture, v_texcoord);
                }
            '''
        )

        # Fullscreen quad: 2 triangles, each vertex has (x, y, u, v)
        # positions cover NDC [-1,1], texcoords cover [0,1]
        quad_vertices = np.array([
            # x,    y,    u,   v
            -1.0, -1.0,  0.0, 0.0,
            1.0, -1.0,  1.0, 0.0,
            1.0,  1.0,  1.0, 1.0,
            -1.0, -1.0,  0.0, 0.0,
            1.0,  1.0,  1.0, 1.0,
            -1.0,  1.0,  0.0, 1.0,
        ], dtype='f4')

        self.vbo_bg = self.ctx.buffer(quad_vertices.tobytes())
        self.vao_bg = self.ctx.vertex_array(
            self.prog_bg,
            [(self.vbo_bg, '2f 2f', 'in_vert', 'in_texcoord')]
        )

        # Pre-allocate a reusable OpenGL texture for the webcam frames
        self.capture = cv2.VideoCapture(0)

        ret, frame = self.capture.read()
        self.aspect_ratio = float(frame.shape[1]) / frame.shape[0]
        self.window_size = (int(720.0 * self.aspect_ratio), 720)

        # h, w = frame.shape[:2]
        self.bg_texture = self.ctx.texture(self.window_size, 3)  # RGB, 3 channels
        self.bg_texture.filter = (moderngl.LINEAR, moderngl.LINEAR)

        # Start OpenCV camera 
        
        # Get a frame to set the window size and aspect ratio
        # ret, frame = self.capture.read() 

    def on_render(self, time: float, frame_time: float):
        self.ctx.clear(1.0, 1.0, 1.0)
        self.ctx.enable(moderngl.DEPTH_TEST | moderngl.CULL_FACE)

        """
        ---------------------------------------------------------------
        TODO: Task 3. 
        Get OpenCV video frame, display in OpenGL. 
        Render the frame to a screen-sized rectange. 
        ---------------------------------------------------------------
        """
        
        ret, frame = self.capture.read()
        if not ret:
            return

        frame = cv2.resize(frame, self.window_size)
        frame = cv2.flip(frame, 1)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        

        """
        ---------------------------------------------------------------
        TODO: Task 4.
        Perform hand landmark prediction, and 
        solve PnP to get world landmarks list.
        ---------------------------------------------------------------
        """

        detection_result = predict(frame_rgb)
        camera_matrix = get_camera_matrix(self.window_size[0], self.window_size[1])

        world_landmarks_list = []
        if detection_result:
            world_landmarks_list = solvepnp(
                detection_result.hand_world_landmarks,
                detection_result.hand_landmarks,
                camera_matrix,
                self.window_size[0], self.window_size[1]
            )
            
            
            for hand_landmarks in detection_result.hand_landmarks:
                for lm in hand_landmarks:
                    x = int(lm.x * self.window_size[0])
                    y = int(lm.y * self.window_size[1])
                    cv2.circle(frame_rgb, (x, y), 5, (255, 0, 0), -1)
        
        frame_gl = cv2.flip(frame_rgb, 0)
        self.bg_texture.write(frame_gl.tobytes())

        self.ctx.disable(moderngl.DEPTH_TEST)
        self.bg_texture.use(location=0)
        self.prog_bg['bg_texture'].value = 0
        self.vao_bg.render(moderngl.TRIANGLES)
        self.ctx.enable(moderngl.DEPTH_TEST)

        # OpenCV to OpenGL conversion
        # The world points from OpenCV need some changes to be OpenGL ready. 
        # First, the model points are in meters (MediaPipe convention), while our camera matrix is in units. There exists a scale ambiguity of the true hand landmarks, i.e., if we scale up the world points by 1000, its projection remains the same (due to perspective division). 
        # Here we shift the measurement from meter to centimeter, and assume our world space in OpenGL is in centimeters, just for easy visualization and object interaction. So we multiply all points by 100.
        
        # Second, the OpenCV and OpenGL camera coordinate system are different. # OpenCV: right x, down y, into screen z. Image: right x, down y.  
        # OpenGL: right x, up y, out of screen z. Image: right x, up y.
        # Check for image and 3D points flip to make sure the points are properly converted. 
        
        """
        ----------------------------------------------------------------------
        TODO: Task 5.
        We detect a simple pinch gesture, and check if the index finger hits 
        the cube. We approximate by just checking the finger tip is close 
        enough to the cube location.
        ----------------------------------------------------------------------
        """
        grabbed = False

        for world_landmarks in world_landmarks_list:
            # Convert landmarks to OpenGL space (same as marker rendering)
            def to_gl(pt):
                return np.array([pt[0] * 100, -pt[1] * 100, -pt[2] * 100])

            thumb_tip  = to_gl(world_landmarks[4])   # thumb tip
            index_tip  = to_gl(world_landmarks[8])   # index tip

            
            pinch_dist = np.linalg.norm(thumb_tip - index_tip)
            pinching = pinch_dist < 3.0

        
            hit_dist = np.linalg.norm(index_tip - self.object_pos)
            hitting = hit_dist < 12.0

            if pinching and hitting:
                grabbed = True
                self.object_pos = index_tip.copy()
       
        
        
        """
        ----------------------------------------------------------------------
        TODO: Task 4. 
        Render the markers.
        ----------------------------------------------------------------------
        """
        # Note we have to set the OpenGL projection matrix by following parameters from the OpenCV camera matrix, i.e., the field of view.
        # You can use Matrix44.perspective_projection function, and set the parameters accordingly. Note that the fov must be computed based on the camera matrix. See prediction.py. 
        
        # In this example, a random FOV value is set. Do not use this value in your final program. 
        fov_y = get_fov_y(camera_matrix, self.window_size[1])
        proj = Matrix44.perspective_projection(fov_y, self.aspect_ratio, 0.1, 1000)
        
        translate = Matrix44.from_translation(self.object_pos)
        
        if grabbed:
            rotate = Matrix44.identity()
        else:
            rotate = Matrix44.from_y_rotation(np.sin(time) * 0.5 + 0.2)
       
        scale = Matrix44.from_scale((3, 3, 3))
        
        mvp = proj * translate * rotate * scale
        self.color.value = (1.0, 1.0, 1.0)
        if grabbed: 
            self.color.value = (1.0, 0.0, 0.0)
        self.light.value = (10, 10, 10)
        self.mvp.write(mvp.astype('f4'))
        self.withTexture.value = True
        
        # Render the object
        self.texture.use()
        self.vao_cube.render()
        
        # Render the landmarks
        self.withTexture.value = False

        for world_landmarks in world_landmarks_list:
            for pt in world_landmarks:
                
                pt_gl = np.array([pt[0] * 100, -pt[1] * 100, -pt[2] * 100])

                translate_marker = Matrix44.from_translation(pt_gl)
                scale_marker = Matrix44.from_scale((0.3, 0.3, 0.3))  
                mvp_marker = proj * translate_marker * scale_marker

                self.color.value = (0.0, 1.0, 0.0)  
                self.light.value = (10, 10, 10)
                self.mvp.write(mvp_marker.astype('f4'))
                self.vao_marker.render()


if __name__ == '__main__':
    CameraAR.run()
