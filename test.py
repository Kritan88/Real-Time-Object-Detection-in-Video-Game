import os
import types
from pathlib import Path
import yaml
from ultralytics import YOLO

# Usage example
dataset_path = "D:/Y3S2 Computer Vision/Workspace/CW/custom_dataset/test"
data_yaml_path = "D:/Y3S2 Computer Vision/Workspace/CW/dataset.yaml"
model_path = "D:/Y3S2 Computer Vision/Workspace/CW/runs/train/castle_crashers_v182/weights/best.pt"

# Load the trained model
model = YOLO(model_path)

# Patch the forward method
original_forward = model.model.forward
def patched_forward(self, x, *args, **kwargs):
    kwargs.pop('embed', None)  # Remove embed if present
    return original_forward(x, *args, **kwargs)
model.model.forward = types.MethodType(patched_forward, model.model)

# Evaluate the model on the test set
results = model.val(
    data="dataset.yaml",  # path to data.yaml in test folder
    split='test',  # use test split
    imgsz=640,     # inference size (pixels)
    batch=8,       # batch size
    conf=0.25,     # confidence threshold
    iou=0.45,      # NMS IoU threshold
    device='cpu',   # use 'cuda' if you have GPU
    plots=True,    # save plots (including confusion matrix)
    name='yolo_val' # save results to 'runs/detect/yolo_val'
)

# Print key metrics
print("\nEvaluation Metrics:")
print(f"Precision: {results.box.mp}")
print(f"Recall: {results.box.mr}")
print(f"mAP50: {results.box.map50}")
print(f"mAP50-95: {results.box.map}")