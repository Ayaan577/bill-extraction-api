"""
OCR Service - Step A: Extract text from images and PDFs
Uses Google Gemini Vision API for robust text extraction
"""

import os
import base64
import logging
from typing import Dict, List, Any
import google.generativeai as genai
from pathlib import Path
import pdf2image
import io
from PIL import Image

logger = logging.getLogger(__name__)

class OCRService:
    def __init__(self):
        """Initialize OCR service with Gemini API"""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found in environment variables")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        logger.info("OCR Service initialized with Gemini")
    
    async def extract_text(self, document_path: str, file_type: str) -> Dict[str, Any]:
        """
        Extract text from document using OCR
        
        Args:
            document_path: Path to the document file
            file_type: Type of file (pdf, png, jpg, jpeg)
            
        Returns:
            Dictionary containing extracted text per page
        """
        try:
            if file_type == 'pdf':
                return await self._extract_from_pdf(document_path)
            else:
                return await self._extract_from_image(document_path)
        except Exception as e:
            logger.error(f"Error in OCR extraction: {str(e)}")
            raise
    
    async def _extract_from_image(self, image_path: str) -> Dict[str, Any]:
        """Extract text from a single image"""
        try:
            logger.info(f"Extracting text from image: {image_path}")
            
            # Load image
            img = Image.open(image_path)
            
            # Create OCR prompt - focus on accurate text extraction
            ocr_prompt = """You are an expert OCR system. Extract ALL text from this medical bill/invoice image.

CRITICAL INSTRUCTIONS:
1. Extract text EXACTLY as it appears - preserve all numbers, decimals, and formatting
2. Maintain the spatial layout and structure of the document
3. Include ALL visible text including headers, footers, line items, amounts, dates, etc.
4. Pay special attention to:
   - Line item descriptions
   - Quantities
   - Unit prices/rates
   - Amount columns
   - Subtotals and grand totals
   - Page numbers
5. If text is unclear, provide your best interpretation but maintain numeric accuracy
6. Output the text in a structured format that preserves the document layout

Output the extracted text in a clear, organized format."""

            # Generate content with image
            response = self.model.generate_content([ocr_prompt, img])
            
            extracted_text = response.text
            logger.info(f"Successfully extracted text from image (length: {len(extracted_text)})")
            
            return {
                'pages': [
                    {
                        'page_no': '1',
                        'text': extracted_text
                    }
                ],
                'total_pages': 1
            }
            
        except Exception as e:
            logger.error(f"Error extracting text from image: {str(e)}")
            raise
    
    async def _extract_from_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """Extract text from PDF by converting to images first"""
        try:
            logger.info(f"Extracting text from PDF: {pdf_path}")
            
            # Convert PDF to images
            images = pdf2image.convert_from_path(pdf_path, dpi=300)
            logger.info(f"PDF converted to {len(images)} images")
            
            pages = []
            
            # Process each page
            for idx, img in enumerate(images, start=1):
                logger.info(f"Processing page {idx}/{len(images)}")
                
                # Create OCR prompt
                ocr_prompt = f"""You are an expert OCR system. Extract ALL text from page {idx} of this medical bill/invoice.

CRITICAL INSTRUCTIONS:
1. Extract text EXACTLY as it appears - preserve all numbers, decimals, and formatting
2. Maintain the spatial layout and structure of the document
3. Include ALL visible text including headers, footers, line items, amounts, dates, etc.
4. Pay special attention to:
   - Line item descriptions
   - Quantities
   - Unit prices/rates
   - Amount columns
   - Subtotals and grand totals
   - Page numbers
5. If text is unclear, provide your best interpretation but maintain numeric accuracy
6. Output the text in a structured format that preserves the document layout

Output the extracted text in a clear, organized format."""

                # Generate content with image
                response = self.model.generate_content([ocr_prompt, img])
                extracted_text = response.text
                
                pages.append({
                    'page_no': str(idx),
                    'text': extracted_text
                })
                
                logger.info(f"Page {idx} extracted (length: {len(extracted_text)})")
            
            return {
                'pages': pages,
                'total_pages': len(pages)
            }
            
        except Exception as e:
            logger.error(f"Error extracting text from PDF: {str(e)}")
            raise
