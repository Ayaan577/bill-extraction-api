from fastapi import FastAPI, HTTPException
from models import BillExtractionRequest, BillExtractionResponse
from extractor import process_document
import uvicorn

app = FastAPI(title="Bill Extraction API")

@app.post("/extract-bill-data", response_model=BillExtractionResponse)
async def extract_bill_data(request: BillExtractionRequest):
    """
    Extracts line item data and totals from a bill document (PDF/Image).
    """
    try:
        response = process_document(request.document)
        if not response.is_success:
            # We still return 200 as per the spec "If Status code 200 ... then true"
            # But if it failed internally, we might want to signal that in the body
            pass 
        return response
    except Exception as e:
        # Log error
        print(f"Server error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
