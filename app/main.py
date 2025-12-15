"""
Nagdi Backend - Unfiltered AI Image & Video Generation
Main FastAPI Application
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
import time
import sys
from pathlib import Path

# Add parent directory to path for imports outside app/
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

# Import config (it's in the same folder as main.py)
from .config import config

# ============================================
# LIFESPAN - Model Loading
# ============================================
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle startup and shutdown events"""
    
    print("=" * 50)
    print("🚀 NAGDI BACKEND STARTING...")
    print("=" * 50)
    print(f"📁 Base Directory: {config.BASE_DIR}")
    print(f"🖥️  Device: {config.DEVICE}")
    print("=" * 50)
    
    # Load AI Models
    print("\n📦 Loading AI Models...")
    
    # Import from parent directory's models folder
    try:
        from app.models.image_to_image import ImageToImageModel
        app.state.img2img_model = ImageToImageModel()
        print("✅ Image-to-Image model loaded!")
    except Exception as e:
        print(f"⚠️  Image-to-Image model failed to load: {e}")
        app.state.img2img_model = None
    
    try:
        from app.models.image_to_video import ImageToVideoModel
        app.state.img2vid_model = ImageToVideoModel()
        print("✅ Image-to-Video model loaded!")
    except Exception as e:
        print(f"⚠️  Image-to-Video model failed to load: {e}")
        app.state.img2vid_model = None
    
    print("\n" + "=" * 50)
    print("✅ NAGDI BACKEND READY!")
    print(f"📡 API: http://{config.HOST}:{config.PORT}")
    print(f"📄 Docs: http://{config.HOST}:{config.PORT}/docs")
    print("=" * 50 + "\n")
    
    yield
    
    # Shutdown
    print("\n🛑 Shutting down...")
    if hasattr(app.state, 'img2img_model') and app.state.img2img_model:
        del app.state.img2img_model
    if hasattr(app.state, 'img2vid_model') and app.state.img2vid_model:
        del app.state.img2vid_model
    print("👋 Goodbye!")

# ============================================
# CREATE APP
# ============================================
app = FastAPI(
    title="Nagdi API",
    description="Unfiltered AI Image-to-Image and Image-to-Video Generation",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# ============================================
# MIDDLEWARE
# ============================================
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(round(process_time, 3))
    return response

# ============================================
# STATIC FILES
# ============================================

# Serve outputs (inside app/)
if config.OUTPUT_DIR.exists():
    app.mount("/outputs", StaticFiles(directory=config.OUTPUT_DIR), name="outputs")

# Serve uploads (inside app/)
if config.UPLOAD_DIR.exists():
    app.mount("/uploads", StaticFiles(directory=config.UPLOAD_DIR), name="uploads")

# Serve frontend (inside app/)
if config.FRONTEND_DIR.exists():
    if (config.FRONTEND_DIR / "css").exists():
        app.mount("/css", StaticFiles(directory=config.FRONTEND_DIR / "css"), name="css")
    if (config.FRONTEND_DIR / "js").exists():
        app.mount("/js", StaticFiles(directory=config.FRONTEND_DIR / "js"), name="js")

# ============================================
# ROUTES
# ============================================
from .routes import generate, upload

app.include_router(generate.router, prefix=config.API_PREFIX, tags=["Generation"])
app.include_router(upload.router, prefix=config.API_PREFIX, tags=["Upload"])

# ============================================
# ENDPOINTS
# ============================================
@app.get("/", include_in_schema=False)
async def serve_frontend():
    """Serve the frontend"""
    index_path = config.FRONTEND_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {"message": "Nagdi API is running", "docs": "/docs"}

@app.get("/api")
async def api_root():
    return {
        "message": "Welcome to Nagdi API",
        "version": "1.0.0",
        "device": config.DEVICE,
        "endpoints": {
            "image_to_image": f"{config.API_PREFIX}/generate/image-to-image",
            "image_to_video": f"{config.API_PREFIX}/generate/image-to-video",
            "upload": f"{config.API_PREFIX}/upload",
            "health": "/health"
        }
    }

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "device": config.DEVICE,
        "models": {
            "image_to_image": hasattr(app.state, 'img2img_model') and app.state.img2img_model is not None,
            "image_to_video": hasattr(app.state, 'img2vid_model') and app.state.img2vid_model is not None
        }
    }