# 🌿 AgriLeaf Pro — Smart Agriculture & Leaf Disease Detection

<div align="center">

![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=for-the-badge&logo=python)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100%2B-009688?style=for-the-badge&logo=fastapi)
![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-Active-brightgreen?style=for-the-badge)

**AI-powered leaf disease detection and intelligent crop recommendation system for modern farming.**

[Features](#-features) • [Demo](#-demo) • [Installation](#-installation) • [API Reference](#-api-reference) • [Configuration](#-configuration) • [Contributing](#-contributing)

</div>

---

## 📋 Overview

AgriLeaf Pro is a full-stack smart agriculture platform that leverages AI and machine learning to help farmers detect plant diseases from leaf images and receive data-driven crop recommendations based on soil and climate conditions. It delivers instant diagnoses, treatment guides, and professional PDF reports — directly to the farmer's inbox.

---

## ✨ Features

### 🦠 Leaf Disease Detection
- Upload a leaf image (JPG, PNG, WebP) via drag-and-drop or file picker
- AI-powered analysis returns disease name, severity level, and confidence score
- Detailed breakdown of symptoms, possible causes, and step-by-step treatment recommendations
- PDF report generation with the uploaded leaf image embedded

### 🌾 Crop Recommendation
- Input soil nutrients (Nitrogen, Phosphorus, Potassium), climate data (temperature, humidity, rainfall), and soil pH
- Machine learning model predicts the optimal crop for your farm conditions
- Includes cultivation recommendations and best farming practices

### 📧 Email Report Delivery
- Send professional HTML-styled emails with PDF attachments
- Disease detection reports include visual reference and full treatment guide
- Crop recommendation reports include soil conditions and farming guidelines

### 📄 PDF Report Generation
- Clean, professionally formatted reports for both disease detection and crop recommendations
- Includes embedded leaf image, analysis summary, and actionable recommendations

---

## 🖥️ Demo

```
Disease Detection
─────────────────────────────────────────
Disease:     Tomato Early Blight
Confidence:  92%
Severity:    High
Type:        Fungal

Crop Recommendation
─────────────────────────────────────────
Recommended Crop:  Rice
Temperature:       28.5°C
Humidity:          75%
Rainfall:          1200 mm
Soil pH:           6.8
```

---

## 🏗️ Project Structure

```
agrileaf-pro/
├── main.py                     # FastAPI application & all routes
├── utils.py                    # Image processing & AI inference utilities
├── smart-agriculture.joblib    # Pre-trained crop prediction model
├── templates/
│   └── index.html              # Main frontend UI
├── static/
│   ├── styles.css              # Application styles
│   └── script.js               # Frontend JavaScript
├── .env                        # Environment variables (not committed)
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation

### Prerequisites

- Python 3.9 or higher
- pip

### 1. Clone the Repository

```bash
git clone https://github.com/your-username/agrileaf-pro.git
cd agrileaf-pro
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
source venv/bin/activate       # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```env
SMTP_HOST=smtp.gmail.com
SMTP_PORT=465
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
EMAIL_FROM=your-email@gmail.com
SMTP_USE_TLS=true
```

> **Note:** For Gmail, use an [App Password](https://support.google.com/accounts/answer/185833) instead of your account password.

### 5. Run the Application

```bash
uvicorn main:app --host 0.0.0.0 --port 8001 --reload
```

Visit `http://localhost:8001` in your browser.

---

## 📡 API Reference

### Base URL
```
http://localhost:8001
```

### Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/` | Serve the main UI |
| `GET` | `/health` | Health check |
| `GET` | `/api/info` | API information |
| `POST` | `/disease-detection-file` | Detect leaf disease from image upload |
| `POST` | `/send-disease-report` | Email disease report as PDF |
| `POST` | `/predict` | Get crop recommendation |
| `POST` | `/send-crop-recommendation` | Email crop recommendation as PDF |
| `POST` | `/test-email` | Test SMTP configuration |
| `POST` | `/test-disease-report` | Send test disease report email |
| `POST` | `/test-crop-recommendation` | Send test crop recommendation email |

---

### `POST /disease-detection-file`

Upload a leaf image for disease analysis.

**Request:** `multipart/form-data`

```bash
curl -X POST http://localhost:8001/disease-detection-file \
  -F "file=@leaf_image.jpg"
```

**Response:**
```json
{
  "disease_detected": true,
  "disease_name": "Tomato Early Blight",
  "disease_type": "Fungal",
  "severity": "High",
  "confidence": 92,
  "symptoms": ["Brown circular spots...", "Yellowing of leaves..."],
  "possible_causes": ["High humidity...", "Overhead watering..."],
  "treatment": ["Remove infected leaves...", "Apply fungicide..."]
}
```

---

### `POST /predict`

Get crop recommendation based on soil and climate data.

**Request:** `application/json`

```json
{
  "N": 85.5,
  "P": 40.2,
  "K": 45.8,
  "temperature": 28.5,
  "humidity": 75.0,
  "ph": 6.8,
  "rainfall": 1200.0
}
```

**Response:**
```json
{
  "crop": "Rice",
  "success": true
}
```

---

### `POST /send-disease-report`

Email a disease report as a PDF attachment.

**Request:** `application/json`

```json
{
  "email": "farmer@example.com",
  "description": "Field plot A, sector 3",
  "result": { /* disease detection response object */ },
  "image_base64": "base64-encoded-image-string"
}
```

---

### `POST /send-crop-recommendation`

Email a crop recommendation report as a PDF.

**Request:** `application/json`

```json
{
  "email": "farmer@example.com",
  "crop_name": "Rice",
  "soil_conditions": {
    "N": 85.5, "P": 40.2, "K": 45.8,
    "temperature": 28.5, "humidity": 75.0,
    "rainfall": 1200.0, "ph": 6.8
  }
}
```

---

## 🔐 Configuration

| Variable | Description | Example |
|----------|-------------|---------|
| `SMTP_HOST` | SMTP server host | `smtp.gmail.com` |
| `SMTP_PORT` | SMTP server port | `465` (SSL) or `587` (TLS) |
| `SMTP_USER` | SMTP login username | `you@gmail.com` |
| `SMTP_PASSWORD` | SMTP login password or app password | `xxxx xxxx xxxx xxxx` |
| `EMAIL_FROM` | Sender email address | `you@gmail.com` |
| `SMTP_USE_TLS` | Enable STARTTLS (for port 587) | `true` |

---

## 📦 Requirements

```
fastapi
uvicorn
numpy
joblib
python-dotenv
fpdf
python-multipart
```

Install all at once:

```bash
pip install fastapi uvicorn numpy joblib python-dotenv fpdf python-multipart
```

---

## 🧪 Testing

### Test Email Configuration
```bash
curl -X POST http://localhost:8001/test-email \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com"}'
```

### Health Check
```bash
curl http://localhost:8001/health
```

Expected response:
```json
{
  "status": "healthy",
  "disease_detection": "ready",
  "crop_prediction": "ready"
}
```

---

## 📊 ML Model

The crop recommendation engine uses a pre-trained scikit-learn model (`smart-agriculture.joblib`) trained on agricultural datasets. It accepts 7 input features:

| Feature | Unit | Description |
|---------|------|-------------|
| `N` | mg/kg | Nitrogen content in soil |
| `P` | mg/kg | Phosphorus content in soil |
| `K` | mg/kg | Potassium content in soil |
| `temperature` | °C | Average temperature |
| `humidity` | % | Relative humidity |
| `ph` | 0–14 | Soil pH level |
| `rainfall` | mm | Annual rainfall |

---

## 🤝 Contributing

Contributions are welcome and appreciated!

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature-name`
3. Commit your changes: `git commit -m 'Add some feature'`
4. Push to the branch: `git push origin feature/your-feature-name`
5. Open a Pull Request

Please make sure your code follows the existing style and includes relevant comments.

---

## 📜 License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

---

## ⭐ Support

If you find this project useful, please consider giving it a ⭐ on GitHub — it helps others discover the project!

---

## 👨‍💻 Author

Built with ❤️ by the **AgriLeaf Pro Team**

> *Empowering farmers with AI-driven agricultural intelligence.*
