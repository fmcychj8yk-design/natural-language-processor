import os
import json
import logging
from typing import Dict, Any

import functions_framework
import vertexai
from vertexai.generative_models import GenerativeModel, Part

# Initialize logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Configuration from environment variables
GCP_PROJECT = os.environ.get('GCP_PROJECT')
GCP_REGION = os.environ.get('GCP_REGION', 'us-central1')
MODEL_ID = os.environ.get('MODEL_ID', 'gemini-1.0-pro-001')

# Initialize Vertex AI
try:
    vertexai.init(project=GCP_PROJECT, location=GCP_REGION)
except Exception as e:
    logger.critical(f"Could not initialize Vertex AI: {e}")

def process_with_gemini(user_input: str) -> str:
    """
    Process natural language input with Google's Gemini Model via Vertex AI.
    """
    system_prompt = """คุณเป็น AI ที่ช่วยแปลงภาษาธรรมชาติเป็นโค้ด

    หน้าที่ของคุณ:
    1. เข้าใจความต้องการจากภาษาธรรมชาติ
    2. สร้างโค้ดที่เหมาะสม (Python, JavaScript, หรือ gcloud CLI)
    3. อธิบายโค้ดที่สร้างขึ้น
    4. ให้คำแนะนำการใช้งาน

    ตอบเป็นภาษาไทยและให้โค้ดที่พร้อมใช้งาน"""

    prompt_parts = [
        Part.from_text(f"{system_prompt}\n\nUser Request: {user_input}")
    ]

    try:
        # Initialize the generative model
        model = GenerativeModel(MODEL_ID)
        
        # Generate content
        response = model.generate_content(prompt_parts)
        
        ai_response = response.text
        logger.info("Gemini response generated successfully.")
        return ai_response

    except Exception as e:
        logger.error(f"Error calling Vertex AI: {str(e)}")
        return f"เกิดข้อผิดพลาดในการประมวลผลกับ Vertex AI: {str(e)}"

@functions_framework.http
def process_with_gemini(request) -> Dict[str, Any]:
    """
    HTTP Cloud Function for natural language to code processing.
    Processes user input using Google's Gemini model via Vertex AI.
    """
    request_json = request.get_json(silent=True)
    
    if request_json and 'message' in request_json:
        user_input = request_json['message']
    else:
        logger.warning("User input is empty or invalid.")
        return {
            'success': False,
            'error': 'Invalid request. Please provide a JSON body with a "message" key.'
        }, 400

    logger.info(f"Processing user input: {user_input}")

    # Process with Gemini
    ai_response = process_with_gemini(user_input)

    # Prepare the response
    response_data = {
        'success': True,
        'user_input': user_input,
        'ai_response': ai_response
    }
    
    headers = {
        'Content-Type': 'application/json',
        'Access-Control-Allow-Origin': '*'
    }

    return json.dumps(response_data, ensure_ascii=False), 200, headers
