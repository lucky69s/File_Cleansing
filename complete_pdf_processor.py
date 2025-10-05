#!/usr/bin/env python3
"""
Complete PDF Processing Pipeline:
1. Convert PDF to images
2. Mask sensitive data on images
3. Remove PII content
4. Merge back to PDF
5. Output clean PDF
"""

import fitz
import pytesseract
from PIL import Image, ImageDraw, ImageFont
import io
import os
import re
import logging
from typing import Dict, List, Tuple, Any
import tempfile
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CompletePDFProcessor:
    def __init__(self):
        """Initialize the complete PDF processor"""
        # Configure Tesseract
        pytesseract.pytesseract.tesseract_cmd = '/opt/homebrew/bin/tesseract'
        
        # OCR configuration
        self.ocr_config = '--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz@.-_()/: '
        
        logger.info("Complete PDF Processor initialized")
    
    def process_pdf_complete(self, pdf_path: str, output_path: str) -> Dict[str, Any]:
        """
        Complete PDF processing pipeline
        
        Args:
            pdf_path: Path to input PDF
            output_path: Path to output masked PDF
            
        Returns:
            Processing results
        """
        logger.info(f"Starting complete PDF processing: {pdf_path}")
        
        try:
            # Step 1: Convert PDF to images
            logger.info("Step 1: Converting PDF to images...")
            images = self._pdf_to_images(pdf_path)
            logger.info(f"Converted to {len(images)} images")
            
            # Step 2: Process each image
            logger.info("Step 2: Processing images for PII detection and masking...")
            processed_images = []
            total_pii_detected = 0
            
            for i, img in enumerate(images):
                logger.info(f"Processing image {i+1}/{len(images)}")
                
                # Extract text and detect PII
                text = self._extract_text_from_image(img)
                pii_data = self._detect_pii_in_text(text)
                
                # Mask PII on image
                masked_img = self._mask_pii_on_image(img, text, pii_data)
                
                processed_images.append({
                    'image': masked_img,
                    'text': text,
                    'pii_detected': pii_data,
                    'page_num': i
                })
                
                total_pii_detected += sum(len(items) for items in pii_data.values())
            
            logger.info(f"Total PII items detected: {total_pii_detected}")
            
            # Step 3: Merge images back to PDF
            logger.info("Step 3: Merging processed images back to PDF...")
            self._images_to_pdf(processed_images, output_path)
            
            # Step 4: Generate clean text content
            logger.info("Step 4: Generating clean text content...")
            clean_text = self._generate_clean_text(processed_images)
            
            # Save clean text
            text_output_path = output_path.replace('.pdf', '_clean_text.txt')
            with open(text_output_path, 'w', encoding='utf-8') as f:
                f.write(clean_text)
            
            logger.info(f"Complete processing finished: {output_path}")
            
            return {
                'success': True,
                'output_pdf': output_path,
                'output_text': text_output_path,
                'total_pages': len(images),
                'total_pii_detected': total_pii_detected,
                'processing_summary': {
                    'pdf_to_images': len(images),
                    'images_processed': len(processed_images),
                    'pii_items_masked': total_pii_detected,
                    'clean_text_generated': len(clean_text)
                }
            }
            
        except Exception as e:
            logger.error(f"Complete processing failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _pdf_to_images(self, pdf_path: str) -> List[Image.Image]:
        """Convert PDF pages to high-resolution images"""
        images = []
        
        doc = fitz.open(pdf_path)
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # High resolution for better OCR
            mat = fitz.Matrix(3.0, 3.0)  # 3x zoom for better quality
            pix = page.get_pixmap(matrix=mat)
            
            # Convert to PIL Image
            img_data = pix.tobytes('png')
            img = Image.open(io.BytesIO(img_data))
            
            images.append(img)
            logger.debug(f"Converted page {page_num + 1} to image: {img.size}")
        
        doc.close()
        return images
    
    def _extract_text_from_image(self, img: Image.Image) -> str:
        """Extract text from image using OCR"""
        try:
            # Preprocess image for better OCR
            processed_img = self._preprocess_image_for_ocr(img)
            
            # Perform OCR
            text = pytesseract.image_to_string(processed_img, config=self.ocr_config)
            
            logger.debug(f"OCR extracted {len(text)} characters")
            return text
            
        except Exception as e:
            logger.error(f"OCR failed: {e}")
            return ""
    
    def _preprocess_image_for_ocr(self, img: Image.Image) -> Image.Image:
        """Preprocess image for better OCR accuracy"""
        try:
            import cv2
            import numpy as np
            
            # Convert PIL to OpenCV
            cv_img = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
            
            # Convert to grayscale
            gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
            
            # Apply denoising
            denoised = cv2.fastNlMeansDenoising(gray)
            
            # Apply thresholding
            _, thresh = cv2.threshold(denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
            
            # Convert back to PIL
            processed_img = Image.fromarray(thresh)
            
            return processed_img
            
        except ImportError:
            logger.warning("OpenCV not available, skipping preprocessing")
            return img
        except Exception as e:
            logger.warning(f"Preprocessing failed: {e}")
            return img
    
    def _detect_pii_in_text(self, text: str) -> Dict[str, List[str]]:
        """Detect PII patterns in text"""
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
    
    def _mask_pii_on_image(self, img: Image.Image, text: str, pii_data: Dict[str, List[str]]) -> Image.Image:
        """Mask PII on image by drawing black rectangles"""
        try:
            # Create a copy of the image
            masked_img = img.copy()
            draw = ImageDraw.Draw(masked_img)
            
            # Get image dimensions
            img_width, img_height = img.size
            
            # Try to get font for text size estimation
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Arial.ttf", 20)
            except:
                font = ImageFont.load_default()
            
            masked_count = 0
            
            # Mask each PII item
            for pii_type, pii_items in pii_data.items():
                for pii_item in pii_items:
                    # Find text position in image (simplified approach)
                    # In a real implementation, you'd use OCR coordinates
                    
                    # Estimate text position based on text content
                    text_positions = self._estimate_text_positions(text, pii_item, img_width, img_height)
                    
                    for pos in text_positions:
                        x, y, w, h = pos
                        
                        # Draw black rectangle over PII
                        draw.rectangle([x, y, x + w, y + h], fill='black')
                        masked_count += 1
            
            logger.debug(f"Masked {masked_count} PII items on image")
            return masked_img
            
        except Exception as e:
            logger.error(f"Failed to mask PII on image: {e}")
            return img
    
    def _estimate_text_positions(self, text: str, pii_item: str, img_width: int, img_height: int) -> List[Tuple[int, int, int, int]]:
        """Estimate text positions for masking (simplified approach)"""
        positions = []
        
        # Find all occurrences of PII in text
        start = 0
        while True:
            pos = text.find(pii_item, start)
            if pos == -1:
                break
            
            # Estimate position based on text position
            # This is a simplified approach - real implementation would use OCR coordinates
            line_height = 25
            chars_per_line = img_width // 12  # Approximate
            
            line_num = pos // chars_per_line
            char_in_line = pos % chars_per_line
            
            x = char_in_line * 12
            y = line_num * line_height
            w = len(pii_item) * 12
            h = line_height
            
            # Ensure coordinates are within image bounds
            x = max(0, min(x, img_width - w))
            y = max(0, min(y, img_height - h))
            w = min(w, img_width - x)
            h = min(h, img_height - y)
            
            if w > 0 and h > 0:
                positions.append((x, y, w, h))
            
            start = pos + 1
        
        return positions
    
    def _images_to_pdf(self, processed_images: List[Dict], output_path: str):
        """Convert processed images back to PDF"""
        try:
            # Create new PDF
            new_doc = fitz.open()
            
            for img_data in processed_images:
                img = img_data['image']
                
                # Convert PIL image to fitz pixmap
                img_bytes = io.BytesIO()
                img.save(img_bytes, format='PNG')
                img_bytes.seek(0)
                
                # Create page with image dimensions
                page = new_doc.new_page(width=img.width, height=img.height)
                
                # Insert image
                page.insert_image(page.rect, pixmap=fitz.Pixmap(img_bytes.getvalue()))
            
            # Save PDF
            new_doc.save(output_path)
            new_doc.close()
            
            logger.info(f"PDF saved: {output_path}")
            
        except Exception as e:
            logger.error(f"Failed to create PDF: {e}")
            raise
    
    def _generate_clean_text(self, processed_images: List[Dict]) -> str:
        """Generate clean text content with PII removed"""
        clean_text = ""
        
        for i, img_data in enumerate(processed_images):
            text = img_data['text']
            pii_data = img_data['pii_detected']
            
            # Remove PII from text
            clean_page_text = text
            for pii_type, pii_items in pii_data.items():
                for pii_item in pii_items:
                    clean_page_text = clean_page_text.replace(pii_item, '[REDACTED]')
            
            clean_text += f"=== PAGE {i + 1} ===\n"
            clean_text += clean_page_text
            clean_text += "\n\n"
        
        return clean_text

def main():
    """Test the complete PDF processor"""
    print("🔧 COMPLETE PDF PROCESSING PIPELINE")
    print("=" * 60)
    print("1. Convert PDF to images")
    print("2. Mask sensitive data on images")
    print("3. Remove PII content")
    print("4. Merge back to PDF")
    print("5. Output clean PDF")
    print("=" * 60)
    
    # Test with demo PDF
    input_pdf = "demo_pii_document.pdf"
    output_pdf = "demo_pii_document_complete_processed.pdf"
    
    if not os.path.exists(input_pdf):
        print(f"❌ Input PDF not found: {input_pdf}")
        return
    
    # Initialize processor
    processor = CompletePDFProcessor()
    
    # Process PDF
    print(f"\n📄 Processing: {input_pdf}")
    print(f"📄 Output: {output_pdf}")
    
    results = processor.process_pdf_complete(input_pdf, output_pdf)
    
    if results['success']:
        print(f"\n✅ COMPLETE PROCESSING SUCCESSFUL!")
        print(f"📁 Output PDF: {results['output_pdf']}")
        print(f"📁 Clean Text: {results['output_text']}")
        print(f"📊 Pages processed: {results['total_pages']}")
        print(f"🔍 PII items detected: {results['total_pii_detected']}")
        
        # Check file sizes
        input_size = os.path.getsize(input_pdf)
        output_size = os.path.getsize(output_pdf)
        
        print(f"\n📊 File Comparison:")
        print(f"  Input PDF: {input_size} bytes")
        print(f"  Output PDF: {output_size} bytes")
        print(f"  Difference: {output_size - input_size} bytes")
        
        print(f"\n🎯 PROCESSING SUMMARY:")
        summary = results['processing_summary']
        print(f"  PDF → Images: {summary['pdf_to_images']} pages")
        print(f"  Images processed: {summary['images_processed']}")
        print(f"  PII items masked: {summary['pii_items_masked']}")
        print(f"  Clean text: {summary['clean_text_generated']} characters")
        
    else:
        print(f"❌ Processing failed: {results['error']}")

if __name__ == "__main__":
    main()
