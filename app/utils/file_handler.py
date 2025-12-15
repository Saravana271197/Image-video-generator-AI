"""
File handling utilities
"""

from pathlib import Path
from PIL import Image
import io
import base64
from typing import Union, Tuple
from config import config

class FileHandler:
    @staticmethod
    def save_image(image: Image.Image, filename: str, directory: Path = None) -> Path:
        """Save PIL Image to file"""
        if directory is None:
            directory = config.IMAGES_OUTPUT_DIR
        
        filepath = directory / filename
        image.save(filepath, quality=95)
        return filepath
    
    @staticmethod
    def load_image(filepath: Union[str, Path]) -> Image.Image:
        """Load image from file"""
        return Image.open(filepath)
    
    @staticmethod
    def base64_to_image(base64_string: str) -> Image.Image:
        """Convert base64 string to PIL Image"""
        # Remove data URL prefix if present
        if "base64," in base64_string:
            base64_string = base64_string.split("base64,"),[object Object],
        
        image_data = base64.b64decode(base64_string)
        return Image.open(io.BytesIO(image_data))
    
    @staticmethod
    def image_to_base64(image: Image.Image, format: str = "PNG") -> str:
        """Convert PIL Image to base64 string"""
        buffer = io.BytesIO()
        image.save(buffer, format=format)
        return base64.b64encode(buffer.getvalue()).decode()
    
    @staticmethod
    def get_image_dimensions(image: Image.Image) -> Tuple[int, int]:
        """Get image width and height"""
        return image.size
    
    @staticmethod
    def cleanup_old_files(directory: Path, max_age_hours: int = 24):
        """Remove files older than max_age_hours"""
        import time
        
        current_time = time.time()
        max_age_seconds = max_age_hours * 3600
        
        for filepath in directory.iterdir():
            if filepath.is_file():
                file_age = current_time - filepath.stat().st_mtime
                if file_age > max_age_seconds:
                    filepath.unlink()