# Extended Reality (CSP7GV7)

Augmented and virtual reality work from my MSc *Extended Reality* module at **Trinity College
Dublin**: photogrammetry and 3D Gaussian Splatting capture, real-time hand tracking, stereoscopic
rendering, and MetaHuman avatars, spanning Python, C++/OpenGL, Unity, and Unreal Engine 5.

![Python](https://img.shields.io/badge/Python-3.10-3776AB?logo=python&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-hands-00A98F)
![C++](https://img.shields.io/badge/C%2B%2B-OpenGL-00599C?logo=cplusplus&logoColor=white)
![Unity](https://img.shields.io/badge/Unity-URP-000000?logo=unity&logoColor=white)
![Unreal Engine](https://img.shields.io/badge/Unreal%20Engine-5-0E1128?logo=unrealengine&logoColor=white)

## Assignments

| Demo | Assignment |
|:---:|:---|
| <img src="01-Virtual-Field-Trip/demo.gif" width="260"> | **[01 · Virtual Field Trip](01-Virtual-Field-Trip/)**<br>Photogrammetry reconstruction of the **James Joyce statue** (RealityScan + Meshroom), plus a **3D Gaussian Splatting** (Nerfstudio Splatfacto) dataset, viewed in AR and a Unity scene. [View the model on Sketchfab](https://skfb.ly/pGLSN). |
| <img src="02-Hand-Tracking/demo.gif" width="260"> | **[02 · Hand Tracking](02-Hand-Tracking/)**<br>Marker-based AR with real-time **hand tracking** (MediaPipe 21-landmark model) driving interaction with a virtual object, rendered over the webcam feed with moderngl. |

## Labs

| Demo | Lab |
|:---:|:---|
| <img src="labs/3d-synthesis/demo.gif" width="200"> | **[3D Synthesis](labs/3d-synthesis/)** (Blender). A short narrated scene assembled from modelled/animated shots. |
| <img src="labs/avatar-metahuman/demo.gif" width="200"> | **[Avatar Creation](labs/avatar-metahuman/)** (UE5 MetaHuman). A personal avatar from a Polycam face scan. |
| <img src="labs/landmarking/demo.gif" width="200"> | **[Landmarking](labs/landmarking/)** (Python + MediaPipe). Face/pose/hand landmark detection annotated onto video. |
| *(code)* | **[Anaglyph Stereo](labs/anaglyph/)** (C++/OpenGL). Red/cyan stereoscopic 3D rendering with adjustable eye separation. |

## Final project

**[SplatXR](https://github.com/yash-jain221/SplatXR)** is the group final project: an end-to-end
pipeline for rendering **3D Gaussian Splatting** scenes in VR/AR across Unity and Unreal Engine 5,
evaluated on a Meta Quest 3.

---
*Yash Jain · MSc Computer Science, Trinity College Dublin · [github.com/yash-jain221](https://github.com/yash-jain221)*
