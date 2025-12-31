// File Upload Handler

let selectedFile = null;

// DOM Elements
const dropZone = document.getElementById('drop-zone');
const fileInput = document.getElementById('file-input');
const uploadBtn = document.getElementById('upload-btn');
const fileInfo = document.getElementById('file-info');
const uploadPrompt = document.getElementById('upload-prompt');
const loadingState = document.getElementById('loading-state');
const resultsContainer = document.getElementById('results-container');

// Click to browse
dropZone.addEventListener('click', () => {
    fileInput.click();
});

// Drag and drop handlers
dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('border-white', 'bg-white/10');
});

dropZone.addEventListener('dragleave', (e) => {
    e.preventDefault();
    dropZone.classList.remove('border-white', 'bg-white/10');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('border-white', 'bg-white/10');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileSelect(files[0]);
    }
});

// File input change
fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFileSelect(e.target.files[0]);
    }
});

// Handle file selection
function handleFileSelect(file) {
    selectedFile = file;
    
    // Display file info
    document.getElementById('file-name').textContent = file.name;
    document.getElementById('file-size').textContent = formatFileSize(file.size);
    
    fileInfo.classList.remove('hidden');
    uploadBtn.classList.remove('hidden');
    resultsContainer.classList.add('hidden');
}

// Remove file
document.getElementById('remove-file').addEventListener('click', (e) => {
    e.stopPropagation();
    selectedFile = null;
    fileInput.value = '';
    fileInfo.classList.add('hidden');
    uploadBtn.classList.add('hidden');
});

// Upload button click
uploadBtn.addEventListener('click', () => {
    if (!selectedFile) return;
    
    uploadFile(selectedFile);
});

// Upload file to server
async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    // Show loading state
    uploadPrompt.classList.add('hidden');
    loadingState.classList.remove('hidden');
    uploadBtn.classList.add('hidden');
    fileInfo.classList.add('hidden');
    
    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showResults(data);
            showToast('Analysis complete!', 'success');
        } else {
            showError(data.error || 'An error occurred');
            showToast(data.error || 'Upload failed', 'error');
        }
    } catch (error) {
        showError('Network error: ' + error.message);
        showToast('Network error occurred', 'error');
    } finally {
        // Reset UI
        uploadPrompt.classList.remove('hidden');
        loadingState.classList.add('hidden');
        selectedFile = null;
        fileInput.value = '';
    }
}

// Display results
function showResults(data) {
    const { summary, results, filename } = data;
    
    resultsContainer.innerHTML = `
        <div class="bg-white/5 rounded-3xl border border-white/10 p-8 mb-8">
            <h2 class="text-3xl font-bold mb-6">Analysis Results</h2>
            
            <!-- Summary Cards -->
            <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
                <div class="bg-white/5 rounded-xl p-6 border border-white/10">
                    <p class="text-sm text-gray-400 mb-2">Total Analyzed</p>
                    <p class="text-4xl font-bold">${summary.total}</p>
                </div>
                <div class="bg-red-500/10 rounded-xl p-6 border border-red-500/20">
                    <p class="text-sm text-gray-400 mb-2">Malicious</p>
                    <p class="text-4xl font-bold text-red-400">${summary.malicious}</p>
                </div>
                <div class="bg-green-500/10 rounded-xl p-6 border border-green-500/20">
                    <p class="text-sm text-gray-400 mb-2">Benign</p>
                    <p class="text-4xl font-bold text-green-400">${summary.benign}</p>
                </div>
            </div>
            
            <!-- Sample Results -->
            <h3 class="text-xl font-semibold mb-4">Sample Detections (First 10)</h3>
            <div class="space-y-3">
                ${results.map((result, index) => `
                    <div class="bg-white/5 rounded-xl p-4 border border-white/10 flex items-center justify-between hover:bg-white/10 transition-all">
                        <div>
                            <p class="font-semibold">${result.prediction}</p>
                            <p class="text-sm text-gray-400">Confidence: ${(result.confidence * 100).toFixed(2)}%</p>
                        </div>
                        <div class="px-4 py-2 rounded-full text-sm font-medium ${getSeverityColor(result.severity)}">
                            ${result.is_malicious ? '⚠️ Malicious' : '✓ Benign'}
                        </div>
                    </div>
                `).join('')}
            </div>
            
            <!-- View All Button -->
            <div class="mt-6 text-center">
                <a href="/dashboard" class="inline-block px-8 py-3 bg-white text-black rounded-full font-semibold hover:bg-gray-200 transition-all">
                    View Full Dashboard →
                </a>
            </div>
        </div>
    `;
    
    resultsContainer.classList.remove('hidden');
}

// Show error message
function showError(message) {
    resultsContainer.innerHTML = `
        <div class="bg-red-500/10 rounded-3xl border border-red-500/20 p-8 text-center">
            <svg class="w-16 h-16 mx-auto mb-4 text-red-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 8v4m0 4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"></path>
            </svg>
            <h3 class="text-2xl font-bold mb-2">Analysis Failed</h3>
            <p class="text-gray-400">${message}</p>
        </div>
    `;
    resultsContainer.classList.remove('hidden');
}

// Helper functions
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function getSeverityColor(severity) {
    const colors = {
        'safe': 'bg-green-500/20 text-green-400 border border-green-500/30',
        'low': 'bg-yellow-500/20 text-yellow-400 border border-yellow-500/30',
        'medium': 'bg-orange-500/20 text-orange-400 border border-orange-500/30',
        'high': 'bg-red-500/20 text-red-400 border border-red-500/30',
        'critical': 'bg-purple-500/20 text-purple-400 border border-purple-500/30'
    };
    return colors[severity] || colors['medium'];
}
