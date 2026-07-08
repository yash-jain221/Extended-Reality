#!/usr/bin/env python3
"""
Convert raw images to NeRF Synthetic (Lego) format with automatic COLMAP processing.
Handles COLMAP if needed, then converts to train/test/val split with PNG images.
"""

import json
import os
import shutil
import subprocess
import numpy as np
from pathlib import Path
from PIL import Image
import argparse
import logging
from typing import Dict, List, Tuple

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class NeRFSyntheticConverter:
    def __init__(self, dataset_dir: str, camera_angle_x: float = 0.6911, train_ratio: float = 0.8, skip_colmap: bool = False):
        """
        Initialize converter.
        
        Args:
            dataset_dir: Path to splatfacto_dataset directory
            camera_angle_x: Camera field of view angle in radians
            train_ratio: Fraction of images for training (rest split between val and test)
            skip_colmap: If True, skip COLMAP processing (assumes transforms.json exists)
        """
        self.dataset_dir = Path(dataset_dir)
        self.raw_dir = self.dataset_dir / "raw"
        self.transforms_file = self.dataset_dir / "transforms.json"
        
        self.camera_angle_x = camera_angle_x
        self.train_ratio = train_ratio
        self.skip_colmap = skip_colmap
        
        # Create output directories
        self.train_dir = self.dataset_dir / "train"
        self.test_dir = self.dataset_dir / "test"
        self.val_dir = self.dataset_dir / "val"
        
        self._validate_input()
    
    def _validate_input(self):
        """Check if input files exist."""
        if not self.raw_dir.exists():
            raise FileNotFoundError(f"Raw directory not found: {self.raw_dir}")
        
        # Count images
        image_count = len(list(self.raw_dir.glob("*.jpg"))) + len(list(self.raw_dir.glob("*.JPG")))
        if image_count == 0:
            raise ValueError("No JPG images found in raw/ directory")
        
        logger.info(f"Found {image_count} raw images")
        
        # Check if transforms.json exists, if not we'll run COLMAP
        if not self.transforms_file.exists():
            logger.info("transforms.json not found - will run COLMAP processing")
        else:
            logger.info("transforms.json found - skipping COLMAP")
    
    def _create_directories(self):
        """Create output directories."""
        for d in [self.train_dir, self.test_dir, self.val_dir]:
            d.mkdir(parents=True, exist_ok=True)
        logger.info("Created train/, test/, val/ directories")
    
    def _run_colmap(self):
        """Run COLMAP processing via nerfstudio."""
        logger.info("=" * 60)
        logger.info("Running COLMAP Processing via nerfstudio")
        logger.info("=" * 60)
        
        try:
            cmd = [
                "ns-process-data", "colmap",
                "--data", str(self.raw_dir),
                "--output-dir", str(self.dataset_dir),
                "--num-downscales", "3"
            ]
            
            logger.info(f"Running: {' '.join(cmd)}")
            result = subprocess.run(cmd, check=True)
            
            if self.transforms_file.exists():
                logger.info("✓ COLMAP processing completed successfully!")
                return True
            else:
                logger.error("COLMAP completed but transforms.json was not generated")
                return False
                
        except FileNotFoundError:
            logger.error("'ns-process-data' command not found")
            logger.error("Please install nerfstudio: pip install nerfstudio")
            return False
        except subprocess.CalledProcessError as e:
            logger.error(f"COLMAP processing failed with error code {e.returncode}")
            return False
    
    def _create_directories(self):
        """Create output directories."""
        for d in [self.train_dir, self.test_dir, self.val_dir]:
            d.mkdir(parents=True, exist_ok=True)
        logger.info("Created train/, test/, val/ directories")
    
    def _load_transforms(self) -> Dict:
        """Load transforms.json from nerfstudio format."""
        with open(self.transforms_file, 'r') as f:
            data = json.load(f)
        
        logger.info(f"Loaded {len(data['frames'])} frames from transforms.json")
        return data
    
    def _convert_images_to_png(self) -> Dict[str, str]:
        """
        Convert JPG images to PNG format.
        Returns mapping of original filename to new name without extension.
        """
        logger.info("Converting images from JPG to PNG...")
        
        jpg_files = sorted(self.raw_dir.glob("*.jpg")) + sorted(self.raw_dir.glob("*.JPG"))
        mapping = {}
        
        for i, jpg_path in enumerate(jpg_files):
            try:
                img = Image.open(jpg_path)
                # Use simple numbering like lego dataset: r_0, r_1, etc.
                png_name = f"r_{i}"
                mapping[jpg_path.name] = png_name
                
            except Exception as e:
                logger.warning(f"Failed to load {jpg_path}: {e}")
        
        logger.info(f"Successfully processed {len(mapping)} images")
        return mapping
    
    def _split_indices(self, total: int) -> Tuple[List[int], List[int], List[int]]:
        """
        Split image indices into train, val, test sets.
        Returns (train_indices, val_indices, test_indices)
        """
        indices = np.arange(total)
        np.random.shuffle(indices)
        
        train_count = int(total * self.train_ratio)
        val_count = (total - train_count) // 2
        test_count = total - train_count - val_count
        
        train_idx = sorted(indices[:train_count])
        val_idx = sorted(indices[train_count:train_count + val_count])
        test_idx = sorted(indices[train_count + val_count:])
        
        logger.info(f"Split: train={len(train_idx)}, val={len(val_idx)}, test={len(test_idx)}")
        return list(train_idx), list(val_idx), list(test_idx)
    
    def _process_frames(self, transforms_data: Dict, image_mapping: Dict) -> Tuple[Dict, Dict, Dict]:
        """
        Process transforms.json frames and split into train/val/test.
        Returns (train_data, val_data, test_data)
        """
        frames = transforms_data['frames']
        train_idx, val_idx, test_idx = self._split_indices(len(frames))
        
        # Extract camera intrinsic
        camera_angle_x = transforms_data.get('camera_angle_x', self.camera_angle_x)
        
        train_frames = []
        val_frames = []
        test_frames = []
        
        jpg_files = sorted(self.raw_dir.glob("*.jpg")) + sorted(self.raw_dir.glob("*.JPG"))
        
        for idx, frame in enumerate(frames):
            # Extract filename without extension
            original_path = frame.get('file_path', '')
            jpg_filename = jpg_files[idx].name
            new_name = image_mapping.get(jpg_filename, f"r_{idx}")
            
            # Create new frame entry
            new_frame = {
                "file_path": f"./{['train', 'val', 'test'][0 if idx in train_idx else (1 if idx in val_idx else 2)]}/{new_name}",
                "rotation": frame.get('rotation', 0.0),
                "transform_matrix": frame.get('transform_matrix', np.eye(4).tolist())
            }
            
            if idx in train_idx:
                new_frame['file_path'] = f"./train/{new_name}"
                train_frames.append(new_frame)
            elif idx in val_idx:
                new_frame['file_path'] = f"./val/{new_name}"
                val_frames.append(new_frame)
            else:
                new_frame['file_path'] = f"./test/{new_name}"
                test_frames.append(new_frame)
        
        train_data = {"camera_angle_x": camera_angle_x, "frames": train_frames}
        val_data = {"camera_angle_x": camera_angle_x, "frames": val_frames}
        test_data = {"camera_angle_x": camera_angle_x, "frames": test_frames}
        
        return train_data, val_data, test_data
    
    def _save_png_files(self, image_mapping: Dict, split_mapping: Dict):
        """
        Convert and save PNG files to appropriate directories.
        split_mapping: {filename: 'train'/'val'/'test'}
        """
        logger.info("Saving PNG images to train/val/test directories...")
        
        jpg_files = sorted(self.raw_dir.glob("*.jpg")) + sorted(self.raw_dir.glob("*.JPG"))
        
        for jpg_path in jpg_files:
            try:
                img = Image.open(jpg_path)
                new_name = image_mapping[jpg_path.name]
                split = split_mapping.get(jpg_path.name, 'train')
                
                output_path = getattr(self, f"{split}_dir") / f"{new_name}.png"
                img.save(output_path, 'PNG')
                
            except Exception as e:
                logger.error(f"Failed to save {jpg_path}: {e}")
    
    def _save_transforms_json(self, train_data: Dict, val_data: Dict, test_data: Dict):
        """Save transforms.json files for each split."""
        
        with open(self.dataset_dir / "transforms_train.json", 'w') as f:
            json.dump(train_data, f, indent=2)
        
        with open(self.dataset_dir / "transforms_val.json", 'w') as f:
            json.dump(val_data, f, indent=2)
        
        with open(self.dataset_dir / "transforms_test.json", 'w') as f:
            json.dump(test_data, f, indent=2)
        
        logger.info("Saved transforms_train.json, transforms_val.json, transforms_test.json")
    
    def convert(self):
        """Run full conversion pipeline."""
        logger.info("=" * 60)
        logger.info("Converting to NeRF Synthetic (Lego) Format")
        logger.info("=" * 60)
        
        # Run COLMAP if transforms.json doesn't exist
        if not self.transforms_file.exists() and not self.skip_colmap:
            logger.info("\nPhase 1: COLMAP Processing")
            if not self._run_colmap():
                logger.error("COLMAP processing failed. Aborting conversion.")
                return False
        
        # Verify transforms.json now exists
        if not self.transforms_file.exists():
            logger.error(f"transforms.json still not found: {self.transforms_file}")
            logger.error("Please run COLMAP manually: ns-process-data colmap --data raw --output-dir .")
            return False
        
        logger.info("\nPhase 2: Converting to Lego Format")
        
        # Create output directories
        self._create_directories()
        
        # Load transforms
        transforms_data = self._load_transforms()
        
        # Convert images and get mapping
        image_mapping = self._convert_images_to_png()
        
        # Process frames and split
        train_data, val_data, test_data = self._process_frames(transforms_data, image_mapping)
        
        # Create split mapping for file saving
        split_mapping = {}
        train_frames_set = {f['file_path'].split('/')[-1] for f in train_data['frames']}
        val_frames_set = {f['file_path'].split('/')[-1] for f in val_data['frames']}
        
        for jpg_path, new_name in image_mapping.items():
            if new_name in train_frames_set:
                split_mapping[jpg_path] = 'train'
            elif new_name in val_frames_set:
                split_mapping[jpg_path] = 'val'
            else:
                split_mapping[jpg_path] = 'test'
        
        # Save PNG files
        self._save_png_files(image_mapping, split_mapping)
        
        # Save transforms.json files
        self._save_transforms_json(train_data, val_data, test_data)
        
        logger.info("=" * 60)
        logger.info("Conversion Complete!")
        logger.info("=" * 60)
        logger.info(f"\nDataset structure:")
        logger.info(f"  train/ - {len(train_data['frames'])} images")
        logger.info(f"  val/   - {len(val_data['frames'])} images")
        logger.info(f"  test/  - {len(test_data['frames'])} images")
        logger.info(f"\nNew files:")
        logger.info(f"  transforms_train.json")
        logger.info(f"  transforms_val.json")
        logger.info(f"  transforms_test.json")
        logger.info(f"\nReady for training with:")
        logger.info(f"  ns-train nerfacto --data . --relative-model-dir outputs")
        
        return True


def main():
    parser = argparse.ArgumentParser(description='Convert nerfstudio to NeRF Synthetic format')
    parser.add_argument('--dataset-dir', type=str, default='.', 
                        help='Path to splatfacto_dataset directory')
    parser.add_argument('--camera-angle-x', type=float, default=0.6911,
                        help='Camera field of view angle in radians')
    parser.add_argument('--train-ratio', type=float, default=0.8,
                        help='Fraction of images for training')
    parser.add_argument('--skip-colmap', action='store_true',
                        help='Skip COLMAP processing (assumes transforms.json exists)')
    
    args = parser.parse_args()
    
    converter = NeRFSyntheticConverter(
        args.dataset_dir,
        camera_angle_x=args.camera_angle_x,
        train_ratio=args.train_ratio,
        skip_colmap=args.skip_colmap
    )
    
    success = converter.convert()
    
    if not success:
        logger.error("Conversion failed!")
        exit(1)
    else:
        logger.info("All done!")
        exit(0)


if __name__ == '__main__':
    main()
