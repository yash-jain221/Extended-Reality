# 02 · Hand Tracking

A marker-based **augmented reality** system that tracks the hand in real time and lets it interact
with a virtual 3D object rendered over the webcam feed. Part of [Extended Reality (CSP7GV7)](../).

![Hand tracking demo](demo.gif)

## How it works
- **Detection.** MediaPipe **HandLandmarker** returns 21 landmarks per hand (up to two hands), both
  as 2D image landmarks and 3D `hand_world_landmarks` (metres, relative to the hand centre).
- **Alignment.** The 3D landmarks are projected back to pixel space so the overlay lines up with the
  hand in the video.
- **Interaction.** Landmark positions are used to detect when the hand touches the virtual object
  (a crate) so it can be grabbed and moved in 3D.
- **Rendering.** The 3D object is drawn with **moderngl** (a Python OpenGL wrapper) composited on the
  camera frame.

## Code highlight (`prediction.py`)
```python
base_options = python.BaseOptions(model_asset_path='hand_landmarker.task')
options = vision.HandLandmarkerOptions(base_options=base_options, num_hands=2)
detector = vision.HandLandmarker.create_from_options(options)

def predict(frame):
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=frame)
    return detector.detect(mp_image)
```

## Files
`prediction.py` (hand tracking), `gl.py` (moderngl rendering), `data/` (`crate.obj`, `crate.png`,
`marker.obj`), `Report.pdf`.

## Run
```bash
pip install mediapipe opencv-python moderngl numpy
# download the model once:
# https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
python prediction.py
```
> The `hand_landmarker.task` model is fetched separately (kept out of the repo).
