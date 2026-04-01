# 🌿 Smart Agriculture & Leaf Disease Detection - Complete System

**Status**: ✅ Production Ready  
**Version**: 2.0.0 (Fully Integrated)  
**Last Updated**: April 2024

---

## 📋 Quick Summary

This is a **unified, professional AI-powered application** that combines:
- **🍃 Leaf Disease Detection** - Upload leaf images for instant AI analysis
- **🌾 Crop Recommendation** - Get crop suggestions based on soil/climate data

Everything is in one application with a modern, responsive web interface.

---

## 🚀 Quick Start (Choose Your System)

### **Option 1: Linux/macOS (Recommended)**

```bash
cd "leaf-diseases-detect-main"
chmod +x run.sh
./run.sh
```

Then open: **http://localhost:8001**

### **Option 2: Windows**

Double-click: **run.bat**

Or manually:
```batch
cd "leaf-diseases-detect-main"
venv\Scripts\activate
uvicorn app_unified:app --reload --host 0.0.0.0 --port 8001
```

Then open: **http://localhost:8001**

### **Option 3: Manual Terminal**

```bash
cd "leaf-diseases-detect-main"
source venv/bin/activate  # Linux/macOS
# or: venv\Scripts\activate  # Windows

uvicorn app_unified:app --reload --host 0.0.0.0 --port 8001
```

Then open: **http://localhost:8001**

---

## 🎯 What You Get

### **Leaf Disease Detection** 🍃
✅ Drag-drop image upload  
✅ AI-powered disease analysis  
✅ Severity level assessment  
✅ Confidence scoring (0-100%)  
✅ Symptom identification  
✅ Treatment recommendations  
⏱️ Response time: 2-4 seconds

### **Crop Recommendation** 🌾
✅ Simple form input  
✅ Soil nutrient analysis (N, K, P)  
✅ Climate optimization  
✅ Instant crop prediction  
⏱️ Response time: <1 second

---

## 📁 Project Structure

```
leaf-diseases-detect-main/
├── app_unified.py              ← MAIN APPLICATION (FastAPI)
├── run.sh                       ← Linux/macOS startup script
├── run.bat                      ← Windows startup script
├── templates/
│   └── index.html              ← Web interface
├── static/
│   ├── styles.css              ← Professional styling
│   └── script.js               ← Interactive features
├── Leaf Disease/
│   ├── main.py                 ← Disease detection engine
│   └── config.py               ← AI configuration
├── .env                        ← API key configuration
├── requirements.txt            ← Dependencies
├── utils.py                    ← Helper functions
└── README.md                   ← This file
```

---

## ⚙️ System Requirements

- **Python**: 3.8 or higher
- **RAM**: 4GB minimum
- **OS**: Windows, macOS, or Linux
- **Browser**: Modern browser (Chrome, Firefox, Safari, Edge)
- **Internet**: Required for Groq AI API

---

## 🔑 Enable Leaf Disease Detection (Important!)

Disease detection requires a **free Groq API key**:

### Step 1: Get API Key
1. Visit: https://console.groq.com/keys
2. Sign up (free account)
3. Generate API key

### Step 2: Configure
Edit `.env` file:
```env
GROQ_API_KEY=your_api_key_here
```

Replace `your_api_key_here` with your actual key

### Step 3: Restart
Stop the server (CTRL+C) and restart it

### Step 4: Test
Upload a leaf image → Should get instant analysis!

---

## 🎨 Web Interface

The application features:
- **Modern Design**: Professional gradient UI
- **Responsive Layout**: Works on desktop and mobile
- **Tabbed Interface**: Easy navigation between features
- **Real-time Feedback**: Loading indicators and status messages
- **Professional Colors**: Green/blue theme for agriculture focus

---

## 📡 API Endpoints

All endpoints are documented in the app at: **http://localhost:8001/docs**

### Leaf Disease Detection
```bash
curl -X POST "http://localhost:8001/disease-detection-file" \
  -F "file=@leaf_image.jpg"
```

### Crop Recommendation
```bash
curl -X POST "http://localhost:8001/predict" \
  -H "Content-Type: application/json" \
  -d '{
    "N": 90, "K": 42, "P": 43,
    "temperature": 25.5, "humidity": 80.3,
    "ph": 6.5, "rainfall": 200.5
  }'
```

### Health Check
```bash
curl http://localhost:8001/health
```

---

## 🧪 Testing

### Run Test Suite
```bash
python test_integrated.py
```

### Manual Testing
1. Open http://localhost:8001 in browser
2. Test disease detection: Upload a leaf image
3. Test crop recommendation: Enter sample values
4. View API docs: http://localhost:8001/docs

---

## 🐛 Troubleshooting

| Issue | Solution |
|-------|----------|
| **Port 8001 in use** | `lsof -i :8001` then `kill -9 <PID>` or use different port |
| **Module not found** | Run `pip install -r requirements.txt` |
| **API key error** | Check `.env` file has correct `GROQ_API_KEY` |
| **Slow first request** | Normal - models cache after first use |
| **Disease detection fails** | Ensure API key is set in `.env` |
| **Crop prediction unavailable** | Optional feature, disease detection still works |

---

## 📖 Documentation Files

| File | Purpose |
|------|---------|
| **README.md** | This file - Start here! |
| **app_unified.py** | Main application code |
| **SETUP_API_KEY.md** | Detailed API key setup |
| **QUICK_START.md** | Quick reference guide |
| **README_INTEGRATION.md** | Complete technical documentation |
| **FILE_INDEX.md** | Navigation guide for all files |

---

## 🔒 Security Notes

- ⚠️ **`.env` file** contains your API key - keep it secret!
- ⚠️ **Never commit `.env`** to version control
- ✅ Add to `.gitignore`: `.env`
- ✅ Use environment variables in production
- ✅ Rotate API keys periodically

---

## 📊 Features Status

| Feature | Status | Needs |
|---------|--------|-------|
| Web Interface | ✅ Ready | None |
| Leaf Disease Detection | ✅ Ready | Groq API key |
| Crop Recommendation | ✅ Ready | ML model file (optional) |
| API Docs | ✅ Ready | None |
| Test Suite | ✅ Ready | None |

---

## 🌐 Network Access

### Local Only
Default access: **http://localhost:8001**

### Network Access (Same WiFi)
Replace `localhost` with your machine IP:
**http://192.168.x.x:8001**

Or run with:
```bash
uvicorn app_unified:app --host 0.0.0.0 --port 8001
```

---

## 💡 Usage Examples

### Example 1: Disease Detection
1. Open http://localhost:8001
2. Select "Leaf Disease Detection" tab
3. Upload a leaf image (JPG, PNG, WebP, BMP, TIFF)
4. Click "Analyze Image"
5. Get detailed analysis with treatment options

### Example 2: Crop Recommendation
1. Open http://localhost:8001
2. Select "Crop Recommendation" tab
3. Enter values:
   - N: 90, K: 42, P: 43
   - Temp: 25.5°C, Humidity: 80.3%
   - pH: 6.5, Rainfall: 200.5mm
4. Click "Get Crop Recommendation"
5. Receive crop suggestion optimized for your conditions

---

## 🚀 Deployment Options

### Local Development
```bash
./run.sh  # or run.bat on Windows
```

### Production (Gunicorn)
```bash
pip install gunicorn
gunicorn -w 4 app_unified:app --bind 0.0.0.0:8001
```

### Docker
See deployment guides in `README_INTEGRATION.md`

### Cloud (Heroku, AWS, Google Cloud)
See deployment guides in `README_INTEGRATION.md`

---

## 📞 Getting Help

1. **Quick answers**: Check `QUICK_START.md`
2. **API setup**: Read `SETUP_API_KEY.md`
3. **Technical details**: See `README_INTEGRATION.md`
4. **API testing**: Visit http://localhost:8001/docs
5. **File navigation**: Check `FILE_INDEX.md`

---

## ✅ Verification Checklist

After setup, verify:
- [ ] Server running on http://localhost:8001
- [ ] Web interface loads correctly
- [ ] API docs accessible at /docs
- [ ] Health check responds: `http://localhost:8001/health`
- [ ] Form inputs work in crop recommendation
- [ ] API key configured in `.env` (optional but recommended)
- [ ] Disease detection works (if API key set)

---

## 🎉 You're Ready!

### Next Steps:
1. **Start the app**: Use `./run.sh` or `run.bat`
2. **Open browser**: http://localhost:8001
3. **Get API key** (optional): https://console.groq.com/keys
4. **Configure**: Update `.env` with your key
5. **Use**: Upload images or enter crop data
6. **Explore**: Check `/docs` for API reference

---

## 📝 Key Features Summary

✨ **All-in-One Application**
- No switching between apps
- Single modern interface
- Both features integrated

🎨 **Professional UI**
- Modern responsive design
- Smooth animations
- Professional styling
- Mobile-friendly

📚 **Well-Documented**
- Multiple guides
- Step-by-step setup
- API documentation
- Code comments

🧪 **Production-Ready**
- Error handling
- Logging
- Test suite
- Health checks

---

## 📈 Performance

- **First disease analysis**: ~5-10 seconds (models load)
- **Subsequent analyses**: 2-4 seconds
- **Crop recommendation**: <1 second
- **API response**: Real-time

---

## 🎓 Technology Stack

- **Backend**: FastAPI (Python)
- **Frontend**: HTML5 + CSS3 + Vanilla JavaScript
- **AI Models**: Groq's Llama Vision + Scikit-learn
- **Server**: Uvicorn (ASGI)
- **Database**: None (stateless)

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🤝 Contributing

Pull requests welcome! To contribute:
1. Fork the repository
2. Create feature branch
3. Make changes
4. Submit pull request

---

**Ready to get started?**

### **Linux/macOS**: `./run.sh`
### **Windows**: `run.bat`
### **Browser**: http://localhost:8001

**Happy farming with AI! 🌾🍃**

---

**Questions?** Check the documentation files or visit http://localhost:8001/docs for API help.
