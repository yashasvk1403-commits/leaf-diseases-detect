/**
 * AgriLeaf Pro - Updated JavaScript
 * Enhanced UI + Existing Functionalities
 */

// ============ PAGE LOAD ANIMATION ============
document.addEventListener("DOMContentLoaded", () => {
    document.body.style.opacity = "0";
    setTimeout(() => {
        document.body.style.transition = "opacity 1s ease";
        document.body.style.opacity = "1";
    }, 100);

    console.log("AgriLeaf Pro Loaded 🚀");
});


// ============ TAB SWITCHING ============
function switchTab(tabName) {
    const tabPanels = document.querySelectorAll('.tab-panel');
    const tabButtons = document.querySelectorAll('.tab-nav-btn');

    tabPanels.forEach(panel => panel.classList.remove('active'));
    tabButtons.forEach(btn => btn.classList.remove('active'));

    document.getElementById(tabName).classList.add('active');
    document.querySelector(`[data-tab="${tabName}"]`).classList.add('active');
}


// ============ IMAGE UPLOAD ============
const uploadArea = document.getElementById('uploadArea');
const imageInput = document.getElementById('imageInput');
const imagePreview = document.getElementById('imagePreview');
const previewImg = document.getElementById('previewImg');
let lastDiseaseResult = null;

if (uploadArea) {
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('drag-over');
    });

    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('drag-over');
    });

    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('drag-over');

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            imageInput.files = files;
            previewImage();
        }
    });
}

if (imageInput) {
    imageInput.addEventListener('change', previewImage);
}


// ============ IMAGE PREVIEW ============
function previewImage() {
    const file = imageInput.files[0];

    if (!file) return;

    if (!file.type.startsWith('image/')) {
        showDiseaseError("Please upload a valid image");
        return;
    }

    if (file.size > 10 * 1024 * 1024) {
        showDiseaseError("Image must be under 10MB");
        return;
    }

    const reader = new FileReader();
    reader.onload = (e) => {
        previewImg.src = e.target.result;
        uploadArea.style.display = 'none';
        imagePreview.style.display = 'flex';
    };
    reader.readAsDataURL(file);
}

function resetImageUpload() {
    imageInput.value = "";
    imagePreview.style.display = "none";
    uploadArea.style.display = "block";

    hideAllDiseaseStates();
}


// ============ DISEASE DETECTION ============
async function analyzeDiseaseImage() {
    const file = imageInput.files[0];

    if (!file) {
        showDiseaseError("Please upload an image first");
        return;
    }

    showDiseaseLoading();

    try {
        const formData = new FormData();
        formData.append("file", file);

        const response = await fetch("/disease-detection-file", {
            method: "POST",
            body: formData
        });

        if (!response.ok) {
            throw new Error("Server error");
        }

        const result = await response.json();
        displayDiseaseResults(result);

    } catch (error) {
        showDiseaseError(error.message);
    } finally {
        hideDiseaseLoading();
    }
}


// ============ DISPLAY RESULTS ============
function displayDiseaseResults(result) {
    hideAllDiseaseStates();

    document.getElementById("diseaseResults").style.display = "block";

    document.getElementById("analysisTimestamp").innerText =
        "Analyzed at " + new Date().toLocaleTimeString();

    document.getElementById("diseaseDetected").innerText =
        result.disease_detected ? "✅ Yes" : "Healthy";

    document.getElementById("diseaseName").innerText =
        result.disease_name || "None";

    lastDiseaseResult = result;
    clearReportStatus();

    document.getElementById("diseaseSeverity").innerText =
        result.severity || "Low";

    document.getElementById("diseaseConfidence").innerText =
        Math.round(result.confidence || 0) + "%";

    updateList("symptomsList", result.symptoms);
    updateList("causesList", result.possible_causes);
    updateTreatments(result.treatment);
}

function updateList(id, data) {
    const el = document.getElementById(id);
    el.innerHTML = "";

    if (data && data.length > 0) {
        data.forEach(item => {
            const li = document.createElement("li");
            li.innerText = item;
            el.appendChild(li);
        });
    } else {
        el.innerHTML = "<li>No data available</li>";
    }
}

function updateTreatments(data) {
    const el = document.getElementById("treatmentList");
    el.innerHTML = "";

    if (data && data.length > 0) {
        data.forEach((t, i) => {
            const div = document.createElement("div");
            div.innerHTML = `<strong>${i + 1}.</strong> ${t}`;
            el.appendChild(div);
        });
    } else {
        el.innerHTML = "<div>No treatment needed</div>";
    }
}


async function sendReportByEmail() {
    const emailInput = document.getElementById('reportEmail');
    const descriptionInput = document.getElementById('reportDescription');
    const email = emailInput.value.trim();
    const description = descriptionInput.value.trim();

    if (!lastDiseaseResult) {
        showReportStatus('Please analyze an image before sending a report.', 'error');
        return;
    }

    if (!email) {
        showReportStatus('Please enter a valid email address.', 'error');
        return;
    }

    showReportStatus('Sending report, please wait...', 'info');
    document.getElementById('sendReportBtn').disabled = true;

    try {
        const response = await fetch('/send-disease-report', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                email,
                description,
                result: lastDiseaseResult
            })
        });

        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Unable to send report.');
        }

        showReportStatus(data.message || 'Report sent successfully!', 'success');
    } catch (err) {
        showReportStatus(err.message || 'Failed to send report.', 'error');
    } finally {
        document.getElementById('sendReportBtn').disabled = false;
    }
}

function showReportStatus(message, type) {
    const statusEl = document.getElementById('reportStatus');
    statusEl.style.display = 'block';
    statusEl.innerText = message;
    statusEl.className = 'status-text ' + (type === 'success' ? 'success' : type === 'error' ? 'error' : 'info');
}

function clearReportStatus() {
    const statusEl = document.getElementById('reportStatus');
    statusEl.style.display = 'none';
    statusEl.innerText = '';
    statusEl.className = 'status-text';
}


// ============ STATES ============
function showDiseaseLoading() {
    document.getElementById("diseaseLoading").style.display = "flex";
}

function hideDiseaseLoading() {
    document.getElementById("diseaseLoading").style.display = "none";
}

function showDiseaseError(msg) {
    hideAllDiseaseStates();
    const el = document.getElementById("diseaseError");
    el.innerText = msg;
    el.style.display = "block";
}

function hideAllDiseaseStates() {
    document.getElementById("diseaseLoading").style.display = "none";
    document.getElementById("diseaseResults").style.display = "none";
    document.getElementById("diseaseError").style.display = "none";
}


// ============ CROP PREDICTION ============
async function predictCrop(event) {
    event.preventDefault();

    const formData = new FormData(event.target);
    const data = Object.fromEntries(formData);

    const payload = {
        N: parseFloat(data.N),
        P: parseFloat(data.P),
        K: parseFloat(data.K),
        temperature: parseFloat(data.temperature),
        humidity: parseFloat(data.humidity),
        ph: parseFloat(data.ph),
        rainfall: parseFloat(data.rainfall)
    };

    showCropLoading();

    try {
        const response = await fetch("/predict", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify(payload)
        });

        if (!response.ok) throw new Error("Prediction failed");

        const result = await response.json();
        displayCropResults(result, payload);

    } catch (err) {
        showCropError(err.message);
    } finally {
        hideCropLoading();
    }
}


// ============ DISPLAY CROP ============
function displayCropResults(result, inputs) {
    document.getElementById("cropResults").style.display = "block";

    document.getElementById("recommendedCrop").innerText = result.crop;
    document.getElementById("cropDescription").innerText =
        "Best suitable crop based on your conditions";

    document.getElementById("paramTemp").innerText = inputs.temperature + "°C";
    document.getElementById("paramHumidity").innerText = inputs.humidity + "%";
    document.getElementById("paramPh").innerText = inputs.ph;
    document.getElementById("paramRainfall").innerText = inputs.rainfall + " mm";
}


// ============ CROP STATES ============
function showCropLoading() {
    document.getElementById("cropLoading").style.display = "flex";
}

function hideCropLoading() {
    document.getElementById("cropLoading").style.display = "none";
}

function showCropError(msg) {
    const el = document.getElementById("cropError");
    el.innerText = msg;
    el.style.display = "block";
}

function resetCropForm() {
    document.getElementById("cropForm").reset();
    document.getElementById("cropResults").style.display = "none";
}