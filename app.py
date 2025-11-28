"""
Bill Data Extraction API
Health Insurance Claims Processing - OPD & IPD Bills
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, HttpUrl
from typing import List, Optional, Literal
import logging
from dotenv import load_dotenv
import os

from services.ocr_service import OCRService
from services.extraction_service import ExtractionService
from utils.document_handler import DocumentHandler

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Load environment variables from .env if present
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Bill Data Extraction API",
    description="Extracts line item details and totals from medical bills",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models for request/response
class BillExtractionRequest(BaseModel):
    document: str = Field(..., description="URL to the bill document (image or PDF)")

class BillItem(BaseModel):
    item_name: str = Field(..., description="Exactly as mentioned in the bill")
    item_amount: float = Field(..., description="Net Amount of the item post discounts")
    item_rate: float = Field(..., description="Exactly as mentioned in the bill")
    item_quantity: float = Field(..., description="Exactly as mentioned in the bill")

class PageWiseLineItems(BaseModel):
    page_no: str = Field(..., description="Page number")
    page_type: Literal["Bill Detail", "Final Bill", "Pharmacy"] = Field(..., description="Type of page")
    bill_items: List[BillItem] = Field(default_factory=list, description="List of bill items on this page")

class TokenUsage(BaseModel):
    total_tokens: int = Field(..., description="Cumulative tokens from all LLM calls")
    input_tokens: int = Field(..., description="Cumulative input tokens")
    output_tokens: int = Field(..., description="Cumulative output tokens")

class ExtractionData(BaseModel):
    pagewise_line_items: List[PageWiseLineItems] = Field(..., description="Page-wise line items")
    total_item_count: int = Field(..., description="Count of items across all pages")

class BillExtractionResponse(BaseModel):
    is_success: bool = Field(..., description="Success status")
    token_usage: TokenUsage = Field(..., description="Token usage information")
    data: ExtractionData = Field(..., description="Extracted bill data")

# Initialize services (after env loaded)
ocr_service = OCRService()
extraction_service = ExtractionService()
document_handler = DocumentHandler()

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "running",
        "service": "Bill Data Extraction API",
        "version": "1.0.0"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}

@app.post("/extract-bill-data", response_model=BillExtractionResponse)
async def extract_bill_data(request: BillExtractionRequest):
    """
    Extract line item details and totals from a bill document
    
    Args:
        request: Contains the document URL
        
    Returns:
        Structured bill data with line items and totals
    """
    try:
        logger.info(f"Received extraction request for document: {request.document}")
        
        # Step 1: Download the document
        logger.info("Step 1: Downloading document...")
        document_path, file_type = await document_handler.download_document(request.document)
        logger.info(f"Document downloaded: {document_path} (type: {file_type})")
        
        # Step 2: Extract text using OCR
        logger.info("Step 2: Performing OCR on document...")
        ocr_result = await ocr_service.extract_text(document_path, file_type)
        logger.info(f"OCR completed. Extracted {len(ocr_result.get('pages', []))} pages")
        
        # Step 3: Extract structured data using LLM
        logger.info("Step 3: Extracting structured data using LLM...")
        extraction_result = await extraction_service.extract_bill_data(ocr_result)
        logger.info(f"Extraction completed. Found {extraction_result['data']['total_item_count']} items")
        
        # Clean up downloaded file
        document_handler.cleanup(document_path)
        
        # Return response
        response = BillExtractionResponse(**extraction_result)
        logger.info("Successfully completed extraction")
        return response
        
    except Exception as e:
        logger.error(f"Error processing document: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Error processing document: {str(e)}"
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
