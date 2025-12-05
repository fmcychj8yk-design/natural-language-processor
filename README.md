# Natural Language to Code Processor

A Google Cloud Function that uses Google's Gemini AI model via Vertex AI to translate natural language requests into code with explanations in Thai language.

## 🎯 Features

- **Natural Language Processing**: Accepts natural language input (Thai supported)
- **AI-Powered Code Generation**: Uses Google's Gemini 1.0 Pro model via Vertex AI
- **Multiple Language Support**: Can generate Python, JavaScript, gcloud CLI code, etc.
- **Explanations**: Provides Thai language explanations for generated code
- **HTTP Cloud Function**: Deploys as a Google Cloud HTTP function
- **Unit Tests**: Includes comprehensive unit tests
- **Production Ready**: Error handling and logging included

## 📋 Project Structure

```
natural-language-processor/
├── src/
│   ├── main.py                 # Cloud Function entry point
│   ├── requirements.txt        # Python dependencies
│   ├── test_main.py           # Unit tests
│   └── __pycache__/           # Python cache (gitignored)
├── app.yaml                    # Google Cloud deployment config
├── .env.example               # Environment variables template
├── .gitignore                 # Git ignore rules
├── README.md                  # This file
└── LICENSE                    # License file
```

## 🚀 Prerequisites

### Required:
- **Google Cloud Account** with:
  - Enabled APIs: `cloudfunctions.googleapis.com`, `run.googleapis.com`, `aiplatform.googleapis.com`
  - Vertex AI API enabled
  - Access to Gemini model
- **Python 3.11+** (for local development)
- **Google Cloud CLI** (`gcloud`) - [Install](https://cloud.google.com/sdk/docs/install)

### Optional (for local development):
- Python `venv` or `virtualenv`
- IDE (VS Code, PyCharm, etc.)

## ⚙️ Configuration

### Environment Variables

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Edit `.env`:
```env
GCP_PROJECT=your-gcp-project-id
GCP_REGION=us-central1
MODEL_ID=gemini-1.0-pro-001
```

**Variable Descriptions:**
- `GCP_PROJECT`: Your Google Cloud Project ID
- `GCP_REGION`: Region for Vertex AI (e.g., `us-central1`, `asia-southeast1`)
- `MODEL_ID`: Vertex AI model to use (default: Gemini 1.0 Pro)

### Google Cloud Authentication

For local development, set up authentication:

```bash
gcloud auth application-default login
```

Or use a service account key:
```bash
export GOOGLE_APPLICATION_CREDENTIALS=/path/to/service-account-key.json
```

## 🛠️ Local Development

### 1. Set Up Virtual Environment

```bash
# Windows
python -m venv venv
.\venv\Scripts\Activate.ps1

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 2. Install Dependencies

```bash
cd src
pip install -r requirements.txt
```

### 3. Set Environment Variables

```bash
# Windows PowerShell
$env:GCP_PROJECT = "your-project-id"
$env:GCP_REGION = "us-central1"
$env:MODEL_ID = "gemini-1.0-pro-001"

# Linux/macOS
export GCP_PROJECT="your-project-id"
export GCP_REGION="us-central1"
export MODEL_ID="gemini-1.0-pro-001"
```

### 4. Test Locally with Functions Framework

```bash
cd src
functions-framework --target=process_with_gemini --debug --port=8080
```

Then test with curl:
```bash
curl -X POST http://localhost:8080 \
  -H "Content-Type: application/json" \
  -d '{
    "message": "สร้างโค้ด Python ที่พิมพ์ Hello World"
  }'
```

Expected response:
```json
{
  "success": true,
  "user_input": "สร้างโค้ด Python ที่พิมพ์ Hello World",
  "ai_response": "```python\nprint('Hello, World!')\n```\n\nนี่คือโค้ด Python ที่ง่าย..."
}
```

## 🧪 Running Tests

```bash
cd src
python -m unittest test_main.py -v
```

Or with coverage:
```bash
pip install coverage
coverage run -m unittest test_main.py
coverage report
```

## 🚀 Deployment

### Deploy to Google Cloud Functions

```bash
# Set your project
gcloud config set project YOUR_PROJECT_ID

# Deploy the function
gcloud functions deploy process_with_gemini \
  --runtime python311 \
  --trigger-http \
  --allow-unauthenticated \
  --source ./src \
  --entry-point process_with_gemini \
  --region us-central1 \
  --set-env-vars GCP_PROJECT=YOUR_PROJECT_ID,GCP_REGION=us-central1,MODEL_ID=gemini-1.0-pro-001 \
  --memory 512MB \
  --timeout 60s
```

### Deploy to Cloud Run (Recommended)

```bash
# Build the container
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/nlp-processor

# Deploy to Cloud Run
gcloud run deploy nlp-processor \
  --image gcr.io/YOUR_PROJECT_ID/nlp-processor \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GCP_PROJECT=YOUR_PROJECT_ID,GCP_REGION=us-central1 \
  --memory 512Mi \
  --timeout 60s
```

## 📝 API Usage

### Request Format

**Endpoint:** `POST /`

**Request Body:**
```json
{
  "message": "Your natural language request in Thai or English"
}
```

### Response Format

**Success Response (200):**
```json
{
  "success": true,
  "user_input": "Your request",
  "ai_response": "Generated code with explanation"
}
```

**Error Response (400):**
```json
{
  "success": false,
  "error": "Error message"
}
```

### Example Requests

```bash
# Generate Python code
curl -X POST https://your-cloud-function-url \
  -H "Content-Type: application/json" \
  -d '{"message": "สร้างฟังก์ชัน Fibonacci ใน Python"}'

# Generate JavaScript code
curl -X POST https://your-cloud-function-url \
  -H "Content-Type: application/json" \
  -d '{"message": "แสดง array sorting ใน JavaScript"}'
```

## 🔒 Security Considerations

- **Authentication**: The Cloud Function is set to `--allow-unauthenticated` for demo purposes. For production:
  ```bash
  gcloud functions deploy process_with_gemini --no-allow-unauthenticated
  ```
  And use Identity-Aware Proxy (IAP) or API keys.

- **Rate Limiting**: Consider adding rate limiting using Cloud Load Balancer or third-party services.

- **Input Validation**: The function validates request format. Additional validation recommended for production.

- **Service Account Permissions**: Ensure service account has minimum required IAM roles:
  - `roles/aiplatform.user` (for Vertex AI access)
  - `roles/logging.logWriter` (for Cloud Logging)

## 📊 Monitoring & Logs

View function logs:
```bash
gcloud functions logs read process_with_gemini --region us-central1 --limit 50
```

Or in Cloud Console:
1. Go to Cloud Functions
2. Click on your function
3. View logs in the "Logs" tab

## 🐛 Troubleshooting

| Problem | Solution |
|---------|----------|
| `ImportError: No module named 'vertexai'` | Run `pip install -r src/requirements.txt` |
| `Error: GCP_PROJECT environment variable not set` | Set `GCP_PROJECT` environment variable |
| `Permission denied` error | Ensure service account has `roles/aiplatform.user` |
| Function timeout | Increase timeout in deployment command to 60+ seconds |
| Empty response from Gemini | Check Vertex AI API is enabled and model is accessible |

## 📚 Resources

- [Google Cloud Functions Documentation](https://cloud.google.com/functions/docs)
- [Vertex AI Documentation](https://cloud.google.com/vertex-ai/docs)
- [Gemini API Documentation](https://cloud.google.com/vertex-ai/generative-ai/docs/learn/overview)
- [Functions Framework for Python](https://github.com/GoogleCloudPlatform/functions-framework-python)
- [gcloud CLI Reference](https://cloud.google.com/sdk/gcloud/reference)

## 📄 License

[Add your license here - MIT, Apache 2.0, etc.]

## 👨‍💻 Author

Created for natural language to code processing using Google Cloud Platform.

---

**Note:** Remember to replace `YOUR_PROJECT_ID` with your actual Google Cloud Project ID in all commands.
