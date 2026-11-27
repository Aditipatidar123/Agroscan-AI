# AI-Based Crop Disease Detection, Severity Estimation & Advisory System

[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Streamlit](https://img.shields.io/badge/Frontend-Streamlit-FF4B4B.svg?logo=streamlit&logoColor=white)](https://streamlit.io)
[![YOLOv8](https://img.shields.io/badge/Object%20Detection-YOLOv8-blue.svg)](https://ultralytics.com)
[![ONNX](https://img.shields.io/badge/Edge%20Inference-ONNX%20Runtime-grey.svg)](https://onnxruntime.ai)

> **Major Project-I | Academic Session July-Dec 2026**  
> **Jawaharlal Institute of Technology, Borawan**  
> *Department of Computer Science & Engineering / Information Technology*  
> **Group Leader:** Aditi Patidar (Roll No.: 0805CS231008)

---

## 📖 1. Project Overview

Early detection of agricultural plant diseases is critical for curbing yield loss and preventing widespread crop failure. Field conditions (such as shadows, variable lighting, background vegetation, and overlapping leaf symptoms) make visual diagnosis challenging for farmers.

This project implements an end-to-end AI system that:
1. **Detects and localizes crop diseases** from field images using **YOLO-based object detection**.
2. **Estimates disease severity** based on affected lesion area relative to leaf area:
   - **Mild:** `< 10%` leaf area affected
   - **Moderate:** `10% – 30%` leaf area affected
   - **Severe:** `> 30%` leaf area affected
3. **Generates a 4-pillar structured advisory**:
   - 🛡️ **Preventive Measures** (cultural practices, crop rotation, spacing)
   - 🌿 **Biological / Organic Treatments** (bio-agents, neem formulations, bio-fungicides)
   - 🧪 **Chemical Disease Management** (verified fungicides with safety warnings)
   - 🚜 **Immediate Field Actions** (containment, pruning, disposal)
4. **Provides an intuitive interface** supporting both **live camera capture** and **image upload**.
5. **Incorporates explainability & edge benchmarking** using **Grad-CAM++** saliency heatmaps and **ONNX Runtime** latency evaluation.

---

## 📁 2. Project Directory Structure

```text
crop_diceases_/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                     # FastAPI server entrypoint & lifecycle
│   │   ├── config.py                   # Paths, thresholds & hyperparameters
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py               # API endpoints (/predict, /advisory, /health)
│   │   │   └── schemas.py              # Pydantic request/response schemas
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── yolo_detector.py        # Ultralytics YOLO loader & detection logic
│   │   │   └── onnx_inference.py       # ONNX Runtime session & benchmarking
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── severity_engine.py      # Lesion-to-leaf severity calculator (<10%, 10-30%, >30%)
│   │   │   ├── advisory_engine.py      # Knowledge-base advisory lookup
│   │   │   └── explainability.py       # Grad-CAM++ saliency heatmap generator
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── image_processing.py    # OpenCV bounding boxes & Base64 encoders
│   │       └── logger.py               # App logger
│   ├── weights/
│   │   └── README.md                   # Model weights directory (best.pt / best.onnx)
│   └── requirements.txt                # Backend dependencies (fastapi, torch, ultralytics, etc.)
│
├── frontend/
│   ├── app.py                          # Streamlit user interface with camera & upload
│   ├── components/
│   │   ├── __init__.py
│   │   ├── ui_widgets.py               # Severity badges & metric card components
│   │   └── advisory_view.py            # Categorized advisory tabs component
│   ├── utils/
│   │   ├── __init__.py
│   │   └── api_client.py               # REST API client calling FastAPI backend
│   └── requirements.txt                # Frontend dependencies (streamlit, requests, etc.)
│
├── data/
│   ├── advisory_data.json              # Curated disease knowledge base
│   └── sample_images/                  # Sample test leaf images
│       └── README.md
│
├── synopsis.docx                       # Project synopsis document
└── README.md                           # Documentation & execution guide
```

---

## ⚙️ 3. Installation & Setup

### Prerequisites
- Python 3.10+ (Python 3.11 or 3.12/3.13 supported)
- Virtual environment tool (`venv`)

### Step 1: Clone or Navigate to the Workspace
```powershell
cd c:\Users\HP\Desktop\workspace\crop_diceases_
```

### Step 2: Set Up Backend Virtual Environment
```powershell
# Open a terminal for the backend
cd backend
python -m venv venv_backend

# Activate virtual environment (Windows PowerShell)
.\venv_backend\Scripts\Activate.ps1

# Install backend dependencies
pip install -r requirements.txt
```

### Step 3: Set Up Frontend Virtual Environment
```powershell
# Open a second terminal for the frontend
cd frontend
python -m venv venv_frontend

# Activate virtual environment (Windows PowerShell)
.\venv_frontend\Scripts\Activate.ps1

# Install frontend dependencies
pip install -r requirements.txt
```

---

## 🚀 4. Running the Application

### 1. Start the FastAPI Backend Server
Run the following in the backend terminal:
```powershell
cd backend
.\venv_backend\Scripts\Activate.ps1
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```
- Swagger API Docs will be available at: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- Interactive ReDoc available at: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

### 2. Start the Streamlit Frontend Dashboard
Run the following in the frontend terminal:
```powershell
cd frontend
.\venv_frontend\Scripts\Activate.ps1
streamlit run app.py
```
- Streamlit Web UI will launch in your browser at: [http://localhost:8501](http://localhost:8501)

---

## 📡 5. Backend REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | API welcome message & endpoints registry |
| `GET` | `/api/v1/health` | Health status, loaded model engine, advisory count |
| `POST` | `/api/v1/predict` | Uploads leaf image, returns YOLO bounding boxes, severity assessment, advisory, and Grad-CAM++ heatmap |
| `GET` | `/api/v1/diseases` | Returns list of all diseases registered in knowledge base |
| `GET` | `/api/v1/advisory/{disease}` | Returns structured recommendations for a disease |
| `GET` | `/api/v1/benchmark/onnx` | Benchmarks ONNX runtime inference latency |

---

## 🧠 6. Model Weights & Training Integration

1. Train your YOLOv8 model using field-oriented datasets (e.g. **PlantDoc**, Roboflow field datasets).
2. Save your trained PyTorch weights file as `best.pt` in `backend/weights/`:
   ```text
   backend/weights/best.pt
   ```
3. *(Optional for edge benchmarking)* Export the model to ONNX:
   ```python
   from ultralytics import YOLO
   model = YOLO("backend/weights/best.pt")
   model.export(format="onnx", imgsz=640)
   ```
   Place the resulting `best.onnx` inside `backend/weights/best.onnx`.

> **Smart Fallback:** If `best.pt` has not been placed yet, the backend automatically operates in an intelligent demonstration mode using contour/color lesion detection so you can immediately test the entire frontend, severity engine, advisory engine, and Grad-CAM++ visualizations without waiting for training to finish!

---

## 🔬 7. Technologies & Frameworks

- **Backend:** FastAPI, Uvicorn, Pydantic, OpenCV, PIL, NumPy, Albumentations
- **Deep Learning / Vision:** Ultralytics YOLOv8, PyTorch, Torchvision, ONNX Runtime, Grad-CAM++
- **Frontend:** Streamlit, Requests, Pillow
- **Knowledge Base:** Curated JSON Agricultural Advisory Database
