// TikTok Video Generator - Frontend JavaScript

let currentTaskId = null;
let processingInterval = null;

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

function initializeApp() {
    // Setup event listeners
    setupEventListeners();
    
    // Initialize form validation
    setupFormValidation();
    
    // Setup tooltips
    initializeTooltips();
}

function setupEventListeners() {
    // Form submission
    document.getElementById('videoForm').addEventListener('submit', function(e) {
        e.preventDefault();
        processVideo();
    });
    
    // URL input validation
    document.getElementById('videoUrl').addEventListener('input', validateUrl);
    
    // Download button
    document.getElementById('downloadBtn').addEventListener('click', downloadVideo);
    
    // Reset form on new video
    document.querySelector('[onclick="resetForm()"]').addEventListener('click', resetForm);
}

function setupFormValidation() {
    const urlInput = document.getElementById('videoUrl');
    const processBtn = document.getElementById('processBtn');
    
    function updateButtonState() {
        const isValid = urlInput.value.trim() && urlInput.checkValidity();
        processBtn.disabled = !isValid;
        
        if (isValid) {
            processBtn.classList.remove('btn-secondary');
            processBtn.classList.add('btn-primary');
        } else {
            processBtn.classList.remove('btn-primary');
            processBtn.classList.add('btn-secondary');
        }
    }
    
    urlInput.addEventListener('input', updateButtonState);
    urlInput.addEventListener('blur', updateButtonState);
    
    // Initial state
    updateButtonState();
}

function initializeTooltips() {
    // Initialize Bootstrap tooltips if available
    if (typeof bootstrap !== 'undefined' && bootstrap.Tooltip) {
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function(tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }
}

function validateUrl() {
    const urlInput = document.getElementById('videoUrl');
    const url = urlInput.value.trim();
    
    if (!url) {
        setInputState(urlInput, 'neutral');
        return false;
    }
    
    // Basic URL pattern validation
    const urlPattern = /^https?:\/\/.+/i;
    
    // Supported platforms
    const supportedPlatforms = [
        'youtube.com', 'youtu.be', 'vimeo.com', 'dailymotion.com',
        'facebook.com', 'instagram.com', 'twitter.com', 'tiktok.com',
        'twitch.tv', 'streamable.com', 'reddit.com'
    ];
    
    const isValidFormat = urlPattern.test(url);
    const isSupportedPlatform = supportedPlatforms.some(platform => 
        url.toLowerCase().includes(platform)
    ) || url.toLowerCase().match(/\.(mp4|avi|mov|mkv|webm|m4v)$/);
    
    if (isValidFormat && isSupportedPlatform) {
        setInputState(urlInput, 'valid');
        return true;
    } else {
        setInputState(urlInput, 'invalid');
        return false;
    }
}

function setInputState(input, state) {
    input.classList.remove('is-valid', 'is-invalid');
    
    switch (state) {
        case 'valid':
            input.classList.add('is-valid');
            break;
        case 'invalid':
            input.classList.add('is-invalid');
            break;
        case 'neutral':
        default:
            // No additional classes
            break;
    }
}

async function processVideo() {
    try {
        // Validate form
        if (!validateForm()) {
            return;
        }
        
        // Show processing state
        showProcessingState();
        
        // Prepare form data
        const formData = new FormData();
        formData.append('url', document.getElementById('videoUrl').value.trim());
        formData.append('max_duration', document.getElementById('maxDuration').value);
        formData.append('crop_type', document.getElementById('cropType').value);
        formData.append('add_text', document.getElementById('addText').value);
        formData.append('text_position', document.getElementById('textPosition').value);
        formData.append('filter_type', document.getElementById('filterType').value);
        formData.append('brightness', document.getElementById('brightness').value);
        formData.append('contrast', document.getElementById('contrast').value);
        formData.append('saturation', document.getElementById('saturation').value);
        
        // Submit processing request
        const response = await fetch('/api/process-video', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            currentTaskId = result.task_id;
            startProgressMonitoring();
        } else {
            throw new Error(result.detail || 'Erreur de traitement');
        }
        
    } catch (error) {
        console.error('Processing error:', error);
        showError(error.message);
        hideProcessingState();
    }
}

function validateForm() {
    const url = document.getElementById('videoUrl').value.trim();
    
    if (!url) {
        showError('Veuillez saisir une URL de vidéo');
        return false;
    }
    
    if (!validateUrl()) {
        showError('URL non valide ou plateforme non supportée');
        return false;
    }
    
    return true;
}

function showProcessingState() {
    // Disable form
    const form = document.getElementById('videoForm');
    const inputs = form.querySelectorAll('input, select, button');
    inputs.forEach(input => input.disabled = true);
    
    // Show processing button state
    const processBtn = document.getElementById('processBtn');
    processBtn.classList.add('btn-loading');
    processBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Traitement en cours...';
    
    // Show progress section
    document.getElementById('progressSection').style.display = 'block';
    document.getElementById('resultSection').style.display = 'none';
    
    // Scroll to progress section
    document.getElementById('progressSection').scrollIntoView({ 
        behavior: 'smooth', 
        block: 'center' 
    });
}

function hideProcessingState() {
    // Re-enable form
    const form = document.getElementById('videoForm');
    const inputs = form.querySelectorAll('input, select, button');
    inputs.forEach(input => input.disabled = false);
    
    // Reset process button
    const processBtn = document.getElementById('processBtn');
    processBtn.classList.remove('btn-loading');
    processBtn.innerHTML = '<i class="fas fa-video me-2"></i>Générer la vidéo TikTok';
    
    // Hide progress section
    document.getElementById('progressSection').style.display = 'none';
    
    // Clear monitoring interval
    if (processingInterval) {
        clearInterval(processingInterval);
        processingInterval = null;
    }
}

function startProgressMonitoring() {
    let progress = 0;
    const progressBar = document.getElementById('progressBar');
    const progressText = document.getElementById('progressText');
    
    // Simulate progress for user feedback
    const simulateProgress = () => {
        if (progress < 90) {
            progress += Math.random() * 10;
            progressBar.style.width = `${Math.min(progress, 90)}%`;
            
            if (progress < 30) {
                progressText.textContent = 'Téléchargement de la vidéo...';
            } else if (progress < 60) {
                progressText.textContent = 'Analyse de la vidéo...';
            } else {
                progressText.textContent = 'Optimisation pour TikTok...';
            }
        }
    };
    
    // Update progress every 500ms
    const progressInterval = setInterval(simulateProgress, 500);
    
    // Check actual status every 3 seconds
    processingInterval = setInterval(async () => {
        try {
            const response = await fetch(`/api/status/${currentTaskId}`);
            const status = await response.json();
            
            if (status.status === 'completed') {
                clearInterval(progressInterval);
                clearInterval(processingInterval);
                
                // Complete progress
                progressBar.style.width = '100%';
                progressText.textContent = 'Traitement terminé!';
                
                // Show success after a short delay
                setTimeout(() => {
                    showProcessingSuccess(status.download_url);
                }, 1000);
                
            } else if (status.status === 'error') {
                clearInterval(progressInterval);
                clearInterval(processingInterval);
                throw new Error(status.message || 'Erreur de traitement');
            }
            
        } catch (error) {
            clearInterval(progressInterval);
            clearInterval(processingInterval);
            console.error('Status check error:', error);
            showError('Erreur lors de la vérification du statut');
            hideProcessingState();
        }
    }, 3000);
}

function showProcessingSuccess(downloadUrl) {
    hideProcessingState();
    
    // Update download button
    const downloadBtn = document.getElementById('downloadBtn');
    downloadBtn.onclick = () => downloadVideo();
    
    // Show result section with animation
    const resultSection = document.getElementById('resultSection');
    resultSection.style.display = 'block';
    resultSection.classList.add('success-animation');
    
    // Scroll to result
    resultSection.scrollIntoView({ 
        behavior: 'smooth', 
        block: 'center' 
    });
    
    // Remove animation class after animation completes
    setTimeout(() => {
        resultSection.classList.remove('success-animation');
    }, 600);
}

async function downloadVideo() {
    if (!currentTaskId) {
        showError('Aucune vidéo à télécharger');
        return;
    }
    
    try {
        // Create download link
        const downloadUrl = `/api/download/${currentTaskId}`;
        
        // Create temporary link element
        const link = document.createElement('a');
        link.href = downloadUrl;
        link.download = `tiktok_video_${currentTaskId}.mp4`;
        link.style.display = 'none';
        
        // Add to DOM, click, and remove
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);
        
        // Show success message
        showSuccess('Téléchargement démarré!');
        
    } catch (error) {
        console.error('Download error:', error);
        showError('Erreur lors du téléchargement');
    }
}

function resetForm() {
    // Reset form fields
    document.getElementById('videoForm').reset();
    
    // Reset sliders to default values
    document.getElementById('maxDuration').value = 60;
    document.getElementById('brightness').value = 1.0;
    document.getElementById('contrast').value = 1.0;
    document.getElementById('saturation').value = 1.0;
    
    // Update displays
    updateDurationDisplay(60);
    updateBrightnessDisplay(1.0);
    updateContrastDisplay(1.0);
    updateSaturationDisplay(1.0);
    
    // Hide sections
    document.getElementById('progressSection').style.display = 'none';
    document.getElementById('resultSection').style.display = 'none';
    
    // Clear task ID
    currentTaskId = null;
    
    // Clear processing interval
    if (processingInterval) {
        clearInterval(processingInterval);
        processingInterval = null;
    }
    
    // Reset input states
    const urlInput = document.getElementById('videoUrl');
    setInputState(urlInput, 'neutral');
    
    // Re-enable form
    hideProcessingState();
    
    // Focus on URL input
    urlInput.focus();
}

// Display update functions
function updateDurationDisplay(value) {
    document.getElementById('durationDisplay').textContent = value;
}

function updateBrightnessDisplay(value) {
    document.getElementById('brightnessDisplay').textContent = parseFloat(value).toFixed(1);
}

function updateContrastDisplay(value) {
    document.getElementById('contrastDisplay').textContent = parseFloat(value).toFixed(1);
}

function updateSaturationDisplay(value) {
    document.getElementById('saturationDisplay').textContent = parseFloat(value).toFixed(1);
}

// Error and success handling
function showError(message) {
    const errorModal = document.getElementById('errorModal');
    const errorMessage = document.getElementById('errorMessage');
    
    errorMessage.textContent = message;
    
    if (typeof bootstrap !== 'undefined' && bootstrap.Modal) {
        const modal = new bootstrap.Modal(errorModal);
        modal.show();
    } else {
        // Fallback alert
        alert('Erreur: ' + message);
    }
}

function showSuccess(message) {
    // Create and show a temporary success toast
    const toast = document.createElement('div');
    toast.className = 'toast show position-fixed top-0 end-0 m-3';
    toast.style.zIndex = '9999';
    toast.innerHTML = `
        <div class="toast-header bg-success text-white">
            <i class="fas fa-check-circle me-2"></i>
            <strong class="me-auto">Succès</strong>
            <button type="button" class="btn-close btn-close-white" onclick="this.parentElement.parentElement.remove()"></button>
        </div>
        <div class="toast-body">
            ${message}
        </div>
    `;
    
    document.body.appendChild(toast);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (toast.parentElement) {
            toast.remove();
        }
    }, 5000);
}

// Utility functions
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function formatDuration(seconds) {
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
}

// Keyboard shortcuts
document.addEventListener('keydown', function(e) {
    // Ctrl/Cmd + Enter to process video
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        e.preventDefault();
        if (!document.getElementById('processBtn').disabled) {
            processVideo();
        }
    }
    
    // Escape to reset form
    if (e.key === 'Escape') {
        resetForm();
    }
});

// Handle page visibility changes (pause/resume monitoring)
document.addEventListener('visibilitychange', function() {
    if (document.hidden && processingInterval) {
        // Page is hidden, we could pause monitoring
        console.log('Page hidden, monitoring continues...');
    } else if (!document.hidden && processingInterval) {
        // Page is visible again
        console.log('Page visible, monitoring active...');
    }
});
