# Quick Start Guide - Splatfacto Training

## 1. Environment Setup

### Option A: Using Existing Nerfstudio Environment
If you already have nerfstudio installed, activate it:
```bash
conda activate nerfstudio  # or your environment name
```

### Option B: Fresh Installation
```bash
# Create conda environment
conda create -n nerfstudio -c conda-forge python=3.10
conda activate nerfstudio

# Install nerfstudio
pip install nerfstudio

# Install CUDA support (if you have NVIDIA GPU)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

## 2. Process Dataset with COLMAP

Navigate to the splatfacto_dataset directory and run:

```bash
# Automatic processing (recommended)
python setup_dataset.py

# OR manually
ns-process-data colmap --data raw --output-dir .
```

This will:
- Extract SIFT features from all images
- Match features between images
- Reconstruct sparse 3D point cloud
- Estimate camera poses
- Generate `transforms.json` with camera calibration

**Estimated Time**: 10-30 minutes for 167 images

## 3. Train the Splatfacto Model

Once processing is complete, start training:

```bash
ns-train splatfacto --data . --relative-model-dir outputs
```

Optional parameters for faster training:
```bash
ns-train splatfacto \
  --data . \
  --relative-model-dir outputs \
  --pipeline.datamanager.train-num-rays-per-batch 8192 \
  --pipeline.datamanager.eval-num-rays-per-batch 4096 \
  --max-num-iterations 30000
```

**Training Progress**: Watch the terminal for iteration count and PSNR improvement

## 4. View Results

In another terminal window:
```bash
ns-viewer
```

This opens a web viewer at `http://localhost:7007` where you can:
- Rotate around the reconstructed scene
- Toggle viewport shading
- Adjust camera controls
- Export the model

## 5. Export the Model

After training completes:

```bash
# Export as a point cloud
ns-export gaussian-splat-ply --load-config outputs/splatfacto/*/config.yaml --output-dir exports/

# Export for real-time viewing
ns-export poligen --load-config outputs/splatfacto/*/config.yaml --output-dir exports/
```

## Troubleshooting

### COLMAP Fails / No Camera Initialization
- **Cause**: Insufficient image overlap or poor image quality
- **Solution**: Ensure images have at least 30% overlap and sufficient texture

### Out of Memory (OOM)
- **Cause**: Too many rays per batch for your GPU
- **Solution**: Reduce `train-num-rays-per-batch` to 4096 or lower

### Slow Training
- **Cause**: Resolution too high or batch size too large
- **Solution**: Add `--pipeline.datamanager.camera-res-scale-factor 0.5` to downscale

### Black/Empty Scene
- **Cause**: Camera poses not correctly estimated
- **Solution**: Check `transforms.json` for scale factors or verify image capture

## Useful Commands

```bash
# List available models
ns-train -h

# Use different model
ns-train nerfacto --data .

# Check GPU utilization
nvidia-smi

# Resume training from checkpoint
ns-train splatfacto --data . --load-dir outputs/splatfacto/*/
```

## Dataset Information

- **Total Images**: 167
- **Scene**: Statue + outdoor environment
- **Image Format**: JPG
- **Recommended Training Time**: 2-8 hours on RTX 3090/4090

## Support & Resources

- [Nerfstudio Docs](https://docs.nerf.studio/)
- [Gaussian Splatting Paper](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/)
- [COLMAP Documentation](https://colmap.github.io/)
