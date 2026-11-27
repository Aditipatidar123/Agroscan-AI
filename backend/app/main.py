import sys
from pathlib import Path

# Ensure backend directory is in sys.path so 'app.*' imports work from any working directory
_BACKEND_DIR = Path(__file__).resolve().parent.parent
if str(_BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(_BACKEND_DIR))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.config import settings
from app.api.routes import router as api_router
from app.services.advisory_engine import advisory_engine
from app.utils.logger import logger

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: ensure advisory engine is loaded
    logger.info(f"Starting {settings.PROJECT_NAME} v{settings.VERSION}")
    advisory_engine.load_advisory_data()
    yield
    # Shutdown
    logger.info("Shutting down application...")

app = FastAPI(
    title=settings.PROJECT_NAME,
    version=settings.VERSION,
    description=(
        "AI-based Field Crop Disease Detection, Severity Estimation, "
        "and Multimodal Advisory System powered by YOLOv8, Grad-CAM++, and FastAPI."
    ),
    lifespan=lifespan
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Routes
app.include_router(api_router, prefix=settings.API_V1_STR)

@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Welcome to Crop Disease Detection and Advisory API",
        "documentation": "/docs",
        "version": settings.VERSION,
        "endpoints": {
            "predict": f"{settings.API_V1_STR}/predict",
            "advisory": f"{settings.API_V1_STR}/advisory/{{disease_name}}",
            "diseases": f"{settings.API_V1_STR}/diseases",
            "health": f"{settings.API_V1_STR}/health",
            "onnx_benchmark": f"{settings.API_V1_STR}/benchmark/onnx"
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.HOST, port=settings.PORT, reload=True)
