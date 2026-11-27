import requests
from typing import Dict, Any, Optional, Tuple, List

class APIClient:
    """HTTP client to communicate with the FastAPI backend."""

    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url.rstrip("/")

    def _get_candidate_urls(self, path: str) -> List[str]:
        """Returns candidate URLs trying both 127.0.0.1 and localhost to avoid Windows IPv6 resolution issues."""
        norm_path = path if path.startswith("/") else f"/{path}"
        primary = f"{self.base_url}{norm_path}"
        candidates = [primary]
        if "localhost" in self.base_url:
            candidates.append(f"{self.base_url.replace('localhost', '127.0.0.1')}{norm_path}")
        elif "127.0.0.1" in self.base_url:
            candidates.append(f"{self.base_url.replace('127.0.0.1', 'localhost')}{norm_path}")
        return candidates

    def check_health(self) -> Tuple[bool, Dict[str, Any]]:
        """Checks if backend service is reachable and healthy."""
        last_error = "Unknown error"
        for url in self._get_candidate_urls("/api/v1/health"):
            try:
                resp = requests.get(url, timeout=3.0)
                if resp.status_code == 200:
                    # Update base_url to working candidate
                    if "127.0.0.1" in url and "localhost" in self.base_url:
                        self.base_url = self.base_url.replace("localhost", "127.0.0.1")
                    elif "localhost" in url and "127.0.0.1" in self.base_url:
                        self.base_url = self.base_url.replace("127.0.0.1", "localhost")
                    return True, resp.json()
                last_error = f"Status code: {resp.status_code}"
            except Exception as e:
                last_error = str(e)
        return False, {"error": last_error}

    def predict_disease(
        self, 
        image_bytes: bytes, 
        conf_threshold: float = 0.40, 
        include_explainability: bool = True
    ) -> Tuple[bool, Optional[Dict[str, Any]], str]:
        """Sends image to backend /predict endpoint."""
        params = {
            "conf_threshold": conf_threshold,
            "include_explainability": include_explainability
        }
        files = {
            "file": ("leaf_image.jpg", image_bytes, "image/jpeg")
        }
        
        last_err = ""
        for url in self._get_candidate_urls("/api/v1/predict"):
            try:
                resp = requests.post(url, params=params, files=files, timeout=35.0)
                if resp.status_code == 200:
                    return True, resp.json(), "Success"
                return False, None, f"Backend returned HTTP {resp.status_code}: {resp.text}"
            except (requests.exceptions.ConnectionError, requests.exceptions.ConnectTimeout) as e:
                last_err = f"Could not connect to FastAPI backend at {url}. Ensure backend server is running on port 8000."
                continue
            except requests.exceptions.ReadTimeout:
                return False, None, "Inference request timed out. The backend model is taking longer than expected."
            except Exception as e:
                return False, None, f"Request failed: {str(e)}"
        
        return False, None, last_err or f"Could not connect to FastAPI backend at {self.base_url}. Ensure backend is running."

    def get_supported_diseases(self) -> list:
        """Fetches list of registered diseases."""
        for url in self._get_candidate_urls("/api/v1/diseases"):
            try:
                resp = requests.get(url, timeout=3.0)
                if resp.status_code == 200:
                    return resp.json()
            except Exception:
                continue
        return []

    def get_advisory(self, disease_name: str, severity: str = "Mild") -> Optional[Dict[str, Any]]:
        """Fetches disease advisory details."""
        params = {"severity_level": severity}
        for url in self._get_candidate_urls(f"/api/v1/advisory/{disease_name}"):
            try:
                resp = requests.get(url, params=params, timeout=3.0)
                if resp.status_code == 200:
                    return resp.json()
            except Exception:
                continue
        return None
