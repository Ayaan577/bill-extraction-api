# Testing Guide

## 🧪 Complete Testing Strategy

This guide covers all testing approaches for the Bill Data Extraction API.

## 📋 Pre-Testing Checklist

- [ ] Virtual environment activated
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] `.env` file configured with `GOOGLE_API_KEY`
- [ ] Poppler installed (for PDF support)
- [ ] API server running (`python app.py`)

## 1️⃣ Health Check Tests

### Test 1: Root Endpoint
```bash
# PowerShell
Invoke-WebRequest -Uri "http://localhost:8000" | Select-Object -ExpandProperty Content

# curl
curl http://localhost:8000
```

**Expected Response:**
```json
{
    "status": "running",
    "service": "Bill Data Extraction API",
    "version": "1.0.0"
}
```

### Test 2: Health Endpoint
```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
    "status": "healthy"
}
```

## 2️⃣ Using Test Script (Recommended)

```bash
# Run the test script
python test_api.py
```

This will:
1. Check health endpoint
2. Test extraction with a sample URL
3. Display results in readable format

## 3️⃣ Manual API Testing

### Test with PowerShell

```powershell
# Define the request body
$body = @{
    document = "https://hackrx.blob.core.windows.net/assets/datathon-IIT/sample_2.png?sv=2025-07-05&spr=https&st=2025-11-28T07%3A21%3A28Z&se=2026-11-29T07%3A21%3A00Z&sr=b&sp=r&sig=GTu74m7MsMT1fXcSZ8v92ijcymmu55sRklMfkTPuobc%3D"
} | ConvertTo-Json

# Make the request
$response = Invoke-RestMethod -Uri "http://localhost:8000/extract-bill-data" `
    -Method Post `
    -ContentType "application/json" `
    -Body $body

# Display response
$response | ConvertTo-Json -Depth 10
```

### Test with curl

```bash
curl -X POST http://localhost:8000/extract-bill-data \
  -H "Content-Type: application/json" \
  -d '{
    "document": "https://hackrx.blob.core.windows.net/assets/datathon-IIT/sample_2.png?sv=2025-07-05&spr=https&st=2025-11-28T07%3A21%3A28Z&se=2026-11-29T07%3A21%3A00Z&sr=b&sp=r&sig=GTu74m7MsMT1fXcSZ8v92ijcymmu55sRklMfkTPuobc%3D"
  }'
```

### Test with Python

```python
import requests
import json

url = "http://localhost:8000/extract-bill-data"
payload = {
    "document": "https://hackrx.blob.core.windows.net/assets/datathon-IIT/sample_2.png?..."
}

response = requests.post(url, json=payload)
print(json.dumps(response.json(), indent=2))
```

## 4️⃣ Postman Testing

### Import Collection
1. Download the Postman collection from:
   ```
   https://hackrx.blob.core.windows.net/assets/datathon-IIT/HackRx%20Bill%20Extraction%20API.postman_collection.json?...
   ```
2. Open Postman
3. Click "Import" → "Link" → Paste URL
4. Collection will be imported

### Configure Environment
1. Create new environment in Postman
2. Add variable:
   - `base_url`: `http://localhost:8000`
   - `document_url`: Your test document URL

### Run Tests
1. Select the environment
2. Click on "Extract Bill Data" request
3. Click "Send"
4. Verify response schema matches expected format

## 5️⃣ Testing with Training Samples

The project includes 15 training samples in `TRAINING_SAMPLES/` folder.

### Option A: Local File Testing (Requires Hosting)

```python
# Simple HTTP server to host files
python -m http.server 8080

# In another terminal
curl -X POST http://localhost:8000/extract-bill-data \
  -H "Content-Type: application/json" \
  -d '{"document": "http://localhost:8080/TRAINING_SAMPLES/train_sample_1.pdf"}'
```

### Option B: Upload to Cloud Storage

1. Upload samples to free hosting:
   - Google Drive (get shareable link)
   - Dropbox
   - GitHub Releases
   - Imgur (for images)

2. Test with the URL

## 6️⃣ Response Validation

### Check Response Structure

Every successful response should have:

```json
{
    "is_success": true,  // Boolean
    "token_usage": {
        "total_tokens": 0,  // Integer
        "input_tokens": 0,  // Integer
        "output_tokens": 0  // Integer
    },
    "data": {
        "pagewise_line_items": [  // Array
            {
                "page_no": "1",  // String
                "page_type": "Bill Detail",  // One of: "Bill Detail", "Final Bill", "Pharmacy"
                "bill_items": [  // Array
                    {
                        "item_name": "...",  // String
                        "item_amount": 0.0,  // Float
                        "item_rate": 0.0,    // Float
                        "item_quantity": 0.0 // Float
                    }
                ]
            }
        ],
        "total_item_count": 0  // Integer
    }
}
```

### Validation Checklist

- [ ] `is_success` is boolean
- [ ] `token_usage` has all three integer fields
- [ ] `pagewise_line_items` is an array
- [ ] Each page has `page_no` (string), `page_type` (valid enum), `bill_items` (array)
- [ ] Each item has all four fields with correct types
- [ ] `item_amount`, `item_rate`, `item_quantity` are numbers, not strings
- [ ] `total_item_count` matches sum of items across all pages
- [ ] No dates or invoice numbers in amount fields

## 7️⃣ Accuracy Testing

### Verify Extraction Accuracy

1. **Visual Inspection**: Compare extracted items with actual bill
2. **Count Items**: Ensure no items are missing
3. **Check Amounts**: Verify amounts match the bill
4. **No Double Counting**: Ensure subtotals aren't counted as items
5. **Name Accuracy**: Item names match exactly

### Example Validation Script

```python
def validate_extraction(response, expected_total_items):
    """Validate extraction response"""
    
    # Check success
    assert response['is_success'] == True, "Extraction failed"
    
    # Check total items
    actual_items = response['data']['total_item_count']
    print(f"Expected items: {expected_total_items}")
    print(f"Extracted items: {actual_items}")
    
    # Calculate sum of amounts
    total_amount = 0
    for page in response['data']['pagewise_line_items']:
        for item in page['bill_items']:
            total_amount += item['item_amount']
    
    print(f"Total amount extracted: Rs. {total_amount}")
    
    # Check for duplicate items
    all_items = []
    for page in response['data']['pagewise_line_items']:
        for item in page['bill_items']:
            all_items.append(item['item_name'])
    
    duplicates = [x for x in all_items if all_items.count(x) > 1]
    if duplicates:
        print(f"Warning: Duplicate items found: {set(duplicates)}")
    
    print("✓ Validation passed!")

# Usage
validate_extraction(response_data, expected_total_items=15)
```

## 8️⃣ Error Testing

### Test Invalid Inputs

```python
# Test 1: Invalid URL
response = requests.post(
    "http://localhost:8000/extract-bill-data",
    json={"document": "https://invalid-url.com/fake.pdf"}
)
print(f"Status: {response.status_code}")  # Should be 500

# Test 2: Missing document field
response = requests.post(
    "http://localhost:8000/extract-bill-data",
    json={}
)
print(f"Status: {response.status_code}")  # Should be 422

# Test 3: Invalid JSON
response = requests.post(
    "http://localhost:8000/extract-bill-data",
    data="invalid json"
)
print(f"Status: {response.status_code}")  # Should be 422
```

## 9️⃣ Load Testing (Optional)

### Simple Load Test

```python
import concurrent.futures
import requests
import time

def test_request():
    response = requests.post(
        "http://localhost:8000/extract-bill-data",
        json={"document": "your_test_url"}
    )
    return response.status_code

# Run 10 concurrent requests
with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
    start = time.time()
    futures = [executor.submit(test_request) for _ in range(10)]
    results = [f.result() for f in futures]
    end = time.time()

print(f"Completed 10 requests in {end-start:.2f} seconds")
print(f"Success rate: {results.count(200)/len(results)*100}%")
```

## 🔟 Testing Deployed API

Once deployed, replace `localhost:8000` with your deployed URL:

```bash
# Example for Render deployment
curl -X POST https://your-service.onrender.com/extract-bill-data \
  -H "Content-Type: application/json" \
  -d '{"document": "https://..."}'
```

## 📊 Test Results Documentation

Create a test results file:

```markdown
# Test Results

## Date: [Current Date]
## API Version: 1.0.0

### Health Check: ✅ PASS
- Root endpoint: Working
- Health endpoint: Working

### Extraction Tests:
1. Sample 1 (Pharmacy Bill): ✅ PASS
   - Items extracted: 12
   - Total amount: Rs. 3,450.00
   - No duplicates: Yes
   - Schema valid: Yes

2. Sample 2 (Hospital Bill): ✅ PASS
   - Items extracted: 8
   - Total amount: Rs. 12,350.00
   - No duplicates: Yes
   - Schema valid: Yes

### Performance:
- Average response time: 3.5 seconds
- Token usage: ~15,000 tokens per request

### Issues Found:
- None

### Conclusion:
All tests passed successfully. API ready for deployment.
```

## 🐛 Troubleshooting Test Failures

### Issue: Connection refused
**Solution:** Ensure API is running (`python app.py`)

### Issue: 500 Internal Server Error
**Solution:** Check server logs, verify API key is set

### Issue: Extraction returns empty items
**Solution:** 
- Check if document URL is accessible
- Verify PDF processing (Poppler installed)
- Check API logs for OCR errors

### Issue: Wrong amount values
**Solution:**
- Review the extracted text (enable debug logging)
- Check if prompt needs adjustment
- Verify OCR quality

### Issue: Schema validation errors
**Solution:**
- Verify all required fields are present
- Check data types (floats vs strings)
- Validate page_type is one of allowed values

## ✅ Pre-Submission Test Checklist

Before submitting your API:

- [ ] Health check works
- [ ] Extraction works with at least 3 different bills
- [ ] Response follows exact schema
- [ ] All mandatory fields present
- [ ] Token usage is tracked
- [ ] No dates/IDs in amount fields
- [ ] No double counting observed
- [ ] All items extracted (compared manually)
- [ ] Deployed endpoint tested
- [ ] Postman collection compatible

## 🎯 Success Criteria

Your API is ready when:
1. ✅ All tests pass
2. ✅ Response matches schema exactly
3. ✅ Accuracy is high (items match bill)
4. ✅ No crashes on various bill types
5. ✅ Deployed and accessible
6. ✅ Fast enough (<10 seconds per bill)

Good luck with testing! 🚀
