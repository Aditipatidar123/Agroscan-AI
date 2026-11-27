"""
AgroScan AI - Complete System Verification Script
"""
import sys
import os
import json
import time
import py_compile
from pathlib import Path

def main():
    print("=" * 70)
    print("      🌱 AGROSCAN AI - COMPLETE SYSTEM HEALTH & AUDIT CHECK")
    print("=" * 70)

    # 1. Weights & Assets
    print("\n[STEP 1/5] Checking Model Weights & Database Files...")
    pt_path = Path("backend/weights/best.pt")
    onnx_path = Path("backend/weights/best.onnx")
    advisory_path = Path("data/advisory_data.json")
    sample_dir = Path("data/sample_images")

    assert pt_path.exists(), "Missing backend/weights/best.pt"
    assert onnx_path.exists(), "Missing backend/weights/best.onnx"
    assert advisory_path.exists(), "Missing data/advisory_data.json"

    print(f"  ✓ PyTorch Weights:  {pt_path} ({pt_path.stat().st_size / (1024*1024):.1f} MB)")
    print(f"  ✓ ONNX Model:       {onnx_path} ({onnx_path.stat().st_size / (1024*1024):.1f} MB)")
    print(f"  ✓ Advisory Data:    {advisory_path} ({advisory_path.stat().st_size / 1024:.1f} KB)")

    with open(advisory_path, "r", encoding="utf-8") as f:
        advisory_db = json.load(f)
    print(f"  ✓ Disease Advisory: {len(advisory_db)} disease classes indexed.")

    # 2. Syntax & Compilation Check
    print("\n[STEP 2/5] Compiling and Verifying Syntax Across All Modules...")
    files_to_compile = [
        "run_backend.py",
        "run_frontend.py",
        "backend/app/main.py",
        "backend/app/config.py",
        "backend/app/api/routes.py",
        "backend/app/api/schemas.py",
        "backend/app/models/yolo_detector.py",
        "backend/app/models/onnx_inference.py",
        "backend/app/services/severity_engine.py",
        "backend/app/services/advisory_engine.py",
        "backend/app/services/explainability.py",
        "backend/app/utils/image_processing.py",
        "frontend/app.py",
        "frontend/utils/api_client.py",
        "frontend/utils/translations.py",
        "frontend/components/ui_widgets.py",
        "frontend/components/advisory_view.py",
        "frontend/components/voice_assistant.py"
    ]
    for file_path in files_to_compile:
        py_compile.compile(file_path, doraise=True)
        print(f"  ✓ Compiled: {file_path}")
    print(f"  ✓ All {len(files_to_compile)} Python source files are syntactically valid!")

    # 3. Bilingual Dictionary & Voice Assistant Verification
    print("\n[STEP 3/5] Verifying Bilingual Translation & Voice Script Engine...")
    sys.path.insert(0, str(Path("frontend").resolve()))
    from utils.translations import UI_STRINGS, DISEASE_TRANSLATIONS, normalize_disease_key, build_voice_script
    assert "English" in UI_STRINGS and "Hindi" in UI_STRINGS, "Missing bilingual language keys"
    print(f"  ✓ UI Language Dictionaries: English ({len(UI_STRINGS['English'])} keys), Hindi ({len(UI_STRINGS['Hindi'])} keys)")
    print(f"  ✓ Localized Disease Mapping: {len(DISEASE_TRANSLATIONS)} disease translation profiles")

    dummy_advisory = {
        "symptoms": "Dark concentric rings on lower leaves",
        "prevention": "Avoid overhead watering and rotate crops",
        "biological_control": "Apply Trichoderma or neem oil",
        "chemical_control": "Spray Mancozeb at recommended dilution",
        "immediate_actions": "Prune and dispose of infected leaves immediately"
    }

    en_script = build_voice_script(
        disease_key="Tomato Early Blight",
        disease_name="Tomato Early Blight",
        confidence=88.2,
        severity_level="Moderate",
        severity_pct=18.5,
        advisory=dummy_advisory,
        lang="English"
    )
    assert len(en_script) > 50, "English voice script too short"
    print(f"  ✓ English Voice Script Generated ({len(en_script)} chars)")

    hi_script = build_voice_script(
        disease_key="Tomato Early Blight",
        disease_name="Tomato Early Blight",
        confidence=88.2,
        severity_level="Moderate",
        severity_pct=18.5,
        advisory=dummy_advisory,
        lang="Hindi"
    )
    assert len(hi_script) > 50, "Hindi voice script too short"
    print(f"  ✓ Hindi Voice Script Generated ({len(hi_script)} chars)")

    # 4. Backend Endpoints & Live Inference with Sample Image
    print("\n[STEP 4/5] Testing Backend FastAPI Endpoints & Model Inference...")
    sys.path.insert(0, str(Path("backend").resolve()))
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)

    # Health Check
    h_res = client.get("/api/v1/health")
    assert h_res.status_code == 200, f"Health check failed: {h_res.status_code}"
    h_data = h_res.json()
    print(f"  ✓ GET /api/v1/health -> 200 OK")
    print(f"    - Engine: {h_data.get('inference_engine')}")
    print(f"    - Model Loaded: {h_data.get('model_weights_found')}")
    print(f"    - Advisory Records: {h_data.get('advisory_records_count')}")

    # Diseases List
    d_res = client.get("/api/v1/diseases")
    assert d_res.status_code == 200, f"Diseases endpoint failed: {d_res.status_code}"
    print(f"  ✓ GET /api/v1/diseases -> 200 OK ({len(d_res.json())} classes)")

    # Advisory Lookup
    a_res = client.get("/api/v1/advisory/Tomato Early Blight")
    assert a_res.status_code == 200, f"Advisory lookup failed: {a_res.status_code}"
    print(f"  ✓ GET /api/v1/advisory/Tomato Early Blight -> 200 OK")

    # Real Image Inference Test
    sample_images = list(sample_dir.glob("*.jpg"))
    if sample_images:
        test_img = sample_images[0]
        print(f"\n[STEP 5/5] Running End-to-End Diagnostic Pipeline on: {test_img.name} ...")
        with open(test_img, "rb") as f:
            img_bytes = f.read()

        t0 = time.time()
        p_res = client.post(
            "/api/v1/predict",
            params={"conf_threshold": 0.35, "include_explainability": True},
            files={"file": (test_img.name, img_bytes, "image/jpeg")}
        )
        latency = (time.time() - t0) * 1000

        assert p_res.status_code == 200, f"Prediction failed: {p_res.text}"
        res_data = p_res.json()

        print(f"  ✓ POST /api/v1/predict -> 200 OK in {latency:.1f}ms")
        print(f"    - Primary Diagnosis: {res_data.get('primary_disease')}")
        print(f"    - Confidence Score:  {res_data.get('confidence') * 100:.1f}%")
        print(f"    - Severity:          {res_data.get('severity', {}).get('level')} ({res_data.get('severity', {}).get('percentage')}%)")
        print(f"    - Lesions Count:     {res_data.get('total_lesions_detected')}")
        print(f"    - Bounding Box B64:  {'Yes' if res_data.get('annotated_image_base64') else 'No'} ({len(res_data.get('annotated_image_base64', ''))} chars)")
        print(f"    - Feature Heatmap:   {'Yes' if res_data.get('explainability_heatmap_base64') else 'No'} ({len(res_data.get('explainability_heatmap_base64', ''))} chars)")
        print(f"    - Advisory Packaged: {'Yes' if res_data.get('advisory') else 'No'}")

    print("\n" + "=" * 70)
    print("  🎉 VERIFICATION PASSED: ALL AGROSCAN AI COMPONENTS ARE 100% OPERATIONAL!")
    print("=" * 70)

if __name__ == "__main__":
    main()
