"""
Generation API Routes
- Image-to-Image
- Image-to-Video
"""

from fastapi import APIRouter, UploadFile, File, Form, HTTPException, Request
from fastapi.responses import JSONResponse
from PIL import Image
import io
from typing import Optional
from pathlib import Path

from ..config import config

router = APIRouter()

# ============================================
# IMAGE-TO-IMAGE ENDPOINT
# ============================================
@router.post("/generate/image-to-image")
async def generate_image_to_image(
    request: Request,
    image: UploadFile = File(...),
    prompt: str = Form(...),
    negative_prompt: str = Form(""),
    strength: float = Form(0.75),
    guidance_scale: float = Form(7.5),
    num_inference_steps: int = Form(30),
    seed: Optional[int] = Form(None)
):
    """
    Transform an image using AI
    
    - **image**: Input image file (JPG, PNG, WebP)
    - **prompt**: Description of desired transformation
    - **negative_prompt**: What to avoid in generation
    - **strength**: Transformation strength (0.0-1.0)
    - **guidance_scale**: How closely to follow prompt (1-20)
    - **num_inference_steps**: Quality steps (10-50)
    - **seed**: Random seed for reproducibility
    """
    
    # Check if model is loaded
    model = getattr(request.app.state, 'img2img_model', None)
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Image-to-Image model not loaded. Please wait for model initialization."
        )
    
    # Validate file type
    if image.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Supported: JPG, PNG, WebP"
        )
    
    # Validate parameters
    strength = max(0.1, min(1.0, strength))
    guidance_scale = max(1.0, min(20.0, guidance_scale))
    num_inference_steps = max(10, min(50, num_inference_steps))
    
    try:
        # Read image
        image_data = await image.read()
        pil_image = Image.open(io.BytesIO(image_data))
        
        # Generate
        result = model.generate(
            image=pil_image,
            prompt=prompt,
            negative_prompt=negative_prompt,
            strength=strength,
            guidance_scale=guidance_scale,
            num_inference_steps=num_inference_steps,
            seed=seed,
            output_dir=config.OUTPUT_DIR
        )
        
        if result["success"]:
            # Return relative URL for frontend
            output_url = f"/outputs/{result['filename']}"
            return JSONResponse({
                "success": True,
                "output_url": output_url,
                "filename": result["filename"],
                "seed": result["seed"],
                "width": result["width"],
                "height": result["height"]
            })
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "Generation failed"))
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in image-to-image: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ============================================
# IMAGE-TO-VIDEO ENDPOINT
# ============================================
@router.post("/generate/image-to-video")
async def generate_image_to_video(
    request: Request,
    image: UploadFile = File(...),
    num_frames: int = Form(14),
    fps: int = Form(7),
    motion_bucket_id: int = Form(127),
    noise_aug_strength: float = Form(0.02),
    seed: Optional[int] = Form(None)
):
    """
    Generate a video from an image
    
    - **image**: Input image file (JPG, PNG, WebP)
    - **num_frames**: Number of frames (14-25)
    - **fps**: Frames per second (4-12)
    - **motion_bucket_id**: Motion intensity (1-255)
    - **noise_aug_strength**: Noise augmentation (0.0-0.1)
    - **seed**: Random seed for reproducibility
    """
    
    # Check if model is loaded
    model = getattr(request.app.state, 'img2vid_model', None)
    if model is None:
        raise HTTPException(
            status_code=503,
            detail="Image-to-Video model not loaded. Requires 16GB+ VRAM."
        )
    
    # Validate file type
    if image.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Supported: JPG, PNG, WebP"
        )
    
    # Validate parameters
    num_frames = max(14, min(25, num_frames))
    fps = max(4, min(12, fps))
    motion_bucket_id = max(1, min(255, motion_bucket_id))
    noise_aug_strength = max(0.0, min(0.1, noise_aug_strength))
    
    try:
        # Read image
        image_data = await image.read()
        pil_image = Image.open(io.BytesIO(image_data))
        
        # Generate
        result = model.generate(
            image=pil_image,
            num_frames=num_frames,
            fps=fps,
            motion_bucket_id=motion_bucket_id,
            noise_aug_strength=noise_aug_strength,
            seed=seed,
            output_dir=config.OUTPUT_DIR
        )
        
        if result["success"]:
            output_url = f"/outputs/{result['filename']}"
            return JSONResponse({
                "success": True,
                "output_url": output_url,
                "filename": result["filename"],
                "seed": result["seed"],
                "num_frames": result["num_frames"],
                "fps": result["fps"]
            })
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "Video generation failed"))
            
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in image-to-video: {e}")
        raise HTTPException(status_code=500, detail=str(e))