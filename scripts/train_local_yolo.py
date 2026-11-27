"""
Local YOLOv8 Training & Export Script (CPU-Optimized)
Author: Aditi Patidar (0805CS231008) | Major Project | JIT Borawan
Scope: Tomato, Potato, Maize (14 Canonical Foliar Disease & Health Classes)
"""

import sys
import shutil
import argparse
from pathlib import Path
from ultralytics import YOLO

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_YAML = PROJECT_ROOT / "data" / "crop_dataset_yolo" / "data.yaml"
BACKEND_WEIGHTS_DIR = PROJECT_ROOT / "backend" / "weights"

def parse_args():
    parser = argparse.ArgumentParser(description="Train YOLOv8 locally on CPU")
    parser.add_argument("--epochs", type=int, default=10, help="Number of training epochs (default: 10 for CPU)")
    parser.add_argument("--batch", type=int, default=8, help="Batch size (default: 8 to preserve RAM)")
    parser.add_argument("--imgsz", type=int, default=416, help="Image size (default: 416 for fast CPU training)")
    parser.add_argument("--model", type=str, default="yolov8n.pt", help="Base model (default: yolov8n.pt)")
    parser.add_argument("--workers", type=int, default=2, help="Dataloader workers (default: 2 for dual-core CPU)")
    return parser.parse_args()

def main():
    args = parse_args()
    print("=" * 70)
    print("LOCAL YOLOV8 TRAINING PIPELINE (CPU OPTIMIZED)")
    print("=" * 70)
    print(f"Base Model    : {args.model}")
    print(f"Dataset Config: {DATA_YAML}")
    print(f"Target Epochs : {args.epochs}")
    print(f"Batch Size    : {args.batch}")
    print(f"Image Size    : {args.imgsz}x{args.imgsz}")
    print(f"Compute Device: CPU ({args.workers} workers)")
    print("=" * 70)

    if not DATA_YAML.exists():
        print(f"ERROR: Dataset YAML not found at {DATA_YAML}")
        sys.exit(1)

    # 1. Initialize Model
    print(f"\n[1/5] Initializing {args.model} architecture...")
    model = YOLO(args.model)

    # 2. Train Model
    print("\n[2/5] Starting local transfer learning on CPU...")
    runs_dir = PROJECT_ROOT / "runs" / "train"
    run_name = "crop_yolov8n_local"
    
    model.train(
        data=str(DATA_YAML),
        epochs=args.epochs,
        batch=args.batch,
        imgsz=args.imgsz,
        device="cpu",
        workers=args.workers,
        optimizer="AdamW",
        lr0=0.001,
        lrf=0.01,
        cos_lr=True,
        hsv_h=0.015,
        hsv_s=0.5,
        hsv_v=0.4,
        fliplr=0.5,
        project=str(runs_dir),
        name=run_name,
        exist_ok=True,
        save=True,
        plots=True,
        verbose=True
    )
    print("\nTraining stage finished!")

    # 3. Locate best.pt
    best_weights = runs_dir / run_name / "weights" / "best.pt"
    if not best_weights.exists():
        # Fallback to last.pt if best.pt is not present
        best_weights = runs_dir / run_name / "weights" / "last.pt"

    if not best_weights.exists():
        print("ERROR: Training weights were not produced!")
        sys.exit(1)

    print(f"\n[3/5] Evaluating best model ({best_weights}) on test split...")
    trained_model = YOLO(str(best_weights))
    metrics = trained_model.val(data=str(DATA_YAML), split="test", imgsz=args.imgsz)

    print("\n" + "=" * 60)
    print("OBJECTIVE TEST EVALUATION METRICS")
    print("=" * 60)
    print(f"mAP@50     : {metrics.box.map50:.4f} ({metrics.box.map50 * 100:.2f}%)")
    print(f"mAP@50-95  : {metrics.box.map:.4f} ({metrics.box.map * 100:.2f}%)")
    print(f"Precision  : {metrics.box.mp:.4f}")
    print(f"Recall     : {metrics.box.mr:.4f}")
    print("=" * 60)

    # 4. Export to ONNX Edge Format
    print(f"\n[4/5] Exporting trained model to ONNX edge format ({args.imgsz}x{args.imgsz})...")
    onnx_file_path = trained_model.export(
        format="onnx",
        imgsz=args.imgsz,
        simplify=True,
        dynamic=False
    )
    print(f"ONNX exported: {onnx_file_path}")

    # 5. Deploy to Backend Weights Directory
    print(f"\n[5/5] Deploying weights into {BACKEND_WEIGHTS_DIR}...")
    BACKEND_WEIGHTS_DIR.mkdir(parents=True, exist_ok=True)
    
    target_pt = BACKEND_WEIGHTS_DIR / "best.pt"
    target_onnx = BACKEND_WEIGHTS_DIR / "best.onnx"

    shutil.copy2(best_weights, target_pt)
    shutil.copy2(onnx_file_path, target_onnx)

    print("\n" + "=" * 70)
    print("SUCCESS: LOCAL TRAINING & WEIGHTS DEPLOYMENT COMPLETE!")
    print("=" * 70)
    print(f"PyTorch Weights : {target_pt} ({target_pt.stat().st_size / (1024*1024):.2f} MB)")
    print(f"ONNX Model      : {target_onnx} ({target_onnx.stat().st_size / (1024*1024):.2f} MB)")
    print("Both weights are now active in backend/weights/!")
    print("\nNext step: Start the FastAPI backend and Streamlit frontend:")
    print("  Backend : uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload (inside backend/)")
    print("  Frontend: streamlit run app.py (inside frontend/)")
    print("=" * 70)

if __name__ == "__main__":
    main()

