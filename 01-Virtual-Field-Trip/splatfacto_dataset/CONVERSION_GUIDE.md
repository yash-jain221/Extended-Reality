# Converting to NeRF Synthetic (Lego) Format

This guide explains how to convert your splatfacto dataset into the **NeRF Synthetic** format used by the lego dataset.

## Overview

The conversion process transforms:
- **Input**: `transforms.json` + raw JPG images (from COLMAP)
- **Output**: NeRF Synthetic format with:
  - `train/`, `test/`, `val/` directories with PNG images
  - `transforms_train.json`, `transforms_test.json`, `transforms_val.json`
  - Properly organized camera poses and intrinsics

## Prerequisites

1. **COLMAP processing must be complete**
   ```bash
   ns-process-data colmap --data raw --output-dir .
   ```
   This generates `transforms.json` which is required for conversion.

2. **Python packages**
   ```bash
   pip install Pillow numpy
   ```

## Installation

The conversion scripts are already in your dataset directory:
- `convert_to_lego_format.py` - Main Python conversion script
- `convert_to_lego.sh` - Bash wrapper (Linux/WSL)
- `convert_to_lego.bat` - Windows batch wrapper

## Usage

### Option 1: Using WSL/Linux (Recommended)
```bash
cd /mnt/c/Users/Yash/Desktop/MS/XR/3D\ Project/splatfacto_dataset
bash convert_to_lego.sh
```

### Option 2: Using Python Directly
```bash
conda activate xrproject-env
python convert_to_lego_format.py --dataset-dir .
```

### Option 3: Advanced - Custom Parameters
```bash
python convert_to_lego_format.py \
  --dataset-dir . \
  --camera-angle-x 0.6911 \
  --train-ratio 0.8
```

**Parameters:**
- `--dataset-dir`: Path to splatfacto_dataset directory (default: `.`)
- `--camera-angle-x`: Camera field of view in radians (default: `0.6911`)
- `--train-ratio`: Fraction of images for training set (default: `0.8`)
  - `0.8` = 80% train, 10% val, 10% test
  - `0.7` = 70% train, 15% val, 15% test

## What the Script Does

1. **Validates input**
   - Checks for `transforms.json` from COLMAP
   - Verifies raw JPG images exist

2. **Creates directory structure**
   - `train/` - Training images (80%)
   - `val/` - Validation images (10%)
   - `test/` - Test images (10%)

3. **Converts images**
   - JPG → PNG format
   - Renames to sequential format (r_0.png, r_1.png, etc.)

4. **Processes camera poses**
   - Extracts transform matrices from `transforms.json`
   - Creates separate JSON files per split:
     - `transforms_train.json`
     - `transforms_val.json`
     - `transforms_test.json`

5. **Maintains camera intrinsics**
   - Preserves `camera_angle_x` from COLMAP calibration
   - Each frame includes:
     ```json
     {
       "file_path": "./train/r_0",
       "rotation": 0.0,
       "transform_matrix": [[...], [...], [...], [0,0,0,1]]
     }
     ```

## Output Structure

After conversion, your dataset will look like:
```
splatfacto_dataset/
├── raw/                      # Original JPG images
├── train/                     # PNG images for training (107 images)
├── test/                      # PNG images for testing (17 images)
├── val/                       # PNG images for validation (17 images)
├── transforms_train.json      # Camera poses for training
├── transforms_test.json       # Camera poses for testing
├── transforms_val.json        # Camera poses for validation
├── transforms.json            # Original COLMAP output
├── convert_to_lego_format.py
├── convert_to_lego.sh
├── convert_to_lego.bat
└── ... (other files)
```

## Training with NeRF Models

After conversion, train with nerfacto or instant-ngp:

```bash
# Using nerfacto (recommended for your dataset)
ns-train nerfacto --data . --relative-model-dir outputs

# Using instant-ngp (faster training)
ns-train instant-ngp --data . --relative-model-dir outputs

# Using splatfacto (for comparison)
ns-train splatfacto --data . --relative-model-dir outputs
```

## Viewing Results

```bash
ns-viewer
```

Opens web viewer at `http://localhost:7007`

## Troubleshooting

**Error: "transforms.json not found"**
- Solution: Run COLMAP processing first
  ```bash
  ns-process-data colmap --data raw --output-dir .
  ```

**Error: "No JPG images found"**
- Check that raw/ directory contains your images
- Make sure images are .jpg or .JPG format

**Error: "ModuleNotFoundError: No module named 'PIL'"**
- Install Pillow: `pip install Pillow`

**Images not converting properly**
- Check image file permissions
- Ensure images are valid, readable JPG files
- Try: `convert_to_lego_format.py --help` for more options

## File Format Details

### transforms_train.json Structure
```json
{
  "camera_angle_x": 0.6911112070083618,
  "frames": [
    {
      "file_path": "./train/r_0",
      "rotation": 0.012566370614359171,
      "transform_matrix": [
        [-0.9999, 0.0042, -0.0133, -0.0538],
        [-0.0140, -0.2997, 0.9539, 3.8455],
        [0.0000, 0.9540, 0.2997, 1.2081],
        [0.0, 0.0, 0.0, 1.0]
      ]
    },
    ...
  ]
}
```

**Key fields:**
- `camera_angle_x`: Horizontal field of view in radians
- `file_path`: Path to image (without extension)
- `rotation`: Rotation value (radians)
- `transform_matrix`: 4x4 camera-to-world transformation matrix

## Comparison: Splatfacto vs NeRF Synthetic Format

| Aspect | Splatfacto | NeRF Synthetic |
|--------|-----------|-----------------|
| Data Source | COLMAP poses + raw images | COLMAP poses + organized splits |
| Directory Structure | Single transforms.json | Separate train/test/val JSON/IMG |
| Image Format | JPG (original) | PNG (converted) |
| Directory Split | No splitting | train/test/val folders |
| Best For | Gaussian Splatting | Traditional NeRF models |
| Training Command | `ns-train splatfacto` | `ns-train nerfacto/instant-ngp` |

## Next Steps

1. ✅ Run COLMAP processing
2. ✅ Run conversion script
3. Choose a model and train:
   - `nerfacto` - General purpose, best quality
   - `instant-ngp` - Fast training, good quality
   - `depth-nerfacto` - For depth-supervised training
4. Evaluate results and export models

## References

- [NeRF Synthetic Dataset Format](https://github.com/bmild/nerf)
- [Nerfstudio Documentation](https://docs.nerf.studio/)
- [NeRFacto Model](https://docs.nerf.studio/nerfstudio/model_configs/nerfacto.html)
