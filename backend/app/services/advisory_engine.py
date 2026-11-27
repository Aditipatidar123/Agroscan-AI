import json
from pathlib import Path
from typing import Dict, Any, Optional
from app.config import settings
from app.api.schemas import AdvisoryDetails
from app.utils.logger import logger

class AdvisoryEngine:
    """
    Retrieves and tailors actionable agricultural disease advisory 
    including preventive, biological/organic, chemical, and field action advice.
    """

    def __init__(self, data_path: Path = settings.ADVISORY_DATA_PATH):
        self.data_path = data_path
        self.advisory_db: Dict[str, Any] = {}
        self.load_advisory_data()

    def load_advisory_data(self) -> None:
        """Loads JSON advisory knowledge base."""
        if not self.data_path.exists():
            logger.warning(f"Advisory data file not found at {self.data_path}")
            self.advisory_db = {}
            return

        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                self.advisory_db = json.load(f)
            logger.info(f"Loaded {len(self.advisory_db)} disease advisory records.")
        except Exception as e:
            logger.error(f"Failed to load advisory data: {e}")
            self.advisory_db = {}

    def normalize_disease_key(self, raw_name: str) -> str:
        """Normalizes class names (e.g. 'Tomato Early Blight' -> 'tomato_early_blight')."""
        if raw_name in self.advisory_db:
            return raw_name
            
        raw_clean = raw_name.strip().lower().replace("-", "_").replace(" ", "_")
        if raw_clean in self.advisory_db:
            return raw_clean

        aliases = {
            "tomato_leaf": "tomato_healthy",
            "potato_leaf": "potato_healthy",
            "corn_rust_leaf": "corn_common_rust",
            "corn_leaf_blight": "corn_leaf_blight",
            "corn_gray_leaf_spot": "corn_gray_leaf_spot",
            "tomato_early_blight_leaf": "tomato_early_blight",
            "tomato_leaf_late_blight": "tomato_late_blight",
            "tomato_leaf_bacterial_spot": "tomato_bacterial_spot",
            "tomato_septoria_leaf_spot": "tomato_septoria_leaf_spot",
            "tomato_mold_leaf": "tomato_leaf_mold",
            "tomato_leaf_mosaic_virus": "tomato_mosaic_virus",
            "tomato_leaf_yellow_virus": "tomato_yellow_leaf_curl",
            "potato_leaf_early_blight": "potato_early_blight",
            "potato_leaf_late_blight": "potato_late_blight"
        }
        if raw_clean in aliases:
            return aliases[raw_clean]

        clean = raw_clean.replace("_", " ")
        for key in self.advisory_db.keys():
            k_clean = key.replace("_", " ")
            if clean == k_clean:
                return key
        for key in self.advisory_db.keys():
            k_clean = key.replace("_", " ")
            if clean in k_clean or k_clean in clean:
                return key
        return "healthy_plant"

    def get_advisory(self, disease_name: str, severity_level: str = "Mild") -> AdvisoryDetails:
        """
        Fetches tailored advisory for a given disease and adjusts severity-based notes.
        """
        key = self.normalize_disease_key(disease_name)
        data = self.advisory_db.get(key)

        if not data:
            # Fallback default advisory
            return AdvisoryDetails(
                disease_name=disease_name,
                scientific_name="Unspecified pathogen",
                affected_crops=["Multiple"],
                symptoms="Foliar discoloration or necrotic lesions detected.",
                favorable_conditions="High moisture, inadequate aeration.",
                preventive_measures=[
                    "Inspect surrounding crops regularly.",
                    "Ensure adequate field drainage and proper plant spacing."
                ],
                biological_organic_treatments=[
                    "Apply prophylactic neem oil spray (1%).",
                    "Introduce beneficial biocontrol agents such as Trichoderma."
                ],
                chemical_management=[
                    "Consult local agricultural extension officer for certified fungicide recommendations."
                ],
                field_actions=[
                    "Isolate diseased plants to curb contagion.",
                    "Sanitize field instruments after handling infected vegetation."
                ],
                severity_note=f"Current condition classified as {severity_level}."
            )

        severity_info = data.get("severity_levels", {}).get(
            severity_level, 
            f"Condition classified as {severity_level} severity."
        )

        return AdvisoryDetails(
            disease_name=data.get("disease_name", disease_name),
            scientific_name=data.get("scientific_name", "N/A"),
            affected_crops=data.get("affected_crops", []),
            symptoms=data.get("symptoms", ""),
            favorable_conditions=data.get("favorable_conditions", ""),
            preventive_measures=data.get("preventive_measures", []),
            biological_organic_treatments=data.get("biological_organic_treatments", []),
            chemical_management=data.get("chemical_management", []),
            field_actions=data.get("field_actions", []),
            severity_note=severity_info
        )

# Singleton instance
advisory_engine = AdvisoryEngine()
