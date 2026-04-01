#!/usr/bin/env python3
"""
Test suite for the integrated Smart Agriculture & Leaf Disease Detection System
Run this script to verify all components are working correctly
"""

import requests
import json
import time
from pathlib import Path

# Configuration
BASE_URL = "http://localhost:8000"
API_TIMEOUT = 30

class Colors:
    """ANSI color codes for terminal output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    END = '\033[0m'
    BOLD = '\033[1m'

def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}\n")

def print_success(text):
    print(f"{Colors.GREEN}✓ {text}{Colors.END}")

def print_error(text):
    print(f"{Colors.RED}✗ {text}{Colors.END}")

def print_info(text):
    print(f"{Colors.BLUE}ℹ {text}{Colors.END}")

def print_warning(text):
    print(f"{Colors.YELLOW}⚠ {text}{Colors.END}")

def test_server_connectivity():
    """Test if server is running and responding"""
    print_header("TEST 1: Server Connectivity")
    
    try:
        response = requests.get(f"{BASE_URL}/", timeout=5)
        if response.status_code == 200:
            print_success(f"Server is running on {BASE_URL}")
            return True
        else:
            print_error(f"Server returned status code {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error(f"Cannot connect to server at {BASE_URL}")
        print_info("Make sure the server is running: uvicorn app_unified:app --host 0.0.0.0 --port 8000")
        return False
    except Exception as e:
        print_error(f"Error: {str(e)}")
        return False

def test_health_endpoint():
    """Test the health check endpoint"""
    print_header("TEST 2: Health Check Endpoint")
    
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_success("Health endpoint responding")
            print(f"  Status: {data.get('status')}")
            print(f"  Disease Detection: {data.get('disease_detection')}")
            print(f"  Crop Prediction: {data.get('crop_prediction')}")
            
            if data.get('disease_detection') == 'ready':
                print_success("Disease detection module is ready")
            else:
                print_warning("Disease detection module not ready")
            
            if data.get('crop_prediction') == 'ready':
                print_success("Crop prediction module is ready")
            else:
                print_warning("Crop prediction module not available (model file missing)")
            
            return True
        else:
            print_error(f"Health endpoint returned status {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Failed to connect to health endpoint: {str(e)}")
        return False

def test_api_info():
    """Test the API info endpoint"""
    print_header("TEST 3: API Information Endpoint")
    
    try:
        response = requests.get(f"{BASE_URL}/api/info", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_success("API info endpoint responding")
            print(f"  Message: {data.get('message')}")
            print(f"  Version: {data.get('version')}")
            print(f"  Features: {len(data.get('features', {}))} available")
            print(f"  Endpoints: {len(data.get('endpoints', {}))} endpoints")
            return True
        else:
            print_error(f"API info endpoint returned status {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Failed to get API info: {str(e)}")
        return False

def test_crop_prediction():
    """Test the crop prediction endpoint"""
    print_header("TEST 4: Crop Recommendation Endpoint")
    
    test_data = {
        "N": 90,
        "K": 42,
        "P": 43,
        "temperature": 25.5,
        "humidity": 80.3,
        "ph": 6.5,
        "rainfall": 200.5
    }
    
    print_info("Sending crop prediction request...")
    print(f"  Nitrogen (N): {test_data['N']}")
    print(f"  Potassium (K): {test_data['K']}")
    print(f"  Phosphorus (P): {test_data['P']}")
    print(f"  Temperature: {test_data['temperature']}°C")
    print(f"  Humidity: {test_data['humidity']}%")
    print(f"  pH: {test_data['ph']}")
    print(f"  Rainfall: {test_data['rainfall']}mm")
    
    try:
        response = requests.post(
            f"{BASE_URL}/predict",
            json=test_data,
            timeout=API_TIMEOUT
        )
        
        if response.status_code == 200:
            data = response.json()
            if 'crop' in data:
                print_success(f"Crop prediction successful")
                print(f"  Recommended Crop: {Colors.BOLD}{data['crop']}{Colors.END}")
                return True
            elif 'error' in data:
                print_warning(f"Crop prediction unavailable: {data['error']}")
                return False
            else:
                print_error(f"Unexpected response format: {data}")
                return False
        elif response.status_code == 503:
            print_warning("Crop prediction model not available (expected if model file missing)")
            return False
        else:
            print_error(f"Crop endpoint returned status {response.status_code}")
            print_error(f"Response: {response.text}")
            return False
    except requests.exceptions.Timeout:
        print_error("Crop prediction request timed out")
        return False
    except Exception as e:
        print_error(f"Failed to test crop prediction: {str(e)}")
        return False

def test_disease_detection():
    """Test disease detection endpoint with a test image"""
    print_header("TEST 5: Disease Detection Endpoint")
    
    # Look for test images in the Media folder
    media_folder = Path("Media")
    if media_folder.exists():
        image_files = list(media_folder.glob("*.jpg")) + list(media_folder.glob("*.png"))
        if image_files:
            test_image = image_files[0]
            print_info(f"Using test image: {test_image}")
            
            try:
                with open(test_image, 'rb') as f:
                    files = {'file': f}
                    print_info("Sending disease detection request...")
                    
                    start_time = time.time()
                    response = requests.post(
                        f"{BASE_URL}/disease-detection-file",
                        files=files,
                        timeout=API_TIMEOUT
                    )
                    elapsed_time = time.time() - start_time
                    
                    if response.status_code == 200:
                        data = response.json()
                        print_success(f"Disease detection successful (took {elapsed_time:.2f}s)")
                        print(f"  Disease Detected: {data.get('disease_detected')}")
                        print(f"  Disease Name: {data.get('disease_name', 'N/A')}")
                        print(f"  Disease Type: {data.get('disease_type', 'N/A')}")
                        print(f"  Severity: {data.get('severity', 'N/A')}")
                        print(f"  Confidence: {data.get('confidence', 'N/A')}%")
                        
                        if data.get('symptoms'):
                            print(f"  Symptoms: {', '.join(data['symptoms'][:2])}...")
                        
                        return True
                    else:
                        print_error(f"Disease detection returned status {response.status_code}")
                        return False
            except Exception as e:
                print_error(f"Failed to test disease detection: {str(e)}")
                return False
        else:
            print_warning("No test images found in Media folder")
            print_info("To test disease detection, upload an image through the web interface")
            return None
    else:
        print_warning("Media folder not found")
        print_info("To test disease detection, upload an image through the web interface")
        return None

def test_endpoints_documentation():
    """Test that API documentation endpoints are available"""
    print_header("TEST 6: API Documentation Endpoints")
    
    doc_endpoints = {
        '/docs': 'Swagger UI',
        '/redoc': 'ReDoc'
    }
    
    all_available = True
    for endpoint, name in doc_endpoints.items():
        try:
            response = requests.get(f"{BASE_URL}{endpoint}", timeout=5)
            if response.status_code == 200:
                print_success(f"{name} available at {BASE_URL}{endpoint}")
            else:
                print_warning(f"{name} returned status {response.status_code}")
                all_available = False
        except Exception as e:
            print_error(f"Cannot access {name}: {str(e)}")
            all_available = False
    
    return all_available

def run_all_tests():
    """Run all tests and generate a summary"""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}Smart Agriculture & Leaf Disease Detection - Test Suite{Colors.END}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.END}\n")
    
    results = {
        'Server Connectivity': test_server_connectivity(),
        'Health Endpoint': test_health_endpoint(),
        'API Info': test_api_info(),
        'Crop Prediction': test_crop_prediction(),
        'Disease Detection': test_disease_detection(),
        'Documentation': test_endpoints_documentation()
    }
    
    # Summary
    print_header("TEST SUMMARY")
    
    passed = sum(1 for v in results.values() if v is True)
    failed = sum(1 for v in results.values() if v is False)
    skipped = sum(1 for v in results.values() if v is None)
    
    for test_name, result in results.items():
        if result is True:
            print_success(f"{test_name}")
        elif result is False:
            print_error(f"{test_name}")
        else:
            print_warning(f"{test_name} (skipped)")
    
    print(f"\n{Colors.BOLD}Results:{Colors.END}")
    print(f"  Passed: {Colors.GREEN}{passed}{Colors.END}")
    print(f"  Failed: {Colors.RED}{failed}{Colors.END}")
    print(f"  Skipped: {Colors.YELLOW}{skipped}{Colors.END}")
    
    if failed == 0 and passed > 0:
        print(f"\n{Colors.GREEN}{Colors.BOLD}✓ All tests passed! System is operational.{Colors.END}\n")
        return True
    elif failed > 0:
        print(f"\n{Colors.RED}{Colors.BOLD}✗ Some tests failed. Check the errors above.{Colors.END}\n")
        return False
    else:
        print(f"\n{Colors.YELLOW}{Colors.BOLD}⚠ Unable to perform tests. Check server status.{Colors.END}\n")
        return False

if __name__ == "__main__":
    try:
        success = run_all_tests()
        exit(0 if success else 1)
    except KeyboardInterrupt:
        print(f"\n{Colors.YELLOW}Tests interrupted by user{Colors.END}")
        exit(1)
