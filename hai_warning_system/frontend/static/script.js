// HAI Early Warning System - Enhanced JavaScript
const API_BASE = 'http://127.0.0.1:5000/api';

// Store prediction data for PDF export
let lastPredictionData = null;

// ============================================================
// TOAST NOTIFICATION SYSTEM
// ============================================================
function showNotification(message, type = 'info', duration = 4000) {
    const container = document.getElementById('toastContainer');
    if (!container) return;
    
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    let iconClass = 'fas fa-info-circle';
    if (type === 'success') iconClass = 'fas fa-check-circle';
    if (type === 'error') iconClass = 'fas fa-exclamation-circle';
    if (type === 'warning') iconClass = 'fas fa-exclamation-triangle';
    
    toast.innerHTML = `<i class="${iconClass}"></i><span>${message}</span><span class="toast-close"><i class="fas fa-times"></i></span>`;
    container.appendChild(toast);
    
    toast.querySelector('.toast-close').addEventListener('click', () => {
        toast.classList.add('removing');
        setTimeout(() => toast.remove(), 300);
    });
    
    if (duration > 0) setTimeout(() => {
        if (toast.parentNode) {
            toast.classList.add('removing');
            setTimeout(() => toast.remove(), 300);
        }
    }, duration);
}

function showLoadingSpinner() { 
    const s = document.getElementById('loadingSpinner'); 
    if (s) s.style.display = 'flex'; 
}

function hideLoadingSpinner() { 
    const s = document.getElementById('loadingSpinner'); 
    if (s) s.style.display = 'none'; 
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
        showNotification('System ready. Checking backend...', 'success', 3000);
    setupEventListeners();
    checkHealth();
    setInterval(checkHealth, 30000);
});

// Setup Event Listeners
function setupEventListeners() {
    // Tab switching
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const tabName = e.currentTarget.dataset.tab;
            switchTab(tabName);
        });
    });

    // Single prediction form
    const form = document.getElementById('patientForm');
    if (form) {
        form.addEventListener('submit', (e) => {
            e.preventDefault();
                        showLoadingSpinner();
            predictSingle();
        });
    }

    // Batch prediction
    const batchBtn = document.getElementById('batchPredictBtn');
    if (batchBtn) batchBtn.addEventListener('click', () => {
        showLoadingSpinner();
        setTimeout(predictBatch, 100);
    });
    
    const sampleBtn = document.getElementById('generateSampleBtn');
    if (sampleBtn) sampleBtn.addEventListener('click', generateSampleData);
    
    const clearBtn = document.getElementById('clearBatchBtn');
    if (clearBtn) clearBtn.addEventListener('click', () => {
        document.getElementById('batchInput').value = '';
        showNotification('Data cleared', 'info', 2000);

        // Export PDF and reset buttons
        const exportBtn = document.getElementById('exportPdfBtn');
        if (exportBtn) exportBtn.addEventListener('click', exportPredictionPDF);
    
        const newPredBtn = document.getElementById('newPredictionBtn');
        if (newPredBtn) newPredBtn.addEventListener('click', resetPredictionForm);
    });
}

// Tab Switching
function switchTab(tabName) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.remove('active');
    });

    // Show selected tab
    const selectedTab = document.getElementById(tabName);
    if (selectedTab) {
        selectedTab.classList.add('active');
    }
    
    const selectedBtn = document.querySelector(`[data-tab="${tabName}"]`);
    if (selectedBtn) {
        selectedBtn.classList.add('active');
    }
}

// Check API Health
async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE}/health`);
        const data = await response.json();
        
        const statusText = document.getElementById('statusText');
        const statusDot = document.querySelector('.status-dot');
        
        if (response.ok && data.models_loaded) {
            statusText.textContent = 'Connected';
            if (statusDot) {
                statusDot.style.background = '#10b981';
            }
        } else {
            statusText.textContent = 'Models Loading...';
            if (statusDot) {
                statusDot.style.background = '#f59e0b';
            }
        }
    } catch (error) {
        const statusText = document.getElementById('statusText');
        const statusDot = document.querySelector('.status-dot');
        statusText.textContent = 'Disconnected';
        if (statusDot) {
            statusDot.style.background = '#ef4444';
        }
    }
}

// Single Patient Prediction
async function predictSingle() {
    const form = document.getElementById('patientForm');
    const formData = new FormData(form);
    
    // Convert form data to object
    const patientData = {
        age: parseInt(formData.get('age')),
        gender: formData.get('gender'),
        los_days: parseInt(formData.get('los_days')),
        icu_admission: parseInt(formData.get('icu_admission')),
        ventilator_use: parseInt(formData.get('ventilator_use')),
        catheter_use: parseInt(formData.get('catheter_use')),
        antibiotic_days: parseInt(formData.get('antibiotic_days')),
        prophylactic_antibiotics: parseInt(formData.get('prophylactic_antibiotics')),
        wbc_count: parseFloat(formData.get('wbc_count')),
        creatinine: parseFloat(formData.get('creatinine')),
        bmi: parseFloat(formData.get('bmi')),
        temperature_avg: parseFloat(formData.get('temperature_avg')),
        prior_infections: parseInt(formData.get('prior_infections')),
        hygiene_score: parseFloat(formData.get('hygiene_score')),
        diabetes: parseInt(formData.get('diabetes')),
        heart_disease: 0,
        comorbidities: formData.get('comorbidities')
    };

    try {
        const response = await fetch(`${API_BASE}/predict`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(patientData)
        });

        if (!response.ok) {
            throw new Error('Prediction failed');
        }

        const result = await response.json();
            lastPredictionData = { patientData, result };
            hideLoadingSpinner();
            showNotification('Prediction completed successfully', 'success', 3000);
        displayPredictionResult(result);
    } catch (error) {
        hideLoadingSpinner();
        showNotification('Error making prediction: ' + error.message, 'error', 5000);
    }
}

// Display Prediction Result
function displayPredictionResult(result) {
    const container = document.getElementById('resultContainer');
    
    if (result.error) {
        showNotification('Prediction Error: ' + result.error, 'error', 5000);
        return;
    }

    const riskScore = result.risk_score;
    const riskLevel = result.risk_level.toLowerCase();
    const confidence = (result.confidence * 100).toFixed(1);
    
    // Update risk score circle
    const circle = document.getElementById('riskScoreCircle');
    circle.className = `risk-score-circle ${riskLevel}`;
    document.getElementById('riskScore').textContent = (riskScore * 100).toFixed(1);
    
    // Update risk level
    const levelDiv = document.getElementById('riskLevel');
    levelDiv.className = `risk-level ${riskLevel}`;
    levelDiv.textContent = result.risk_level;
    
    // Update confidence
    document.getElementById('confidence').textContent = confidence + '%';
    
    // Update progress bar
    const progressFill = document.getElementById('progressFill');
    progressFill.className = `progress-fill ${riskLevel}`;
    progressFill.style.width = (riskScore * 100) + '%';
    
    // Update recommendation
    document.getElementById('recommendation').textContent = result.recommendation;
    
    // Show result container
    container.style.display = 'block';
    container.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Batch Prediction
async function predictBatch() {
    const input = document.getElementById('batchInput').value.trim();
    
    if (!input) {
        hideLoadingSpinner();
        showNotification('Please enter patient data', 'warning', 3000);
        return;
    }

    try {
        const patients = JSON.parse(input);
        if (!Array.isArray(patients)) {
            hideLoadingSpinner();
            showNotification('Data must be a JSON array', 'error', 3000);
            return;
        }

        const response = await fetch(`${API_BASE}/batch-predict`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ patients })
        });

        if (!response.ok) {
            throw new Error('Batch prediction failed');
        }

        const data = await response.json();
        displayBatchResults(data.results);
    } catch (error) {
        hideLoadingSpinner();
        if (error instanceof SyntaxError) {
            showNotification('Invalid JSON format', 'error', 5000);
        } else {
            showNotification('Error: ' + error.message, 'error', 5000);
        }
    }
}

// Display Batch Results
function displayBatchResults(results) {
    const resultsDiv = document.getElementById('batchResults');
    const contentDiv = document.getElementById('batchResultsContent');
    
    let html = '<table class="metrics-table"><thead><tr><th>Patient</th><th>Risk Score</th><th>Risk Level</th><th>Confidence</th></tr></thead><tbody>';
    
    results.forEach((result, index) => {
        if (result.error) {
            html += `<tr><td colspan="4" style="color: #ef4444;">Error: ${result.error}</td></tr>`;
        } else {
            const riskClass = result.risk_level.toLowerCase();
            html += `
                <tr>
                    <td>Patient ${index + 1}</td>
                    <td>${(result.risk_score * 100).toFixed(2)}%</td>
                    <td><span style="background: ${getRiskBg(result.risk_level)}; color: ${getRiskColor(result.risk_level)}; padding: 5px 10px; border-radius: 5px; font-weight: bold;">${result.risk_level}</span></td>
                    <td>${(result.confidence * 100).toFixed(2)}%</td>
                </tr>
            `;
        }
    });
    
    html += '</tbody></table>';
    contentDiv.innerHTML = html;
    resultsDiv.style.display = 'block';
}

// Get Risk Color
function getRiskColor(riskLevel) {
    const level = riskLevel.toUpperCase();
    if (level === 'LOW') return '#065f46';
    if (level === 'MEDIUM') return '#78350f';
    if (level === 'HIGH') return '#7f1d1d';
    return '#666';
}

function getRiskBg(riskLevel) {
    const level = riskLevel.toUpperCase();
    if (level === 'LOW') return '#d1fae5';
    if (level === 'MEDIUM') return '#fef3c7';
    if (level === 'HIGH') return '#fee2e2';
    return '#f0f0f0';
}

// Generate Sample Data
function generateSampleData() {
    const samples = [
        {
            age: 72, gender: "M", los_days: 14, icu_admission: 1, ventilator_use: 1,
            catheter_use: 1, antibiotic_days: 10, prophylactic_antibiotics: 1,
            wbc_count: 12.5, creatinine: 1.8, bmi: 28, temperature_avg: 38.2,
            prior_infections: 1, hygiene_score: 0.4, diabetes: 1, heart_disease: 1,
            comorbidities: "Multiple"
        },
        {
            age: 45, gender: "F", los_days: 3, icu_admission: 0, ventilator_use: 0,
            catheter_use: 0, antibiotic_days: 0, prophylactic_antibiotics: 0,
            wbc_count: 7.2, creatinine: 0.9, bmi: 24, temperature_avg: 37.1,
            prior_infections: 0, hygiene_score: 0.9, diabetes: 0, heart_disease: 0,
            comorbidities: "None"
        },
        {
            age: 68, gender: "M", los_days: 8, icu_admission: 0, ventilator_use: 0,
            catheter_use: 1, antibiotic_days: 5, prophylactic_antibiotics: 1,
            wbc_count: 9.5, creatinine: 1.2, bmi: 26, temperature_avg: 37.4,
            prior_infections: 0, hygiene_score: 0.7, diabetes: 1, heart_disease: 0,
            comorbidities: "Diabetes"
        }
    ];

    document.getElementById('batchInput').value = JSON.stringify(samples, null, 2);
    showSuccess('Sample data generated successfully!');
}

// Show Error Message
function showError(message) {
    alert(message);
}

// Show Success Message
function showSuccess(message) {
    console.log('Success:', message);
}

// Format number to percentage
function formatPercent(value) {
    return (value * 100).toFixed(2) + '%';
}


