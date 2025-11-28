# Bill Data Extraction API

A FastAPI-based solution for extracting line item details and totals from medical bills (OPD & IPD) for health insurance claims processing.

## 🎯 Problem Statement

Extract line item data from multi-page medical bills/invoices including:
- Individual line items (name, quantity, rate, amount)
- Page-wise categorization
- Accurate totals without double-counting
- Support for various bill formats (pharmacy, consultations, procedures, etc.)

## 🏗️ Architecture

The solution uses a **two-step approach**:

### Step A: OCR (Text Extraction)
- Uses **Google Gemini Vision API** (`gemini-1.5-flash`) for robust text extraction
- Handles both images (PNG, JPG) and PDFs
- Converts PDFs to images at 300 DPI for optimal quality
- Preserves document layout and structure

### Step B: Structured Extraction
- Uses **Google Gemini LLM** to parse extracted text
- Applies carefully crafted prompts to:
  - Identify monetary values vs. non-monetary data
  - Extract all line items without missing any
  - Avoid double-counting subtotals/totals
  - Classify page types (Bill Detail, Final Bill, Pharmacy)
- Returns data in strict JSON schema

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Google Gemini API Key ([Get it here](https://makersuite.google.com/app/apikey))
- Poppler (for PDF processing - see installation below)

### Poppler Installation

**Windows:**
```powershell
# Download from: https://github.com/oschwartz10612/poppler-windows/releases/
# Extract and add bin folder to PATH
# Or use Chocolatey:
choco install poppler
```

**Linux:**
```bash
sudo apt-get install poppler-utils
```

**macOS:**
```bash
brew install poppler
```

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd TRAINING_SAMPLES
```

2. **Create virtual environment**
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Configure environment**
```bash
# Copy example env file
copy .env.example .env  # Windows
cp .env.example .env    # Linux/Mac

# Edit .env and add your Google API key
GOOGLE_API_KEY=your_actual_api_key_here
```

5. **Run the API**
```bash
python app.py
# Or use uvicorn directly:
uvicorn app:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

## 📡 API Endpoints

### Health Check
```http
GET /
GET /health
```

### Extract Bill Data
```http
POST /extract-bill-data
Content-Type: application/json

{
    "document": "https://example.com/bill.pdf"
}
```

**Response:**
```json
{
    "is_success": true,
    "token_usage": {
        "total_tokens": 15420,
        "input_tokens": 12340,
        "output_tokens": 3080
    },
    "data": {
        "pagewise_line_items": [
            {
                "page_no": "1",
                "page_type": "Bill Detail",
                "bill_items": [
                    {
                        "item_name": "Consultation Charges",
                        "item_amount": 500.0,
                        "item_rate": 500.0,
                        "item_quantity": 1.0
                    }
                ]
            }
        ],
        "total_item_count": 15
    }
}
```

## 🧪 Testing

### Test with sample data
```bash
# The training samples are in TRAINING_SAMPLES folder
# You can test locally by hosting them or using the provided Azure URLs

curl -X POST http://localhost:8000/extract-bill-data \
  -H "Content-Type: application/json" \
  -d '{"document": "https://hackrx.blob.core.windows.net/assets/datathon-IIT/sample_2.png?..."}'
```

### Using Postman
Import the provided collection:
- [Postman Collection](https://hackrx.blob.core.windows.net/assets/datathon-IIT/HackRx%20Bill%20Extraction%20API.postman_collection.json?...)

## 🌐 Deployment

### Option 1: Render

1. Create `render.yaml`:
```yaml
services:
  - type: web
    name: bill-extraction-api
    env: python
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn app:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: GOOGLE_API_KEY
        sync: false
```

2. Deploy:
   - Push to GitHub
   - Connect to Render
   - Add environment variables
   - Deploy

### Option 2: Railway

1. Create `railway.toml`:
```toml
[build]
builder = "nixpacks"

[deploy]
startCommand = "uvicorn app:app --host 0.0.0.0 --port $PORT"
```

2. Deploy:
   - Connect to Railway
   - Add environment variables
   - Deploy

### Option 3: Google Cloud Run

```bash
gcloud run deploy bill-extraction-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars GOOGLE_API_KEY=your_key
```

## 📊 Key Features

✅ **Accurate Extraction**: Carefully crafted prompts to avoid common pitfalls
- Guards against interpreting dates/IDs as amounts
- Identifies only monetary values
- Distinguishes line items from subtotals/totals

✅ **No Double Counting**: Smart logic to skip subtotal rows

✅ **Complete Coverage**: Extracts ALL line items without missing any

✅ **Multi-page Support**: Handles complex multi-page bills

✅ **Page Classification**: Automatically categorizes pages

✅ **Robust Error Handling**: Comprehensive logging and error recovery

## 🔧 Project Structure

```
TRAINING_SAMPLES/
├── app.py                      # Main FastAPI application
├── services/
│   ├── __init__.py
│   ├── ocr_service.py         # Step A: Text extraction
│   └── extraction_service.py  # Step B: Structured data extraction
├── utils/
│   ├── __init__.py
│   └── document_handler.py    # Document download/management
├── requirements.txt           # Python dependencies
├── .env.example              # Environment template
├── .gitignore               # Git ignore rules
├── render.yaml              # Render deployment config
├── railway.toml             # Railway deployment config
└── README.md               # This file
```

## 🎯 Evaluation Criteria

The solution is optimized for:
1. **Accuracy**: Extracting all line items correctly
2. **No Missing Items**: Ensuring complete coverage
3. **No Double Counting**: Smart subtotal/total handling
4. **Schema Compliance**: Exact adherence to response format
5. **Token Efficiency**: Using Flash model for cost-effectiveness

## 🔑 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GOOGLE_API_KEY` | Yes | Google Gemini API key |
| `PORT` | No | Server port (default: 8000) |
| `HOST` | No | Server host (default: 0.0.0.0) |
| `LOG_LEVEL` | No | Logging level (default: INFO) |

## 📝 Notes

- The solution uses Gemini 1.5 Flash for optimal balance of speed, cost, and accuracy
- PDF processing requires Poppler to be installed on the system
- Token usage is tracked and returned in the response
- All monetary values are returned as floats
- Page numbers are returned as strings
- Item names are preserved exactly as they appear in the bill

## 🐛 Troubleshooting

**Issue**: `pdf2image` fails
- **Solution**: Install Poppler (see Poppler Installation section)

**Issue**: API key error
- **Solution**: Ensure `GOOGLE_API_KEY` is set in `.env` file

**Issue**: Out of memory on large PDFs
- **Solution**: Consider reducing PDF DPI in `ocr_service.py` (line with `dpi=300`)

## 👥 Contributing

This is a hackathon submission. For any questions or improvements:
1. Ensure all changes maintain the exact API schema
2. Test with the provided training samples
3. Update documentation accordingly

## 📄 License

This project is developed for the HackRx Health Insurance Claims Processing challenge.

## 🙏 Acknowledgments

- Bajaj Health for the problem statement
- Google Gemini API for OCR and extraction capabilities
- FastAPI framework for rapid API development
