import os
import sys
import json
import shutil
import hashlib
from pathlib import Path
from collections import defaultdict, Counter

import pandas as pd
import matplotlib.pyplot as plt
import cv2
import requests

# Resolve project paths
SCRIPT_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SCRIPT_DIR.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DIR = DATA_DIR / "raw_datasets"
REPORT_DIR = DATA_DIR / "inspection_reports"
PLANTDOC_DIR = RAW_DIR / "plantdoc_github"

RAW_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)
PLANTDOC_DIR.mkdir(parents=True, exist_ok=True)

GITHUB_RAW_BASE = "https://raw.githubusercontent.com/pratikkayal/PlantDoc-Object-Detection-Dataset/master"

def check_disk_space():
    total, used, free = shutil.disk_usage(PROJECT_ROOT)
    gb = 1024 ** 3
    print(f"[Disk Space] Total: {total/gb:.2f} GB | Used: {used/gb:.2f} GB | Free: {free/gb:.2f} GB")
    return free

def verify_source():
    print("=" * 75)
    print("STEP 1: VERIFYING PLANTDOC GITHUB METADATA")
    print("=" * 75)
    try:
        resp = requests.get("https://api.github.com/repos/pratikkayal/PlantDoc-Object-Detection-Dataset", timeout=20)
        if resp.ok:
            data = resp.json()
            lic = data.get("license") or {}
            print("Repository    :", data.get("full_name"))
            print("URL           :", data.get("html_url"))
            print("Default Branch:", data.get("default_branch"))
            print("License       :", lic.get("name", "CC BY 4.0 (as cited in original paper)"))
            print("Repo Size     :", f"{data.get('size', 0) / 1024.0:.1f} MB (git objects)")
        else:
            print("Warning: GitHub API returned status", resp.status_code)
    except Exception as e:
        print("Note: GitHub API check encountered:", e)

def download_annotation_csvs():
    print("\n" + "=" * 75)
    print("STEP 2: FETCHING OFFICIAL PLANTDOC ANNOTATION CSVS")
    print("=" * 75)
    for csv_name in ["train_labels.csv", "test_labels.csv"]:
        dest = PLANTDOC_DIR / csv_name
        if not dest.exists():
            url = f"{GITHUB_RAW_BASE}/{csv_name}"
            print(f"Downloading {csv_name} from {url} ...")
            r = requests.get(url, timeout=30)
            r.raise_for_status()
            dest.write_bytes(r.content)
            print(f"Saved {csv_name} ({len(r.content)/1024:.1f} KB)")
        else:
            print(f"{csv_name} already exists locally.")

def inspect_plantdoc():
    print("\n" + "=" * 75)
    print("STEP 3: COMPREHENSIVE DATASET & ANNOTATION INSPECTION")
    print("=" * 75)

    train_csv = PLANTDOC_DIR / "train_labels.csv"
    test_csv = PLANTDOC_DIR / "test_labels.csv"

    df_train = pd.read_csv(train_csv)
    df_train["split"] = "train"

    df_test = pd.read_csv(test_csv)
    df_test["split"] = "test"

    df_all = pd.concat([df_train, df_test], ignore_index=True)

    print(f"Train split bounding boxes : {len(df_train)} rows across {df_train['filename'].nunique()} images")
    print(f"Test split bounding boxes  : {len(df_test)} rows across {df_test['filename'].nunique()} images")
    print(f"Total annotations in PlantDoc: {len(df_all)} bounding boxes across {df_all['filename'].nunique()} images")

    # Clean class names (strip any accidental trailing whitespace)
    df_all["class"] = df_all["class"].astype(str).str.strip()

    # Bounding Box Coordinate Quality Audit
    invalid_boxes = []
    for idx, row in df_all.iterrows():
        w, h = row["width"], row["height"]
        x1, y1, x2, y2 = row["xmin"], row["ymin"], row["xmax"], row["ymax"]
        issues = []
        if x2 <= x1:
            issues.append("xmax <= xmin")
        if y2 <= y1:
            issues.append("ymax <= ymin")
        if x1 < 0 or y1 < 0:
            issues.append("negative coords")
        if x2 > w + 2 or y2 > h + 2:
            issues.append(f"box exceeds image dimensions (w={w}, h={h}, xmax={x2}, ymax={y2})")
        if issues:
            invalid_boxes.append({
                "row_index": idx,
                "split": row["split"],
                "filename": row["filename"],
                "class": row["class"],
                "box": [x1, y1, x2, y2],
                "size": [w, h],
                "issues": issues
            })

    # Class-wise aggregation
    class_summary = (
        df_all.groupby("class")
        .agg(
            total_boxes=("filename", "count"),
            unique_images=("filename", "nunique"),
            train_boxes=("split", lambda s: (s == "train").sum()),
            test_boxes=("split", lambda s: (s == "test").sum()),
            train_images=("filename", lambda f: f[df_all.loc[f.index, "split"] == "train"].nunique()),
            test_images=("filename", lambda f: f[df_all.loc[f.index, "split"] == "test"].nunique())
        )
        .reset_index()
        .sort_values("class")
    )

    # Filter target crops
    target_mask = class_summary["class"].str.lower().str.contains("tomato|potato|corn")
    target_summary = class_summary[target_mask].reset_index(drop=True)

    print("\n" + "=" * 75)
    print("TARGET CROPS (Tomato, Potato, Maize) IN PLANTDOC:")
    print("=" * 75)
    print(target_summary.to_string(index=False))

    print("\n" + "=" * 75)
    print("ALL 29 CLASSES IN PLANTDOC:")
    print("=" * 75)
    print(class_summary.to_string(index=False))

    # Check image leakage across splits (images appearing in both train and test)
    train_filenames = set(df_train["filename"].unique())
    test_filenames = set(df_test["filename"].unique())
    overlap_filenames = train_filenames.intersection(test_filenames)

    quality_report = {
        "dataset_name": "PlantDoc (Object Detection Dataset)",
        "source_repository": "https://github.com/pratikkayal/PlantDoc-Object-Detection-Dataset",
        "license": "CC BY 4.0",
        "total_classes_declared": int(df_all["class"].nunique()),
        "target_crop_classes": int(len(target_summary)),
        "total_unique_images": int(df_all["filename"].nunique()),
        "train_unique_images": int(df_train["filename"].nunique()),
        "test_unique_images": int(df_test["filename"].nunique()),
        "split_overlap_leakage_images": len(overlap_filenames),
        "total_bounding_boxes": int(len(df_all)),
        "train_bounding_boxes": int(len(df_train)),
        "test_bounding_boxes": int(len(df_test)),
        "valid_bounding_boxes": int(len(df_all) - len(invalid_boxes)),
        "invalid_bounding_boxes_count": len(invalid_boxes),
        "target_crops_total_boxes": int(target_summary["total_boxes"].sum()),
        "target_crops_unique_images": int(df_all[df_all["class"].str.lower().str.contains("tomato|potato|corn")]["filename"].nunique())
    }

    print("\n" + "=" * 75)
    print("QUALITY AUDIT SUMMARY:")
    print("=" * 75)
    print(json.dumps(quality_report, indent=2))

    if invalid_boxes:
        print(f"\nNotice: {len(invalid_boxes)} boxes have out-of-bounds or zero-width coordinates. Sample:")
        for inv in invalid_boxes[:3]:
            print(" ", inv)

    # Save CSV reports and quality JSON
    class_summary.to_csv(REPORT_DIR / "plantdoc_all_classes.csv", index=False)
    target_summary.to_csv(REPORT_DIR / "plantdoc_target_classes.csv", index=False)
    with open(REPORT_DIR / "plantdoc_quality.json", "w", encoding="utf-8") as fp:
        json.dump(quality_report, fp, indent=2)

    print(f"\nSaved CSV & JSON reports into: {REPORT_DIR}")

    # Step 4: Download and draw samples for Target Crops
    print("\n" + "=" * 75)
    print("STEP 4: GENERATING SAMPLE VISUALIZATIONS (Tomato, Potato, Maize)")
    print("=" * 75)

    sample_dir = PLANTDOC_DIR / "sample_cache"
    sample_dir.mkdir(parents=True, exist_ok=True)

    # Pick 6 distinct classes across Tomato, Potato, Maize
    sample_classes = [
        "Tomato Early blight leaf",
        "Tomato leaf late blight",
        "Tomato leaf",
        "Potato leaf early blight",
        "Potato leaf late blight",
        "Corn rust leaf"
    ]

    chosen_samples = []
    for sc in sample_classes:
        matching = df_all[df_all["class"] == sc]
        if not matching.empty:
            first_row = matching.iloc[0]
            chosen_samples.append((first_row["filename"], first_row["split"], sc))

    fig, axes = plt.subplots(2, 3, figsize=(16, 10))
    fig.suptitle("PlantDoc Target Crop Annotations (Tomato / Potato / Maize)", fontsize=15, fontweight="bold")

    for ax, (fname, split, sc) in zip(axes.flat, chosen_samples):
        local_img = sample_dir / fname
        if not local_img.exists():
            folder_name = "TRAIN" if split == "train" else "TEST"
            img_url = f"{GITHUB_RAW_BASE}/{folder_name}/{fname}"
            try:
                r = requests.get(img_url, timeout=15)
                if r.ok:
                    local_img.write_bytes(r.content)
            except Exception as e:
                print(f"Could not download sample {fname}: {e}")

        if local_img.exists():
            img_bgr = cv2.imread(str(local_img))
            if img_bgr is not None:
                img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
                # Find all boxes for this image
                img_boxes = df_all[df_all["filename"] == fname]
                for _, b_row in img_boxes.iterrows():
                    x1, y1 = int(b_row["xmin"]), int(b_row["ymin"])
                    x2, y2 = int(b_row["xmax"]), int(b_row["ymax"])
                    cv2.rectangle(img_rgb, (x1, y1), (x2, y2), (0, 255, 0), 3)
                    cv2.putText(
                        img_rgb,
                        str(b_row["class"]),
                        (x1, max(22, y1 - 8)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.6,
                        (255, 255, 0),
                        2,
                        cv2.LINE_AA
                    )
                ax.imshow(img_rgb)
        ax.set_title(f"{sc}\n({fname})", fontsize=10)
        ax.axis("off")

    plt.tight_layout()
    sample_png = REPORT_DIR / "plantdoc_samples.png"
    plt.savefig(sample_png, dpi=130, bbox_inches="tight")
    plt.close()
    print(f"Saved sample visualization to: {sample_png}")

    print("\n" + "=" * 75)
    print("STAGE A: PLANTDOC INSPECTION COMPLETED SUCCESSFULLY!")
    print("=" * 75)

if __name__ == "__main__":
    check_disk_space()
    verify_source()
    download_annotation_csvs()
    inspect_plantdoc()
