from fastapi import APIRouter, File, UploadFile, Query, HTTPException, status
from typing import Optional, Dict, Any, List
import cv2

from app.config import settings
from app.api.schemas import (
    PredictionResponse, 
    AdvisoryDetails, 
    HealthResponse, 
    BoundingBox
)
from app.utils.image_processing import (
    bytes_to_cv2, 
    cv2_to_base64, 
    draw_detections
)
from app.models.yolo_detector import yolo_detector
from app.models.onnx_inference import onnx_detector
from app.services.severity_engine import severity_engine
from app.services.advisory_engine import advisory_engine
from app.services.explainability import explainability_engine
from app.utils.logger import logger

router = APIRouter()

@router.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check():
    """Health check endpoint indicating model and advisory database readiness."""
    return HealthResponse(
        status="healthy",
        app_name=settings.PROJECT_NAME,
        version=settings.VERSION,
        model_weights_found=yolo_detector.is_loaded,
        inference_engine="Ultralytics YOLO (Trained Weights)" if yolo_detector.is_loaded else "Heuristic Simulation Mode",
        advisory_records_count=len(advisory_engine.advisory_db)
    )

@router.get("/diseases", response_model=List[str], tags=["Advisory"])
async def list_supported_diseases():
    """Lists all diseases registered in the agricultural advisory knowledge base."""
    return list(advisory_engine.advisory_db.keys())

@router.get("/advisory/{disease_name}", response_model=AdvisoryDetails, tags=["Advisory"])
async def get_advisory(
    disease_name: str, 
    severity_level: str = Query("Mild", pattern="^(Mild|Moderate|Severe)$")
):
    """Retrieves structured advisory for a specific disease class and severity tier."""
    return advisory_engine.get_advisory(disease_name, severity_level)

@router.post("/predict", response_model=PredictionResponse, tags=["Inference"])
async def predict_crop_disease(
    file: UploadFile = File(..., description="Crop leaf image file (JPEG, PNG, WebP)"),
    conf_threshold: float = Query(0.40, ge=0.05, le=0.95, description="Confidence threshold"),
    include_explainability: bool = Query(True, description="Generate Grad-CAM++ saliency heatmap overlay")
):
    """
    Main diagnosis pipeline:
    1. Preprocesses uploaded leaf image
    2. Runs YOLO object detection for disease identification and lesion localization
    3. Calculates severity percentage and categorizes as Mild (<10%), Moderate (10-30%), or Severe (>30%)
    4. Gathers tailored preventive, biological, chemical, and field action advisories
    5. Optionally generates Grad-CAM++ attention visualization
    """
    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail="Uploaded file must be a valid image format."
        )

    try:
        image_bytes = await file.read()
        image_bgr = bytes_to_cv2(image_bytes)
    except Exception as e:
        logger.error(f"Image decode failed: {e}")
        raise HTTPException(status_code=400, detail="Corrupted or unreadable image.")

    # 1. Detection
    detections, primary_disease, overall_conf, latency_ms = yolo_detector.predict(
        image_bgr=image_bgr,
        conf_thresh=conf_threshold
    )

    # 2. Severity Estimation
    severity_assessment = severity_engine.estimate_severity(
        image_bgr=image_bgr,
        detections=detections,
        disease_class=primary_disease
    )

    # 3. Advisory Compilation
    advisory_data = advisory_engine.get_advisory(
        disease_name=primary_disease,
        severity_level=severity_assessment.level
    )

    # 4. Image Annotations
    annotated_bgr = draw_detections(
        image=image_bgr,
        detections=detections,
        severity_level=severity_assessment.level
    )
    annotated_base64 = cv2_to_base64(annotated_bgr)

    # 5. Explainability (Feature-CAM / Saliency)
    explainability_base64 = None
    if include_explainability:
        explainability_base64 = explainability_engine.get_explainability_base64(
            image_bgr=image_bgr,
            detections=detections,
            yolo_model=yolo_detector.model
        )

    # Format bounding boxes
    pydantic_boxes = [
        BoundingBox(
            bbox=d["bbox"],
            confidence=d["confidence"],
            class_id=d["class_id"],
            class_name=d["class_name"]
        )
        for d in detections
    ]

    return PredictionResponse(
        success=True,
        primary_disease=advisory_data.disease_name,
        confidence=overall_conf,
        total_lesions_detected=len(detections),
        detections=pydantic_boxes,
        severity=severity_assessment,
        advisory=advisory_data,
        inference_time_ms=latency_ms,
        annotated_image_base64=annotated_base64,
        explainability_heatmap_base64=explainability_base64,
        model_type="YOLOv8-FieldDetection" if yolo_detector.is_loaded else "YOLOv8-Demo"
    )

@router.get("/benchmark/onnx", tags=["Benchmarking"])
async def benchmark_onnx_runtime():
    """Benchmarks ONNX Runtime edge inference latency."""
    return onnx_detector.benchmark_inference()
