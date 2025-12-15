"""
Image-to-Image Model using Stable Diffusion
Works on CUDA, MPS (Apple Silicon), and CPU
"""

import torch
from PIL import Image
from pathlib import Path
from typing import Optional
import uuid
from datetime import datetime

class ImageToImageModel:
    def __init__(self):
        self.pipe = None
        self.device = self._get_device()
        self.dtype = self._get_dtype()
        self._load_model()
    
    def _get_device(self) -> str:
        """Detect best available device"""
        if torch.cuda.is_available():
            return "cuda"
        elif torch.backends.mps.is_available():
            return "mps"
        return "cpu"
    
    def _get_dtype(self):
        """Get appropriate dtype for device"""
        if self.device == "cuda":
            return torch.float16
        elif self.device == "mps":
            return torch.float32  # MPS works better with float32
        return torch.float32
    
    def _load_model(self):
        """Load the Stable Diffusion pipeline"""
        try:
            from diffusers import StableDiffusionImg2ImgPipeline, DPMSolverMultistepScheduler
            
            print(f"🔄 Loading Image-to-Image model on {self.device}...")
            
            model_id = "runwayml/stable-diffusion-v1-5"
            
            # Load pipeline
            self.pipe = StableDiffusionImg2ImgPipeline.from_pretrained(
                model_id,
                torch_dtype=self.dtype,
                safety_checker=None,  # Disable safety checker for unfiltered
                requires_safety_checker=False
            )
            
            # Use faster scheduler
            self.pipe.scheduler = DPMSolverMultistepScheduler.from_config(
                self.pipe.scheduler.config
            )
            
            # Move to device
            self.pipe = self.pipe.to(self.device)
            
            # Enable optimizations
            if self.device == "cuda":
                try:
                    self.pipe.enable_xformers_memory_efficient_attention()
                    print("✅ xformers enabled")
                except:
                    pass
                self.pipe.enable_attention_slicing()
            elif self.device == "mps":
                self.pipe.enable_attention_slicing()
            
            print(f"✅ Image-to-Image model loaded on {self.device}")
            
        except Exception as e:
            print(f"❌ Failed to load Image-to-Image model: {e}")
            raise e
    
    def generate(
        self,
        image: Image.Image,
        prompt: str,
        negative_prompt: str = "",
        strength: float = 0.75,
        guidance_scale: float = 7.5,
        num_inference_steps: int = 30,
        seed: Optional[int] = None,
        output_dir: Optional[Path] = None
    ) -> dict:
        """
        Generate image from image + prompt
        
        Args:
            image: Input PIL Image
            prompt: Text prompt for transformation
            negative_prompt: What to avoid
            strength: How much to transform (0.0-1.0)
            guidance_scale: How closely to follow prompt
            num_inference_steps: Quality steps
            seed: Random seed for reproducibility
            output_dir: Where to save output
        
        Returns:
            dict with success status and output path
        """
        try:
            # Prepare image
            image = image.convert("RGB")
            
            # Resize if too large (for memory efficiency)
            max_size = 768
            if max(image.size) > max_size:
                ratio = max_size / max(image.size)
                new_size = (int(image.size[0], * ratio), int(image.size[0], * ratio))
                # Make dimensions divisible by 8
                new_size = (new_size[0] - new_size[0] % 8, new_size[1] - new_size[1] % 8)
                image = image.resize(new_size, Image.Resampling.LANCZOS)
            
            # Ensure dimensions are divisible by 8
            w, h = image.size
            w, h = w - w % 8, h - h % 8
            image = image.resize((w, h), Image.Resampling.LANCZOS)
            
            # Set seed
            generator = None
            if seed is not None:
                generator = torch.Generator(device=self.device).manual_seed(seed)
            else:
                seed = torch.randint(0, 2**32, (1,)).item()
                generator = torch.Generator(device=self.device).manual_seed(seed)
            
            # Default negative prompt
            if not negative_prompt:
                negative_prompt = "blurry, bad quality, distorted, ugly, deformed"
            
            print(f"🎨 Generating: '{prompt[:50]}...' | Strength: {strength} | Steps: {num_inference_steps}")
            
            # Generate
            with torch.inference_mode():
                result = self.pipe(
                    prompt=prompt,
                    negative_prompt=negative_prompt,
                    image=image,
                    strength=strength,
                    guidance_scale=guidance_scale,
                    num_inference_steps=num_inference_steps,
                    generator=generator
                )
            
            output_image = result.images[0]
            
            # Save output
            if output_dir is None:
                output_dir = Path(__file__).parent.parent / "app" / "outputs"
            output_dir.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"img2img_{timestamp}_{uuid.uuid4().hex[:8]}.png"
            output_path = output_dir / filename
            
            output_image.save(output_path, "PNG")
            
            print(f"✅ Generated: {output_path}")
            
            return {
                "success": True,
                "output_path": str(output_path),
                "filename": filename,
                "seed": seed,
                "width": output_image.size[0],
                "height": output_image.size[0]
            }
            
        except Exception as e:
            print(f"❌ Generation failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def __del__(self):
        """Cleanup"""
        if self.pipe is not None:
            del self.pipe
            if torch.cuda.is_available():
                torch.cuda.empty_cache()