#!/usr/bin/env python3
"""
Enhanced OCR-enabled PDF Processor
This handles both text-based and image-based PDFs with improved OCR
"""

import fitz
import pytesseract
from PIL import Image
import io
import os
import logging
from typing import Dict, List, Tuple, Any

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedOCRProcessor:
    def __init__(self):
        """Initialize the enhanced OCR processor"""
        # Configure Tesseract path for macOS
        pytesseract.pytesseract.tesseract_cmd = '/opt/homebrew/bin/tesseract'
        
        # OCR configuration for better accuracy
        self.ocr_config = '--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz@.-_()/: '
        
        logger.info("Enhanced OCR Processor initialized")
    
    def extract_text_from_pdf(self, pdf_path: str) -> Dict[str, str]:
        """
        Extract text from PDF using both direct text extraction and OCR
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary with page text and metadata
        """
        logger.info(f"Extracting text from PDF: {pdf_path}")
        
        try:
            doc = fitz.open(pdf_path)
            page_texts = {}
            total_text_length = 0
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Method 1: Direct text extraction
                direct_text = page.get_text()
                
                # Method 2: OCR if direct text is insufficient
                ocr_text = ""
                if len(direct_text.strip()) < 50:  # If less than 50 characters, use OCR
                    logger.info(f"Page {page_num + 1}: Using OCR (direct text: {len(direct_text)} chars)")
                    ocr_text = self._extract_text_with_ocr(page)
                else:
                    logger.info(f"Page {page_num + 1}: Using direct text ({len(direct_text)} chars)")
                
                # Combine both methods
                combined_text = direct_text + "\n" + ocr_text if ocr_text else direct_text
                page_texts[f"page_{page_num}"] = combined_text.strip()
                total_text_length += len(combined_text)
            
            doc.close()
            
            logger.info(f"Text extraction completed: {total_text_length} total characters")
            return {
                'page_texts': page_texts,
                'total_text_length': total_text_length,
                'extraction_method': 'enhanced_ocr'
            }
            
        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
            return {'error': str(e)}
    
    def _extract_text_with_ocr(self, page) -> str:
        """
        Extract text from a PDF page using OCR
        
        Args:
            page: PyMuPDF page object
            
        Returns:
            Extracted text string
        """
        try:
            # Convert page to high-resolution image
            zoom = 2.0  # Increase resolution for better OCR
            mat = fitz.Matrix(zoom, zoom)
            pix = page.get_pixmap(matrix=mat)
            
            # Convert to PIL Image
            img_data = pix.tobytes('png')
            img = Image.open(io.BytesIO(img_data))
            
            # Preprocess image for better OCR
            img = self._preprocess_image_for_ocr(img)
            
            # Perform OCR
            text = pytesseract.image_to_string(img, config=self.ocr_config)
            
            logger.debug(f"OCR extracted {len(text)} characters")
            return text
            
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            return ""
    
    def _preprocess_image_for_ocr(self, img: Image.Image) -> Image.Image:
        """
        Preprocess image for better OCR accuracy
        
        Args:
            img: PIL Image object
            
        Returns:
            Preprocessed PIL Image
        """
        try:
            import cv2
            import numpy as np
            
            # Convert PIL to OpenCV format
            cv_img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
            
            # Convert to grayscale
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
            
            # Apply denoising
            denoised = cv2.fastNlMeansDenoising(gray)
            
            # Apply thresholding for better text contrast
            _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Convert back to PIL Image
            processed_img = Image.fromarray(thresh)
            
            return processed_img
            
        except ImportError:
            logger.warning("OpenCV not available, skipping image preprocessing")
            return img
        except Exception as e:
            logger.warning(f"Image preprocessing failed: {e}")
            return img
    
    def detect_pii_in_text(self, text: str) -> Dict[str, List[str]]:
        """
        Detect PII patterns in text using regex
        
        Args:
            text: Text to analyze
            
        Returns:
            Dictionary of detected PII by category
        """
        import re
        
        patterns = {
            'emails': re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text),
            'phones': re.findall(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}|\d{4}[-.\s]?\d{4}[-.\s]?\d{4}', text),
            'ssn': re.findall(r'\b\d{3}-\d{2}-\d{4}\b', text),
            'credit_cards': re.findall(r'\b\d{4}[-.\s]?\d{4}[-.\s]?\d{4}[-.\s]?\d{4}\b', text),
            'bank_accounts': re.findall(r'\b\d{8,12}\b', text),
            'names': re.findall(r'\b[A-Z][a-z]+ [A-Z][a-z]+ [A-Z][a-z]+\b', text),
            'addresses': re.findall(r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)\b', text),
            'dates_of_birth': re.findall(r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b', text)
        }
        
        # Filter out false positives
        filtered = {}
        for pii_type, matches in patterns.items():
            filtered[pii_type] = [match for match in matches if len(match) > 3]
        
        return filtered
    
    def create_masked_pdf_with_ocr(self, pdf_path: str, output_path: str) -> Dict[str, Any]:
        """
        Create masked PDF with enhanced OCR support
        
        Args:
            pdf_path: Path to input PDF
            output_path: Path to output masked PDF
            
        Returns:
            Processing results
        """
        logger.info(f"Creating masked PDF with OCR: {output_path}")
        
        try:
            # Extract text with OCR
            text_results = self.extract_text_from_pdf(pdf_path)
            
            if 'error' in text_results:
                return {'success': False, 'error': text_results['error']}
            
            # Detect PII in extracted text
            all_text = " ".join(text_results['page_texts'].values())
            pii_detected = self.detect_pii_in_text(all_text)
            
            total_pii = sum(len(items) for items in pii_detected.values())
            logger.info(f"Detected {total_pii} PII items")
            
            # Create masked PDF
            doc = fitz.open(pdf_path)
            masked_count = 0
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Get text instances for coordinate mapping
                text_instances = page.get_text("dict")
                
                # Mask each PII item
                for pii_type, pii_items in pii_detected.items():
                    for pii_item in pii_items:
                        # Find and mask this PII item
                        masked_count += self._mask_pii_item_on_page(page, text_instances, pii_item)
                
                # Apply redactions
                page.apply_redactions()
            
            # Save masked PDF
            doc.save(output_path)
            doc.close()
            
            logger.info(f"Masked PDF created: {output_path}")
            
            return {
                'success': True,
                'output_path': output_path,
                'pii_detected': pii_detected,
                'total_pii_items': total_pii,
                'masked_items': masked_count,
                'text_extraction': text_results
            }
            
        except Exception as e:
            logger.error(f"Failed to create masked PDF: {e}")
            return {'success': False, 'error': str(e)}
    
    def _mask_pii_item_on_page(self, page, text_instances: Dict, pii_item: str) -> int:
        """
        Mask a specific PII item on a page
        
        Args:
            page: PyMuPDF page object
            text_instances: Text instances from page.get_text("dict")
            pii_item: PII item to mask
            
        Returns:
            Number of items masked
        """
        masked_count = 0
        
        try:
            for block in text_instances.get("blocks", []):
                if "lines" in block:
                    for line in block["lines"]:
                        for span in line["spans"]:
                            text = span["text"]
                            
                            # Check if this span contains the PII item
                            if pii_item.lower() in text.lower():
                                # Get the bounding box for this span
                                bbox = span["bbox"]  # [x0, y0, x1, y1]
                                
                                # Create redaction rectangle
                                rect = fitz.Rect(bbox[0], bbox[1], bbox[2], bbox[3])
                                
                                # Add redaction annotation with black fill
                                page.add_redact_annot(rect, fill=(0, 0, 0))
                                
                                logger.debug(f"Masked PII: '{pii_item}' at {bbox}")
                                masked_count += 1
            
            return masked_count
            
        except Exception as e:
            logger.error(f"Failed to mask PII item '{pii_item}': {e}")
            return 0

def main():
    """Test the enhanced OCR processor"""
    print("🔧 ENHANCED OCR PDF PROCESSOR")
    print("=" * 60)
    
    # Test with demo PDF
    test_pdf = "demo_pii_document.pdf"
    output_pdf = "demo_pii_document_ocr_masked.pdf"
    
    if not os.path.exists(test_pdf):
        print(f"❌ Test PDF not found: {test_pdf}")
        return
    
    # Initialize processor
    processor = EnhancedOCRProcessor()
    
    # Test text extraction
    print(f"\n📄 Testing text extraction with: {test_pdf}")
    text_results = processor.extract_text_from_pdf(test_pdf)
    
    if 'error' in text_results:
        print(f"❌ Text extraction failed: {text_results['error']}")
        return
    
    print(f"✅ Text extraction successful:")
    print(f"  Total characters: {text_results['total_text_length']}")
    print(f"  Pages processed: {len(text_results['page_texts'])}")
    
    # Test PII detection
    all_text = " ".join(text_results['page_texts'].values())
    pii_detected = processor.detect_pii_in_text(all_text)
    
    print(f"\n🔍 PII Detection Results:")
    total_pii = 0
    for pii_type, items in pii_detected.items():
        if items:
            print(f"  {pii_type}: {len(items)} items")
            total_pii += len(items)
    
    print(f"📊 Total PII items: {total_pii}")
    
    # Test masked PDF creation
    print(f"\n🔧 Creating masked PDF: {output_pdf}")
    mask_results = processor.create_masked_pdf_with_ocr(test_pdf, output_pdf)
    
    if mask_results['success']:
        print(f"✅ Masked PDF created successfully!")
        print(f"📁 Output: {mask_results['output_path']}")
        print(f"📊 PII items masked: {mask_results['masked_items']}")
        
        # Check file size
        original_size = os.path.getsize(test_pdf)
        masked_size = os.path.getsize(output_pdf)
        print(f"📊 File sizes:")
        print(f"  Original: {original_size} bytes")
        print(f"  Masked: {masked_size} bytes")
        print(f"  Difference: {masked_size - original_size} bytes")
        
    else:
        print(f"❌ Masked PDF creation failed: {mask_results['error']}")

if __name__ == "__main__":
    main()
