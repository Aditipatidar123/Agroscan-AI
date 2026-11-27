# Model Weights Directory

Place your trained YOLO model weights and exported ONNX models in this directory.

## Expected Files:
- `best.pt`: Trained YOLOv8 object detection weights (e.g. trained on PlantDoc or field dataset).
- `best.onnx`: Exported ONNX format model for edge deployment and latency benchmarking.

## How to export YOLO to ONNX:
```python
from ultralytics import YOLO

model = YOLO("best.pt")
model.export(format="onnx", imgsz=640, dynamic=False)
```

> **Note:** If `best.pt` is not present, the system runs in an automated simulation mode for demonstration and testing purposes.
