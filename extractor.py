import os
import tempfile
import requests
import json
import google.generativeai as genai
from models import BillExtractionResponse, TokenUsage, ExtractionData, PageLineItems, BillItem
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

def download_file(url: str) -> str:
    """Downloads a file from a URL to a temporary file and returns the path."""
    try:
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        # Determine extension from url or content-type, default to .tmp
        # Simple heuristic for now
        ext = ".tmp"
        if ".pdf" in url.lower():
            ext = ".pdf"
        elif ".png" in url.lower():
            ext = ".png"
        elif ".jpg" in url.lower() or ".jpeg" in url.lower():
            ext = ".jpg"

        with tempfile.NamedTemporaryFile(delete=False, suffix=ext) as tmp_file:
            for chunk in response.iter_content(chunk_size=8192):
                tmp_file.write(chunk)
            return tmp_file.name
    except Exception as e:
        raise Exception(f"Failed to download file: {str(e)}")

def process_document(document_url: str) -> BillExtractionResponse:
    """
    Downloads the document, sends it to Gemini for extraction, 
    and returns the structured response.
    """
    if not GEMINI_API_KEY:
         return BillExtractionResponse(
            is_success=False,
            token_usage=TokenUsage(total_tokens=0, input_tokens=0, output_tokens=0),
            data=ExtractionData(pagewise_line_items=[], total_item_count=0)
        )

    temp_file_path = None
    try:
        temp_file_path = download_file(document_url)
        
        # Upload to Gemini
        # Gemini 1.5 Flash is good for this
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        uploaded_file = genai.upload_file(temp_file_path)
        
        # Wait for processing if it's a PDF (though usually fast)
        import time
        while uploaded_file.state.name == "PROCESSING":
            time.sleep(1)
            uploaded_file = genai.get_file(uploaded_file.name)
            
        if uploaded_file.state.name == "FAILED":
             raise Exception("Gemini file processing failed.")

        prompt = """
        You are an expert data extraction assistant for medical bills.
        Your task is to extract line item details from the provided bill document.
        
        The document may contain multiple pages.
        
        Output strictly valid JSON following this structure:
        {
            "pagewise_line_items": [
            {
                "page_no": "string (e.g., '1', '2')",
                "page_type": "Bill Detail | Final Bill | Pharmacy",
                "bill_items": [
                {
                    "item_name": "string (Exactly as mentioned in the bill)",
                    "item_amount": float (Net Amount of the item post discounts),
                    "item_rate": float (Exactly as mentioned in the bill),
                    "item_quantity": float (Exactly as mentioned in the bill)
                }
                ]
            }
            ],
            "total_item_count": integer (Count of items across all pages)
        }
        
        IMPORTANT RULES:
        1. Do NOT miss any line item.
        2. Do NOT double count. If a summary page repeats items, identify the 'Bill Detail' pages vs 'Final Bill' pages carefully. Usually 'Bill Detail' has the granular items.
        3. 'item_amount' must be a number. Do NOT interpret dates (e.g., 12/05/2023) or Invoice Numbers as amounts.
        4. If a value is missing, use 0.0 for numbers and "" for strings, but try to find it.
        5. Return ONLY the JSON. No markdown formatting like ```json ... ```.
        """

        response = model.generate_content([prompt, uploaded_file])
        
        # Clean up response text if it contains markdown
        text_response = response.text.strip()
        if text_response.startswith("```json"):
            text_response = text_response[7:]
        if text_response.endswith("```"):
            text_response = text_response[:-3]
        
        try:
            data_dict = json.loads(text_response)
        except json.JSONDecodeError:
            # Fallback or retry logic could go here
            raise Exception("Failed to parse LLM response as JSON")

        # Calculate token usage (approximate if not provided directly in a simple way, 
        # but usage_metadata is available in newer SDK versions)
        input_tokens = response.usage_metadata.prompt_token_count
        output_tokens = response.usage_metadata.candidates_token_count
        total_tokens = response.usage_metadata.total_token_count

        # Validate with Pydantic to ensure types
        # We might need to cast some things if LLM messed up, but let's try direct mapping first
        extraction_data = ExtractionData(**data_dict)

        return BillExtractionResponse(
            is_success=True,
            token_usage=TokenUsage(
                total_tokens=total_tokens,
                input_tokens=input_tokens,
                output_tokens=output_tokens
            ),
            data=extraction_data
        )

    except Exception as e:
        print(f"Error processing document: {e}")
        return BillExtractionResponse(
            is_success=False,
            token_usage=TokenUsage(total_tokens=0, input_tokens=0, output_tokens=0),
            data=ExtractionData(pagewise_line_items=[], total_item_count=0)
        )
    finally:
        if temp_file_path and os.path.exists(temp_file_path):
            os.unlink(temp_file_path)

