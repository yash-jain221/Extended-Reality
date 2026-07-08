# Lab · Landmarking

Real-time **face / pose / hand landmark** detection with MediaPipe, annotated onto a video stream.
Groundwork for the hand-tracking assignment. Part of [Extended Reality (CSP7GV7)](../../).

![Landmarking demo](demo.gif)

## What it does
Runs a MediaPipe landmark detector over each frame and overlays the detected landmarks and
connections, exporting an annotated video.

## Files
`main.py` (detection + annotation), `Report.pdf`.

```bash
pip install mediapipe opencv-python
python main.py
```
