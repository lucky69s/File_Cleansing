#!/usr/bin/env python3
"""
Three-Level PDF Processing Pipeline:
1. OCR Text Extraction
2. Gemini PII Detection & Masking
3. Logo Detection & Masking
4. Unified Output Generation
"""

import os
import io
import json
import logging
from typing import List, Dict, Any, Tuple
from pathlib import Path
import fitz  # PyMuPDF
import cv2
import numpy as np
from PIL import Image
import pytesseract
import google.generativeai as genai
from ultralytics import YOLO
import streamlit as st

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PDFThreeLevelProcessor:
    def __init__(self, gemini_api_key: str = None):
        """
        Initialize the three-level PDF processor
        
        Args:
            gemini_api_key: Google Gemini API key for PII detection
        """
        self.gemini_api_key = gemini_api_key or os.getenv('GEMINI_API_KEY')
        self.setup_gemini()
        self.setup_yolo()
        
    def setup_gemini(self):
        """Setup Gemini AI for PII detection"""
        if self.gemini_api_key:
            genai.configure(api_key=self.gemini_api_key)
            try:
                # Try different model names in order of preference (updated to current API)
                model_names = ['models/gemini-2.5-flash', 'models/gemini-2.5-pro', 'models/gemini-flash-latest', 'models/gemini-pro-latest', 'models/gemini-2.0-flash']
                self.gemini_model = None
                
                for model_name in model_names:
                    try:
                        self.gemini_model = genai.GenerativeModel(model_name)
                        logger.info(f"Gemini AI configured successfully with model: {model_name}")
                        break
                    except Exception as model_error:
                        logger.debug(f"Failed to load model {model_name}: {model_error}")
                        continue
                
                if self.gemini_model is None:
                    logger.warning("Failed to configure any Gemini model")
                    
            except Exception as e:
                logger.warning(f"Failed to configure Gemini: {e}")
                self.gemini_model = None
        else:
            logger.warning("Gemini API key not provided. PII detection will use fallback method.")
            self.gemini_model = None
    
    def setup_yolo(self):
        """Setup YOLO model for logo detection"""
        try:
            # Import torch and set proper device handling
            import torch
            import os
            
            # Set environment variables to avoid torch class registration issues
            os.environ['TORCH_HOME'] = os.path.expanduser('~/.torch')
            os.environ['ULTRALYTICS_OFFLINE'] = '1'
            
            # Force CPU usage to avoid CUDA-related torch class issues
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            # Load YOLO model with explicit device specification
            self.yolo_model = YOLO('yolov8n.pt')
            logger.info("YOLO model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            logger.warning("Continuing without YOLO model - logo detection will be disabled")
            self.yolo_model = None
    
    def extract_text_with_ocr(self, pdf_path: str) -> Dict[int, str]:
        """
        Level 1: Extract text from PDF using OCR
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary mapping page numbers to extracted text
        """
        logger.info(f"Starting OCR text extraction from: {pdf_path}")
        
        try:
            # Open PDF with PyMuPDF
            pdf_document = fitz.open(pdf_path)
            page_texts = {}
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                
                # Convert page to image
                mat = fitz.Matrix(2.0, 2.0)  # Increase resolution
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes("png")
                
                # Convert to PIL Image
                img = Image.open(io.BytesIO(img_data))
                
                # Perform OCR
                text = pytesseract.image_to_string(img, lang='eng')
                page_texts[page_num] = text.strip()
                
                logger.info(f"Extracted text from page {page_num + 1}: {len(text)} characters")
            
            pdf_document.close()
            return page_texts
            
        except Exception as e:
            logger.error(f"OCR extraction failed: {e}")
            return {}
    
    def detect_pii_with_gemini(self, text: str) -> Dict[str, List[str]]:
        """
        Primary PII detection using Gemini AI (regex only as fallback)
        
        Args:
            text: Text to analyze for PII
            
        Returns:
            Dictionary with PII types and detected values
        """
        if not self.gemini_model:
            logger.warning("Gemini model not available, using regex fallback")
            return self._fallback_pii_detection(text)
        
        try:
            logger.info("Using Gemini as primary PII detection method")
            prompt = f"""
            Analyze the following text and identify all Personally Identifiable Information (PII). 
            Return ONLY a JSON object with the following structure (no markdown formatting, no code blocks):
            {{
                "names": ["list of person names"],
                "emails": ["list of email addresses"],
                "phones": ["list of phone numbers"],
                "addresses": ["list of addresses"],
                "ssn": ["list of social security numbers"],
                "credit_cards": ["list of credit card numbers"],
                "dates_of_birth": ["list of birth dates"],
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
            filtered_result = {k: v for k, v in result.items() if v}
            logger.info(f"Gemini detected PII in {len(filtered_result)} categories")
            return filtered_result
            
        except Exception as e:
            logger.error(f"Gemini PII detection failed: {e}, using regex fallback")
            return self._fallback_pii_detection(text)
    
    def _fallback_pii_detection(self, text: str) -> Dict[str, List[str]]:
        """Fallback PII detection using regex patterns"""
        import re
        
        pii_patterns = {
            'emails': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phones': r'\b(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}\b',
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'credit_cards': r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b'
        }
        
        detected = {}
        for pii_type, pattern in pii_patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                detected[pii_type] = matches
        
        return detected
    
    def detect_logos_in_pdf(self, pdf_path: str) -> Dict[int, List[Dict]]:
        """
        Level 3: Detect logos in PDF pages
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary mapping page numbers to detected logo bounding boxes
        """
        if not self.yolo_model:
            logger.warning("YOLO model not available for logo detection")
            return {}
        
        logger.info(f"Starting logo detection in: {pdf_path}")
        
        try:
            pdf_document = fitz.open(pdf_path)
            page_logos = {}
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                
                # Convert page to image
                mat = fitz.Matrix(2.0, 2.0)
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes("png")
                
                # Convert to OpenCV format
                nparr = np.frombuffer(img_data, np.uint8)
                img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                
                # Run YOLO detection
                results = self.yolo_model(img)
                
                logos = []
                for result in results:
                    boxes = result.boxes
                    if boxes is not None:
                        for box in boxes:
                            # Get bounding box coordinates
                            x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                            confidence = box.conf[0].cpu().numpy()
                            
                            if confidence > 0.5:  # Confidence threshold
                                logos.append({
                                    'bbox': [int(x1), int(y1), int(x2), int(y2)],
                                    'confidence': float(confidence),
                                    'class': 'logo'
                                })
                
                page_logos[page_num] = logos
                logger.info(f"Detected {len(logos)} logos on page {page_num + 1}")
            
            pdf_document.close()
            return page_logos
            
        except Exception as e:
            logger.error(f"Logo detection failed: {e}")
            return {}
    
    def create_masked_pdf(self, pdf_path: str, pii_data: Dict[int, Dict], 
                         logo_data: Dict[int, List], output_path: str):
        """
        Create masked PDF with PII and logos redacted
        
        Args:
            pdf_path: Original PDF path
            pii_data: PII detection results per page
            logo_data: Logo detection results per page
            output_path: Output PDF path
        """
        logger.info(f"Creating masked PDF: {output_path}")
        
        try:
            pdf_document = fitz.open(pdf_path)
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                
                # Mask logos
                if page_num in logo_data:
                    for logo in logo_data[page_num]:
                        bbox = logo['bbox']
                        rect = fitz.Rect(bbox[0], bbox[1], bbox[2], bbox[3])
                        page.add_redact_annot(rect, fill=(0, 0, 0))  # Black fill
                
                # Mask PII text with enhanced coordinate mapping
                if page_num in pii_data:
                    self._mask_pii_text_on_page(page, pii_data[page_num])
                
                page.apply_redactions()
            
            pdf_document.save(output_path)
            pdf_document.close()
            
            logger.info(f"Masked PDF saved to: {output_path}")
            
        except Exception as e:
            logger.error(f"Failed to create masked PDF: {e}")
    
    def _mask_pii_text_on_page(self, page, pii_data: Dict[str, List[str]]):
        """
        Mask PII text on a PDF page by finding text instances and applying redaction
        
        Args:
            page: PyMuPDF page object
            pii_data: Dictionary of PII types and detected values
        """
        try:
            # Get all text instances on the page with their coordinates
            text_instances = page.get_text("dict")
            
            for pii_type, pii_values in pii_data.items():
                for pii_value in pii_values:
                    # Find text instances that match this PII value
                    for block in text_instances.get("blocks", []):
                        if "lines" in block:
                            for line in block["lines"]:
                                for span in line["spans"]:
                                    text = span["text"]
                                    
                                    # Check if this span contains the PII value
                                    if pii_value.lower() in text.lower():
                                        # Get the bounding box for this span
                                        bbox = span["bbox"]  # [x0, y0, x1, y1]
                                        
                                        # Create redaction rectangle
                                        rect = fitz.Rect(bbox[0], bbox[1], bbox[2], bbox[3])
                                        
                                        # Add redaction annotation with black fill
                                        page.add_redact_annot(rect, fill=(0, 0, 0))
                                        
                                        logger.debug(f"Masked {pii_type}: {pii_value} at {bbox}")
                                        # Don't break - continue to find all instances
            
        except Exception as e:
            logger.error(f"Failed to mask PII text on page: {e}")
    
    def process_pdf_complete(self, pdf_path: str, output_dir: str = None) -> Dict[str, Any]:
        """
        Complete three-level PDF processing pipeline
        
        Args:
            pdf_path: Path to input PDF
            output_dir: Directory for output files
            
        Returns:
            Processing results and file paths
        """
        if not output_dir:
            output_dir = os.path.dirname(pdf_path)
        
        pdf_name = Path(pdf_path).stem
        results = {
            'input_file': pdf_path,
            'processing_steps': {},
            'output_files': {},
            'summary': {}
        }
        
        try:
            # Level 1: OCR Text Extraction
            logger.info("=== LEVEL 1: OCR Text Extraction ===")
            page_texts = self.extract_text_with_ocr(pdf_path)
            results['processing_steps']['ocr'] = {
                'status': 'completed',
                'pages_processed': len(page_texts),
                'total_characters': sum(len(text) for text in page_texts.values())
            }
            
            # Level 2: Gemini PII Detection
            logger.info("=== LEVEL 2: Gemini PII Detection ===")
            all_pii = {}
            for page_num, text in page_texts.items():
                if text.strip():
                    pii_detected = self.detect_pii_with_gemini(text)
                    if pii_detected:
                        all_pii[page_num] = pii_detected
            
            results['processing_steps']['pii_detection'] = {
                'status': 'completed',
                'pages_with_pii': len(all_pii),
                'total_pii_items': sum(len(category) for page_pii in all_pii.values() 
                                     for category in page_pii.values())
            }
            
            # Level 3: Logo Detection
            logger.info("=== LEVEL 3: Logo Detection ===")
            logo_data = self.detect_logos_in_pdf(pdf_path)
            results['processing_steps']['logo_detection'] = {
                'status': 'completed',
                'pages_with_logos': len(logo_data),
                'total_logos': sum(len(logos) for logos in logo_data.values())
            }
            
            # Generate Output Files
            logger.info("=== Generating Output Files ===")
            
            # Save processing report
            report_path = os.path.join(output_dir, f"{pdf_name}_processing_report.json")
            with open(report_path, 'w') as f:
                json.dump({
                    'page_texts': page_texts,
                    'pii_detected': all_pii,
                    'logos_detected': logo_data,
                    'processing_summary': results['processing_steps']
                }, f, indent=2)
            
            results['output_files']['report'] = report_path
            
            # Create masked PDF
            masked_pdf_path = os.path.join(output_dir, f"{pdf_name}_masked.pdf")
            self.create_masked_pdf(pdf_path, all_pii, logo_data, masked_pdf_path)
            results['output_files']['masked_pdf'] = masked_pdf_path
            
            # Summary
            results['summary'] = {
                'total_pages': len(page_texts),
                'pages_with_pii': len(all_pii),
                'pages_with_logos': len(logo_data),
                'total_pii_items': sum(len(category) for page_pii in all_pii.values() 
                                     for category in page_pii.values()),
                'total_logos': sum(len(logos) for logos in logo_data.values())
            }
            
            logger.info("=== Processing Complete ===")
            logger.info(f"Summary: {results['summary']}")
            
            return results
            
        except Exception as e:
            logger.error(f"Complete processing failed: {e}")
            results['error'] = str(e)
            return results

def main():
    """Main function for testing the three-level processor"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Three-Level PDF Processing Pipeline')
    parser.add_argument('pdf_path', help='Path to PDF file')
    parser.add_argument('--output-dir', help='Output directory')
    parser.add_argument('--gemini-key', help='Gemini API key')
    
    args = parser.parse_args()
    
    # Initialize processor
    processor = PDFThreeLevelProcessor(gemini_api_key=args.gemini_key)
    
    # Process PDF
    results = processor.process_pdf_complete(args.pdf_path, args.output_dir)
    
    # Print results
    print("\n" + "="*50)
    print("PROCESSING RESULTS")
    print("="*50)
    print(f"Input File: {results['input_file']}")
    print(f"Summary: {results['summary']}")
    print(f"Output Files: {results['output_files']}")

if __name__ == "__main__":
    main()
