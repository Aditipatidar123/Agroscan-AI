import base64
import cv2
import numpy as np
from typing import List, Dict, Any, Tuple
from PIL import Image
import io

def bytes_to_cv2(image_bytes: bytes) -> np.ndarray:
    """Converts raw image bytes to an OpenCV BGR image."""
    nparr = np.frombuffer(image_bytes, np.uint8)
    image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Failed to decode image from bytes. Unsupported format or corrupted file.")
    return image

def cv2_to_base64(image: np.ndarray, format: str = ".jpg") -> str:
    """Encodes an OpenCV image to base64 JPEG/PNG string."""
    success, buffer = cv2.imencode(format, image)
    if not success:
        raise ValueError("Failed to encode image to buffer")
    return base64.b64encode(buffer).decode("utf-8")

def draw_detections(
    image: np.ndarray, 
    detections: List[Dict[str, Any]], 
    severity_level: str = "Mild"
) -> np.ndarray:
    """
    Draws professional bounding boxes, label badges, and confidence metrics on the image.
    Uses colors aligned with disease severity.
    """
    annotated = image.copy()
    h, w, _ = annotated.shape
    
    # Severity color mapping (BGR format for OpenCV)
    color_map = {
        "Mild": (46, 204, 113),      # Green
        "Moderate": (0, 165, 255),    # Orange
        "Severe": (50, 50, 220)       # Crimson Red
    }
    box_color = color_map.get(severity_level, (0, 255, 0))

    for det in detections:
        bbox = det.get("bbox", [])
        if len(bbox) != 4:
            continue
            
        xmin, ymin, xmax, ymax = [int(coord) for coord in bbox]
        # Clamp to bounds
        xmin = max(0, min(xmin, w - 1))
        xmax = max(0, min(xmax, w - 1))
        ymin = max(0, min(ymin, h - 1))
        ymax = max(0, min(ymax, h - 1))
        
        label = det.get("class_name", "Lesion")
        conf = det.get("confidence", 0.0)
        label_text = f"{label} {conf*100:.1f}%"
        
        # Bounding box
        thickness = max(2, int(min(h, w) / 250))
        cv2.rectangle(annotated, (xmin, ymin), (xmax, ymax), box_color, thickness)
        
        # Label badge background
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = max(0.45, min(w, h) / 1200)
        (text_w, text_h), baseline = cv2.getTextSize(label_text, font, font_scale, 1)
        
        badge_ymin = max(0, ymin - text_h - 10)
        badge_ymax = ymin
        badge_xmax = min(w, xmin + text_w + 10)
        
        cv2.rectangle(annotated, (xmin, badge_ymin), (badge_xmax, badge_ymax), box_color, -1)
        cv2.putText(
            annotated, 
            label_text, 
            (xmin + 5, ymin - 5), 
            font, 
            font_scale, 
            (255, 255, 255), 
            1, 
            cv2.LINE_AA
        )
        
    return annotated
