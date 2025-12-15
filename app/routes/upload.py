"""
File Upload Routes
"""

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
from PIL import Image
import io
import uuid
from datetime import datetime

from ..config import config

router = APIRouter()

@router.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    """
    Upload an image file
    
    Returns the URL to access the uploaded file
    """
    
    # Validate file type
    if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid file type. Supported: JPG, PNG, WebP"
        )
    
    # Check file size
    contents = await file.read()
    if len(contents) > config.MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {config.MAX_FILE_SIZE // (1024*1024)}MB"
        )
    
    try:
        # Validate it's a real image
        pil_image = Image.open(io.BytesIO(contents))
        pil_image.verify()
        
        # Re-open after verify (verify closes the file)
        pil_image = Image.open(io.BytesIO(contents))
        
        # Generate unique filename
        ext = file.filename.split('.')[-1] if '.' in file.filename else 'png'
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"upload_{timestamp}_{uuid.uuid4().hex[:8]}.{ext}"
        
        # Save file
        upload_path = config.UPLOAD_DIR / filename
        
        # Save as PNG for consistency
        pil_image.save(upload_path, "PNG")
        
        return JSONResponse({
            "success": True,
            "filename": filename,
            "url": f"/uploads/{filename}",
            "width": pil_image.size[0],
            "height": pil_image.size[1],
        })
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid image file: {str(e)}")