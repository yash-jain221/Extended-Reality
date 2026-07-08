# Nerfstudio Splatfacto Dataset

This dataset is prepared for training with the **nerfstudio splatfacto** model (RGB-D Gaussian Splatting).

## Dataset Structure

```
splatfacto_dataset/
├── raw/                    # Original raw images (167 JPG images)
├── colmap/                 # COLMAP intermediate files
├── sparse/                 # Sparse reconstruction output
├── transforms.json         # Camera poses and intrinsics (generated)
├── camera_intrinsics.txt   # Camera calibration parameters
└── metadata.json           # Dataset metadata
```

## Dataset Information

- **Image Count**: 167 images
- **Format**: JPG
- **Scene**: Statue and outdoor scene with multiple viewpoints
- **Original Source**: `XR/3D Project/Pictures/`

## Processing Instructions

### Option 1: Using Nerfstudio CLI (Recommended)

If you have nerfstudio installed, use the built-in data processor:

```bash
# Navigate to the nerfstudio environment
conda activate nerfstudio  # or your nerfstudio environment

# Process the dataset with COLMAP
ns-process-data colmap \
  --data "path/to/splatfacto_dataset/raw" \
  --output-dir "path/to/splatfacto_dataset"

# Train splatfacto model
ns-train splatfacto --data path/to/splatfacto_dataset
```

### Option 2: Manual COLMAP Processing

If you prefer manual control:

```bash
# 1. Feature extraction
colmap feature_extractor \
  --database_path colmap/database.db \
  --image_path raw

# 2. Feature matching
colmap exhaustive_matcher \
  --database_path colmap/database.db

# 3. Sparse reconstruction
colmap mapper \
  --database_path colmap/database.db \
  --image_path raw \
  --output_path sparse

# 4. Convert to nerfstudio format
python colmap_to_nerfs.py sparse/ transforms.json
```

## Camera Intrinsics

Camera parameters should be automatically detected from EXIF data. If your images lack EXIF data, you may need to manually specify:

```json
{
  "fl_x": 1000.0,
  "fl_y": 1000.0,
  "cx": 960.0,
  "cy": 540.0,
  "w": 1920,
  "h": 1080
}
```

Edit `camera_intrinsics.txt` with your actual camera parameters.

## Training

After processing with COLMAP and generating `transforms.json`:

```bash
# Start training
ns-train splatfacto --data . --relative-model-dir outputs

# View the model
ns-viewer
```

## Troubleshooting

- **No EXIF data**: Images may lack GPS/camera information. Ensure images are from the same camera and settings.
- **COLMAP failure**: Check that you have at least 100+ images with sufficient overlap.
- **Memory issues**: Reduce image resolution or use `--downscale-factor 2` during processing.

## Notes

- This dataset contains 167 high-resolution images
- Multiple viewpoints suggest good coverage for 3D reconstruction
- The statue subject should produce good results due to its static nature
- Outdoor lighting variations may affect convergence

## See Also

- [Nerfstudio Documentation](https://docs.nerf.studio/)
- [COLMAP Documentation](https://colmap.github.io/)
- [Gaussian Splatting Paper](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/)
