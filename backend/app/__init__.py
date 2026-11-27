"""
Crop Diseases Detection & Advisory Backend Application Package
"""
import sys
from pathlib import Path

# Ensure backend directory is in sys.path so 'app.*' imports resolve
_BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

__version__ = "1.0.0"

# Expose 'app' directly so `uvicorn backend.app:app` works seamlessly
try:
    from app.main import app
except ImportError:
    try:
        from backend.app.main import app
    except ImportError:
        app = None

__all__ = ["app", "__version__"]
