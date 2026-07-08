# 01 · Virtual Field Trip

3D reconstruction of the **James Joyce statue** (Dublin) for AR/VR exploration, produced two ways:
classic photogrammetry and **3D Gaussian Splatting**. Part of [Extended Reality (CSP7GV7)](../).

![AR demo](demo.gif)

## Pipeline
- **Capture.** 134 photographs of the statue with the RealityScan mobile app, multiple angles and
  elevations.
- **Photogrammetry.** Meshroom reconstruction (4096² texture, LSCM unwrap), cleaned in Blender 4.3
  and decimated from ~1.5M to ~75k triangles while preserving texture detail. Published to
  **[Sketchfab](https://skfb.ly/pGLSN)**.
- **3D Gaussian Splatting.** A Nerfstudio **Splatfacto** dataset of the same scene. The
  `splatfacto_dataset/` scripts convert the capture into the training format (COLMAP intrinsics,
  transforms, metadata) with `convert_to_lego_format.py` and setup helpers.
- **XR viewing.** An AR visualisation and a Unity virtual scene (shown in the demo above).

## Contents
- `Report.pdf` : full write-up (capture settings, processing, editing workflow, results).
- `splatfacto_dataset/` : dataset conversion scripts and guides (`README.md`, `QUICKSTART.md`,
  `CONVERSION_GUIDE.md`, `convert_to_lego_format.py`, `setup_dataset.py`, `camera_intrinsics.txt`,
  `metadata.json`).

> The raw captures, meshes, Unity project, and multi-hundred-MB result archives are omitted for
> size. The Sketchfab model, report, and demo GIF show the output.
