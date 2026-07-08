#!/bin/bash
# Convert dataset to NeRF Synthetic (Lego) format
# Run this after COLMAP processing completes

set -e

echo "==========================================================="
echo "Converting to NeRF Synthetic (Lego) Format"
echo "==========================================================="
echo ""

# Check if transforms.json exists
if [ ! -f "transforms.json" ]; then
    echo "ERROR: transforms.json not found!"
    echo "Make sure you've run COLMAP processing first:"
    echo "  ns-process-data colmap --data raw --output-dir ."
    exit 1
fi

echo "Running conversion script..."
python3 convert_to_lego_format.py --dataset-dir .

if [ $? -eq 0 ]; then
    echo ""
    echo "==========================================================="
    echo "Conversion Complete!"
    echo "==========================================================="
    echo ""
    echo "You can now train with nerfacto or instant-ngp:"
    echo "  ns-train nerfacto --data . --relative-model-dir outputs"
else
    echo "Conversion failed! Check output above for errors."
    exit 1
fi
