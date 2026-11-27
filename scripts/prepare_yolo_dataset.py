import os
import sys
import json
import shutil
import random
from pathlib import Path
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed

import pandas as pd
import numpy as np
import yaml
import requests

try:
    from tqdm import tqdm
except ImportError:
    def tqdm(iterable, *args, **kwargs):
        return iterable

# Set seed for reproducible stratified train/val/test splits
RANDOM_SEED = 42
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)

# Resolve project paths
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw_datasets"
REPORT_DIR = DATA_DIR / "inspection_reports"
PLANTDOC_DIR = RAW_DIR / "plantdoc_github"
OUTPUT_YOLO_DIR = DATA_DIR / "crop_dataset_yolo"

GITHUB_RAW_BASE = "https://raw.githubusercontent.com/pratikkayal/PlantDoc-Object-Detection-Dataset/master"

# Canonical 14-class mapping
CLASS_MAP = {
    "Tomato leaf": (0, "tomato_healthy"),
    "Tomato Early blight leaf": (1, "tomato_early_blight"),
    "Tomato leaf late blight": (2, "tomato_late_blight"),
    "Tomato leaf bacterial spot": (3, "tomato_bacterial_spot"),
    "Tomato Septoria leaf spot": (4, "tomato_septoria_leaf_spot"),
    "Tomato mold leaf": (5, "tomato_leaf_mold"),
    "Tomato leaf mosaic virus": (6, "tomato_mosaic_virus"),
    "Tomato leaf yellow virus": (7, "tomato_yellow_leaf_curl"),
    "Potato leaf": (8, "potato_healthy"),
    "Potato leaf early blight": (9, "potato_early_blight"),
    "Potato leaf late blight": (10, "potato_late_blight"),
    "Corn leaf blight": (11, "corn_leaf_blight"),
    "Corn rust leaf": (12, "corn_common_rust"),
    "Corn Gray leaf spot": (13, "corn_gray_leaf_spot")
}

def voc_to_yolo(xmin, ymin, xmax, ymax, img_w, img_h):
    """Converts Pascal VOC [xmin, ymin, xmax, ymax] to normalized YOLO [x_center, y_center, width, height]."""
    # Clamp coordinates to image boundaries
    xmin = max(0.0, float(xmin))
    ymin = max(0.0, float(ymin))
    xmax = min(float(img_w), float(xmax))
    ymax = min(float(img_h), float(ymax))

    box_w = xmax - xmin
    box_h = ymax - ymin

    if box_w <= 0 or box_h <= 0 or img_w <= 0 or img_h <= 0:
        return None

    x_center = (xmin + xmax) / (2.0 * img_w)
    y_center = (ymin + ymax) / (2.0 * img_h)
    norm_w = box_w / float(img_w)
    norm_h = box_h / float(img_h)

    # Clamp normalized values strictly to [0.0, 1.0]
    x_center = round(min(1.0, max(0.0, x_center)), 6)
    y_center = round(min(1.0, max(0.0, y_center)), 6)
    norm_w = round(min(1.0, max(0.0001, norm_w)), 6)
    norm_h = round(min(1.0, max(0.0001, norm_h)), 6)

    return x_center, y_center, norm_w, norm_h

def prepare_yolo_directories():
    """Sets up standard YOLO folder structure: images/{train,val,test} and labels/{train,val,test}."""
    for split in ["train", "val", "test"]:
        (OUTPUT_YOLO_DIR / "images" / split).mkdir(parents=True, exist_ok=True)
        (OUTPUT_YOLO_DIR / "labels" / split).mkdir(parents=True, exist_ok=True)
    print(f"Prepared directory structure in: {OUTPUT_YOLO_DIR}")

def load_and_filter_annotations():
    """Loads CSVs, filters target crops, and groups by filename to prevent split leakage."""
    train_csv = PLANTDOC_DIR / "train_labels.csv"
    test_csv = PLANTDOC_DIR / "test_labels.csv"

    if not train_csv.exists() or not test_csv.exists():
        raise FileNotFoundError(f"Annotation files missing in {PLANTDOC_DIR}. Run inspect_plantdoc.py first.")

    df_train = pd.read_csv(train_csv)
    df_train["raw_split"] = "train"
    df_test = pd.read_csv(test_csv)
    df_test["raw_split"] = "test"

    df_all = pd.concat([df_train, df_test], ignore_index=True)
    df_all["class"] = df_all["class"].astype(str).str.strip()

    # Filter strictly for canonical classes
    df_target = df_all[df_all["class"].isin(CLASS_MAP.keys())].copy()
    df_target["class_id"] = df_target["class"].map(lambda c: CLASS_MAP[c][0])
    df_target["canonical_name"] = df_target["class"].map(lambda c: CLASS_MAP[c][1])

    print(f"Total target bounding boxes filtered: {len(df_target)} across {df_target['filename'].nunique()} images.")
    return df_target

def split_dataset(df_target, train_ratio=0.70, val_ratio=0.15, test_ratio=0.15):
    """
    Performs stratified image-level splitting to prevent data leakage.
    Each unique image is assigned to exactly one split (train, val, or test).
    """
    # Determine dominant class per image for stratification
    img_dominant = (
        df_target.groupby("filename")["class_id"]
        .agg(lambda s: s.value_counts().index[0])
        .to_dict()
    )

    class_to_imgs = defaultdict(list)
    for fn, cid in img_dominant.items():
        class_to_imgs[cid].append(fn)

    split_map = {}
    for cid, imgs in class_to_imgs.items():
        random.shuffle(imgs)
        n = len(imgs)
        n_train = int(round(n * train_ratio))
        n_val = int(round(n * val_ratio))
        # Ensure at least 1 image in train if class has items
        if n_train == 0 and n > 0:
            n_train = 1

        train_set = imgs[:n_train]
        val_set = imgs[n_train:n_train + n_val]
        test_set = imgs[n_train + n_val:]

        # Handle edge cases for very small classes (e.g. potato leaf with 3 images)
        if len(test_set) == 0 and len(train_set) > 2:
            test_set.append(train_set.pop())
        if len(val_set) == 0 and len(train_set) > 2:
            val_set.append(train_set.pop())

        for fn in train_set:
            split_map[fn] = "train"
        for fn in val_set:
            split_map[fn] = "val"
        for fn in test_set:
            split_map[fn] = "test"

    print("\nImage-Level Split Distribution:")
    split_counts = pd.Series(split_map.values()).value_counts().to_dict()
    for s, c in split_counts.items():
        print(f"  - {s.upper():5s}: {c} images ({c/len(split_map)*100:.1f}%)")

    return split_map

def sanitize_filename(fname: str) -> str:
    """Removes URL query parameters and illegal characters for clean filesystem storage."""
    cleaned = fname.split("?")[0]
    for ch in '<>:"/\\|?*':
        cleaned = cleaned.replace(ch, "_")
    return cleaned

def write_yolo_labels(df_target, split_map):
    """Converts bounding boxes and writes .txt files for every image in its respective split folder."""
    grouped = df_target.groupby("filename")
    valid_boxes_count = 0
    skipped_boxes_count = 0

    for fname, group in grouped:
        split = split_map.get(fname, "train")
        clean_name = sanitize_filename(fname)
        lbl_path = OUTPUT_YOLO_DIR / "labels" / split / (Path(clean_name).stem + ".txt")

        lines = []
        for _, row in group.iterrows():
            cid = int(row["class_id"])
            box = voc_to_yolo(row["xmin"], row["ymin"], row["xmax"], row["ymax"], row["width"], row["height"])
            if box is not None:
                lines.append(f"{cid} {box[0]:.6f} {box[1]:.6f} {box[2]:.6f} {box[3]:.6f}")
                valid_boxes_count += 1
            else:
                skipped_boxes_count += 1

        if lines:
            lbl_path.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Successfully wrote YOLO labels for {len(split_map)} images.")
    print(f"Valid boxes written: {valid_boxes_count} (Skipped invalid: {skipped_boxes_count})")

def download_single_image(fname, raw_split, dest_path):
    """Downloads an individual image if not already cached."""
    if dest_path.exists() and dest_path.stat().st_size > 0:
        return True

    folder = "TRAIN" if raw_split == "train" else "TEST"
    url = f"{GITHUB_RAW_BASE}/{folder}/{fname}"
    try:
        r = requests.get(url, timeout=20)
        if r.status_code == 200 and len(r.content) > 0:
            dest_path.write_bytes(r.content)
            return True
        alt_folder = "TEST" if folder == "TRAIN" else "TRAIN"
        alt_url = f"{GITHUB_RAW_BASE}/{alt_folder}/{fname}"
        r_alt = requests.get(alt_url, timeout=20)
        if r_alt.status_code == 200 and len(r_alt.content) > 0:
            dest_path.write_bytes(r_alt.content)
            return True
    except Exception:
        pass
    return False

def sync_images(df_target, split_map, max_workers=10):
    """Fast multi-threaded image downloader with progress bar."""
    print("\nSynchronizing target crop images into YOLO directories...")
    fn_to_raw = df_target.groupby("filename")["raw_split"].first().to_dict()

    tasks = []
    for fname, target_split in split_map.items():
        clean_name = sanitize_filename(fname)
        dest = OUTPUT_YOLO_DIR / "images" / target_split / clean_name
        tasks.append((fname, fn_to_raw.get(fname, "train"), dest))

    success = 0
    failed = []
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(download_single_image, fn, rs, dst): fn for fn, rs, dst in tasks}
        for future in tqdm(as_completed(futures), total=len(futures), desc="Downloading images"):
            fn = futures[future]
            try:
                if future.result():
                    success += 1
                else:
                    failed.append(fn)
            except Exception:
                failed.append(fn)

    print(f"Image sync completed: {success} downloaded/verified, {len(failed)} failed.")
    return failed

def generate_data_yaml():
    """Generates the official data.yaml file required by Ultralytics YOLOv8."""
    yaml_dict = {
        "path": str(OUTPUT_YOLO_DIR.as_posix()),
        "train": "images/train",
        "val": "images/val",
        "test": "images/test",
        "nc": len(CLASS_MAP),
        "names": {cid: clean_name for _, (cid, clean_name) in CLASS_MAP.items()}
    }

    yaml_path = OUTPUT_YOLO_DIR / "data.yaml"
    with open(yaml_path, "w", encoding="utf-8") as f:
        yaml.dump(yaml_dict, f, default_flow_style=False, sort_keys=False)

    print(f"\nGenerated official data.yaml at: {yaml_path}")
    print(json.dumps(yaml_dict, indent=2))
    return yaml_path

def audit_final_yolo_dataset():
    """Runs a complete validation audit on the converted dataset and saves yolo_dataset_summary.json."""
    print("\n" + "=" * 75)
    print("FINAL YOLO DATASET AUDIT")
    print("=" * 75)

    stats = {}
    for split in ["train", "val", "test"]:
        img_dir = OUTPUT_YOLO_DIR / "images" / split
        lbl_dir = OUTPUT_YOLO_DIR / "labels" / split

        imgs = list(img_dir.glob("*.*"))
        lbls = list(lbl_dir.glob("*.txt"))

        # Count boxes per class in this split
        class_boxes = defaultdict(int)
        for lbl in lbls:
            for line in lbl.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    parts = line.split()
                    if len(parts) >= 5:
                        cid = int(parts[0])
                        class_boxes[cid] += 1

        stats[split] = {
            "image_count": len(imgs),
            "label_file_count": len(lbls),
            "total_boxes": sum(class_boxes.values()),
            "class_box_distribution": {CLASS_MAP[k][1]: class_boxes.get(CLASS_MAP[k][0], 0) for k in CLASS_MAP}
        }

    total_imgs = sum(stats[s]["image_count"] for s in stats)
    total_boxes = sum(stats[s]["total_boxes"] for s in stats)

    audit_report = {
        "dataset_name": "CropDisease-YOLOv8-Target3Crops",
        "num_classes": len(CLASS_MAP),
        "classes": [CLASS_MAP[k][1] for k in CLASS_MAP],
        "total_images": total_imgs,
        "total_bounding_boxes": total_boxes,
        "splits": stats,
        "data_yaml_path": str((OUTPUT_YOLO_DIR / "data.yaml").as_posix())
    }

    report_path = REPORT_DIR / "yolo_dataset_summary.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(audit_report, f, indent=2)

    print(f"Total Images in YOLO Dataset : {total_imgs}")
    print(f"Total Bounding Boxes in Dataset: {total_boxes}")
    print(f"Audit report saved into        : {report_path}")
    return audit_report

def run_pipeline():
    print("=" * 75)
    print("PHASE 2: DATASET PREPARATION & YOLO CONVERSION PIPELINE")
    print("=" * 75)
    prepare_yolo_directories()
    df_target = load_and_filter_annotations()
    split_map = split_dataset(df_target, train_ratio=0.70, val_ratio=0.15, test_ratio=0.15)
    write_yolo_labels(df_target, split_map)
    sync_images(df_target, split_map, max_workers=12)
    generate_data_yaml()
    audit_final_yolo_dataset()
    print("\n" + "=" * 75)
    print("PHASE 2 COMPLETED SUCCESSFULLY!")
    print("=" * 75)

if __name__ == "__main__":
    run_pipeline()
