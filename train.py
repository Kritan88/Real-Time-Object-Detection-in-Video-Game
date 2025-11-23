import torch
from yolov5 import train
from pathlib import Path

# Use absolute paths
# Since it just doesn't seem to run with relative path
BASE_DIR = Path(__file__).parent.resolve()
DATASET_ROOT = BASE_DIR / "custom_dataset"
YAML_PATH = BASE_DIR / "dataset.yaml"

# Verifying Paths
print(f"Dataset exists: {DATASET_ROOT.exists()}")
print(f"YAML exists: {YAML_PATH.exists()}")

args = {
    'weights': 'yolov5s.pt',
    'data': str(YAML_PATH),
    'epochs': 100,
    'batch-size': 8,
    'imgsz': 640,
    'device': '0' if torch.cuda.is_available() else 'cpu',
    'name': 'castle_crashers_v1',
    'exist-ok': True,  # Allow overwriting
    'workers': 4  # Reduce for CPU
}

if __name__ == '__main__':
    # Since my PC just crashes when workers
    # and batch-size attributes are specified.
    # freeze_support is imported to fix this problem
    from multiprocessing import freeze_support
    freeze_support()
    train.run(**args)