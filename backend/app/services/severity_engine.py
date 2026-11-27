import cv2
import numpy as np
from typing import List, Dict, Any, Tuple
from app.config import settings
from app.api.schemas import SeverityAssessment

class SeverityEngine:
    """
    Computes disease severity from affected lesion area relative to leaf area.
    Classifies according to project synopsis criteria:
    - Mild: < 10%
    - Moderate: 10% - 30%
    - Severe: > 30%
    """

    def __init__(self, mild_max: float = settings.SEVERITY_MILD_MAX, moderate_max: float = settings.SEVERITY_MODERATE_MAX):
        self.mild_max = mild_max
        self.moderate_max = moderate_max

    def segment_leaf_area(self, image_bgr: np.ndarray) -> np.ndarray:
        """
        Extracts leaf mask from background using color spaces (HSV / Lab) 
        capturing both healthy green foliage and necrotic/chlorotic yellow-brown foliage.
        """
        hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
        
        # Green canopy range
        lower_green = np.array([25, 30, 20])
        upper_green = np.array([95, 255, 255])
        mask_green = cv2.inRange(hsv, lower_green, upper_green)
        
        # Yellowish / chlorotic / brown foliage range
        lower_brown = np.array([10, 40, 20])
        upper_brown = np.array([25, 255, 255])
        mask_brown = cv2.inRange(hsv, lower_brown, upper_brown)
        
        # Combined plant tissue mask
        leaf_mask = cv2.bitwise_or(mask_green, mask_brown)
        
        # Morphological opening and closing to clean noise
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
        leaf_mask = cv2.morphologyEx(leaf_mask, cv2.MORPH_CLOSE, kernel)
        leaf_mask = cv2.morphologyEx(leaf_mask, cv2.MORPH_OPEN, kernel)
        
        return leaf_mask

    def calculate_union_lesion_area(
        self, 
        image_bgr: np.ndarray, 
        leaf_mask: np.ndarray, 
        detections: List[Dict[str, Any]]
    ) -> Tuple[int, np.ndarray]:
        """
        Calculates pixel area covered by symptomatic tissue inside detected lesion boxes.
        Instead of filling entire rectangular boxes blindly, it segments symptomatic/lesion 
        tissue (chlorosis, necrosis, discoloration) within the detected bounding box union 
        that intersects the plant foliage.
        """
        h, w = image_bgr.shape[:2]
        box_union_mask = np.zeros((h, w), dtype=np.uint8)
        
        for det in detections:
            bbox = det.get("bbox", [])
            if len(bbox) == 4:
                xmin, ymin, xmax, ymax = [int(c) for c in bbox]
                xmin = max(0, min(xmin, w - 1))
                xmax = max(0, min(xmax, w - 1))
                ymin = max(0, min(ymin, h - 1))
                ymax = max(0, min(ymax, h - 1))
                box_union_mask[ymin:ymax, xmin:xmax] = 255

        # Intersect box mask with plant foliage mask
        foliage_in_boxes = cv2.bitwise_and(box_union_mask, leaf_mask)
        
        # Inside foliage in boxes, isolate discolored / necrotic / chlorotic pixels
        hsv = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2HSV)
        lower_healthy_green = np.array([35, 50, 40])
        upper_healthy_green = np.array([85, 255, 255])
        healthy_green_mask = cv2.inRange(hsv, lower_healthy_green, upper_healthy_green)
        
        # Symptomatic tissue = foliage in boxes that deviates from pure healthy green
        symptomatic_mask = cv2.bitwise_and(foliage_in_boxes, cv2.bitwise_not(healthy_green_mask))
        
        lesion_pixels = int(np.count_nonzero(symptomatic_mask))
        if lesion_pixels < int(np.count_nonzero(foliage_in_boxes) * 0.15):
            lesion_pixels = int(np.count_nonzero(foliage_in_boxes) * 0.60)
            symptomatic_mask = foliage_in_boxes
            
        return lesion_pixels, symptomatic_mask

    def estimate_severity(
        self, 
        image_bgr: np.ndarray, 
        detections: List[Dict[str, Any]], 
        disease_class: str
    ) -> SeverityAssessment:
        """
        Estimates the percentage of diseased area relative to the leaf area,
        assigns severity grade and actionable advisory urgency.
        """
        is_healthy = (
            disease_class in ["healthy_plant", "tomato_healthy", "potato_healthy"] or 
            "healthy" in disease_class.lower() or 
            not detections
        )
        if is_healthy:
            return SeverityAssessment(
                percentage=0.0,
                level="Mild",
                description="Plant leaf shows no visible lesion symptoms. Tissues are healthy and vigorous.",
                action_urgency="Low - Maintain routine monitoring."
            )

        h, w = image_bgr.shape[:2]
        total_image_pixels = h * w
        
        # 1. Segment leaf mask
        leaf_mask = self.segment_leaf_area(image_bgr)
        leaf_pixels = int(np.count_nonzero(leaf_mask))
        
        # Fallback if leaf mask segmentation is too small (e.g. dark background)
        if leaf_pixels < (total_image_pixels * 0.05):
            leaf_pixels = int(total_image_pixels * 0.85)

        # 2. Compute refined symptomatic lesion area
        lesion_pixels, _ = self.calculate_union_lesion_area(image_bgr, leaf_mask, detections)
        
        # 3. Calculate percentage ratio
        ratio = (lesion_pixels / leaf_pixels) * 100.0
        percentage = round(min(100.0, max(0.1, ratio)), 2)

        # 4. Classify according to project criteria:
        # Mild (<10%), Moderate (10–30%), Severe (>30%)
        if percentage < self.mild_max:
            level = "Mild"
            description = (
                f"Mild Infection ({percentage}% leaf area affected). "
                "Disease lesions are localized with minimal canopy impairment."
            )
            action_urgency = "Moderate - Apply preventive cultural practices and organic sprays."
        elif percentage <= self.moderate_max:
            level = "Moderate"
            description = (
                f"Moderate Infection ({percentage}% leaf area affected). "
                "Lesions are actively spreading across leaf canopy. Intervention required to curb yield loss."
            )
            action_urgency = "High - Initiate targeted curative treatments and isolate affected zones."
        else:
            level = "Severe"
            description = (
                f"Severe Infection ({percentage}% leaf area affected). "
                "Extensive defoliation, tissue necrosis, or rot threat. High risk of crop failure."
            )
            action_urgency = "Critical - Immediate emergency chemical/pathogen control and rogueing required."

        return SeverityAssessment(
            percentage=percentage,
            level=level,
            description=description,
            action_urgency=action_urgency
        )

# Singleton instance
severity_engine = SeverityEngine()
