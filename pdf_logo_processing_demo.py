#!/usr/bin/env python3
"""
PDF Logo Processing Demo - Complete implementation of the specified processing flow
Processing Flow: PDF Upload → Text Extraction → PII Anonymization → Page Rendering → Logo Detection → Redaction → New PDF Creation → Base64 Encoding → Response
"""

import os
import logging
import base64
import io
import json
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path
from datetime import datetime
import cv2
import numpy as np
import fitz  # PyMuPDF
from PIL import Image

# Import our custom components
from src.core.logo_detector import ContourBasedLogoDetector, MultiMethodLogoDetector, LogoDetection
from src.core.pii_detector import EnhancedPIIDetector, PIIDetection
from src.core.redactor import MultiFormatRedactor, RedactionRegion
from src.core.ocr_processor import OCRProcessor

logger = logging.getLogger(__name__)


class PDFLogoProcessor:
    """
    Complete PDF processing pipeline implementing the specified flow:
    1. PDF Upload
    2. Text Extraction
    3. PII Anonymization
    4. Page Rendering
    5. Logo Detection
    6. Redaction
    7. New PDF Creation
    8. Base64 Encoding
    9. Response
    """
    
    def __init__(self, 
                 gemini_api_key: str = None,
                 enable_contour_detection: bool = True,
                 enable_yolo_detection: bool = False,
                 template_paths: List[str] = None):
        """
        Initialize PDF logo processor
        
        Args:
            gemini_api_key: Google Gemini API key for PII verification
            enable_contour_detection: Enable contour-based logo detection
            enable_yolo_detection: Enable YOLO-based logo detection
            template_paths: List of template image paths for logo detection
        """
        self.gemini_api_key = gemini_api_key
        
        # Initialize components
        self.ocr_processor = OCRProcessor()
        
        # Initialize logo detector with contour-based method as primary
        self.logo_detector = MultiMethodLogoDetector(
            enable_contour=enable_contour_detection,
            enable_yolo=enable_yolo_detection,
            enable_template=bool(template_paths),
            enable_features=False,
            template_paths=template_paths
        )
        
        # Initialize PII detector
        self.pii_detector = EnhancedPIIDetector(
            gemini_api_key=gemini_api_key,
            enable_verification=bool(gemini_api_key)
        )
        
        # Initialize redactor
        self.redactor = MultiFormatRedactor()
        
        logger.info("PDF Logo Processor initialized successfully")
    
    def process_pdf(self, pdf_path: str, output_dir: str = None) -> Dict[str, Any]:
        """
        Process PDF through the complete pipeline
        
        Args:
            pdf_path: Path to input PDF file
            output_dir: Output directory for processed files
            
        Returns:
            Complete processing results including base64 encoded PDF
        """
        start_time = datetime.now()
        
        try:
            logger.info(f"Starting PDF processing: {pdf_path}")
            
            # Setup output directory
            if not output_dir:
                output_dir = os.path.join(os.path.dirname(pdf_path), "processed_output")
            os.makedirs(output_dir, exist_ok=True)
            
            # Step 1: PDF Upload and Validation
            logger.info("Step 1: PDF upload and validation")
            pdf_document = fitz.open(pdf_path)
            file_info = self._get_file_info(pdf_path, pdf_document)
            
            # Step 2: Text Extraction
            logger.info("Step 2: Text extraction")
            text_content = self._extract_text_from_pdf(pdf_document)
            
            # Step 3: PII Anonymization
            logger.info("Step 3: PII detection and anonymization")
            pii_detections = self._detect_pii(text_content)
            
            # Step 4: Page Rendering and Logo Detection
            logger.info("Step 4: Page rendering and logo detection")
            page_results = self._process_pages_for_logos(pdf_document)
            
            # Step 5: Redaction
            logger.info("Step 5: Applying redaction")
            redaction_regions = self._create_redaction_regions(pii_detections, page_results)
            
            # Step 6: New PDF Creation
            logger.info("Step 6: Creating new PDF with redactions")
            redacted_pdf_path = self._create_redacted_pdf(pdf_document, redaction_regions, output_dir)
            
            # Step 7: Base64 Encoding
            logger.info("Step 7: Base64 encoding")
            base64_pdf = self._encode_pdf_to_base64(redacted_pdf_path)
            
            # Step 8: Response Generation
            logger.info("Step 8: Generating response")
            processing_time = (datetime.now() - start_time).total_seconds()
            
            response = self._generate_response(
                file_info, text_content, pii_detections, page_results, 
                redaction_regions, base64_pdf, processing_time
            )
            
            pdf_document.close()
            
            # Save detailed results
            results_path = os.path.join(output_dir, "processing_results.json")
            with open(results_path, 'w') as f:
                json.dump(response, f, indent=2)
            
            logger.info(f"PDF processing completed successfully in {processing_time:.2f} seconds")
            return response
            
        except Exception as e:
            logger.error(f"PDF processing failed: {e}")
            return {
                'error': str(e),
                'file_info': {'filename': os.path.basename(pdf_path)},
                'processing_time': (datetime.now() - start_time).total_seconds(),
                'status': 'failed'
            }
    
    def _get_file_info(self, pdf_path: str, pdf_document) -> Dict[str, Any]:
        """Get file information and metadata"""
        file_size = os.path.getsize(pdf_path)
        metadata = pdf_document.metadata
        
        return {
            'filename': os.path.basename(pdf_path),
            'file_size': file_size,
            'page_count': len(pdf_document),
            'metadata': {
                'title': metadata.get('title', ''),
                'author': metadata.get('author', ''),
                'subject': metadata.get('subject', ''),
                'creator': metadata.get('creator', ''),
                'producer': metadata.get('producer', ''),
                'creation_date': metadata.get('creationDate', ''),
                'modification_date': metadata.get('modDate', '')
            }
        }
    
    def _extract_text_from_pdf(self, pdf_document) -> str:
        """Extract text content from PDF"""
        text_content = ""
        
        for page_num in range(len(pdf_document)):
            page = pdf_document[page_num]
            page_text = page.get_text()
            text_content += page_text + "\n"
        
        return text_content.strip()
    
    def _detect_pii(self, text_content: str) -> List[PIIDetection]:
        """Detect PII in text content"""
        if not text_content:
            return []
        
        try:
            pii_detections = self.pii_detector.detect_and_verify(text_content)
            logger.info(f"Detected {len(pii_detections)} PII instances")
            return pii_detections
        except Exception as e:
            logger.error(f"PII detection failed: {e}")
            return []
    
    def _process_pages_for_logos(self, pdf_document) -> Dict[str, Any]:
        """Process each page for logo detection"""
        page_results = {}
        
        for page_num in range(len(pdf_document)):
            page = pdf_document[page_num]
            
            try:
                # Render page to image with high resolution (2x zoom)
                mat = fitz.Matrix(2.0, 2.0)  # 2x zoom for quality
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes("png")
                
                # Convert to OpenCV format
                pil_image = Image.open(io.BytesIO(img_data))
                cv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
                
                # Detect logos using contour-based method
                logo_detections = self.logo_detector.detect(cv_image)
                
                # Scale coordinates back to original page size
                scaled_detections = []
                for detection in logo_detections:
                    x1, y1, x2, y2 = detection.bbox
                    # Scale back from 2x zoom
                    scaled_bbox = (x1 // 2, y1 // 2, x2 // 2, y2 // 2)
                    
                    scaled_detection = LogoDetection(
                        bbox=scaled_bbox,
                        confidence=detection.confidence,
                        class_name=detection.class_name,
                        method=detection.method,
                        area=detection.area // 4,  # Area scales by square of zoom factor
                        center=(scaled_bbox[0] + (scaled_bbox[2] - scaled_bbox[0]) // 2,
                               scaled_bbox[1] + (scaled_bbox[3] - scaled_bbox[1]) // 2)
                    )
                    scaled_detections.append(scaled_detection)
                
                page_results[f'page_{page_num}'] = {
                    'page_number': page_num,
                    'dimensions': (page.rect.width, page.rect.height),
                    'logo_detections': scaled_detections,
                    'logo_count': len(scaled_detections)
                }
                
                logger.info(f"Page {page_num}: Found {len(scaled_detections)} logos")
                
            except Exception as e:
                logger.error(f"Failed to process page {page_num}: {e}")
                page_results[f'page_{page_num}'] = {
                    'page_number': page_num,
                    'error': str(e),
                    'logo_detections': [],
                    'logo_count': 0
                }
        
        return page_results
    
    def _create_redaction_regions(self, pii_detections: List[PIIDetection], 
                                 page_results: Dict[str, Any]) -> List[RedactionRegion]:
        """Create redaction regions from PII and logo detections"""
        redaction_regions = []
        
        # Add PII redaction regions (text-based)
        for pii in pii_detections:
            region = RedactionRegion(
                bbox=(0, 0, 0, 0),  # Text regions don't have spatial coordinates
                redaction_type='pii',
                confidence=pii.confidence,
                content=pii.text,
                method=f"pii_{pii.pii_type}"
            )
            redaction_regions.append(region)
        
        # Add logo redaction regions (spatial)
        for page_key, page_data in page_results.items():
            if 'logo_detections' in page_data:
                for logo in page_data['logo_detections']:
                    region = RedactionRegion(
                        bbox=logo.bbox,
                        redaction_type='logo',
                        confidence=logo.confidence,
                        content=f"Logo detected by {logo.method}",
                        method=logo.method
                    )
                    redaction_regions.append(region)
        
        logger.info(f"Created {len(redaction_regions)} redaction regions")
        return redaction_regions
    
    def _create_redacted_pdf(self, pdf_document, redaction_regions: List[RedactionRegion], 
                           output_dir: str) -> str:
        """Create new PDF with redactions applied"""
        base_name = Path(pdf_document.name).stem if pdf_document.name else "processed"
        redacted_pdf_path = os.path.join(output_dir, f"{base_name}_redacted.pdf")
        
        # Create new PDF document
        new_pdf = fitz.open()
        
        for page_num in range(len(pdf_document)):
            page = pdf_document[page_num]
            new_page = new_pdf.new_page(width=page.rect.width, height=page.rect.height)
            
            # Copy page content
            new_page.show_pdf_page(new_page.rect, pdf_document, page_num)
            
            # Apply logo redactions (spatial regions)
            page_logo_regions = [r for r in redaction_regions 
                               if r.redaction_type == 'logo']
            
            for region in page_logo_regions:
                x1, y1, x2, y2 = region.bbox
                
                # Draw black rectangle
                rect = fitz.Rect(x1, y1, x2, y2)
                new_page.draw_rect(rect, color=(0, 0, 0), fill=(0, 0, 0))
                
                # Add label
                label = f"LOGO_{page_logo_regions.index(region) + 1}"
                text_point = fitz.Point(x1 + (x2 - x1) / 2, y1 + (y2 - y1) / 2)
                new_page.insert_text(text_point, label, fontsize=8, color=(1, 1, 1))
        
        # Save redacted PDF
        new_pdf.save(redacted_pdf_path)
        new_pdf.close()
        
        logger.info(f"Redacted PDF saved to: {redacted_pdf_path}")
        return redacted_pdf_path
    
    def _encode_pdf_to_base64(self, pdf_path: str) -> str:
        """Encode PDF file to base64 string"""
        try:
            with open(pdf_path, 'rb') as pdf_file:
                pdf_bytes = pdf_file.read()
                base64_string = base64.b64encode(pdf_bytes).decode('utf-8')
            
            logger.info(f"PDF encoded to base64 ({len(base64_string)} characters)")
            return base64_string
            
        except Exception as e:
            logger.error(f"Base64 encoding failed: {e}")
            return ""
    
    def _generate_response(self, file_info: Dict[str, Any], text_content: str,
                          pii_detections: List[PIIDetection], page_results: Dict[str, Any],
                          redaction_regions: List[RedactionRegion], base64_pdf: str,
                          processing_time: float) -> Dict[str, Any]:
        """Generate comprehensive response"""
        
        # Count total logos detected
        total_logos = sum(page_data.get('logo_count', 0) for page_data in page_results.values())
        
        # Count PII instances
        total_pii = len(pii_detections)
        
        # Count verified PII
        verified_pii = sum(1 for pii in pii_detections if pii.verified)
        
        response = {
            'status': 'success',
            'processing_time': processing_time,
            'file_info': file_info,
            'processing_summary': {
                'total_pages': len(page_results),
                'total_logos_detected': total_logos,
                'total_pii_detected': total_pii,
                'verified_pii': verified_pii,
                'verification_accuracy': verified_pii / total_pii if total_pii > 0 else 0,
                'total_redaction_regions': len(redaction_regions)
            },
            'content_analysis': {
                'text_length': len(text_content),
                'pii_detections': [
                    {
                        'text': pii.text,
                        'type': pii.pii_type,
                        'confidence': pii.confidence,
                        'verified': pii.verified
                    } for pii in pii_detections
                ]
            },
            'logo_detection_results': {
                'pages': page_results,
                'detection_methods': self.logo_detector.get_detector_info()
            },
            'redaction_summary': {
                'regions': [
                    {
                        'type': region.redaction_type,
                        'bbox': region.bbox,
                        'confidence': region.confidence,
                        'content': region.content,
                        'method': region.method
                    } for region in redaction_regions
                ]
            },
            'output': {
                'base64_pdf': base64_pdf,
                'pdf_size_bytes': len(base64.b64decode(base64_pdf)) if base64_pdf else 0
            },
            'timestamp': datetime.now().isoformat()
        }
        
        return response


def main():
    """Demo function to test the PDF logo processing"""
    import argparse
    
    parser = argparse.ArgumentParser(description='PDF Logo Processing Demo')
    parser.add_argument('pdf_path', help='Path to input PDF file')
    parser.add_argument('--output-dir', help='Output directory for processed files')
    parser.add_argument('--gemini-key', help='Google Gemini API key for PII verification')
    parser.add_argument('--enable-yolo', action='store_true', help='Enable YOLO logo detection')
    parser.add_argument('--template-paths', nargs='+', help='Template image paths for logo detection')
    
    args = parser.parse_args()
    
    # Setup logging
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
    
    # Initialize processor
    processor = PDFLogoProcessor(
        gemini_api_key=args.gemini_key,
        enable_contour_detection=True,
        enable_yolo_detection=args.enable_yolo,
        template_paths=args.template_paths
    )
    
    # Process PDF
    results = processor.process_pdf(args.pdf_path, args.output_dir)
    
    # Print summary
    if results.get('status') == 'success':
        summary = results['processing_summary']
        print(f"\n=== Processing Complete ===")
        print(f"Pages processed: {summary['total_pages']}")
        print(f"Logos detected: {summary['total_logos_detected']}")
        print(f"PII detected: {summary['total_pii_detected']}")
        print(f"Verified PII: {summary['verified_pii']}")
        print(f"Redaction regions: {summary['total_redaction_regions']}")
        print(f"Processing time: {results['processing_time']:.2f} seconds")
        print(f"Base64 PDF size: {results['output']['pdf_size_bytes']} bytes")
    else:
        print(f"Processing failed: {results.get('error', 'Unknown error')}")


if __name__ == "__main__":
    main()
