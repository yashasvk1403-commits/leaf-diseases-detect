/**
 * Smart Agriculture & Leaf Disease Detection System
 * Frontend JavaScript for handling user interactions and API calls
 */

// ============ TAB SWITCHING ============
function switchTab(tabName) {
    // Hide all tab contents
    const tabContents = document.querySelectorAll('.tab-content');
    tabContents.forEach(tab => {
        tab.classList.remove('active');
    });

    // Remove active class from all tab buttons
    const tabButtons = document.querySelectorAll('.tab-button');
    tabButtons.forEach(button => {
        button.classList.remove('active');
    });

    // Show selected tab
    const selectedTab = document.getElementById(tabName);
    if (selectedTab) {
        selectedTab.classList.add('active');
    }

    // Highlight selected button
    event.target.closest('.tab-button').classList.add('active');
}

// ============ IMAGE UPLOAD HANDLING ============
const uploadArea = document.getElementById('uploadArea');
const imageInput = document.getElementById('imageInput');
const imagePreview = document.getElementById('imagePreview');
const analyzeSection = document.getElementById('analyzeSection');
const previewImg = document.getElementById('previewImg');

// Drag and drop functionality
if (uploadArea) {
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#4CAF50';
        uploadArea.style.backgroundColor = '#f0f8f0';
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.style.borderColor = '#ddd';
        uploadArea.style.backgroundColor = '#fafafa';
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.style.borderColor = '#ddd';
        uploadArea.style.backgroundColor = '#fafafa';

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            imageInput.files = files;
            previewImage();
        }
    });
}

// File input change event
if (imageInput) {
    imageInput.addEventListener('change', previewImage);
}

function previewImage() {
    const file = imageInput.files[0];

    if (!file) {
        resetImageUpload();
        return;
    }

    // Validate file type
    if (!file.type.startsWith('image/')) {
        showDiseasError('Please upload a valid image file');
        return;
    }

    // Validate file size (10MB max)
    if (file.size > 10 * 1024 * 1024) {
        showDiseasError('File size must be less than 10MB');
        return;
    }

    // Show preview
    const reader = new FileReader();
    reader.onload = (e) => {
        previewImg.src = e.target.result;
        uploadArea.style.display = 'none';
        imagePreview.style.display = 'block';
        analyzeSection.style.display = 'block';
    };
    reader.readAsDataURL(file);
}

function resetImageUpload() {
    imageInput.value = '';
    imagePreview.style.display = 'none';
    analyzeSection.style.display = 'none';
    uploadArea.style.display = 'block';
    document.getElementById('diseaseResults').style.display = 'none';
    document.getElementById('diseaseLoading').style.display = 'none';
    document.getElementById('diseaseError').style.display = 'none';
}

// ============ DISEASE DETECTION ============
async function analyzeDiseaseImage() {
    const file = imageInput.files[0];

    if (!file) {
        showDiseasError('Please select an image first');
        return;
    }

    // Show loading spinner
    document.getElementById('diseaseLoading').style.display = 'flex';
    document.getElementById('diseaseResults').style.display = 'none';
    document.getElementById('diseaseError').style.display = 'none';

    try {
        // Create FormData for file upload
        const formData = new FormData();
        formData.append('file', file);

        // Send request to backend
        const response = await fetch('/disease-detection-file', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.detail || 'Disease detection failed');
        }

        const result = await response.json();
        displayDiseaseResults(result);

    } catch (error) {
        showDiseasError(`Error: ${error.message}`);
        console.error('Disease detection error:', error);
    } finally {
        document.getElementById('diseaseLoading').style.display = 'none';
    }
}

function displayDiseaseResults(result) {
    // Hide error and show results
    document.getElementById('diseaseError').style.display = 'none';
    document.getElementById('diseaseResults').style.display = 'block';

    // Update timestamp
    const timestamp = new Date().toLocaleTimeString();
    document.getElementById('analysisTimestamp').textContent = `Analysis at ${timestamp}`;

    // Handle invalid images
    if (result.disease_type === 'invalid_image') {
        document.getElementById('diseaseDetected').textContent = '❌ Not a plant';
        document.getElementById('diseaseName').textContent = 'N/A';
        document.getElementById('diseaseType').textContent = 'Invalid Image';
        document.getElementById('diseaseSeverity').textContent = 'N/A';
        document.getElementById('diseaseConfidence').textContent = '0%';
        document.getElementById('symptomsList').innerHTML = '<li>This image does not contain a plant leaf. Please upload a clear leaf image.</li>';
        document.getElementById('causesList').innerHTML = '<li>Not applicable</li>';
        document.getElementById('treatmentList').innerHTML = '<p>Please upload a valid plant leaf image for analysis.</p>';
        return;
    }

    // Update disease information
    document.getElementById('diseaseDetected').textContent = result.disease_detected ? '✅ Yes' : '✓ Healthy';
    document.getElementById('diseaseName').textContent = result.disease_name || 'No disease detected';
    document.getElementById('diseaseType').textContent = result.disease_type || 'N/A';
    document.getElementById('diseaseSeverity').textContent = result.severity || 'None';
    document.getElementById('diseaseConfidence').textContent = `${Math.round(result.confidence || 0)}%`;

    // Update symptoms list
    const symptomsList = document.getElementById('symptomsList');
    symptomsList.innerHTML = '';
    if (result.symptoms && result.symptoms.length > 0) {
        result.symptoms.forEach(symptom => {
            const li = document.createElement('li');
            li.textContent = symptom;
            symptomsList.appendChild(li);
        });
    } else {
        symptomsList.innerHTML = '<li>No symptoms observed</li>';
    }

    // Update causes list
    const causesList = document.getElementById('causesList');
    causesList.innerHTML = '';
    if (result.possible_causes && result.possible_causes.length > 0) {
        result.possible_causes.forEach(cause => {
            const li = document.createElement('li');
            li.textContent = cause;
            causesList.appendChild(li);
        });
    } else {
        causesList.innerHTML = '<li>No specific causes identified</li>';
    }

    // Update treatment list
    const treatmentList = document.getElementById('treatmentList');
    treatmentList.innerHTML = '';
    if (result.treatment && result.treatment.length > 0) {
        result.treatment.forEach((treatment, index) => {
            const treatmentDiv = document.createElement('div');
            treatmentDiv.className = 'treatment-item';
            treatmentDiv.innerHTML = `<strong>${index + 1}. </strong>${treatment}`;
            treatmentList.appendChild(treatmentDiv);
        });
    } else {
        treatmentList.innerHTML = '<p>No specific treatment needed</p>';
    }

    // Scroll to results
    document.getElementById('diseaseResults').scrollIntoView({ behavior: 'smooth' });
}

function showDiseasError(message) {
    document.getElementById('diseaseError').textContent = message;
    document.getElementById('diseaseError').style.display = 'block';
    document.getElementById('diseaseResults').style.display = 'none';
}

// ============ CROP RECOMMENDATION ============
async function predictCrop(event) {
    event.preventDefault();

    // Collect form data
    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData);

    // Convert string values to numbers
    const payload = {
        N: parseFloat(data.N),
        K: parseFloat(data.K),
        P: parseFloat(data.P),
        temperature: parseFloat(data.temperature),
        humidity: parseFloat(data.humidity),
        ph: parseFloat(data.ph),
        rainfall: parseFloat(data.rainfall)
    };

    // Validate inputs
    for (const [key, value] of Object.entries(payload)) {
        if (isNaN(value)) {
            showCropError(`Invalid value for ${key}`);
            return;
        }
    }

    // Show loading spinner
    document.getElementById('cropLoading').style.display = 'flex';
    document.getElementById('cropResults').style.display = 'none';
    document.getElementById('cropError').style.display = 'none';

    try {
        // Send request to backend
        const response = await fetch('/predict', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Crop prediction failed');
        }

        const result = await response.json();
        displayCropResults(result, payload);

    } catch (error) {
        showCropError(`Error: ${error.message}`);
        console.error('Crop prediction error:', error);
    } finally {
        document.getElementById('cropLoading').style.display = 'none';
    }
}

function displayCropResults(result, inputs) {
    // Hide error and show results
    document.getElementById('cropError').style.display = 'none';
    document.getElementById('cropResults').style.display = 'block';

    // Update crop name
    const cropName = result.crop || 'Unknown Crop';
    document.getElementById('recommendedCrop').textContent = cropName;
    document.getElementById('cropDescription').textContent = 
        `${cropName} is well-suited for your soil and climate conditions.`;

    // Update parameters
    document.getElementById('paramTemp').textContent = `${inputs.temperature}°C`;
    document.getElementById('paramHumidity').textContent = `${inputs.humidity}%`;
    document.getElementById('paramPh').textContent = `${inputs.ph}`;
    document.getElementById('paramRainfall').textContent = `${inputs.rainfall}mm`;

    // Scroll to results
    document.getElementById('cropResults').scrollIntoView({ behavior: 'smooth' });
}

function showCropError(message) {
    document.getElementById('cropError').textContent = message;
    document.getElementById('cropError').style.display = 'block';
    document.getElementById('cropResults').style.display = 'none';
}

function resetCropForm() {
    document.getElementById('cropForm').reset();
    document.getElementById('cropResults').style.display = 'none';
    document.getElementById('cropLoading').style.display = 'none';
    document.getElementById('cropError').style.display = 'none';
}

// ============ PAGE INITIALIZATION ============
document.addEventListener('DOMContentLoaded', () => {
    console.log('Smart Agriculture & Leaf Disease Detection System loaded');
    // Set the disease tab as active by default
    const diseaseTab = document.querySelector('[data-tab="disease"]');
    if (diseaseTab) {
        diseaseTab.classList.add('active');
    }
});
