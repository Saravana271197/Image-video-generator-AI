"""
Image-to-Video Model using Stable Video Diffusion
Note: Requires significant VRAM (16GB+)
"""

import torch
from PIL import Image
from pathlib import Path
from typing import Optional
import uuid
from datetime import datetime

class ImageToVideoModel:
    def __init__(self):
        self.pipe = None
        self.device = self._get_device()
        self.dtype = self._get_dtype()
        self._load_model()
    
    def _get_device(self) -> str:
        if torch.cuda.is_available():
            return "cuda"
        elif torch.backends.mps.is_available():
            return "mps"
        return "cpu"
    
    def _get_dtype(self):
        if self.device == "cuda":
            return torch.float16
        return torch.float32
    
    def _load_model(self):
        """Load Stable Video Diffusion pipeline"""
        try:
            # Check if we have enough VRAM for video model
            if self.device == "cuda":
                vram = torch.cuda.get_device_properties(0).total_memory / 1024**3
                if vram < 16:
                    print(f"⚠️ Only {vram:.1f}GB VRAM available. Video model needs 16GB+")
                    print("⚠️ Video generation may fail or be very slow")
            
            if self.device == "mps":
                print("⚠️ MPS device detected. Video model may not work well on Apple Silicon")
                print("⚠️ Consider using CUDA (RunPod) for video generation")
            
            from diffusers import StableVideoDiffusionPipeline
            
            print(f"🔄 Loading Image-to-Video model on {self.device}...")
            
            self.pipe = StableVideoDiffusionPipeline.from_pretrained(
                "stabilityai/stable-video-diffusion-img2vid",
                torch_dtype=self.dtype,
                variant="fp16" if self.device == "cuda" else None
            )
            
            self.pipe = self.pipe.to(self.device)
            
            # Enable memory optimizations
            if self.device == "cuda":
                self.pipe.enable_model_cpu_offload()
            
            print(f"✅ Image-to-Video model loaded on {self.device}")
            
        except Exception as e:
            print(f"❌ Failed to load Image-to-Video model: {e}")
            print("💡 Video generation will be disabled")
            self.pipe = None
    
    def generate(
        self,
        image: Image.Image,
        num_frames: int = 14,
        fps: int = 7,
        motion_bucket_id: int = 127,
        noise_aug_strength: float = 0.02,
        seed: Optional[int] = None,
        output_dir: Optional[Path] = None
    ) -> dict:
        """
        Generate video from image
        
        Args:
            image: Input PIL Image
            num_frames: Number of frames to generate
            fps: Frames per second
            motion_bucket_id: Controls motion amount (1-255)
            noise_aug_strength: Noise augmentation
            seed: Random seed
            output_dir: Output directory
        
        Returns:
            dict with success status and output path
        """
        if self.pipe is None:
            return {
                "success": False,
                "error": "Video model not loaded. Requires 16GB+ VRAM."
            }
        
        try:
            from diffusers.utils import export_to_video
            
            # Prepare image - SVD expects 1024x576
            image = image.convert("RGB")
            image = image.resize((1024, 576), Image.Resampling.LANCZOS)
            
            # Set seed
            generator = None
            if seed is not None:
                generator = torch.Generator(device=self.device).manual_seed(seed)
            else:
                seed = torch.randint(0, 2**32, (1,)).item()
                generator = torch.Generator(device=self.device).manual_seed(seed)
            
            print(f"🎬 Generating video: {num_frames} frames @ {fps}fps")
            
            # Generate frames
            with torch.inference_mode():
                frames = self.pipe(
                    image,
                    num_frames=num_frames,
                    motion_bucket_id=motion_bucket_id,
                    noise_aug_strength=noise_aug_strength,
                    generator=generator
                ).frames[0]
            
            # Save video
            if output_dir is None:
                output_dir = Path(__file__).parent.parent / "app" / "outputs"
            output_dir.mkdir(parents=True, exist_ok=True)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"video_{timestamp}_{uuid.uuid4().hex[:8]}.mp4"
            output_path = output_dir / filename
            
            export_to_video(frames, str(output_path), fps=fps)
            
            print(f"✅ Generated video: {output_path}")
            
            return {
                "success": True,
                "output_path": str(output_path),
                "filename": filename,
                "seed": seed,
                "num_frames": num_frames,
                "fps": fps
            }
            
        except Exception as e:
            print(f"❌ Video generation failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def __del__(self):
        if self.pipe is not None:
            del self.pipe
            if torch.cuda.is_available():
                torch.cuda.empty_cache()