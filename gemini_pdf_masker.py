#!/usr/bin/env python3
"""
GEMINI PDF MASKER - Masks only text detected by Gemini AI
This implementation uses Gemini for PII detection and masks only the detected text
"""

import fitz
import pytesseract
from PIL import Image
import io
import os
import re
import json
import logging
from typing import Dict, List, Tuple, Any
import google.generativeai as genai

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GeminiPDFMasker:
    def __init__(self, gemini_api_key: str = None):
        """Initialize the Gemini PDF masker"""
        pytesseract.pytesseract.tesseract_cmd = '/opt/homebrew/bin/tesseract'
        
        # Initialize Gemini
        self.gemini_model = None
        if gemini_api_key:
            try:
                genai.configure(api_key=gemini_api_key)
                self.gemini_model = genai.GenerativeModel('gemini-2.0-flash-exp')
                logger.info("Gemini model initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize Gemini: {e}")
        else:
            logger.warning("No Gemini API key provided")
        
        logger.info("Gemini PDF Masker initialized")
    
    def mask_pdf_with_gemini(self, input_pdf: str, output_pdf: str) -> Dict[str, Any]:
        """
        Mask PDF using only Gemini-detected PII
        """
        logger.info(f"Masking PDF with Gemini detection: {input_pdf}")
        
        try:
            # Open the PDF
            doc = fitz.open(input_pdf)
            
            # Process each page
            total_masked = 0
            page_results = []
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                logger.info(f"Processing page {page_num + 1}")
                
                # Extract text from page
                page_text = self._extract_page_text(page)
                
                if not page_text.strip():
                    logger.warning(f"No text found on page {page_num + 1}")
                    continue
                
                # Detect PII using Gemini
                pii_detected = self._detect_pii_with_gemini(page_text)
                
                if not pii_detected:
                    logger.info(f"No PII detected by Gemini on page {page_num + 1}")
                    page_results.append({
                        'page': page_num + 1,
                        'pii_detected': {},
                        'masked_count': 0
                    })
                    continue
                
                # Mask only Gemini-detected PII
                masked_count = self._mask_gemini_detected_pii(page, page_text, pii_detected)
                total_masked += masked_count
                
                page_results.append({
                    'page': page_num + 1,
                    'pii_detected': pii_detected,
                    'masked_count': masked_count
                })
                
                logger.info(f"Page {page_num + 1}: Masked {masked_count} PII items")
            
            # Save the masked PDF
            doc.save(output_pdf)
            doc.close()
            
            logger.info(f"Masked PDF saved: {output_pdf}")
            logger.info(f"Total PII items masked: {total_masked}")
            
            return {
                'success': True,
                'output_path': output_pdf,
                'total_masked': total_masked,
                'page_results': page_results,
                'message': f'PDF successfully masked with {total_masked} Gemini-detected PII items'
            }
            
        except Exception as e:
            logger.error(f"Masking failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _extract_page_text(self, page) -> str:
        """Extract text from PDF page"""
        try:
            # Try direct text extraction first
            direct_text = page.get_text()
            
            if len(direct_text.strip()) > 50:
                logger.debug("Using direct text extraction")
                return direct_text
            else:
                logger.debug("Using OCR for text extraction")
                # Convert to image and use OCR
                mat = fitz.Matrix(2.0, 2.0)  # High resolution
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes('png')
                img = Image.open(io.BytesIO(img_data))
                
                # Extract text using OCR
                ocr_text = pytesseract.image_to_string(img)
                return ocr_text
                
        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
            return ""
    
    def _detect_pii_with_gemini(self, text: str) -> Dict[str, List[str]]:
        """Detect PII using Gemini AI"""
        if not self.gemini_model:
            logger.warning("Gemini model not available")
            return {}
        
        try:
            logger.info("Using Gemini for PII detection")
            prompt = f"""
            Analyze the following text and identify all Personally Identifiable Information (PII) and sensitive data.
            Return ONLY a JSON object with the following structure (no markdown formatting, no code blocks):
            {{
                "names": ["list of person names"],
                "emails": ["list of email addresses"],
                "phones": ["list of phone numbers"],
                "addresses": ["list of addresses"],
                "ssn": ["list of social security numbers"],
                "credit_cards": ["list of credit card numbers"],
                "dates_of_birth": ["list of birth dates"],
                "client_names": ["list of company/client names"],
                "other_pii": ["list of other sensitive information"]
            }}
            
            Text to analyze:
            {text}
            
            Return only the JSON object, no additional text or formatting.
            """
            
            response = self.gemini_model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Clean up response text to extract JSON
            if '```json' in response_text:
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif '```' in response_text:
                response_text = response_text.split('```')[1].split('```')[0].strip()
            
            result = json.loads(response_text)
            
            # Filter out empty categories
            filtered_result = {k: v for k, v in result.items() if v and len(v) > 0}
            
            total_pii = sum(len(items) for items in filtered_result.values())
            logger.info(f"Gemini detected {total_pii} PII items")
            
            return filtered_result
            
        except Exception as e:
            logger.error(f"Gemini PII detection failed: {e}")
            return {}
    
    def _mask_gemini_detected_pii(self, page, page_text: str, pii_detected: Dict[str, List[str]]) -> int:
        """Mask only the PII detected by Gemini"""
        masked_count = 0
        
        try:
            # Get text instances with coordinates
            text_instances = page.get_text("dict")
            
            # Mask each Gemini-detected PII item
            for pii_type, pii_values in pii_detected.items():
                for pii_value in pii_values:
                    # Clean the PII value for better matching
                    clean_pii = pii_value.strip()
                    
                    # Find and mask this specific PII item
                    masked_count += self._mask_specific_pii_item(page, text_instances, clean_pii, pii_type)
            
            # Apply redactions
            page.apply_redactions()
            
        except Exception as e:
            logger.error(f"Failed to mask Gemini-detected PII: {e}")
        
        return masked_count
    
    def _mask_specific_pii_item(self, page, text_instances: Dict, pii_item: str, pii_type: str) -> int:
        """Mask a specific PII item found by Gemini with improved precision"""
        masked_count = 0
        
        try:
            # Method 1: Direct text search with coordinates
            text_instances_found = page.search_for(pii_item)
            for inst in text_instances_found:
                rect = fitz.Rect(inst)
                # Only mask if rectangle is reasonable size (not too large or too small)
                page_width = page.rect.width
                page_height = page.rect.height
                
                # Check if rectangle is reasonable size
                if (rect.width < page_width * 0.5 and rect.height < page_height * 0.5 and 
                    rect.width > 5 and rect.height > 5):
                    page.add_redact_annot(rect, fill=(0, 0, 0))
                    logger.debug(f"Masked {pii_type}: {pii_item} at {inst}")
                    masked_count += 1
                else:
                    logger.warning(f"Skipping masking {pii_item} - rectangle too large/small: {rect.width}x{rect.height}")
            
            # Method 2: Coordinate-based masking using text instances
            if masked_count == 0:
                masked_count += self._mask_using_text_instances(page, text_instances, pii_item, pii_type)
            
            # Method 3: Partial matching for complex PII
            if masked_count == 0:
                masked_count += self._mask_partial_matches(page, text_instances, pii_item, pii_type)
            
        except Exception as e:
            logger.error(f"Failed to mask specific PII item {pii_item}: {e}")
        
        return masked_count
    
    def _mask_using_text_instances(self, page, text_instances: Dict, pii_item: str, pii_type: str) -> int:
        """Mask using text instances dictionary with improved precision"""
        masked_count = 0
        
        try:
            page_width = page.rect.width
            page_height = page.rect.height
            
            for block in text_instances.get("blocks", []):
                if "lines" in block:
                    for line in block["lines"]:
                        for span in line["spans"]:
                            span_text = span["text"]
                            
                            # Check for exact match or partial match
                            if pii_item.lower() in span_text.lower():
                                # Get bounding box
                                bbox = span["bbox"]  # [x0, y0, x1, y1]
                                
                                # Calculate rectangle dimensions
                                rect_width = bbox[2] - bbox[0]
                                rect_height = bbox[3] - bbox[1]
                                
                                # Validate rectangle size
                                if (rect_width < page_width * 0.5 and rect_height < page_height * 0.5 and 
                                    rect_width > 5 and rect_height > 5):
                                    
                                    # Create redaction rectangle
                                    rect = fitz.Rect(bbox[0], bbox[1], bbox[2], bbox[3])
                                    
                                    # Add redaction annotation
                                    page.add_redact_annot(rect, fill=(0, 0, 0))
                                    masked_count += 1
                                    logger.debug(f"Masked {pii_type}: {pii_item} using text instances at {bbox}")
                                else:
                                    logger.warning(f"Skipping masking {pii_item} - span too large/small: {rect_width}x{rect_height}")
        
        except Exception as e:
            logger.error(f"Failed to mask using text instances: {e}")
        
        return masked_count
    
    def _mask_partial_matches(self, page, text_instances: Dict, pii_item: str, pii_type: str) -> int:
        """Mask using partial matching for complex PII"""
        masked_count = 0
        
        try:
            # Clean PII for partial matching
            clean_pii_no_spaces = re.sub(r'[^\w@.-]', '', pii_item)
            
            if clean_pii_no_spaces != pii_item:
                text_instances_found = page.search_for(clean_pii_no_spaces)
                for inst in text_instances_found:
                    rect = fitz.Rect(inst)
                    # Only mask if rectangle is reasonable size (not too large)
                    if rect.width < page.rect.width * 0.8 and rect.height < page.rect.height * 0.8:
                        page.add_redact_annot(rect, fill=(0, 0, 0))
                        logger.debug(f"Masked {pii_type}: {pii_item} (partial match) at {inst}")
                        masked_count += 1
        
        except Exception as e:
            logger.error(f"Failed to mask partial matches: {e}")
        
        return masked_count

def main():
    """Test the Gemini PDF masker"""
    print("🤖 GEMINI PDF MASKER - Masks only Gemini-detected PII")
    print("=" * 60)
    
    # Get Gemini API key
    gemini_api_key = os.getenv('GEMINI_API_KEY')
    if not gemini_api_key:
        print("❌ Please set GEMINI_API_KEY environment variable")
        return
    
    # Test with demo PDF
    input_pdf = "demo_pii_document.pdf"
    output_pdf = "demo_pii_document_GEMINI_MASKED.pdf"
    
    if not os.path.exists(input_pdf):
        print(f"❌ Input PDF not found: {input_pdf}")
        return
    
    # Initialize masker
    masker = GeminiPDFMasker(gemini_api_key)
    
    # Mask the PDF
    print(f"📄 Masking: {input_pdf}")
    print(f"📄 Output: {output_pdf}")
    
    results = masker.mask_pdf_with_gemini(input_pdf, output_pdf)
    
    if results['success']:
        print(f"✅ SUCCESS! PDF masked with Gemini-detected PII only!")
        print(f"📁 Output: {results['output_path']}")
        print(f"🔢 Total PII items masked: {results['total_masked']}")
        
        # Show page-by-page results
        for page_result in results['page_results']:
            if page_result['masked_count'] > 0:
                print(f"  Page {page_result['page']}: {page_result['masked_count']} items masked")
                for pii_type, items in page_result['pii_detected'].items():
                    if items:
                        print(f"    {pii_type}: {len(items)} items")
        
        # Verify the masking worked
        try:
            doc = fitz.open(output_pdf)
            page = doc[0]
            text = page.get_text()
            doc.close()
            
            print(f"📊 Verification:")
            print(f"  Text length: {len(text)} characters")
            
            if len(text) < 500:  # Should be reduced due to masking
                print("✅ PDF appears to be properly masked!")
            else:
                print("⚠️  PDF may not be fully masked")
                
        except Exception as e:
            print(f"❌ Verification failed: {e}")
            
    else:
        print(f"❌ Masking failed: {results['error']}")

if __name__ == "__main__":
    main()
