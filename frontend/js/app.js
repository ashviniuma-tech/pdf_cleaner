// API Configuration
// Auto-detect if running in GitHub Codespaces
let API_BASE_URL;
if (window.location.hostname.includes('github.dev') || window.location.hostname.includes('githubpreview.dev')) {
    // GitHub Codespaces - use same host with port 8000
    const baseUrl = window.location.origin.replace(/-3000\./, '-8000.');
    API_BASE_URL = baseUrl;
    console.log('🔧 GitHub Codespaces detected, using:', API_BASE_URL);
} else {
    // Local development
    API_BASE_URL = 'http://127.0.0.1:8000';
    console.log('🔧 Local development, using:', API_BASE_URL);
}

// DOM Elements
const uploadZone = document.getElementById('uploadZone');
const fileInput = document.getElementById('fileInput');
const selectFileBtn = document.getElementById('selectFileBtn');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const fileSize = document.getElementById('fileSize');
const removeFileBtn = document.getElementById('removeFileBtn');
const transformPanel = document.getElementById('transformPanel');
const processBtn = document.getElementById('processBtn');
const processingPanel = document.getElementById('processingPanel');
const processingStage = document.getElementById('processingStage');
const progressFill = document.getElementById('progressFill');
const resultsPanel = document.getElementById('resultsPanel');
const imagesCount = document.getElementById('imagesCount');
const tablesCount = document.getElementById('tablesCount');
const equationsCount = document.getElementById('equationsCount');
const processingTime = document.getElementById('processingTime');
const downloadBtn = document.getElementById('downloadBtn');
const newTransformBtn = document.getElementById('newTransformBtn');
const errorPanel = document.getElementById('errorPanel');
const errorMessage = document.getElementById('errorMessage');
const retryBtn = document.getElementById('retryBtn');

// State
let currentFile = null;
let transformedDocumentId = null;

// Check backend connectivity on load
window.addEventListener('load', async () => {
    try {
        const response = await fetch(`${API_BASE_URL}/`, {
            method: 'GET',
            mode: 'cors'
        });
        if (response.ok) {
            console.log('✅ Backend connected successfully');
        } else {
            console.warn('⚠️ Backend responded but with error status:', response.status);
        }
    } catch (error) {
        console.error('❌ Cannot connect to backend:', error);
        showError('Cannot connect to backend server. Please ensure the backend is running on ' + API_BASE_URL);
    }
});

// Event Listeners
selectFileBtn.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', handleFileSelect);
removeFileBtn.addEventListener('click', clearFile);
processBtn.addEventListener('click', processDocument);
downloadBtn.addEventListener('click', downloadDocument);
newTransformBtn.addEventListener('click', resetApp);
retryBtn.addEventListener('click', resetApp);

// Drag and Drop
uploadZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadZone.classList.add('dragover');
});

uploadZone.addEventListener('dragleave', () => {
    uploadZone.classList.remove('dragover');
});

uploadZone.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadZone.classList.remove('dragover');
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFile(files[0]);
    }
});

uploadZone.addEventListener('click', (e) => {
    if (e.target === uploadZone || e.target.closest('.upload-icon, .upload-title, .upload-description')) {
        fileInput.click();
    }
});

// File Handling
function handleFileSelect(e) {
    const file = e.target.files[0];
    if (file) {
        handleFile(file);
    }
}

function handleFile(file) {
    // Validate file type
    if (file.type !== 'application/pdf') {
        showError('Invalid file type. Please upload a PDF document.');
        return;
    }

    // Validate file size (50MB max)
    const maxSize = 50 * 1024 * 1024;
    if (file.size > maxSize) {
        showError('File too large. Maximum size is 50MB.');
        return;
    }

    currentFile = file;
    displayFileInfo(file);
    showTransformPanel();
    
    // Hide any previous errors
    errorPanel.classList.add('hidden');
}

function displayFileInfo(file) {
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    fileInfo.classList.remove('hidden');
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function clearFile() {
    currentFile = null;
    fileInput.value = '';
    fileInfo.classList.add('hidden');
    transformPanel.classList.add('hidden');
    errorPanel.classList.add('hidden');
}

function showTransformPanel() {
    transformPanel.classList.remove('hidden');
}

// Document Processing
async function processDocument() {
    if (!currentFile) {
        showError('No file selected. Please upload a PDF first.');
        return;
    }

    console.log('Starting transformation for:', currentFile.name);

    // Hide panels
    hideAllPanels();
    processingPanel.classList.remove('hidden');

    // Simulate processing stages
    const stages = [
        { text: 'Connecting to backend...', progress: 5 },
        { text: 'Uploading document...', progress: 15 },
        { text: 'Analyzing PDF structure...', progress: 25 },
        { text: 'Extracting text content...', progress: 40 },
        { text: 'Identifying images and figures...', progress: 55 },
        { text: 'Processing tables...', progress: 70 },
        { text: 'Converting equations...', progress: 85 },
        { text: 'Finalizing document...', progress: 95 }
    ];

    let currentStage = 0;
    const startTime = Date.now();

    // Update first stage immediately
    processingStage.textContent = stages[0].text;
    progressFill.style.width = stages[0].progress + '%';
    currentStage++;

    // Update stage every 1000ms
    const stageInterval = setInterval(() => {
        if (currentStage < stages.length) {
            processingStage.textContent = stages[currentStage].text;
            progressFill.style.width = stages[currentStage].progress + '%';
            currentStage++;
        }
    }, 1000);

    try {
        // Create FormData
        const formData = new FormData();
        formData.append('file', currentFile);

        console.log('Sending request to:', `${API_BASE_URL}/transform`);

        // Send to backend with timeout
        const controller = new AbortController();
        const timeoutId = setTimeout(() => controller.abort(), 120000); // 2 minute timeout

        const response = await fetch(`${API_BASE_URL}/transform`, {
            method: 'POST',
            body: formData,
            signal: controller.signal,
            mode: 'cors'
        });

        clearTimeout(timeoutId);
        clearInterval(stageInterval);

        console.log('Response status:', response.status);

        if (!response.ok) {
            let errorDetail = 'Transformation failed';
            try {
                const error = await response.json();
                errorDetail = error.detail || errorDetail;
            } catch (e) {
                errorDetail = `Server error: ${response.status} ${response.statusText}`;
            }
            throw new Error(errorDetail);
        }

        const result = await response.json();
        console.log('Transformation result:', result);
        
        const endTime = Date.now();
        const processingTimeMs = endTime - startTime;

        // Store document ID for download
        transformedDocumentId = result.document_id;

        // Show results
        progressFill.style.width = '100%';
        processingStage.textContent = 'Transformation complete!';
        await new Promise(resolve => setTimeout(resolve, 500));

        showResults({
            images: result.stats.images_removed || 0,
            tables: result.stats.tables_converted || 0,
            equations: result.stats.equations_processed || 0,
            time: formatProcessingTime(processingTimeMs)
        });

    } catch (error) {
        clearInterval(stageInterval);
        console.error('Transformation error:', error);
        
        let errorMsg = 'An error occurred during transformation';
        
        if (error.name === 'AbortError') {
            errorMsg = 'Request timed out. The document may be too large or complex.';
        } else if (error.message.includes('NetworkError') || error.message.includes('Failed to fetch')) {
            errorMsg = 'Cannot connect to backend server. Please check:\n\n' +
                      '1. Backend is running (python main.py)\n' +
                      '2. Backend URL is correct: ' + API_BASE_URL + '\n' +
                      '3. No firewall blocking the connection\n' +
                      '4. CORS is properly configured';
        } else {
            errorMsg = error.message;
        }
        
        showError(errorMsg);
    }
}

function formatProcessingTime(ms) {
    const seconds = Math.floor(ms / 1000);
    const minutes = Math.floor(seconds / 60);
    const remainingSeconds = seconds % 60;
    
    if (minutes > 0) {
        return `${minutes}m ${remainingSeconds}s`;
    }
    return `${seconds}s`;
}

function showResults(stats) {
    hideAllPanels();
    resultsPanel.classList.remove('hidden');
    
    imagesCount.textContent = stats.images;
    tablesCount.textContent = stats.tables;
    equationsCount.textContent = stats.equations;
    processingTime.textContent = stats.time;
}

async function downloadDocument() {
    if (!transformedDocumentId) {
        showError('No transformed document available. Please process a document first.');
        return;
    }

    try {
        console.log('Downloading document:', transformedDocumentId);
        
        const response = await fetch(`${API_BASE_URL}/download/${transformedDocumentId}`, {
            method: 'GET',
            mode: 'cors'
        });
        
        if (!response.ok) {
            throw new Error('Download failed');
        }

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `transformed_${currentFile.name}`;
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);
        
        console.log('Download complete');
    } catch (error) {
        console.error('Download error:', error);
        showError('Failed to download document. Please try again.');
    }
}

// UI Helpers
function hideAllPanels() {
    processingPanel.classList.add('hidden');
    resultsPanel.classList.add('hidden');
    errorPanel.classList.add('hidden');
}

function showError(message) {
    console.error('Error:', message);
    hideAllPanels();
    errorPanel.classList.remove('hidden');
    errorMessage.textContent = message;
    errorMessage.style.whiteSpace = 'pre-line'; // Preserve line breaks
}

function resetApp() {
    currentFile = null;
    transformedDocumentId = null;
    fileInput.value = '';
    fileInfo.classList.add('hidden');
    transformPanel.classList.add('hidden');
    hideAllPanels();
    progressFill.style.width = '0%';
}

// Initialize
console.log('DocTransform Engine initialized');
console.log('Backend URL:', API_BASE_URL);