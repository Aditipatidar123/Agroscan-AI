"""
AgroScan AI - Streamlit Frontend Web App Runner
Usage from workspace root:
    python run_frontend.py
"""
import sys
import subprocess
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
APP_PATH = ROOT_DIR / "frontend" / "app.py"

if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("🌾 Starting AgroScan AI Streamlit Frontend UI")
    print(f"   Target:   {APP_PATH}")
    print("   URL:      http://localhost:8501")
    print("=" * 60 + "\n")
    subprocess.run([sys.executable, "-m", "streamlit", "run", str(APP_PATH)])
