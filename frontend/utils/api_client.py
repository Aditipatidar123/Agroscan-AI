import requests
from typing import Dict, Any, Optional, Tuple

class APIClient:
    """HTTP client to communicate with the FastAPI backend."""

    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url.rstrip("/")

    def check_health(self) -> Tuple[bool, Dict[str, Any]]:
        """Checks if backend service is reachable and healthy."""
        url = f"{self.base_url}/api/v1/health"
        try:
            resp = requests.get(url, timeout=3.0)
            if resp.status_code == 200:
                return True, resp.json()
            return False, {"error": f"Status code: {resp.status_code}"}
        except Exception as e:
            return False, {"error": str(e)}

    def predict_disease(
        self, 
        image_bytes: bytes, 
        conf_threshold: float = 0.40, 
        include_explainability: bool = True
    ) -> Tuple[bool, Optional[Dict[str, Any]], str]:
        """Sends image to backend /predict endpoint."""
        url = f"{self.base_url}/api/v1/predict"
        params = {
            "conf_threshold": conf_threshold,
            "include_explainability": include_explainability
        }
        files = {
            "file": ("leaf_image.jpg", image_bytes, "image/jpeg")
        }
        try:
            resp = requests.post(url, params=params, files=files, timeout=30.0)
            if resp.status_code == 200:
                return True, resp.json(), "Success"
            return False, None, f"Backend returned error: {resp.text}"
        except requests.exceptions.ConnectionError:
            return False, None, "Could not connect to FastAPI backend. Ensure backend server is running on port 8000."
        except Exception as e:
            return False, None, f"Request failed: {str(e)}"

    def get_supported_diseases(self) -> list:
        """Fetches list of registered diseases."""
        url = f"{self.base_url}/api/v1/diseases"
        try:
            resp = requests.get(url, timeout=3.0)
            if resp.status_code == 200:
                return resp.json()
            return []
        except Exception:
            return []

    def get_advisory(self, disease_name: str, severity: str = "Mild") -> Optional[Dict[str, Any]]:
        """Fetches disease advisory details."""
        url = f"{self.base_url}/api/v1/advisory/{disease_name}"
        params = {"severity_level": severity}
        try:
            resp = requests.get(url, params=params, timeout=3.0)
            if resp.status_code == 200:
                return resp.json()
            return None
        except Exception:
            return None
