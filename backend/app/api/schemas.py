from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class BoundingBox(BaseModel):
    bbox: List[float] = Field(..., description="[xmin, ymin, xmax, ymax] in pixel coordinates")
    confidence: float = Field(..., ge=0.0, le=1.0)
    class_id: int
    class_name: str

class SeverityAssessment(BaseModel):
    percentage: float = Field(..., ge=0.0, le=100.0, description="Estimated lesion-to-leaf area percentage")
    level: str = Field(..., description="'Mild' (<10%), 'Moderate' (10-30%), or 'Severe' (>30%)")
    description: str
    action_urgency: str

class AdvisoryDetails(BaseModel):
    disease_name: str
    scientific_name: Optional[str] = "N/A"
    affected_crops: List[str] = []
    symptoms: Optional[str] = ""
    favorable_conditions: Optional[str] = ""
    preventive_measures: List[str] = []
    biological_organic_treatments: List[str] = []
    chemical_management: List[str] = []
    field_actions: List[str] = []
    severity_note: Optional[str] = ""

class PredictionResponse(BaseModel):
    success: bool = True
    primary_disease: str
    confidence: float
    total_lesions_detected: int
    detections: List[BoundingBox] = []
    severity: SeverityAssessment
    advisory: AdvisoryDetails
    inference_time_ms: float
    annotated_image_base64: Optional[str] = None
    explainability_heatmap_base64: Optional[str] = None
    model_type: str = "YOLOv8"

class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    model_weights_found: bool
    inference_engine: str
    advisory_records_count: int
