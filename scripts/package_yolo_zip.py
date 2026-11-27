import os
import shutil
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
YOLO_DIR = DATA_DIR / "crop_dataset_yolo"
ZIP_DEST = DATA_DIR / "crop_dataset_yolo"

if YOLO_DIR.exists():
    print(f"Archiving {YOLO_DIR} into {ZIP_DEST}.zip ...")
    shutil.make_archive(str(ZIP_DEST), "zip", root_dir=str(DATA_DIR), base_dir="crop_dataset_yolo")
    zip_size_mb = (ZIP_DEST.with_suffix(".zip")).stat().st_size / (1024 * 1024)
    print(f"Archive created successfully: {ZIP_DEST}.zip ({zip_size_mb:.2f} MB)")
else:
    print(f"Directory {YOLO_DIR} does not exist.")

