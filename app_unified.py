from fastapi import FastAPI, Request, HTTPException, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
import logging
import os
import json
import re
import smtplib
from io import BytesIO
from email.message import EmailMessage
from datetime import datetime
from pathlib import Path
import numpy as np
import joblib
from dotenv import load_dotenv
from fpdf import FPDF
from utils import convert_image_to_base64_and_test

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(title="Smart Agriculture & Leaf Disease Detection", version="2.0.0")

# Load static files
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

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

# Email configuration from environment variables
SMTP_HOST = os.getenv("SMTP_HOST")
SMTP_PORT = int(os.getenv("SMTP_PORT", "465")) if os.getenv("SMTP_PORT") else None
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASSWORD = os.getenv("SMTP_PASSWORD")
SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "true").lower() in ["true", "1", "yes"]
EMAIL_FROM = os.getenv("EMAIL_FROM") or SMTP_USER

# Validate email configuration
if not all([SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, EMAIL_FROM]):
    logger.warning("⚠️ Email service is not fully configured. Some fields are missing:")
    logger.warning(f"  SMTP_HOST: {'✓' if SMTP_HOST else '✗ Missing'}")
    logger.warning(f"  SMTP_PORT: {'✓' if SMTP_PORT else '✗ Missing'}")
    logger.warning(f"  SMTP_USER: {'✓' if SMTP_USER else '✗ Missing'}")
    logger.warning(f"  SMTP_PASSWORD: {'✓' if SMTP_PASSWORD else '✗ Missing'}")
    logger.warning(f"  EMAIL_FROM: {'✓' if EMAIL_FROM else '✗ Missing'}")
    logger.warning("Please configure these values in .env file")
else:
    logger.info("✓ Email service configured successfully")


def is_valid_email(email: str) -> bool:
    return bool(re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", (email or "")))


def create_pdf_report(report_data: dict, description: str = None, image_base64: str = None) -> bytes:
    """Create a professional PDF report with disease analysis and uploaded image"""
    from io import BytesIO
    import base64
    
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()
    
    # === HEADER SECTION ===
    # Header background color (light blue)
    pdf.set_fill_color(41, 128, 185)  # Professional blue
    pdf.rect(0, 0, 210, 25, 'F')
    
    # Title
    pdf.set_font("Arial", "B", 20)
    pdf.set_text_color(255, 255, 255)  # White text
    pdf.cell(0, 15, "AgriLeaf Pro - Leaf Disease Report", ln=True, align="C")
    
    # Reset text color
    pdf.set_text_color(0, 0, 0)
    pdf.ln(8)
    
    # === REPORT METADATA ===
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(230, 230, 230)  # Light gray background
    
    # Report date and time
    pdf.cell(95, 7, f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
             ln=False, fill=True, border=1)
    status_text = "ALERT" if report_data.get('disease_detected') else "HEALTHY"
    pdf.cell(95, 7, f"Status: {status_text}", 
             ln=True, fill=True, border=1, align="R")
    
    pdf.ln(5)
    
    # === UPLOADED IMAGE SECTION ===
    if image_base64:
        try:
            # Decode base64 image
            image_data = base64.b64decode(image_base64)
            image_stream = BytesIO(image_data)
            
            pdf.set_font("Arial", "B", 12)
            pdf.cell(0, 8, "[UPLOADED LEAF IMAGE]", ln=True, border=0)
            pdf.ln(2)
            
            # Add image with reasonable size
            x_pos = pdf.get_x()
            y_pos = pdf.get_y()
            pdf.image(image_stream, x=20, y=y_pos, w=170)
            pdf.ln(110)  # Space for image
            
            pdf.set_line_width(0.5)
            pdf.line(10, pdf.get_y(), 200, pdf.get_y())  # Divider line
            pdf.ln(5)
        except Exception as e:
            logger.warning(f"Could not embed image in PDF: {str(e)}")
            pdf.ln(5)
    
    # === SUMMARY SECTION ===
    disease_detected = bool(report_data.get("disease_detected", False))
    
    pdf.set_font("Arial", "B", 13)
    pdf.set_fill_color(52, 152, 219)  # Medium blue
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, "ANALYSIS SUMMARY", ln=True, fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(3)
    
    # Create summary box with borders
    pdf.set_font("Arial", "", 11)
    disease_status = "DETECTED - WARNING" if disease_detected else "HEALTHY - NO ISSUES"
    summary_fields = [
        ("Disease Status", disease_status),
        ("Disease Name", report_data.get('disease_name') or 'N/A'),
        ("Disease Type", report_data.get('disease_type') or 'N/A'),
        ("Severity Level", report_data.get('severity') or 'N/A'),
        ("Confidence Score", f"{int(report_data.get('confidence', 0))}%"),
    ]
    
    for label, value in summary_fields:
        pdf.set_font("Arial", "B", 10)
        pdf.cell(50, 7, label + ":", ln=False)
        pdf.set_font("Arial", "", 10)
        pdf.cell(0, 7, str(value), ln=True, border='B')
    
    if description:
        pdf.set_font("Arial", "B", 10)
        pdf.cell(50, 7, "Description:", ln=False)
        pdf.set_font("Arial", "", 10)
        pdf.multi_cell(0, 7, str(description))
    
    pdf.ln(5)
    
    # === DETAILED ANALYSIS SECTION ===
    def add_section(title: str, items: list):
        """Add a formatted section with title and items"""
        if not items or (isinstance(items, list) and len(items) == 0):
            items = ["No information available"]
        
        pdf.set_font("Arial", "B", 12)
        pdf.set_fill_color(155, 89, 182)  # Purple
        pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 8, title, ln=True, fill=True)
        pdf.set_text_color(0, 0, 0)
        pdf.ln(2)
        
        pdf.set_font("Arial", "", 10)
        if isinstance(items, list):
            for idx, item in enumerate(items, 1):
                pdf.cell(10, 7, f"{idx}.", ln=False)
                pdf.multi_cell(0, 7, str(item))
        else:
            pdf.multi_cell(0, 7, str(items))
        pdf.ln(3)
    
    add_section("SYMPTOMS", report_data.get("symptoms", []))
    add_section("POSSIBLE CAUSES", report_data.get("possible_causes", []))
    add_section("TREATMENT RECOMMENDATIONS", report_data.get("treatment", []))
    
    # === FOOTER SECTION ===
    pdf.ln(5)
    pdf.set_font("Arial", "I", 9)
    pdf.set_text_color(100, 100, 100)
    pdf.set_fill_color(245, 245, 245)
    pdf.cell(0, 8, "This report is generated by AgriLeaf Pro - Smart Agriculture System", 
             ln=True, align="C", fill=True)
    pdf.cell(0, 6, "For more information, visit our website or contact support", 
             ln=True, align="C", fill=True)
    
    return pdf.output(dest="S").encode("latin-1")


def send_email_with_attachment(to_email: str, subject: str, body: str, attachment_bytes: bytes, 
                               disease_name: str = None, disease_detected: bool = False):
    """Send professional email with PDF attachment"""
    if not SMTP_HOST or not SMTP_PORT or not SMTP_USER or not SMTP_PASSWORD or not EMAIL_FROM:
        raise ValueError("Email service is not configured. Please configure SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, and EMAIL_FROM.")

    # === CREATE PROFESSIONAL EMAIL BODY ===
    html_body = f"""
    <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    background-color: #f9f9f9;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    background-color: #ffffff;
                    padding: 30px;
                    border-radius: 8px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                .header {{
                    background: linear-gradient(135deg, #2980b9 0%, #27ae60 100%);
                    color: #ffffff;
                    padding: 20px;
                    border-radius: 5px;
                    text-align: center;
                    margin-bottom: 25px;
                }}
                .header h1 {{
                    margin: 0;
                    font-size: 28px;
                }}
                .status-alert {{
                    background-color: {'#ffe6e6' if disease_detected else '#e6ffe6'};
                    border-left: 4px solid {'#e74c3c' if disease_detected else '#27ae60'};
                    padding: 12px 15px;
                    margin: 15px 0;
                    border-radius: 3px;
                }}
                .status-alert strong {{
                    color: {'#c0392b' if disease_detected else '#229954'};
                }}
                .section {{
                    margin: 20px 0;
                    padding: 15px;
                    background-color: #f5f5f5;
                    border-radius: 5px;
                }}
                .section-title {{
                    color: #2980b9;
                    font-weight: bold;
                    font-size: 16px;
                    margin-bottom: 10px;
                    border-bottom: 2px solid #2980b9;
                    padding-bottom: 8px;
                }}
                .footer {{
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #ddd;
                    text-align: center;
                    color: #666;
                    font-size: 12px;
                }}
                ul {{
                    margin: 10px 0;
                    padding-left: 20px;
                }}
                li {{
                    margin: 8px 0;
                }}
                .attachment-note {{
                    background-color: #d5f4e6;
                    border: 1px solid #27ae60;
                    padding: 10px;
                    border-radius: 3px;
                    margin: 15px 0;
                    color: #229954;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🌿 Leaf Disease Detection Report</h1>
                    <p>Smart Agriculture System</p>
                </div>
                
                <p>Dear User,</p>
                
                <p>We hope this message finds you well.</p>
                
                <div class="status-alert">
                    <strong>📊 Analysis Status:</strong> {'Disease Detected ⚠️' if disease_detected else 'Healthy Leaf ✓'}
                    {f'<br><strong>Disease:</strong> {disease_name}' if disease_detected and disease_name else ''}
                </div>
                
                <div class="section">
                    <div class="section-title">📋 Report Summary</div>
                    <p>Please find attached the comprehensive report for your recent leaf disease analysis. The report includes:</p>
                    <ul>
                        <li>✓ Detailed disease analysis with visual reference</li>
                        <li>✓ Confidence score and severity assessment</li>
                        <li>✓ Identified symptoms and characteristics</li>
                        <li>✓ Possible causes and contributing factors</li>
                        <li>✓ Professional treatment recommendations</li>
                    </ul>
                </div>
                
                <div class="attachment-note">
                    📎 <strong>PDF Report Attached:</strong> A detailed PDF report is attached to this email with all analysis results and recommendations.
                </div>
                
                <div class="section">
                    <div class="section-title">🎯 Recommendations</div>
                    <p>We recommend reviewing the attached report carefully to understand the health status of your plant. Please take necessary actions as suggested in the treatment section.</p>
                    <p>For best results, follow the treatment recommendations promptly and monitor the plant's progress over time.</p>
                </div>
                
                <div class="section">
                    <div class="section-title">💬 Support & Assistance</div>
                    <p>If you have any questions or need further assistance, please feel free to reach out to our support team. We're here to help!</p>
                </div>
                
                <div class="footer">
                    <p><strong>Thank you for using AgriLeaf Pro!</strong></p>
                    <p>Smart Agriculture System | Leaf Disease Detection Service</p>
                    <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p><em>This is an automated report. Please do not reply directly to this email.</em></p>
                </div>
            </div>
        </body>
    </html>
    """
    
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = EMAIL_FROM
    message["To"] = to_email
    
    # Set both plain text and HTML
    message.set_content(body)
    message.add_alternative(html_body, subtype="html")
    
    # Attach PDF
    message.add_attachment(attachment_bytes, maintype="application", subtype="pdf", 
                          filename="leaf_disease_report.pdf")

    if SMTP_PORT == 465:
        server = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=20)
    else:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20)
        if SMTP_USE_TLS:
            server.starttls()

    try:
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(message)
    finally:
        server.quit()


# ============ CROP RECOMMENDATION EMAIL SERVICE ============

def create_crop_recommendation_pdf(crop_data: dict, soil_conditions: dict = None) -> bytes:
    """Create a professional PDF report for crop recommendations"""
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.add_page()
    
    # === HEADER SECTION ===
    pdf.set_fill_color(76, 175, 80)  # Green for agriculture
    pdf.rect(0, 0, 210, 25, 'F')
    
    # Title
    pdf.set_font("Arial", "B", 20)
    pdf.set_text_color(255, 255, 255)  # White text
    pdf.cell(0, 15, "Smart Agriculture - Crop Recommendation", ln=True, align="C")
    
    # Reset text color
    pdf.set_text_color(0, 0, 0)
    pdf.ln(8)
    
    # === REPORT METADATA ===
    pdf.set_font("Arial", "B", 10)
    pdf.set_fill_color(230, 230, 230)
    
    pdf.cell(95, 7, f"Report Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 
             ln=False, fill=True, border=1)
    pdf.cell(95, 7, f"Status: RECOMMENDATION", 
             ln=True, fill=True, border=1, align="R")
    
    pdf.ln(5)
    
    # === RECOMMENDED CROP SECTION ===
    pdf.set_font("Arial", "B", 13)
    pdf.set_fill_color(76, 175, 80)  # Green
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, "RECOMMENDED CROP", ln=True, fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(3)
    
    # Crop name in large font
    pdf.set_font("Arial", "B", 16)
    crop_name = crop_data.get('crop', 'Not Available')
    pdf.cell(0, 10, crop_name, ln=True, align="C")
    pdf.ln(2)
    
    # === SOIL CONDITIONS SUMMARY ===
    if soil_conditions:
        pdf.set_font("Arial", "B", 12)
        pdf.set_fill_color(100, 181, 246)  # Light blue
        pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 8, "SOIL CONDITIONS", ln=True, fill=True)
        pdf.set_text_color(0, 0, 0)
        pdf.ln(2)
        
        pdf.set_font("Arial", "", 10)
        
        conditions = [
            ("Nitrogen (N)", f"{soil_conditions.get('N', 'N/A')} mg/kg"),
            ("Potassium (K)", f"{soil_conditions.get('K', 'N/A')} mg/kg"),
            ("Phosphorus (P)", f"{soil_conditions.get('P', 'N/A')} mg/kg"),
        ]
        
        for label, value in conditions:
            pdf.set_font("Arial", "B", 10)
            pdf.cell(50, 7, label + ":", ln=False)
            pdf.set_font("Arial", "", 10)
            pdf.cell(0, 7, str(value), ln=True, border='B')
        
        pdf.ln(3)
    
    # === CLIMATE CONDITIONS ===
    if soil_conditions and any(k in soil_conditions for k in ['temperature', 'humidity', 'rainfall']):
        pdf.set_font("Arial", "B", 12)
        pdf.set_fill_color(255, 152, 0)  # Orange
        pdf.set_text_color(255, 255, 255)
        pdf.cell(0, 8, "CLIMATE CONDITIONS", ln=True, fill=True)
        pdf.set_text_color(0, 0, 0)
        pdf.ln(2)
        
        pdf.set_font("Arial", "", 10)
        
        climate_fields = [
            ("Temperature", f"{soil_conditions.get('temperature', 'N/A')} C"),
            ("Humidity", f"{soil_conditions.get('humidity', 'N/A')} %"),
            ("Rainfall", f"{soil_conditions.get('rainfall', 'N/A')} mm"),
            ("pH Level", f"{soil_conditions.get('ph', 'N/A')}"),
        ]
        
        for label, value in climate_fields:
            pdf.set_font("Arial", "B", 10)
            pdf.cell(50, 7, label + ":", ln=False)
            pdf.set_font("Arial", "", 10)
            pdf.cell(0, 7, str(value), ln=True, border='B')
        
        pdf.ln(3)
    
    # === CROP INFORMATION ===
    pdf.set_font("Arial", "B", 12)
    pdf.set_fill_color(156, 39, 176)  # Purple
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, "WHY THIS CROP?", ln=True, fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)
    
    pdf.set_font("Arial", "", 10)
    crop_benefits = [
        "This crop is optimally suited to your soil nutrients and climate conditions",
        "Expected to provide good yield with proper care and management",
        "Recommended fertilizer and irrigation practices should be followed",
        "Monitor soil pH and nutrient levels regularly",
        "Consult local agricultural experts for regional best practices"
    ]
    
    for idx, benefit in enumerate(crop_benefits, 1):
        pdf.cell(10, 7, f"{idx}.", ln=False)
        pdf.multi_cell(0, 7, benefit)
    
    pdf.ln(3)
    
    # === FARMING RECOMMENDATIONS ===
    pdf.set_font("Arial", "B", 12)
    pdf.set_fill_color(76, 175, 80)  # Green
    pdf.set_text_color(255, 255, 255)
    pdf.cell(0, 8, "RECOMMENDATIONS", ln=True, fill=True)
    pdf.set_text_color(0, 0, 0)
    pdf.ln(2)
    
    pdf.set_font("Arial", "", 10)
    recommendations = [
        "Prepare soil: Test and amend soil based on recommendations",
        "Irrigation: Provide adequate water based on rainfall patterns",
        "Fertilization: Use balanced NPK fertilizer as recommended",
        "Pest Control: Monitor and control pests using integrated methods",
        "Harvesting: Follow optimal harvesting time for maximum yield"
    ]
    
    for idx, rec in enumerate(recommendations, 1):
        pdf.cell(10, 7, f"{idx}.", ln=False)
        pdf.multi_cell(0, 7, rec)
    
    pdf.ln(5)
    
    # === FOOTER ===
    pdf.set_font("Arial", "I", 9)
    pdf.set_text_color(100, 100, 100)
    pdf.set_fill_color(245, 245, 245)
    pdf.cell(0, 8, "This recommendation is generated by Smart Agriculture System", 
             ln=True, align="C", fill=True)
    pdf.cell(0, 6, "Consult with local agricultural experts for best results", 
             ln=True, align="C", fill=True)
    
    return pdf.output(dest="S").encode("latin-1")


def send_crop_recommendation_email(to_email: str, subject: str, body: str, attachment_bytes: bytes, 
                                  crop_name: str = None):
    """Send professional email with crop recommendation PDF"""
    if not SMTP_HOST or not SMTP_PORT or not SMTP_USER or not SMTP_PASSWORD or not EMAIL_FROM:
        raise ValueError("Email service is not configured. Please check .env file.")

    # === CREATE PROFESSIONAL HTML EMAIL ===
    html_body = f"""
    <html>
        <head>
            <meta charset="utf-8">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                    background-color: #f9f9f9;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    background-color: #ffffff;
                    padding: 30px;
                    border-radius: 8px;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                }}
                .header {{
                    background: linear-gradient(135deg, #4caf50 0%, #8bc34a 100%);
                    color: #ffffff;
                    padding: 20px;
                    border-radius: 5px;
                    text-align: center;
                    margin-bottom: 25px;
                }}
                .header h1 {{
                    margin: 0;
                    font-size: 28px;
                }}
                .recommendation {{
                    background-color: #e8f5e9;
                    border-left: 4px solid #4caf50;
                    padding: 12px 15px;
                    margin: 15px 0;
                    border-radius: 3px;
                }}
                .recommendation strong {{
                    color: #2e7d32;
                }}
                .section {{
                    margin: 20px 0;
                    padding: 15px;
                    background-color: #f5f5f5;
                    border-radius: 5px;
                }}
                .section-title {{
                    color: #4caf50;
                    font-weight: bold;
                    font-size: 16px;
                    margin-bottom: 10px;
                    border-bottom: 2px solid #4caf50;
                    padding-bottom: 8px;
                }}
                .footer {{
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 1px solid #ddd;
                    text-align: center;
                    color: #666;
                    font-size: 12px;
                }}
                ul {{
                    margin: 10px 0;
                    padding-left: 20px;
                }}
                li {{
                    margin: 8px 0;
                }}
                .attachment-note {{
                    background-color: #c8e6c9;
                    border: 1px solid #4caf50;
                    padding: 10px;
                    border-radius: 3px;
                    margin: 15px 0;
                    color: #2e7d32;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🌾 Crop Recommendation Report</h1>
                    <p>Smart Agriculture System</p>
                </div>
                
                <p>Dear Farmer,</p>
                
                <p>We hope this message finds you well.</p>
                
                <div class="recommendation">
                    <strong>Recommended Crop: {crop_name or 'Analysis Complete'}</strong><br>
                    Based on your soil nutrients and climate conditions, this is the optimal crop choice for your farm.
                </div>
                
                <div class="section">
                    <div class="section-title">🌱 Report Summary</div>
                    <p>Please find attached the comprehensive crop recommendation report that includes:</p>
                    <ul>
                        <li>✓ Optimal crop selection based on your conditions</li>
                        <li>✓ Soil nutrient analysis (Nitrogen, Phosphorus, Potassium)</li>
                        <li>✓ Climate compatibility assessment</li>
                        <li>✓ Cultivation recommendations</li>
                        <li>✓ Best farming practices</li>
                    </ul>
                </div>
                
                <div class="attachment-note">
                    📎 <strong>PDF Report Attached:</strong> A detailed crop recommendation report is attached with all analysis results and farming guidelines.
                </div>
                
                <div class="section">
                    <div class="section-title">🎯 Next Steps</div>
                    <p>We recommend reviewing the attached report carefully. Our analysis shows that <strong>{crop_name or 'the recommended crop'}</strong> will provide optimal yield for your farm conditions.</p>
                    <p>Please follow the recommendations for soil preparation, irrigation, and pest management for best results.</p>
                </div>
                
                <div class="section">
                    <div class="section-title">📞 Support & Assistance</div>
                    <p>If you have any questions or need further assistance in crop planning, please feel free to reach out to our agricultural support team. We are here to help!</p>
                </div>
                
                <div class="footer">
                    <p><strong>Thank you for using Smart Agriculture System!</strong></p>
                    <p>Crop Recommendation & Advisory Service</p>
                    <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p><em>This is an automated recommendation. Please consult local experts for final decisions.</em></p>
                </div>
            </div>
        </body>
    </html>
    """
    
    message = EmailMessage()
    message["Subject"] = subject
    message["From"] = EMAIL_FROM
    message["To"] = to_email
    
    # Set both plain text and HTML
    message.set_content(body)
    message.add_alternative(html_body, subtype="html")
    
    # Attach PDF
    message.add_attachment(attachment_bytes, maintype="application", subtype="pdf", 
                          filename="crop_recommendation_report.pdf")

    if SMTP_PORT == 465:
        server = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=20)
    else:
        server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20)
        if SMTP_USE_TLS:
            server.starttls()

    try:
        server.login(SMTP_USER, SMTP_PASSWORD)
        server.send_message(message)
    finally:
        server.quit()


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


@app.post('/send-disease-report')
async def send_disease_report(request: Request):
    """Send the leaf disease report as a PDF attachment to the provided email with uploaded image."""
    try:
        payload = await request.json()
        email = payload.get('email')
        description = payload.get('description', '')
        report_data = payload.get('result')
        image_base64 = payload.get('image_base64')  # Get base64 encoded image

        if not email or not report_data:
            return JSONResponse(
                status_code=400,
                content={'error': 'Email and report result are required.'}
            )

        if not is_valid_email(email):
            return JSONResponse(
                status_code=400,
                content={'error': 'Please provide a valid email address.'}
            )

        # Extract disease details for email template
        disease_name = report_data.get('disease_name', 'Unknown Disease')
        disease_detected = report_data.get('disease_detected', False)
        severity = report_data.get('severity', 'Not Specified')
        confidence = int(report_data.get('confidence', 0))
        
        # Create subject line with disease details
        if disease_detected:
            subject = f"🚨 Leaf Disease Report: {disease_name} (Confidence: {confidence}%)"
        else:
            subject = "✓ Leaf Health Report: Healthy Leaf"
        
        # Create professional email body
        body = f"""Dear User,

We hope this message finds you well.

Please find attached the report for your recent leaf disease analysis. The report includes detailed insights about the detected condition along with relevant recommendations.

Disease Status: {'DETECTED - ' + disease_name if disease_detected else 'HEALTHY'}
Confidence Level: {confidence}%
Severity: {severity}

We recommend reviewing the report carefully to understand the health status of your plant and take necessary actions.

If you have any questions or need further assistance, feel free to reach out.

Thank you for using our service.

Best regards,
Smart Agriculture Team
AgriLeaf Pro"""

        # Create PDF with image
        pdf_bytes = create_pdf_report(report_data, description, image_base64)
        
        # Send email with professional template
        send_email_with_attachment(
            to_email=email,
            subject=subject,
            body=body,
            attachment_bytes=pdf_bytes,
            disease_name=disease_name,
            disease_detected=disease_detected
        )

        logger.info(f"Disease report email sent successfully to {email}")
        return JSONResponse(content={
            'message': 'Report email sent successfully.',
            'subject': subject,
            'disease': disease_name,
            'confidence': confidence
        })
    except ValueError as e:
        logger.error(f"Send report validation failed: {str(e)}")
        return JSONResponse(status_code=400, content={'error': str(e)})
    except Exception as e:
        logger.error(f"Failed to send disease report: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={'error': f'Could not send report email: {str(e)}'}
        )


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


@app.post('/send-crop-recommendation')
async def send_crop_recommendation(request: Request):
    """Send crop recommendation as professional PDF email"""
    try:
        payload = await request.json()
        email = payload.get('email')
        crop_name = payload.get('crop_name')
        soil_conditions = payload.get('soil_conditions', {})
        
        if not email or not crop_name:
            return JSONResponse(
                status_code=400,
                content={'error': 'Email and crop_name are required.'}
            )
        
        if not is_valid_email(email):
            return JSONResponse(
                status_code=400,
                content={'error': 'Please provide a valid email address.'}
            )
        
        # Create subject line
        subject = f"🌾 Smart Agriculture - Crop Recommendation: {crop_name}"
        
        # Create body
        body = f"""Dear Farmer,

We hope this message finds you well.

Please find attached the crop recommendation report for your farm. Based on your soil nutrients and climate conditions, we recommend growing {crop_name}.

The report includes:
- Soil nutrient analysis
- Climate compatibility assessment
- Cultivation recommendations
- Best farming practices

We recommend reviewing the report carefully and following the guidelines for optimal yield.

If you have any questions or need further assistance, please feel free to reach out.

Thank you for using Smart Agriculture System.

Best regards,
Smart Agriculture Team"""

        # Create PDF
        pdf_bytes = create_crop_recommendation_pdf({'crop': crop_name}, soil_conditions)
        
        # Send email
        send_crop_recommendation_email(
            to_email=email,
            subject=subject,
            body=body,
            attachment_bytes=pdf_bytes,
            crop_name=crop_name
        )
        
        logger.info(f"Crop recommendation email sent successfully to {email} for {crop_name}")
        return JSONResponse(content={
            'message': 'Crop recommendation email sent successfully.',
            'crop': crop_name,
            'recipient': email
        })
    except ValueError as e:
        logger.error(f"Send crop recommendation validation failed: {str(e)}")
        return JSONResponse(status_code=400, content={'error': str(e)})
    except Exception as e:
        logger.error(f"Failed to send crop recommendation: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={'error': f'Could not send crop recommendation email: {str(e)}'}
        )


@app.post('/test-crop-recommendation')
async def test_crop_recommendation(request: Request):
    """Test crop recommendation email with sample data"""
    try:
        payload = await request.json()
        test_email_address = payload.get('email', EMAIL_FROM)
        
        if not test_email_address or not is_valid_email(test_email_address):
            return JSONResponse(
                status_code=400,
                content={'error': 'Please provide a valid email address'}
            )
        
        # Sample crop recommendation data
        sample_crop = "Rice"
        sample_conditions = {
            "N": 85.5,
            "P": 40.2,
            "K": 45.8,
            "temperature": 28.5,
            "humidity": 75.0,
            "rainfall": 1200.0,
            "ph": 6.8
        }
        
        # Create subject line
        subject = f"🌾 Smart Agriculture - Crop Recommendation: {sample_crop}"
        
        # Create body
        body = f"""Dear Farmer,

This is a TEST email from Smart Agriculture System.

We have analyzed your farm conditions and recommend growing {sample_crop}. The attached report includes detailed analysis and recommendations.

Sample Data Used:
- Nitrogen (N): {sample_conditions['N']} mg/kg
- Phosphorus (P): {sample_conditions['P']} mg/kg
- Potassium (K): {sample_conditions['K']} mg/kg
- Temperature: {sample_conditions['temperature']}°C
- Humidity: {sample_conditions['humidity']}%
- Rainfall: {sample_conditions['rainfall']} mm
- pH Level: {sample_conditions['ph']}

Please review the attached PDF report for complete recommendations.

Best regards,
Smart Agriculture Team"""

        # Create PDF
        pdf_bytes = create_crop_recommendation_pdf({'crop': sample_crop}, sample_conditions)
        
        # Send email
        send_crop_recommendation_email(
            to_email=test_email_address,
            subject=subject,
            body=body,
            attachment_bytes=pdf_bytes,
            crop_name=sample_crop
        )
        
        logger.info(f"Test crop recommendation email sent successfully to {test_email_address}")
        return JSONResponse(content={
            'message': f'Test crop recommendation email sent successfully to {test_email_address}',
            'status': 'success',
            'crop': sample_crop,
            'conditions': sample_conditions
        })
    except Exception as e:
        logger.error(f"Failed to send test crop recommendation: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={'error': f'Failed to send test crop recommendation: {str(e)}'}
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


# Test email configuration endpoint
@app.post("/test-email")
async def test_email(request: Request):
    """Test email configuration by sending a test email"""
    try:
        payload = await request.json()
        test_email_address = payload.get('email', EMAIL_FROM)
        
        if not test_email_address or not is_valid_email(test_email_address):
            return JSONResponse(
                status_code=400,
                content={'error': 'Please provide a valid email address'}
            )
        
        if not all([SMTP_HOST, SMTP_PORT, SMTP_USER, SMTP_PASSWORD, EMAIL_FROM]):
            return JSONResponse(
                status_code=400,
                content={'error': 'Email service is not configured. Please check .env file.'}
            )
        
        # Send test email
        message = EmailMessage()
        message["Subject"] = "🧪 AgriLeaf Pro - Email Configuration Test"
        message["From"] = EMAIL_FROM
        message["To"] = test_email_address
        message.set_content("""
Hello!

This is a test email from AgriLeaf Pro to verify your SMTP configuration is working correctly.

If you received this email, your email service is properly configured! ✅

You can now use the disease detection report and other email features.

Best regards,
AgriLeaf Pro Team
        """)
        
        if SMTP_PORT == 465:
            server = smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT, timeout=20)
        else:
            server = smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=20)
            if SMTP_USE_TLS:
                server.starttls()
        
        try:
            server.login(SMTP_USER, SMTP_PASSWORD)
            server.send_message(message)
            logger.info(f"✓ Test email sent successfully to {test_email_address}")
            return JSONResponse(content={
                'message': f'Test email sent successfully to {test_email_address}',
                'status': 'success'
            })
        finally:
            server.quit()
            
    except Exception as e:
        logger.error(f"Failed to send test email: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={'error': f'Failed to send test email: {str(e)}'}
        )


# Test disease report email endpoint (for demonstration)
@app.post("/test-disease-report")
async def test_disease_report(request: Request):
    """Test disease report email with sample data and image"""
    try:
        payload = await request.json()
        test_email_address = payload.get('email', EMAIL_FROM)
        
        if not test_email_address or not is_valid_email(test_email_address):
            return JSONResponse(
                status_code=400,
                content={'error': 'Please provide a valid email address'}
            )
        
        # Sample disease report data
        sample_report = {
            "disease_detected": True,
            "disease_name": "Tomato Early Blight",
            "disease_type": "Fungal",
            "severity": "High",
            "confidence": 92,
            "symptoms": [
                "Brown circular spots with concentric rings on lower leaves",
                "Yellowing of affected leaves",
                "Spots gradually expanding upward on the plant",
                "Fungal spores visible under magnification"
            ],
            "possible_causes": [
                "High humidity and poor air circulation",
                "Overhead watering creating wet leaf surfaces",
                "Soil splash from infected plants",
                "Warm temperatures (60-80°F)"
            ],
            "treatment": [
                "Remove and destroy infected leaves completely",
                "Apply fungicide (copper or chlorothalonil) every 7-10 days",
                "Improve air circulation by pruning lower branches",
                "Use drip irrigation to keep foliage dry",
                "Mulch around plants to prevent soil splash",
                "Spray in early morning for better effectiveness"
            ]
        }
        
        # Create sample base64 image (using a placeholder)
        import base64
        try:
            # Try to load a sample image if it exists in the project
            sample_image_path = BASE_DIR / "Media" / "sample_leaf.jpg"
            if sample_image_path.exists():
                with open(sample_image_path, 'rb') as img_file:
                    image_base64 = base64.b64encode(img_file.read()).decode()
            else:
                image_base64 = None
        except:
            image_base64 = None
        
        # Extract disease details
        disease_name = sample_report.get('disease_name', 'Unknown Disease')
        disease_detected = sample_report.get('disease_detected', False)
        severity = sample_report.get('severity', 'Not Specified')
        confidence = int(sample_report.get('confidence', 0))
        
        # Create subject line
        subject = f"🚨 Leaf Disease Report: {disease_name} (Confidence: {confidence}%)"
        
        # Create body
        body = f"""Dear User,

We hope this message finds you well.

Please find attached the report for your recent leaf disease analysis. The report includes detailed insights about the detected condition along with relevant recommendations.

Disease Status: DETECTED - {disease_name}
Confidence Level: {confidence}%
Severity: {severity}

We recommend reviewing the report carefully to understand the health status of your plant and take necessary actions.

If you have any questions or need further assistance, feel free to reach out.

Thank you for using our service.

Best regards,
Smart Agriculture Team
AgriLeaf Pro"""
        
        # Create PDF with optional image
        pdf_bytes = create_pdf_report(sample_report, "Sample disease report for testing", image_base64)
        
        # Send email
        send_email_with_attachment(
            to_email=test_email_address,
            subject=subject,
            body=body,
            attachment_bytes=pdf_bytes,
            disease_name=disease_name,
            disease_detected=disease_detected
        )
        
        logger.info(f"✓ Test disease report email sent successfully to {test_email_address}")
        return JSONResponse(content={
            'message': f'Test disease report email sent successfully to {test_email_address}',
            'status': 'success',
            'disease': disease_name,
            'confidence': confidence,
            'severity': severity
        })
        
    except Exception as e:
        logger.error(f"Failed to send test disease report: {str(e)}")
        return JSONResponse(
            status_code=500,
            content={'error': f'Failed to send test disease report: {str(e)}'}
        )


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
