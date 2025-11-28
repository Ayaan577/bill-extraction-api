"""
Extraction Service - Step B: Extract structured data from OCR text
Uses Google Gemini to parse text and extract line items with validation
"""

import os
import json
import logging
from typing import Dict, List, Any
import google.generativeai as genai
import re

logger = logging.getLogger(__name__)

class ExtractionService:
    def __init__(self):
        """Initialize extraction service with Gemini API"""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        # Use Flash model for faster processing with good accuracy
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        logger.info("Extraction Service initialized with Gemini")
    
    async def extract_bill_data(self, ocr_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract structured bill data from OCR text
        
        Args:
            ocr_result: Dictionary containing OCR extracted text per page
            
        Returns:
            Structured bill data following the required schema
        """
        try:
            pages = ocr_result.get('pages', [])
            if not pages:
                raise ValueError("No pages found in OCR result")
            
            logger.info(f"Processing {len(pages)} pages for extraction")
            
            # Track token usage
            total_input_tokens = 0
            total_output_tokens = 0
            
            # Process all pages together for better context
            all_pages_text = self._prepare_text_for_extraction(pages)
            
            # Create extraction prompt
            extraction_prompt = self._create_extraction_prompt(all_pages_text, len(pages))
            
            # Generate structured data
            response = self.model.generate_content(extraction_prompt)
            
            # Track tokens (approximate if not available in response)
            total_input_tokens += len(extraction_prompt.split()) * 1.3  # rough estimate
            total_output_tokens += len(response.text.split()) * 1.3
            
            # Parse the JSON response
            extracted_data = self._parse_llm_response(response.text)
            
            # Validate and format the response
            formatted_response = self._format_response(
                extracted_data,
                int(total_input_tokens),
                int(total_output_tokens)
            )
            
            logger.info(f"Successfully extracted {formatted_response['data']['total_item_count']} items")
            return formatted_response
            
        except Exception as e:
            logger.error(f"Error in extraction: {str(e)}")
            raise
    
    def _prepare_text_for_extraction(self, pages: List[Dict]) -> str:
        """Prepare text from all pages for extraction"""
        combined_text = ""
        for page in pages:
            page_no = page.get('page_no', 'unknown')
            text = page.get('text', '')
            combined_text += f"\n\n=== PAGE {page_no} ===\n{text}\n"
        return combined_text
    
    def _create_extraction_prompt(self, text: str, total_pages: int) -> str:
        """Create detailed extraction prompt with examples"""
        prompt = f"""You are an expert at extracting structured data from medical bills and invoices for health insurance claims processing.

INPUT TEXT FROM {total_pages} PAGE(S):
{text}

YOUR TASK:
Extract ALL line items from this bill/invoice and structure them according to the exact JSON schema provided below.

CRITICAL REQUIREMENTS:

1. **IDENTIFY MONETARY VALUES ONLY**: 
   - item_amount, item_rate, and item_quantity should ONLY contain actual monetary/numeric values
   - DO NOT put Invoice Numbers, Dates, Times, or IDs in amount fields
   - Example: "Invoice #12345" is NOT an amount, "25.00" IS an amount

2. **LINE ITEMS IDENTIFICATION**:
   - Extract EVERY line item from the bill (services, medicines, procedures, tests, consultations, etc.)
   - Each line item typically has: name/description, quantity, rate/price, and amount
   - Common patterns: "Item Name | Qty | Rate | Amount" or "Description - Rs. XXX"

3. **AMOUNTS EXTRACTION**:
   - item_amount: Net amount AFTER any discounts (the final amount for that line item)
   - item_rate: Unit price or rate per item
   - item_quantity: Number of units
   - If quantity is not mentioned, assume 1.0
   - Use 0.0 for missing numeric values, never use text or IDs

4. **AVOID DOUBLE COUNTING**:
   - Do NOT include subtotal rows as separate line items
   - Do NOT include the grand total as a line item
   - Only include actual items/services rendered

5. **PAGE TYPE CLASSIFICATION**:
   - "Bill Detail": Pages with detailed line items and descriptions
   - "Final Bill": Summary page with totals, patient info, payment details
   - "Pharmacy": Pharmacy/medicine specific bills

6. **ACCURACY**:
   - Extract item names EXACTLY as written in the bill
   - Preserve all decimal points in amounts
   - Include all items - missing items is worse than minor errors

OUTPUT FORMAT (STRICT JSON):
```json
{{
  "pagewise_line_items": [
    {{
      "page_no": "1",
      "page_type": "Bill Detail",
      "bill_items": [
        {{
          "item_name": "Consultation Charges",
          "item_amount": 500.0,
          "item_rate": 500.0,
          "item_quantity": 1.0
        }},
        {{
          "item_name": "Blood Test - CBC",
          "item_amount": 350.0,
          "item_rate": 350.0,
          "item_quantity": 1.0
        }}
      ]
    }}
  ]
}}
```

IMPORTANT NOTES:
- Output ONLY the JSON, no additional text
- Ensure all numeric fields are numbers (float), not strings
- page_no should be a string
- page_type must be one of: "Bill Detail", "Final Bill", or "Pharmacy"
- If a page has no line items (like a cover page), include it with empty bill_items array

Now extract the data from the bill:"""
        
        return prompt
    
    def _parse_llm_response(self, response_text: str) -> Dict[str, Any]:
        """Parse the LLM response and extract JSON"""
        try:
            # Try to extract JSON from markdown code blocks
            json_match = re.search(r'```json\s*(.*?)\s*```', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # Try to find JSON directly
                json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
                if json_match:
                    json_str = json_match.group(0)
                else:
                    json_str = response_text
            
            # Parse JSON
            data = json.loads(json_str)
            return data
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON response: {str(e)}")
            logger.error(f"Response text: {response_text[:500]}")
            raise ValueError(f"Invalid JSON response from LLM: {str(e)}")
    
    def _format_response(
        self,
        extracted_data: Dict[str, Any],
        input_tokens: int,
        output_tokens: int
    ) -> Dict[str, Any]:
        """Format the response according to the required schema"""
        try:
            # Get pagewise line items
            pagewise_line_items = extracted_data.get('pagewise_line_items', [])
            
            # Calculate total item count
            total_item_count = 0
            for page in pagewise_line_items:
                total_item_count += len(page.get('bill_items', []))
            
            # Validate and clean the data
            cleaned_pages = []
            for page in pagewise_line_items:
                cleaned_page = {
                    'page_no': str(page.get('page_no', '1')),
                    'page_type': page.get('page_type', 'Bill Detail'),
                    'bill_items': []
                }
                
                # Validate page_type
                if cleaned_page['page_type'] not in ['Bill Detail', 'Final Bill', 'Pharmacy']:
                    cleaned_page['page_type'] = 'Bill Detail'
                
                # Clean bill items
                for item in page.get('bill_items', []):
                    cleaned_item = {
                        'item_name': str(item.get('item_name', '')),
                        'item_amount': float(item.get('item_amount', 0.0)),
                        'item_rate': float(item.get('item_rate', 0.0)),
                        'item_quantity': float(item.get('item_quantity', 1.0))
                    }
                    cleaned_page['bill_items'].append(cleaned_item)
                
                cleaned_pages.append(cleaned_page)
            
            # Build final response
            response = {
                'is_success': True,
                'token_usage': {
                    'total_tokens': input_tokens + output_tokens,
                    'input_tokens': input_tokens,
                    'output_tokens': output_tokens
                },
                'data': {
                    'pagewise_line_items': cleaned_pages,
                    'total_item_count': total_item_count
                }
            }
            
            return response
            
        except Exception as e:
            logger.error(f"Error formatting response: {str(e)}")
            raise
