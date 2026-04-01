# Smart Agriculture & Leaf Disease Detection - Project Summary

## ✅ Project Status: READY TO USE

This is a unified agricultural AI application combining leaf disease detection and crop recommendation features.

---

## 📋 What Was Done

### ✓ Merged Two Projects Into One
- **Leaf Disease Detection** (AI image analysis using Groq's Llama Vision)
- **Crop Recommendation** (ML prediction based on soil/climate conditions)

### ✓ Built Modern Web Interface
- Professional HTML/CSS/JavaScript frontend
- Tabbed interface for both features
- Drag-and-drop image upload
- Real-time results display

### ✓ Created Unified FastAPI Backend
- Single `/app_unified.py` application
- RESTful API endpoints for both features
- Health checks and API documentation
- Proper error handling and logging

### ✓ Automated Startup Process
- `run.sh` for Linux/macOS (handles venv, dependencies, server start)
- `run.bat` for Windows (equivalent functionality)
- One-command app launch

### ✓ Cleaned Up Project
**Removed:**
- ❌ `main.py` (old Streamlit app)
- ❌ `test_api.py` (old test script)
- ❌ `.streamlit/` directory
- ❌ `vercel.json` (deployment config)
- ❌ Duplicate documentation files

**Kept:**
- ✅ `app_unified.py` - Main application (172 lines)
- ✅ `static/` - CSS and JavaScript assets
- ✅ `templates/` - HTML interface
- ✅ `Leaf Disease/` - Disease detection backend
- ✅ `utils.py` - Utility functions
- ✅ `requirements.txt` - All dependencies
- ✅ `run.sh` & `run.bat` - Startup scripts
- ✅ `START_HERE.md` - Comprehensive guide
- ✅ `test_integrated.py` - Test suite

---

## 🚀 How to Run

### Option 1: Automatic (Recommended)

#### Linux/macOS:
```bash
cd leaf-diseases-detect-main
./run.sh
```

#### Windows:
```bash
cd leaf-diseases-detect-main
run.bat
```

### Option 2: Manual
```bash
# Create virtual environment
python3 -m venv venv

# Activate it
source venv/bin/activate        # Linux/macOS
# or
venv\Scripts\activate           # Windows

# Install dependencies
pip install -r requirements.txt

# Run the server
python3 -m uvicorn app_unified:app --host 0.0.0.0 --port 8001 --reload
```

---

## 🌐 Access the App

Once running, open your browser to:
- **Web Interface**: `http://localhost:8001`
- **API Documentation**: `http://localhost:8001/docs`
- **Health Check**: `http://localhost:8001/health`

---

## 💡 Using the App

### Leaf Disease Detection
1. Click on "Leaf Disease Detection" tab
2. Drag & drop or select a leaf image
3. Click "Analyze Leaf"
4. View disease name, symptoms, causes, and treatment

### Crop Recommendation
1. Click on "Crop Recommendation" tab
2. Enter soil nutrients (N, K, P), temperature, humidity, pH, rainfall
3. Click "Get Recommendation"
4. View recommended crop

---

## 🔑 Optional: Enable Disease Detection Feature

To use AI-powered disease detection, get a free API key:

1. Visit [Groq Console](https://console.groq.com/keys)
2. Sign up and create an API key
3. Update `.env` file:
   ```
   GROQ_API_KEY=your_actual_api_key_here
   ```
4. Restart the server

---

## 📁 Project Structure

```
leaf-diseases-detect-main/
├── app_unified.py              # Main FastAPI application
├── utils.py                    # Utility functions
├── requirements.txt            # Python dependencies
├── run.sh                      # Linux/macOS startup
├── run.bat                     # Windows startup
├── START_HERE.md              # Detailed user guide
├── .env                       # API key configuration
├── Crop_recommendation.csv    # Training data for crops
│
├── Leaf Disease/
│   ├── config.py              # Disease detection config
│   └── main.py                # Disease detection logic
│
├── static/
│   ├── styles.css             # Application styling
│   └── script.js              # Frontend interactivity
│
├── templates/
│   └── index.html             # Web interface (350+ lines)
│
├── Media/                     # Sample images
│
└── venv/                      # Python virtual environment
```

---

## 🛠️ Technical Stack

- **Framework**: FastAPI (async Python web framework)
- **Server**: Uvicorn (ASGI server)
- **Frontend**: HTML5 + CSS3 + Vanilla JavaScript
- **AI**: Groq's Llama Vision API (vision model)
- **ML**: Scikit-learn (crop prediction model)
- **Image Processing**: OpenCV, Pillow

---

## 🧪 Testing

Run the test suite:
```bash
python3 test_integrated.py
```

Or test endpoints with curl:
```bash
# Health check
curl http://localhost:8001/health

# API info
curl http://localhost:8001/api/info

# Upload image for disease detection
curl -X POST -F "file=@image.jpg" http://localhost:8001/disease-detection-file

# Get crop recommendation
curl -X POST http://localhost:8001/predict \
  -H "Content-Type: application/json" \
  -d '{"N":100,"K":50,"P":30,"temperature":25,"humidity":60,"ph":7,"rainfall":200}'
```

---

## 📝 Next Steps

1. **Run the app**: Execute `./run.sh` (or `run.bat`)
2. **Explore interface**: Open `http://localhost:8001`
3. **Test features**: Try both disease detection and crop recommendation
4. **Add API key** (optional): For AI-powered disease detection, add Groq API key to `.env`

---

## ❓ Troubleshooting

- **Port already in use**: Kill existing process or change port in `app_unified.py`
- **Module not found**: Ensure virtual environment is activated
- **Disease detection not working**: Add Groq API key to `.env`
- **Image upload fails**: Ensure image is JPG/PNG and under 10MB

For more help, see [START_HERE.md](START_HERE.md)

---

## 📄 License

See [LICENSE](LICENSE) file for license information.

---

**Last Updated**: April 1, 2024  
**Status**: ✅ Production Ready  
**Python Version**: 3.8+
