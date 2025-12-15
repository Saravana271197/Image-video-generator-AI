"""
Input validation utilities
"""

from PIL import Image
from config import config
from typing import Tuple, Optional

def validate_image(
    image: Image.Image,
    max_size: int = None,
    min_size: int = 64
) -> Tuple[bool, Optional[str]]:
    """
    Validate an image for processing
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    max_size = max_size or 4096
    
    # Check mode
    if image.mode not in ["RGB", "RGBA", "L"]:
        return False, f"Unsupported image mode: {image.mode}"
    
    # Check dimensions
    width, height = image.size
    
    if width < min_size or height < min_size:
        return False, f"Image too small. Minimum size is {min_size}x{min_size}"
    
    if width > max_size or height > max_size:
        return False, f"Image too large. Maximum size is {max_size}x{max_size}"
    
    return True, None


def validate_prompt(prompt: str, max_length: int = 1000) -> Tuple[bool, Optional[str]]:
    """
    Validate a text prompt
    
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not prompt or not prompt.strip():
        return False, "Prompt cannot be empty"
    
    if len(prompt) > max_length:
        return False, f"Prompt too long. Maximum length is {max_length} characters"
    
    return True, None