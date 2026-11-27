import time
from pathlib import Path
from typing import List, Dict, Any, Tuple
import cv2
import numpy as np
from app.config import settings
from app.utils.logger import logger

class ONNXDiseaseDetector:
    """
    ONNX Runtime inference engine for lightweight and edge deployment benchmarking.
    """

    def __init__(self, model_path: Path = settings.ONNX_MODEL_PATH):
        self.model_path = model_path
        self.session = None
        self.is_loaded = False
        self._init_session()

    def _init_session(self) -> None:
        """Initializes ONNX Runtime session if ONNX model is available."""
        if self.model_path.exists():
            try:
                import onnxruntime as ort
                logger.info(f"Initializing ONNX Runtime session for {self.model_path}...")
                self.session = ort.InferenceSession(
                    str(self.model_path), 
                    providers=["CPUExecutionProvider"]
                )
                self.is_loaded = True
                logger.info("ONNX Runtime session ready.")
            except Exception as e:
                logger.error(f"Failed to load ONNX model: {e}")
                self.session = None
                self.is_loaded = False
        else:
            logger.info(f"ONNX model not found at {self.model_path}. ONNX engine standby.")
            self.session = None
            self.is_loaded = False

    def benchmark_inference(self, num_iterations: int = 20) -> Dict[str, Any]:
        """
        Benchmarks inference latency (useful for edge deployment evaluation).
        """
        if not self.is_loaded or self.session is None:
            return {
                "status": "unavailable",
                "message": "ONNX model not loaded. Export YOLO model to ONNX using `model.export(format='onnx')`."
            }

        inputs = self.session.get_inputs()
        input_name = inputs[0].name
        raw_shape = inputs[0].shape
        # Handle dynamic dimensions safely (replace None or str with valid defaults)
        shape = []
        default_dims = [1, 3, 416, 416]
        for i, dim in enumerate(raw_shape):
            if dim is None or isinstance(dim, str):
                shape.append(default_dims[i] if i < len(default_dims) else 1)
            else:
                shape.append(int(dim))
        dummy_input = np.random.randn(*shape).astype(np.float32)

        latencies = []
        for _ in range(num_iterations):
            t0 = time.perf_counter()
            self.session.run(None, {input_name: dummy_input})
            latencies.append((time.perf_counter() - t0) * 1000.0)

        return {
            "status": "success",
            "model_path": str(self.model_path),
            "iterations": num_iterations,
            "mean_latency_ms": round(float(np.mean(latencies)), 2),
            "min_latency_ms": round(float(np.min(latencies)), 2),
            "max_latency_ms": round(float(np.max(latencies)), 2),
            "fps": round(1000.0 / float(np.mean(latencies)), 1)
        }

onnx_detector = ONNXDiseaseDetector()
