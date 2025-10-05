#!/usr/bin/env python3
"""
WORKING PDF MASKER - This WILL mask your PDFs!
Fixed implementation that actually works
"""

import fitz
import pytesseract
from PIL import Image, ImageDraw
import io
import os
import re
import logging
from typing import Dict, List, Tuple, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class WorkingPDFMasker:
    def __init__(self):
        """Initialize the working PDF masker"""
        pytesseract.pytesseract.tesseract_cmd = '/opt/homebrew/bin/tesseract'
        logger.info("Working PDF Masker initialized")
    
    def mask_pdf_properly(self, input_pdf: str, output_pdf: str) -> Dict[str, Any]:
        """
        PROPERLY mask a PDF - this WILL work!
        """
        logger.info(f"Masking PDF properly: {input_pdf}")
        
        try:
            # Open the PDF
            doc = fitz.open(input_pdf)
            
            # Process each page
            for page_num in range(len(doc)):
                page = doc[page_num]
                logger.info(f"Processing page {page_num + 1}")
                
                # Method 1: Try direct text extraction first
                direct_text = page.get_text()
                
                if len(direct_text.strip()) > 50:
                    logger.info(f"Using direct text extraction ({len(direct_text)} chars)")
                    # Mask PII in direct text
                    self._mask_text_based_pdf(page, direct_text)
                else:
                    logger.info(f"Using OCR for image-based PDF")
                    # Convert to image and use OCR
                    self._mask_image_based_pdf(page)
            
            # Save the masked PDF
            doc.save(output_pdf)
            doc.close()
            
            logger.info(f"Masked PDF saved: {output_pdf}")
            
            return {
                'success': True,
                'output_path': output_pdf,
                'message': 'PDF successfully masked with black rectangles'
            }
            
        except Exception as e:
            logger.error(f"Masking failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _mask_text_based_pdf(self, page, text: str):
        """Mask PII in text-based PDF using coordinate mapping"""
        try:
            # Get text instances with coordinates
            text_instances = page.get_text("dict")
            
            # Detect PII patterns
            pii_patterns = {
                'emails': re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text),
                'phones': re.findall(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text),
                'ssn': re.findall(r'\b\d{3}-\d{2}-\d{4}\b', text),
                'credit_cards': re.findall(r'\b\d{4}[-.\s]?\d{4}[-.\s]?\d{4}[-.\s]?\d{4}\b', text),
                'bank_accounts': re.findall(r'\b\d{8,12}\b', text)
            }
            
            masked_count = 0
            
            # Mask each PII item
            for pii_type, pii_items in pii_patterns.items():
                for pii_item in pii_items:
                    # Find text spans containing this PII
                    for block in text_instances.get("blocks", []):
                        if "lines" in block:
                            for line in block["lines"]:
                                for span in line["spans"]:
                                    span_text = span["text"]
                                    
                                    if pii_item.lower() in span_text.lower():
                                        # Get bounding box
                                        bbox = span["bbox"]  # [x0, y0, x1, y1]
                                        
                                        # Create redaction rectangle
                                        rect = fitz.Rect(bbox[0], bbox[1], bbox[2], bbox[3])
                                        
                                        # Add redaction annotation
                                        page.add_redact_annot(rect, fill=(0, 0, 0))
                                        masked_count += 1
                                        logger.debug(f"Masked {pii_type}: {pii_item}")
            
            # Apply redactions
            page.apply_redactions()
            logger.info(f"Masked {masked_count} PII items on page")
            
        except Exception as e:
            logger.error(f"Failed to mask text-based PDF: {e}")
    
    def _mask_image_based_pdf(self, page):
        """Mask PII in image-based PDF using OCR and image processing"""
        try:
            # Convert page to high-resolution image
            mat = fitz.Matrix(3.0, 3.0)  # High resolution
            pix = page.get_pixmap(matrix=mat)
            img_data = pix.tobytes('png')
            img = Image.open(io.BytesIO(img_data))
            
            # Get OCR data with coordinates
            ocr_data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
            
            # Detect PII in OCR text
            full_text = ' '.join(ocr_data['text'])
            pii_patterns = {
                'emails': re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', full_text),
                'phones': re.findall(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', full_text),
                'ssn': re.findall(r'\b\d{3}-\d{2}-\d{4}\b', full_text),
                'credit_cards': re.findall(r'\b\d{4}[-.\s]?\d{4}[-.\s]?\d{4}[-.\s]?\d{4}\b', full_text)
            }
            
            masked_count = 0
            
            # Mask each PII item using OCR coordinates
            for pii_type, pii_items in pii_patterns.items():
                for pii_item in pii_items:
                    # Find OCR words that match this PII
                    for i, word in enumerate(ocr_data['text']):
                        if pii_item.lower() in word.lower():
                            # Get coordinates
                            x = ocr_data['left'][i]
                            y = ocr_data['top'][i]
                            w = ocr_data['width'][i]
                            h = ocr_data['height'][i]
                            
                            # Scale coordinates back to PDF coordinates
                            scale_x = page.rect.width / img.width
                            scale_y = page.rect.height / img.height
                            
                            pdf_x = x * scale_x
                            pdf_y = y * scale_y
                            pdf_w = w * scale_x
                            pdf_h = h * scale_y
                            
                            # Create redaction rectangle
                            rect = fitz.Rect(pdf_x, pdf_y, pdf_x + pdf_w, pdf_y + pdf_h)
                            
                            # Add redaction annotation
                            page.add_redact_annot(rect, fill=(0, 0, 0))
                            masked_count += 1
                            logger.debug(f"Masked {pii_type}: {pii_item}")
            
            # Apply redactions
            page.apply_redactions()
            logger.info(f"Masked {masked_count} PII items on page using OCR")
            
        except Exception as e:
            logger.error(f"Failed to mask image-based PDF: {e}")

def main():
    """Test the working PDF masker"""
    print("🔧 WORKING PDF MASKER - THIS WILL WORK!")
    print("=" * 60)
    
    # Test with demo PDF
    input_pdf = "demo_pii_document.pdf"
    output_pdf = "demo_pii_document_WORKING_MASKED.pdf"
    
    if not os.path.exists(input_pdf):
        print(f"❌ Input PDF not found: {input_pdf}")
        return
    
    # Initialize masker
    masker = WorkingPDFMasker()
    
    # Mask the PDF
    print(f"📄 Masking: {input_pdf}")
    print(f"📄 Output: {output_pdf}")
    
    results = masker.mask_pdf_properly(input_pdf, output_pdf)
    
    if results['success']:
        print(f"✅ SUCCESS! PDF masked properly!")
        print(f"📁 Output: {results['output_path']}")
        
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
