import os
from pathlib import Path
try:
    from pydantic_settings import BaseSettings
except ImportError:
    class BaseSettings:
        pass

# Resolve base directories
APP_DIR = Path(__file__).resolve().parent
BACKEND_DIR = APP_DIR.parent
PROJECT_ROOT = BACKEND_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"
WEIGHTS_DIR = BACKEND_DIR / "weights"

class Settings:
    PROJECT_NAME: str = "Crop Disease Detection & Advisory API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    
    # Advisory data path
    ADVISORY_DATA_PATH: Path = DATA_DIR / "advisory_data.json"
    
    # Model configuration
    WEIGHTS_DIR: Path = WEIGHTS_DIR
    YOLO_MODEL_PATH: Path = WEIGHTS_DIR / "best.pt"
    ONNX_MODEL_PATH: Path = WEIGHTS_DIR / "best.onnx"
    CONFIDENCE_THRESHOLD: float = 0.40
    IOU_THRESHOLD: float = 0.45
    
    # Severity Thresholds (as specified in Synopsis)
    # Mild: < 10%
    # Moderate: 10% - 30%
    # Severe: > 30%
    SEVERITY_MILD_MAX: float = 10.0
    SEVERITY_MODERATE_MAX: float = 30.0
    
    # Explainability settings
    GRADCAM_TARGET_LAYER: str = "model.22" # Default YOLOv8 backbone/detect head feature layer
    
    # Server settings
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", 8000))
    CORS_ORIGINS: list = ["*"]

settings = Settings()
