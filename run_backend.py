"""
AgroScan AI - FastAPI Backend Server Runner
Usage from workspace root:
    python run_backend.py
"""
import sys
from pathlib import Path

# Add backend directory to sys.path so 'app.*' imports work from anywhere
ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "backend"

if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

if __name__ == "__main__":
    import uvicorn
    print("\n" + "=" * 60)
    print("🌱 Starting AgroScan AI FastAPI Backend Server")
    print("   API Docs: http://127.0.0.1:8000/docs")
    print("   Health:   http://127.0.0.1:8000/api/v1/health")
    print("=" * 60 + "\n")
    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)
