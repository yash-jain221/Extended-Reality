#!/usr/bin/env python3
"""
Setup and process dataset for nerfstudio splatfacto training.
This script prepares the raw images for training with proper camera calibration.
"""

import json
import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class SplatfactoDatasetSetup:
    def __init__(self, dataset_dir):
        self.dataset_dir = Path(dataset_dir)
        self.raw_dir = self.dataset_dir / "raw"
        self.colmap_dir = self.dataset_dir / "colmap"
        self.sparse_dir = self.dataset_dir / "sparse"
        
        if not self.raw_dir.exists():
            raise FileNotFoundError(f"Raw images directory not found: {self.raw_dir}")
    
    def count_images(self):
        """Count images in raw directory"""
        image_count = len(list(self.raw_dir.glob("*.jpg"))) + \
                      len(list(self.raw_dir.glob("*.JPG"))) + \
                      len(list(self.raw_dir.glob("*.png"))) + \
                      len(list(self.raw_dir.glob("*.PNG")))
        return image_count
    
    def create_metadata(self):
        """Create dataset metadata file"""
        metadata = {
            "dataset_name": "Statue and Outdoor Scene - Splatfacto",
            "created": datetime.now().isoformat(),
            "image_count": self.count_images(),
            "source": "XR/3D Project/Pictures/",
            "scene_type": "Outdoor with static subject",
            "recommended_model": "splatfacto",
            "processing_steps": [
                "1. COLMAP feature extraction",
                "2. COLMAP exhaustive matching",
                "3. COLMAP sparse reconstruction",
                "4. Convert to nerfstudio format",
                "5. Train splatfacto model"
            ],
            "estimated_training_time": "2-8 hours (depends on hardware)",
            "minimum_requirements": {
                "gpu": "NVIDIA RTX 2060 or better",
                "vram": "6GB (minimum), 12GB (recommended)",
                "disk_space": "10GB free space",
                "ram": "16GB"
            }
        }
        
        metadata_path = self.dataset_dir / "metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        logger.info(f"Created metadata: {metadata_path}")
        return metadata
    
    def create_camera_config(self):
        """Create default camera configuration template"""
        camera_config = {
            "camera_model": "OPENCV",
            "intrinsics": {
                "fl_x": 1000.0,
                "fl_y": 1000.0,
                "cx": 960.0,
                "cy": 540.0,
                "w": 1920,
                "h": 1080,
                "distortion_params": [0.0, 0.0, 0.0, 0.0, 0.0]
            },
            "notes": "These are default values. Please update with actual camera parameters from EXIF data or calibration results.",
            "supported_models": ["splatfacto", "nerfacto", "tensorf"]
        }
        
        config_path = self.dataset_dir / "camera_config.json"
        with open(config_path, 'w') as f:
            json.dump(camera_config, f, indent=2)
        
        logger.info(f"Created camera config: {config_path}")
        return camera_config
    
    def process_with_ns_cli(self):
        """Process dataset using nerfstudio CLI"""
        try:
            # Check if nerfstudio is available
            result = subprocess.run(
                ["ns-process-data", "--help"],
                capture_output=True,
                timeout=5
            )
            if result.returncode != 0:
                raise EnvironmentError("nerfstudio not installed")
            
            logger.info("Found nerfstudio installation")
            logger.info(f"Processing images from {self.raw_dir}")
            
            # Run COLMAP through nerfstudio
            cmd = [
                "ns-process-data",
                "colmap",
                "--data", str(self.raw_dir),
                "--output-dir", str(self.dataset_dir),
                "--num-downscales", "3"
            ]
            
            logger.info(f"Running: {' '.join(cmd)}")
            result = subprocess.run(cmd, check=True)
            
            logger.info("✓ Dataset processing complete!")
            logger.info(f"Check {self.dataset_dir / 'transforms.json'} for camera information")
            
            return True
            
        except FileNotFoundError:
            logger.error("'ns-process-data' command not found")
            logger.error("Install nerfstudio: pip install nerfstudio")
            return False
        except subprocess.CalledProcessError as e:
            logger.error(f"Processing failed: {e}")
            return False
    
    def setup(self):
        """Complete dataset setup"""
        logger.info("=" * 60)
        logger.info("Splatfacto Dataset Setup")
        logger.info("=" * 60)
        
        image_count = self.count_images()
        logger.info(f"Found {image_count} images in raw directory")
        
        if image_count < 20:
            logger.warning("⚠ Warning: Less than 20 images found. COLMAP may fail.")
        
        # Create necessary files
        logger.info("\nCreating metadata and configuration files...")
        metadata = self.create_metadata()
        camera_config = self.create_camera_config()
        
        # Try to process with nerfstudio
        logger.info("\nAttempting to process dataset with nerfstudio...")
        success = self.process_with_ns_cli()
        
        if not success:
            logger.info("\n" + "=" * 60)
            logger.info("Manual Processing Required")
            logger.info("=" * 60)
            logger.info("\nTo process manually, use one of these options:")
            logger.info("\n1. Via Nerfstudio (Recommended):")
            logger.info("   conda activate nerfstudio")
            logger.info(f"   ns-process-data colmap --data \"{self.raw_dir}\" --output-dir \"{self.dataset_dir}\"")
            logger.info("\n2. Via COLMAP directly:")
            logger.info("   colmap feature_extractor --database_path colmap/database.db --image_path raw")
            logger.info("   colmap exhaustive_matcher --database_path colmap/database.db")
            logger.info("   colmap mapper --database_path colmap/database.db --image_path raw --output_path sparse")
        
        logger.info("\n" + "=" * 60)
        logger.info("Training (after processing completes):")
        logger.info("=" * 60)
        logger.info("ns-train splatfacto --data . --relative-model-dir outputs")
        logger.info("\nView results:")
        logger.info("ns-viewer")


if __name__ == "__main__":
    # Get dataset directory from argument or use current if running from dataset dir
    if len(sys.argv) > 1:
        dataset_path = sys.argv[1]
    else:
        dataset_path = "."
    
    try:
        setup = SplatfactoDatasetSetup(dataset_path)
        setup.setup()
    except Exception as e:
        logger.error(f"Setup failed: {e}")
        sys.exit(1)
