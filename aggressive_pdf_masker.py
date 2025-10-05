#!/usr/bin/env python3
"""
Aggressive PDF Masker - Comprehensive PII Masking
This script provides aggressive masking for PDFs to ensure all PII is properly redacted.
"""

import fitz
import pytesseract
from PIL import Image
import io
import os
import re
import logging
from typing import Dict, List, Tuple, Any
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AggressivePDFMasker:
    def __init__(self):
        # Configure Tesseract path (adjust for your system)
        pytesseract.pytesseract.tesseract_cmd = '/opt/homebrew/bin/tesseract'
        logger.info("Aggressive PDF Masker initialized")

    def mask_pdf_aggressively(self, input_pdf: str, output_pdf: str) -> Dict[str, Any]:
        """
        Aggressively mask all PII in a PDF using multiple methods
        """
        logger.info(f"Aggressively masking PDF: {input_pdf}")
        
        try:
            doc = fitz.open(input_pdf)
            total_masked_items = 0
            masking_summary = {}
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                logger.info(f"Processing page {page_num + 1}")
                
                # Get page text to determine if it's text-based or image-based
                page_text = page.get_text()
                
                if len(page_text.strip()) > 50:
                    # Text-based PDF
                    logger.info(f"Page {page_num + 1}: Text-based PDF")
                    masked_count = self._mask_text_based_page_aggressively(page, page_text)
                else:
                    # Image-based PDF
                    logger.info(f"Page {page_num + 1}: Image-based PDF")
                    masked_count = self._mask_image_based_page_aggressively(page)
                
                masking_summary[f'page_{page_num}'] = masked_count
                total_masked_items += masked_count
                logger.info(f"Masked {masked_count} items on page {page_num + 1}")
            
            # Save the masked PDF
            doc.save(output_pdf)
            doc.close()
            
            logger.info(f"Aggressively masked PDF saved: {output_pdf}")
            
            # Verify masking by checking text content
            masked_doc = fitz.open(output_pdf)
            masked_text = ""
            for page in masked_doc:
                masked_text += page.get_text()
            masked_doc.close()
            
            return {
                "success": True,
                "output_path": output_pdf,
                "total_masked_items": total_masked_items,
                "masking_summary": masking_summary,
                "original_text_length": len(page_text) if 'page_text' in locals() else 0,
                "masked_text_length": len(masked_text),
                "masking_effectiveness": f"{((len(page_text) - len(masked_text)) / len(page_text) * 100):.1f}%" if 'page_text' in locals() and len(page_text) > 0 else "N/A"
            }
            
        except Exception as e:
            logger.error(f"Aggressive masking failed: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def _mask_text_based_page_aggressively(self, page, page_text: str) -> int:
        """Aggressively mask text-based PDF page"""
        masked_count = 0
        
        # Define comprehensive PII patterns
        pii_patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'\b(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',
            'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'date_of_birth': r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            'address_number': r'\b\d+\s+[A-Za-z\s]+\s+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)\b',
            'zip_code': r'\b\d{5}(?:-\d{4})?\b',
            'name_pattern': r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b',  # First Last name pattern
        }
        
        # Apply each pattern
        for pattern_name, pattern in pii_patterns.items():
            matches = re.finditer(pattern, page_text, re.IGNORECASE)
            for match in matches:
                # Get the bounding box for this text
                text_instances = page.search_for(match.group())
                for inst in text_instances:
                    rect = fitz.Rect(inst)
                    page.add_redact_annot(rect, fill=(0, 0, 0))
                    masked_count += 1
                    logger.debug(f"Masked {pattern_name}: {match.group()}")
        
        # Additional aggressive masking for common PII words
        common_pii_words = [
            'name', 'email', 'phone', 'address', 'ssn', 'social security',
            'credit card', 'date of birth', 'dob', 'birth', 'age',
            'driver license', 'passport', 'id number', 'account number'
        ]
        
        for word in common_pii_words:
            text_instances = page.search_for(word)
            for inst in text_instances:
                rect = fitz.Rect(inst)
                page.add_redact_annot(rect, fill=(0, 0, 0))
                masked_count += 1
        
        # Apply redactions
        page.apply_redactions()
        
        return masked_count
    
    def _mask_image_based_page_aggressively(self, page) -> int:
        """Aggressively mask image-based PDF page using OCR"""
        try:
            # Convert page to high-resolution image
            mat = fitz.Matrix(3.0, 3.0)
            pix = page.get_pixmap(matrix=mat)
            img_data = pix.tobytes('png')
            img = Image.open(io.BytesIO(img_data))
            
            # Get OCR data with coordinates
            ocr_config = '--oem 3 --psm 6'
            ocr_data = pytesseract.image_to_data(img, config=ocr_config, output_type=pytesseract.Output.DICT)
            
            masked_count = 0
            
            # Define PII patterns for OCR text
            pii_patterns = {
                'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
                'phone': r'\b(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',
                'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
                'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
                'date_of_birth': r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
                'zip_code': r'\b\d{5}(?:-\d{4})?\b',
            }
            
            # Combine all OCR text
            full_text = ' '.join([word for word in ocr_data['text'] if word.strip()])
            
            # Apply each pattern
            for pattern_name, pattern in pii_patterns.items():
                matches = re.finditer(pattern, full_text, re.IGNORECASE)
                for match in matches:
                    # Find the word indices that contain this match
                    char_count = 0
                    word_start_idx = 0
                    word_end_idx = 0
                    
                    for i, word in enumerate(ocr_data['text']):
                        if char_count <= match.start() < char_count + len(word):
                            word_start_idx = i
                            break
                        char_count += len(word) + 1
                    
                    char_count = 0
                    for i, word in enumerate(ocr_data['text']):
                        char_count += len(word) + 1
                        if char_count > match.end():
                            word_end_idx = i
                            break
                    
                    # Create bounding box
                    if word_start_idx < len(ocr_data['left']):
                        x = min(ocr_data['left'][i] for i in range(word_start_idx, min(word_end_idx + 1, len(ocr_data['left']))))
                        y = min(ocr_data['top'][i] for i in range(word_start_idx, min(word_end_idx + 1, len(ocr_data['top']))))
                        w = max(ocr_data['left'][i] + ocr_data['width'][i] for i in range(word_start_idx, min(word_end_idx + 1, len(ocr_data['left'])))) - x
                        h = max(ocr_data['top'][i] + ocr_data['height'][i] for i in range(word_start_idx, min(word_end_idx + 1, len(ocr_data['top'])))) - y
                        
                        # Scale to PDF coordinates
                        scale_x = page.rect.width / img.width
                        scale_y = page.rect.height / img.height
                        
                        pdf_x = x * scale_x
                        pdf_y = y * scale_y
                        pdf_w = w * scale_x
                        pdf_h = h * scale_y
                        
                        # Create redaction rectangle
                        rect = fitz.Rect(pdf_x, pdf_y, pdf_x + pdf_w, pdf_y + pdf_h)
                        page.add_redact_annot(rect, fill=(0, 0, 0))
                        
                        masked_count += 1
                        logger.debug(f"Masked {pattern_name}: {match.group()}")
            
            # Apply redactions
            page.apply_redactions()
            
            return masked_count
            
        except Exception as e:
            logger.error(f"Failed to mask image-based page: {e}")
            return 0

def main():
    """Test the aggressive PDF masker"""
    masker = AggressivePDFMasker()
    
    # Test with demo PDF
    input_pdf = "demo_pii_document.pdf"
    output_pdf = "demo_pii_document_AGGRESSIVELY_MASKED.pdf"
    
    if not os.path.exists(input_pdf):
        print(f"❌ Input PDF '{input_pdf}' not found.")
        return
    
    print("🔧 AGGRESSIVE PDF MASKING TEST")
    print("=" * 50)
    
    result = masker.mask_pdf_aggressively(input_pdf, output_pdf)
    
    if result['success']:
        print(f"✅ SUCCESS! PDF aggressively masked!")
        print(f"📁 Output: {result['output_path']}")
        print(f"📊 Masking Results:")
        print(f"  Total items masked: {result['total_masked_items']}")
        print(f"  Original text: {result['original_text_length']} characters")
        print(f"  Masked text: {result['masked_text_length']} characters")
        print(f"  Effectiveness: {result['masking_effectiveness']}")
        
        if result['masked_text_length'] < result['original_text_length'] * 0.3:
            print("🎯 EXCELLENT masking effectiveness!")
        elif result['masked_text_length'] < result['original_text_length'] * 0.5:
            print("✅ GOOD masking effectiveness!")
        else:
            print("⚠️  May need more aggressive masking")
    else:
        print(f"❌ MASKING FAILED: {result.get('error', 'Unknown error')}")

if __name__ == "__main__":
    main()
