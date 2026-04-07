from fastapi import FastAPI, Request, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
import logging
import os
import json
import numpy as np
import joblib
from pathlib import Path
from utils import convert_image_to_base64_and_test

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Smart Agriculture & Leaf Disease Detection", version="2.0.0")

# Load static files
BASE_DIR = Path(__file__).resolve().parent

# Mount static files
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Load the pre-trained crop prediction model
SMART_AGRICULTURE_MODEL_PATH = Path(__file__).resolve().parent / "smart-agriculture.joblib"

try:
    if SMART_AGRICULTURE_MODEL_PATH.exists():
        crop_model = joblib.load(str(SMART_AGRICULTURE_MODEL_PATH))
        logger.info("Crop prediction model loaded successfully")
    else:
        logger.warning(f"Crop model not found at {SMART_AGRICULTURE_MODEL_PATH}, crop prediction may fail")
        crop_model = None
except Exception as e:
    logger.error(f"Failed to load crop model: {str(e)}")
    crop_model = None


# ============ ROUTES ============

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main HTML page"""
    html_path = BASE_DIR / "templates" / "index.html"
    if html_path.exists():
        with open(html_path, 'r') as f:
            html_content = f.read()
        return html_content
    else:
        return "<h1>Application UI not found</h1>"


@app.post('/disease-detection-file')
async def disease_detection_file(file: UploadFile = File(...)):
    """
    Endpoint to detect diseases in leaf images using direct image file upload.
    Accepts multipart/form-data with an image file.
    """
    try:
        logger.info("Received image file for disease detection")
        
        # Read uploaded file into memory
        contents = await file.read()
        
        # Process file directly from memory
        result = convert_image_to_base64_and_test(contents)
        
        if result is None:
            raise HTTPException(status_code=500, detail="Failed to process image file")
        logger.info("Disease detection from file completed successfully")
        return JSONResponse(content=result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in disease detection (file): {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.post('/predict')
async def predict_crop(request: Request):
    """
    Endpoint to predict the best crop based on soil nutrients and climate data.
    Expects JSON payload with features: N, K, P, temperature, humidity, ph, rainfall
    """
    try:
        if crop_model is None:
            return JSONResponse(
                status_code=503,
                content={'error': 'Crop prediction model is not available. Please ensure the Smart Agriculture model is properly configured.'}
            )
        
        # Extract features from POST request
        data = await request.json()
        logger.info(f"Received crop prediction request with data: {data}")
        
        # Extract and validate features
        required_features = ['N', 'K', 'P', 'temperature', 'humidity', 'ph', 'rainfall']
        
        for feature in required_features:
            if feature not in data:
                return JSONResponse(
                    status_code=400,
                    content={'error': f'Missing required field: {feature}'}
                )
        
        features = [
            float(data['N']),
            float(data['K']),
            float(data['P']),
            float(data['temperature']),
            float(data['humidity']),
            float(data['ph']),
            float(data['rainfall'])
        ]
        
        # Convert features to numpy array and reshape for prediction
        features_array = np.array(features).reshape(1, -1)
        
        # Make prediction
        prediction = crop_model.predict(features_array)[0]
        
        logger.info(f"Crop prediction completed: {prediction}")
        
        return JSONResponse(content={
            'crop': prediction,
            'success': True
        })
    except ValueError as e:
        logger.error(f"Invalid feature values: {str(e)}")
        return JSONResponse(
            status_code=400,
            content={'error': f'Invalid feature values: {str(e)}'}
        )
    except Exception as e:
        logger.error(f"Error in crop prediction: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={'error': f'Internal server error: {str(e)}'}
        )


@app.get("/api/info")
async def api_info():
    """API information and available endpoints"""
    return {
        "message": "Smart Agriculture & Leaf Disease Detection API",
        "version": "2.0.0",
        "features": {
            "leaf_disease_detection": "Upload leaf images to detect diseases",
            "crop_recommendation": "Get crop recommendations based on soil and climate data"
        },
        "endpoints": {
            "home": "GET /",
            "disease_detection": "POST /disease-detection-file (multipart/form-data with 'file')",
            "crop_prediction": "POST /predict (JSON with N, K, P, temperature, humidity, ph, rainfall)"
        }
    }


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "disease_detection": "ready",
        "crop_prediction": "ready" if crop_model is not None else "unavailable"
    }


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001, reload=True)

app = FastAPI(title="Smart Agriculture & Leaf Disease Detection", version="2.0.0")

# Load static files
BASE_DIR = Path(__file__).resolve().parent

# Mount static files
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

# Load the pre-trained crop prediction model
SMART_AGRICULTURE_MODEL_PATH = Path(__file__).resolve().parent / "smart-agriculture.joblib"

try:
    if SMART_AGRICULTURE_MODEL_PATH.exists():
        crop_model = joblib.load(str(SMART_AGRICULTURE_MODEL_PATH))
        logger.info("Crop prediction model loaded successfully")
    else:
        logger.warning(f"Crop model not found at {SMART_AGRICULTURE_MODEL_PATH}, crop prediction may fail")
        crop_model = None
except Exception as e:
    logger.error(f"Failed to load crop model: {str(e)}")
    crop_model = None


# ============ ROUTES ============

@app.get("/", response_class=HTMLResponse)
async def root():
    """Serve the main HTML page"""
    html_path = BASE_DIR / "templates" / "index.html"
    if html_path.exists():
        with open(html_path, 'r') as f:
            html_content = f.read()
        return html_content
    else:
        return "<h1>Application UI not found</h1>"


@app.post('/disease-detection-file')
async def disease_detection_file(file: UploadFile = File(...)):
    """
    Endpoint to detect diseases in leaf images using direct image file upload.
    Accepts multipart/form-data with an image file.
    """
    try:
        logger.info("Received image file for disease detection")
        
        # Read uploaded file into memory
        contents = await file.read()
        
        # Process file directly from memory
        result = convert_image_to_base64_and_test(contents)
        
        if result is None:
            raise HTTPException(status_code=500, detail="Failed to process image file")
        logger.info("Disease detection from file completed successfully")
        return JSONResponse(content=result)
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in disease detection (file): {str(e)}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


@app.post('/predict')
async def predict_crop(request: Request):
    """
    Endpoint to predict the best crop based on soil nutrients and climate data.
    Expects JSON payload with features: N, K, P, temperature, humidity, ph, rainfall
    """
    try:
        if crop_model is None:
            return JSONResponse(
                status_code=503,
                content={'error': 'Crop prediction model is not available. Please ensure the Smart Agriculture model is properly configured.'}
            )
        
        # Extract features from POST request
        data = await request.json()
        logger.info(f"Received crop prediction request with data: {data}")
        
        # Extract and validate features
        required_features = ['N', 'K', 'P', 'temperature', 'humidity', 'ph', 'rainfall']
        
        for feature in required_features:
            if feature not in data:
                return JSONResponse(
                    status_code=400,
                    content={'error': f'Missing required field: {feature}'}
                )
        
        features = [
            float(data['N']),
            float(data['K']),
            float(data['P']),
            float(data['temperature']),
            float(data['humidity']),
            float(data['ph']),
            float(data['rainfall'])
        ]
        
        # Convert features to numpy array and reshape for prediction
        features_array = np.array(features).reshape(1, -1)
        
        # Make prediction
        prediction = crop_model.predict(features_array)[0]
        
        logger.info(f"Crop prediction completed: {prediction}")
        
        return JSONResponse(content={
            'crop': prediction,
            'success': True
        })
    except ValueError as e:
        logger.error(f"Invalid feature values: {str(e)}")
        return JSONResponse(
            status_code=400,
            content={'error': f'Invalid feature values: {str(e)}'}
        )
    except Exception as e:
        logger.error(f"Error in crop prediction: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={'error': f'Internal server error: {str(e)}'}
        )


@app.get("/api/info")
async def api_info():
    """API information and available endpoints"""
    return {
        "message": "Smart Agriculture & Leaf Disease Detection API",
        "version": "2.0.0",
        "features": {
            "leaf_disease_detection": "Upload leaf images to detect diseases",
            "crop_recommendation": "Get crop recommendations based on soil and climate data"
        },
        "endpoints": {
            "home": "GET /",
            "disease_detection": "POST /disease-detection-file (multipart/form-data with 'file')",
            "crop_prediction": "POST /predict (JSON with N, K, P, temperature, humidity, ph, rainfall)"
        }
    }


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "disease_detection": "ready",
        "crop_prediction": "ready" if crop_model is not None else "unavailable"
    }


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001, reload=True)
