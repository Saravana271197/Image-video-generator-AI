"""
Nagdi Backend Configuration
Auto-detects device (CUDA, MPS, CPU)
"""

import torch
from pathlib import Path
from typing import Literal

# ============================================
# PATHS
# ============================================
BASE_DIR = Path(__file__).resolve().parent.parent  # backend/
APP_DIR = BASE_DIR / "app"
MODELS_DIR = BASE_DIR / "models"
OUTPUT_DIR = APP_DIR / "outputs"
UPLOAD_DIR = APP_DIR / "uploads"
FRONTEND_DIR = APP_DIR / "frontend"

# Create directories if they don't exist
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

# ============================================
# DEVICE DETECTION
# ============================================
def get_device() -> str:
    """Auto-detect the best available device"""
    if torch.cuda.is_available():
        return "cuda"
    elif torch.backends.mps.is_available():
        return "mps"
    else:
        return "cpu"

DEVICE = get_device()

# ============================================
# MODEL CONFIGURATION
# ============================================
class ModelConfig:
    # Stable Diffusion Model for Image-to-Image
    # Using a lighter model for faster loading and MPS compatibility
    IMG2IMG_MODEL = "runwayml/stable-diffusion-v1-5"
    # Alternative for better quality (needs more VRAM):
    # IMG2IMG_MODEL = "stabilityai/stable-diffusion-xl-base-1.0"
    
    # Stable Video Diffusion for Image-to-Video
    IMG2VID_MODEL = "stabilityai/stable-video-diffusion-img2vid"
    
    # Generation defaults
    DEFAULT_STRENGTH = 0.75
    DEFAULT_GUIDANCE_SCALE = 7.5
    DEFAULT_NUM_INFERENCE_STEPS = 30
    
    # Video defaults
    DEFAULT_NUM_FRAMES = 14  # Reduced for faster generation
    DEFAULT_FPS = 7
    DEFAULT_MOTION_BUCKET_ID = 127
    DEFAULT_NOISE_AUG_STRENGTH = 0.02

# ============================================
# SERVER CONFIGURATION
# ============================================
HOST = "0.0.0.0"
PORT = 8000
API_PREFIX = "/api/v1"

# ============================================
# FILE LIMITS
# ============================================
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}

# ============================================
# CONFIG OBJECT (for easy import)
# ============================================
class Config:
    BASE_DIR = BASE_DIR
    APP_DIR = APP_DIR
    MODELS_DIR = MODELS_DIR
    OUTPUT_DIR = OUTPUT_DIR
    UPLOAD_DIR = UPLOAD_DIR
    FRONTEND_DIR = FRONTEND_DIR
    DEVICE = DEVICE
    HOST = HOST
    PORT = PORT
    API_PREFIX = API_PREFIX
    MAX_FILE_SIZE = MAX_FILE_SIZE
    ALLOWED_EXTENSIONS = ALLOWED_EXTENSIONS
    models = ModelConfig()

config = Config()

# Print config on import
print(f"📁 Config loaded | Device: {DEVICE} | Output: {OUTPUT_DIR}")