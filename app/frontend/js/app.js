/* =========================================================
   app.js — Nagdi Frontend Application
   Complete with Image-to-Image and Image-to-Video
   ========================================================= */

document.addEventListener('DOMContentLoaded', () => {
  window.addEventListener('error', (e) => {
    try { showToast(`JS Error: ${e.message}`, 'error'); } catch {}
  });

  initializeApp();
  bindUploadUI();
  setupDragAndDrop();
  initLocalEditsUI();
  showLocalEditsSection(false);
  showTab(STATE.currentTab || 'generate');
});

// ========================================
// INITIALIZATION
// ========================================
function initializeApp() {
  updateUserUI();
  checkBackendHealth();
}

async function checkBackendHealth() {
  try {
    const response = await fetch(`${CONFIG.BASE_URL}/health`);
    const data = await response.json();
    
    if (data.status === 'healthy') {
      console.log('✅ Backend connected:', data);
      showToast('Connected to Nagdi Backend', 'success');
    }
  } catch (err) {
    console.error('❌ Backend connection failed:', err);
    showToast('Backend not available. Start the server first.', 'error');
  }
}

function bindUploadUI() {
  const uploadArea = document.getElementById('uploadArea');
  const uploadInput =
    document.getElementById('uploadInput') ||
    document.getElementById('imageUpload');

  if (uploadInput) {
    uploadInput.addEventListener('change', handleImageUpload);
  }

  if (uploadArea && uploadInput) {
    uploadArea.addEventListener('click', () => uploadInput.click());
  }
}

// ========================================
// LOCAL EDITS (Client-side image adjustments)
// ========================================
let localFlipH = 1;
let localFlipV = 1;
let localEditsWired = false;

function initLocalEditsUI() {
  if (localEditsWired) return;
  localEditsWired = true;

  const enable = document.getElementById('enableLocalEdits');
  if (enable) enable.addEventListener('change', () => toggleLocalEdits(enable.checked));

  ['brightness', 'contrast', 'saturation', 'blur', 'rotate'].forEach((id) => {
    const el = document.getElementById(id);
    if (el) el.addEventListener('input', updateLocalEdits);
  });
}

function showLocalEditsSection(show) {
  const section = document.getElementById('localEditsSection');
  if (section) section.style.display = show ? 'block' : 'none';
  if (!show) clearLocalEditsStyles();
}

function toggleLocalEdits(enabled) {
  const controls = document.getElementById('localEditsControls');
  if (controls) controls.style.display = enabled ? 'block' : 'none';

  if (!enabled) clearLocalEditsStyles();
  else updateLocalEdits();
}

function clearLocalEditsStyles() {
  const clear = (img) => {
    if (!img) return;
    img.style.filter = '';
    img.style.transform = '';
    img.style.transformOrigin = '';
  };
  clear(document.getElementById('uploadedImage'));
  clear(document.getElementById('editPreviewImage'));
}

function updateLocalEdits() {
  const enabled = document.getElementById('enableLocalEdits')?.checked ?? true;
  if (!enabled) return;

  const brightness = Number(document.getElementById('brightness')?.value ?? 100);
  const contrast = Number(document.getElementById('contrast')?.value ?? 100);
  const saturation = Number(document.getElementById('saturation')?.value ?? 100);
  const blur = Number(document.getElementById('blur')?.value ?? 0);
  const rotate = Number(document.getElementById('rotate')?.value ?? 0);

  const setText = (id, val) => {
    const el = document.getElementById(id);
    if (el) el.textContent = String(val);
  };

  setText('brightnessVal', brightness);
  setText('contrastVal', contrast);
  setText('saturationVal', saturation);
  setText('blurVal', blur);
  setText('rotateVal', rotate);

  const filter = `brightness(${brightness}%) contrast(${contrast}%) saturate(${saturation}%) blur(${blur}px)`;
  const transform = `rotate(${rotate}deg) scaleX(${localFlipH}) scaleY(${localFlipV})`;

  const applyTo = (img) => {
    if (!img) return;
    img.style.filter = filter;
    img.style.transform = transform;
    img.style.transformOrigin = 'center center';
  };

  applyTo(document.getElementById('uploadedImage'));
  applyTo(document.getElementById('editPreviewImage'));
}

function resetLocalEdits() {
  localFlipH = 1;
  localFlipV = 1;

  const setVal = (id, val) => {
    const el = document.getElementById(id);
    if (el) el.value = val;
  };

  setVal('brightness', 100);
  setVal('contrast', 100);
  setVal('saturation', 100);
  setVal('blur', 0);
  setVal('rotate', 0);

  updateLocalEdits();
}

function flipHorizontal() { localFlipH *= -1; updateLocalEdits(); }
function flipVertical() { localFlipV *= -1; updateLocalEdits(); }

// ========================================
// USER UI
// ========================================
function updateUserUI() {
  const userEl = document.getElementById('usernameDisplay');
  if (userEl) userEl.textContent = STATE.user?.username || 'Guest';
}

function toggleUserMenu() {
  document.getElementById('userDropdown')?.classList.toggle('active');
}

function showProfile() {
  showToast('Profile feature coming soon!', 'warning');
}

function logout() {
  showToast('You are using guest mode', 'warning');
}

// ========================================
// TABS
// ========================================
function showTab(tabName) {
  document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
  document.getElementById(`${tabName}Tab`)?.classList.add('active');

  document.querySelectorAll('.nav-item').forEach(btn => btn.classList.remove('active'));
  document.querySelector(`.nav-item[data-tab="${tabName}"]`)?.classList.add('active');

  STATE.currentTab = tabName;
}

// ========================================
// GENERATE TAB (Text-to-Image placeholder)
// ========================================
function setPrompt(text) { document.getElementById('generatePrompt').value = text; }
function setDimensions(w, h) { document.getElementById('genWidth').value = w; document.getElementById('genHeight').value = h; }
function updateStepsValue(v) { document.getElementById('stepsValue').textContent = v; }

async function generateImage() {
  const prompt = document.getElementById('generatePrompt').value.trim();
  if (!prompt) return showToast('Please enter a description', 'error');
  
  showToast('Text-to-Image generation coming soon!', 'warning');
}

function regenerate() { generateImage(); }

// ========================================
// UPLOAD + DRAG & DROP
// ========================================
function setupDragAndDrop() {
  const uploadArea = document.getElementById('uploadArea');
  if (!uploadArea) return;

  const prevent = (e) => { e.preventDefault(); e.stopPropagation(); };

  ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(evt =>
    uploadArea.addEventListener(evt, prevent, false)
  );

  ['dragenter', 'dragover'].forEach(evt =>
    uploadArea.addEventListener(evt, () => uploadArea.classList.add('drag-over'), false)
  );

  ['dragleave', 'drop'].forEach(evt =>
    uploadArea.addEventListener(evt, () => uploadArea.classList.remove('drag-over'), false)
  );

  uploadArea.addEventListener('drop', (e) => {
    const files = e && e.dataTransfer && e.dataTransfer.files;
    if (files && files.length > 0) {
      handleFile(files[0]);
    }
  });
}

function handleImageUpload(event) {
  const input = event && event.target;
  const file = input && input.files && input.files[0];
  if (file) handleFile(file);
  if (input) input.value = '';
}

function handleFile(file) {
  if (!CONFIG.ALLOWED_TYPES.includes(file.type)) {
    showToast('Please upload a valid image (JPG, PNG, WebP)', 'error');
    return;
  }
  if (file.size > CONFIG.MAX_FILE_SIZE) {
    showToast('File size must be less than 10MB', 'error');
    return;
  }

  const reader = new FileReader();
  reader.onload = (e) => {
    const src = e.target.result;
    STATE.uploadedImage = src;

    document.getElementById('uploadArea').style.display = 'none';
    document.getElementById('uploadedPreview').style.display = 'block';
    document.getElementById('uploadedImage').src = src;

    document.getElementById('editPreview').innerHTML =
      `<img id="editPreviewImage" src="${src}" alt="Uploaded">`;

    document.getElementById('editButton').disabled = false;
    document.getElementById('videoButton')?.removeAttribute('disabled');

    showLocalEditsSection(true);
    resetLocalEdits();
    
    showToast('Image uploaded successfully!', 'success');
  };
  reader.readAsDataURL(file);
}

function removeUploadedImage() {
  STATE.uploadedImage = null;

  document.getElementById('uploadArea').style.display = 'block';
  document.getElementById('uploadedPreview').style.display = 'none';
  document.getElementById('uploadedImage').src = '';
  document.getElementById('editButton').disabled = true;
  document.getElementById('videoButton')?.setAttribute('disabled', 'true');

  document.getElementById('editPreview').innerHTML = `
    <div class="empty-state">
      <span class="material-icons">compare_arrows</span>
      <p>Upload an image and apply transformations</p>
    </div>
  `;

  showLocalEditsSection(false);
  clearLocalEditsStyles();
}

// ========================================
// IMAGE-TO-IMAGE GENERATION
// ========================================
async function editImage() {
  if (!STATE.uploadedImage) {
    return showToast('Please upload an image first', 'error');
  }
  
  const prompt = document.getElementById('editPrompt').value.trim();
  if (!prompt) {
    return showToast('Please enter editing instructions', 'error');
  }
  
  if (STATE.isProcessing) {
    return showToast('Please wait for current process to complete', 'warning');
  }
  
  STATE.isProcessing = true;
  showLoading('Transforming image...', 'This may take 30-60 seconds');
  
  try {
    // Convert base64 to blob
    const blob = await fetch(STATE.uploadedImage).then(r => r.blob());
    
    const formData = new FormData();
    formData.append('image', blob, 'image.png');
    formData.append('prompt', prompt);
    formData.append('strength', CONFIG.DEFAULTS.IMG2IMG.strength.toString());
    formData.append('guidance_scale', CONFIG.DEFAULTS.IMG2IMG.guidance_scale.toString());
    formData.append('num_inference_steps', CONFIG.DEFAULTS.IMG2IMG.num_inference_steps.toString());
    
    const response = await fetch(`${CONFIG.API_URL}/generate/image-to-image`, {
      method: 'POST',
      body: formData
    });
    
    const data = await response.json();
    
    if (response.ok && data.success) {
      hideLoading();
      
      // Display result
      const preview = document.getElementById('editPreview');
      const imageUrl = `${CONFIG.BASE_URL}${data.output_url}`;
      preview.innerHTML = `
        <img id="editPreviewImage" src="${imageUrl}" alt="Transformed">
        <div class="result-actions" style="margin-top: 15px; display: flex; gap: 10px;">
          <button class="btn btn-secondary" onclick="downloadResult('${imageUrl}', 'transformed-image.png')">
            <span class="material-icons">download</span> Download
          </button>
          <button class="btn btn-secondary" onclick="useAsInput('${imageUrl}')">
            <span class="material-icons">refresh</span> Use as Input
          </button>
        </div>
      `;
      
      STATE.currentEdit = data;
      showToast('Image transformed successfully!', 'success');
    } else {
      hideLoading();
      showToast(data.detail || 'Transformation failed', 'error');
    }
  } catch (err) {
    hideLoading();
    showToast('Connection error: ' + err.message, 'error');
  } finally {
    STATE.isProcessing = false;
  }
}

// ========================================
// IMAGE-TO-VIDEO GENERATION
// ========================================
async function generateVideo() {
  if (!STATE.uploadedImage) {
    return showToast('Please upload an image first', 'error');
  }
  
  if (STATE.isProcessing) {
    return showToast('Please wait for current process to complete', 'warning');
  }
  
  STATE.isProcessing = true;
  showLoading('Generating video...', 'This may take 2-5 minutes. Please be patient.');
  
  try {
    const blob = await fetch(STATE.uploadedImage).then(r => r.blob());
    
    const formData = new FormData();
    formData.append('image', blob, 'image.png');
    formData.append('num_frames', CONFIG.DEFAULTS.IMG2VID.num_frames.toString());
    formData.append('fps', CONFIG.DEFAULTS.IMG2VID.fps.toString());
    formData.append('motion_bucket_id', CONFIG.DEFAULTS.IMG2VID.motion_bucket_id.toString());
    formData.append('noise_aug_strength', CONFIG.DEFAULTS.IMG2VID.noise_aug_strength.toString());
    
    const response = await fetch(`${CONFIG.API_URL}/generate/image-to-video`, {
      method: 'POST',
      body: formData
    });
    
    const data = await response.json();
    
    if (response.ok && data.success) {
      hideLoading();
      
      // Display video result
      const preview = document.getElementById('editPreview');
      const videoUrl = `${CONFIG.BASE_URL}${data.output_url}`;
      preview.innerHTML = `
        <video id="generatedVideo" controls autoplay loop style="max-width:100%; border-radius:8px;">
          <source src="${videoUrl}" type="video/mp4">
          Your browser does not support video playback.
        </video>
        <div class="result-actions" style="margin-top: 15px; display: flex; gap: 10px;">
          <button class="btn btn-secondary" onclick="downloadResult('${videoUrl}', 'generated-video.mp4')">
            <span class="material-icons">download</span> Download Video
          </button>
        </div>
      `;
      
      showToast('Video generated successfully!', 'success');
    } else {
      hideLoading();
      showToast(data.detail || 'Video generation failed', 'error');
    }
  } catch (err) {
    hideLoading();
    showToast('Connection error: ' + err.message, 'error');
  } finally {
    STATE.isProcessing = false;
  }
}

// ========================================
// UTILITY FUNCTIONS
// ========================================
async function downloadResult(url, filename) {
  try {
    const response = await fetch(url);
    const blob = await response.blob();
    const downloadUrl = window.URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.href = downloadUrl;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(downloadUrl);
    
    showToast('Download started!', 'success');
  } catch (err) {
    showToast('Download failed: ' + err.message, 'error');
  }
}

async function useAsInput(imageUrl) {
  try {
    const response = await fetch(imageUrl);
    const blob = await response.blob();
    
    const reader = new FileReader();
    reader.onload = (e) => {
      STATE.uploadedImage = e.target.result;
      document.getElementById('uploadedImage').src = STATE.uploadedImage;
      
      document.getElementById('editPreview').innerHTML =
        `<img id="editPreviewImage" src="${STATE.uploadedImage}" alt="Uploaded">`;
      
      resetLocalEdits();
      showToast('Image set as new input!', 'success');
    };
    reader.readAsDataURL(blob);
  } catch (err) {
    showToast('Failed to set as input: ' + err.message, 'error');
  }
}

function showLoading(title, message) {
  document.getElementById('loadingTitle').textContent = title;
  document.getElementById('loadingMessage').textContent = message;
  document.getElementById('loadingOverlay').classList.add('active');
}

function hideLoading() {
  document.getElementById('loadingOverlay').classList.remove('active');
}

function showToast(message, type = 'success') {
  const container = document.getElementById('toastContainer');
  if (!container) return;

  const toast = document.createElement('div');
  toast.className = `toast ${type}`;

  const icon =
    type === 'success' ? 'check_circle' :
    type === 'error' ? 'error' : 'warning';

  toast.innerHTML = `<span class="material-icons">${icon}</span><span>${message}</span>`;
  container.appendChild(toast);

  setTimeout(() => {
    toast.style.animation = 'slideIn 0.3s ease reverse';
    setTimeout(() => toast.remove(), 300);
  }, 3000);
}

function downloadImage() { showToast('Use the download button on the result', 'warning'); }
function shareImage() { showToast('Share feature coming soon!', 'warning'); }
async function refreshHistory() { showToast('History feature coming soon!', 'warning'); }

// Close dropdown when clicking outside
document.addEventListener('click', (e) => {
  if (!e.target.closest('.user-menu') && !e.target.closest('.user-dropdown')) {
    document.getElementById('userDropdown')?.classList.remove('active');
  }
});