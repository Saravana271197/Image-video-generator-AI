/**
 * Nagdi Frontend Configuration
 */

window.CONFIG = {
  // API Configuration
  API_URL: 'http://localhost:8000/api/v1',
  BASE_URL: 'http://localhost:8000',
  
  // File Settings
  MAX_FILE_SIZE: 10 * 1024 * 1024, // 10MB
  ALLOWED_TYPES: ['image/jpeg', 'image/png', 'image/webp'],
  
  // Timeouts
  GENERATION_TIMEOUT: 180000, // 3 minutes for video
  
  // Default Generation Settings
  DEFAULTS: {
    // Image-to-Image
    IMG2IMG: {
      strength: 0.75,
      guidance_scale: 7.5,
      num_inference_steps: 30
    },
    // Image-to-Video
    IMG2VID: {
      num_frames: 25,
      fps: 7,
      motion_bucket_id: 127,
      noise_aug_strength: 0.02
    }
  }
};

// Initialize state
window.STATE = {
  user: { username: 'Guest' },
  currentTab: 'generate',
  uploadedImage: null,
  currentGeneration: null,
  currentEdit: null,
  isProcessing: false
};  