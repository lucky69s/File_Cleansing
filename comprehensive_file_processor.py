#!/usr/bin/env python3
"""
Comprehensive File Cleansing and Analysis System
Case Study Solution for Security Consultants

Handles multiple file formats:
- PDFs (scanned and text-based)
- Images (JPEG, PNG, screenshots)
- PowerPoint presentations (PPTX)
- Excel spreadsheets (XLSX)
- Text files

Features:
1. Multi-format file cleansing (logos, PII, client names)
2. Content extraction and analysis
3. Security policy interpretation
4. Standardized output generation
"""

import os
import io
import json
import logging
from typing import List, Dict, Any, Tuple, Union
from pathlib import Path
import fitz  # PyMuPDF
import cv2
import numpy as np
from PIL import Image
import pytesseract
import google.generativeai as genai
from ultralytics import YOLO
import pandas as pd
from pptx import Presentation
import zipfile
import tempfile
import shutil
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ComprehensiveFileProcessor:
    def __init__(self, gemini_api_key: str = None):
        """
        Initialize the comprehensive file processor
        
        Args:
            gemini_api_key: Google Gemini API key for enhanced analysis
        """
        self.gemini_api_key = gemini_api_key or os.getenv('GEMINI_API_KEY')
        self.setup_gemini()
        self.setup_yolo()
        
        # Security analysis patterns
        self.security_patterns = {
            'iam_policies': [
                r'policy\s+.*?allow.*?deny',
                r'iam.*?role.*?permission',
                r'access.*?control.*?list',
                r'user.*?group.*?permission'
            ],
            'firewall_rules': [
                r'firewall.*?rule',
                r'iptables.*?rule',
                r'access.*?list.*?\d+',
                r'permit.*?deny.*?protocol',
                r'source.*?destination.*?port'
            ],
            'ids_ips_logs': [
                r'intrusion.*?detection',
                r'security.*?alert',
                r'threat.*?detected',
                r'malicious.*?activity',
                r'attack.*?pattern'
            ],
            'network_config': [
                r'network.*?configuration',
                r'routing.*?table',
                r'vlan.*?configuration',
                r'subnet.*?mask',
                r'gateway.*?address'
            ]
        }
        
    def setup_gemini(self):
        """Setup Gemini AI for enhanced analysis"""
        if self.gemini_api_key:
            genai.configure(api_key=self.gemini_api_key)
            self.gemini_model = genai.GenerativeModel('gemini-pro')
            logger.info("Gemini AI configured for security analysis")
        else:
            logger.warning("Gemini API key not provided. Using fallback analysis methods.")
            self.gemini_model = None
    
    def setup_yolo(self):
        """Setup YOLO model for logo detection"""
        try:
            self.yolo_model = YOLO('yolov8n.pt')
            logger.info("YOLO model loaded for logo detection")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            self.yolo_model = None
    
    def process_zip_file(self, zip_path: str, output_dir: str = None) -> Dict[str, Any]:
        """
        Process a zip file containing multiple file formats
        
        Args:
            zip_path: Path to the zip file
            output_dir: Output directory for processed files
            
        Returns:
            Comprehensive processing results
        """
        if not output_dir:
            output_dir = os.path.join(os.path.dirname(zip_path), "processed_output")
        
        os.makedirs(output_dir, exist_ok=True)
        
        results = {
            'input_file': zip_path,
            'processing_timestamp': datetime.now().isoformat(),
            'files_processed': {},
            'security_analysis': {},
            'cleansed_files': {},
            'summary': {}
        }
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                file_list = zip_ref.namelist()
                logger.info(f"Processing zip file with {len(file_list)} files")
                
                for file_name in file_list:
                    if file_name.endswith('/'):  # Skip directories
                        continue
                    
                    # Extract file to temporary location
                    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file_name).suffix) as tmp_file:
                        tmp_file.write(zip_ref.read(file_name))
                        tmp_path = tmp_file.name
                    
                    try:
                        # Process based on file type
                        file_results = self.process_single_file(tmp_path, file_name, output_dir)
                        results['files_processed'][file_name] = file_results
                        
                    except Exception as e:
                        logger.error(f"Failed to process {file_name}: {e}")
                        results['files_processed'][file_name] = {'error': str(e)}
                    
                    finally:
                        # Clean up temporary file
                        os.unlink(tmp_path)
                
                # Generate comprehensive analysis
                results['security_analysis'] = self.generate_security_analysis(results['files_processed'])
                results['summary'] = self.generate_summary(results)
                
                # Save comprehensive report
                report_path = os.path.join(output_dir, "comprehensive_analysis_report.json")
                with open(report_path, 'w') as f:
                    json.dump(results, f, indent=2)
                
                results['report_path'] = report_path
                logger.info(f"Comprehensive processing complete. Report saved to: {report_path}")
                
                return results
                
        except Exception as e:
            logger.error(f"Failed to process zip file: {e}")
            results['error'] = str(e)
            return results
    
    def process_single_file(self, file_path: str, original_name: str, output_dir: str) -> Dict[str, Any]:
        """
        Process a single file based on its type
        
        Args:
            file_path: Path to the file
            original_name: Original filename
            output_dir: Output directory
            
        Returns:
            Processing results for the file
        """
        file_ext = Path(file_path).suffix.lower()
        results = {
            'original_name': original_name,
            'file_type': file_ext,
            'processing_timestamp': datetime.now().isoformat(),
            'content_extracted': {},
            'pii_detected': {},
            'logos_detected': {},
            'security_elements': {},
            'cleansed_content': {},
            'output_files': {}
        }
        
        try:
            if file_ext == '.pdf':
                results.update(self.process_pdf_file(file_path, output_dir))
            elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']:
                results.update(self.process_image_file(file_path, output_dir))
            elif file_ext == '.pptx':
                results.update(self.process_powerpoint_file(file_path, output_dir))
            elif file_ext in ['.xlsx', '.xls']:
                results.update(self.process_excel_file(file_path, output_dir))
            elif file_ext == '.txt':
                results.update(self.process_text_file(file_path, output_dir))
            else:
                results['error'] = f"Unsupported file type: {file_ext}"
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to process {original_name}: {e}")
            results['error'] = str(e)
            return results
    
    def process_pdf_file(self, pdf_path: str, output_dir: str) -> Dict[str, Any]:
        """Process PDF files with OCR and analysis"""
        logger.info(f"Processing PDF: {pdf_path}")
        
        try:
            pdf_document = fitz.open(pdf_path)
            results = {
                'content_extracted': {},
                'pii_detected': {},
                'logos_detected': {},
                'security_elements': {},
                'cleansed_content': {},
                'output_files': {}
            }
            
            # Extract text and detect content
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                
                # OCR text extraction
                mat = fitz.Matrix(2.0, 2.0)
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes("png")
                img = Image.open(io.BytesIO(img_data))
                text = pytesseract.image_to_string(img, lang='eng')
                
                results['content_extracted'][f'page_{page_num}'] = text.strip()
                
                # PII detection
                if text.strip():
                    pii_detected = self.detect_pii_with_gemini(text)
                    if pii_detected:
                        results['pii_detected'][f'page_{page_num}'] = pii_detected
                
                # Logo detection
                nparr = np.frombuffer(img_data, np.uint8)
                cv_img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                logos = self.detect_logos_in_image(cv_img)
                if logos:
                    results['logos_detected'][f'page_{page_num}'] = logos
                
                # Security analysis
                security_elements = self.analyze_security_content(text)
                if security_elements:
                    results['security_elements'][f'page_{page_num}'] = security_elements
            
            pdf_document.close()
            
            # Generate cleansed content
            results['cleansed_content'] = self.generate_cleansed_content(results)
            
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Save processed files
            base_name = Path(pdf_path).stem
            results['output_files'] = {
                'cleansed_text': os.path.join(output_dir, f"{base_name}_cleansed.txt"),
                'cleansed_pdf': os.path.join(output_dir, f"{base_name}_cleansed.pdf"),
                'analysis_report': os.path.join(output_dir, f"{base_name}_analysis.json")
            }
            
            # Save cleansed text
            with open(results['output_files']['cleansed_text'], 'w') as f:
                f.write(results['cleansed_content'])
            
            # Create cleansed PDF
            self.create_cleansed_pdf(pdf_path, results, results['output_files']['cleansed_pdf'])
            
            # Save analysis report
            with open(results['output_files']['analysis_report'], 'w') as f:
                json.dump(results, f, indent=2)
            
            return results
            
        except Exception as e:
            logger.error(f"PDF processing failed: {e}")
            return {'error': str(e)}
    
    def process_image_file(self, image_path: str, output_dir: str) -> Dict[str, Any]:
        """Process image files with OCR and analysis"""
        logger.info(f"Processing image: {image_path}")
        
        try:
            # Load image
            img = cv2.imread(image_path)
            pil_img = Image.open(image_path)
            
            results = {
                'content_extracted': {},
                'pii_detected': {},
                'logos_detected': {},
                'security_elements': {},
                'cleansed_content': {},
                'output_files': {}
            }
            
            # OCR text extraction
            text = pytesseract.image_to_string(pil_img, lang='eng')
            results['content_extracted']['main'] = text.strip()
            
            # PII detection
            if text.strip():
                pii_detected = self.detect_pii_with_gemini(text)
                if pii_detected:
                    results['pii_detected']['main'] = pii_detected
            
            # Logo detection
            logos = self.detect_logos_in_image(img)
            if logos:
                results['logos_detected']['main'] = logos
            
            # Security analysis
            security_elements = self.analyze_security_content(text)
            if security_elements:
                results['security_elements']['main'] = security_elements
            
            # Generate cleansed content
            results['cleansed_content'] = self.generate_cleansed_content(results)
            
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Save processed files
            base_name = Path(image_path).stem
            results['output_files'] = {
                'cleansed_text': os.path.join(output_dir, f"{base_name}_cleansed.txt"),
                'analysis_report': os.path.join(output_dir, f"{base_name}_analysis.json")
            }
            
            # Save cleansed text
            with open(results['output_files']['cleansed_text'], 'w') as f:
                f.write(results['cleansed_content'])
            
            # Save analysis report
            with open(results['output_files']['analysis_report'], 'w') as f:
                json.dump(results, f, indent=2)
            
            return results
            
        except Exception as e:
            logger.error(f"Image processing failed: {e}")
            return {'error': str(e)}
    
    def process_powerpoint_file(self, pptx_path: str, output_dir: str) -> Dict[str, Any]:
        """Process PowerPoint files"""
        logger.info(f"Processing PowerPoint: {pptx_path}")
        
        try:
            presentation = Presentation(pptx_path)
            results = {
                'content_extracted': {},
                'pii_detected': {},
                'logos_detected': {},
                'security_elements': {},
                'cleansed_content': {},
                'output_files': {}
            }
            
            for slide_num, slide in enumerate(presentation.slides):
                slide_text = ""
                
                # Extract text from shapes
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        slide_text += shape.text + "\n"
                
                results['content_extracted'][f'slide_{slide_num}'] = slide_text.strip()
                
                # PII detection
                if slide_text.strip():
                    pii_detected = self.detect_pii_with_gemini(slide_text)
                    if pii_detected:
                        results['pii_detected'][f'slide_{slide_num}'] = pii_detected
                
                # Security analysis
                security_elements = self.analyze_security_content(slide_text)
                if security_elements:
                    results['security_elements'][f'slide_{slide_num}'] = security_elements
            
            # Generate cleansed content
            results['cleansed_content'] = self.generate_cleansed_content(results)
            
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Save processed files
            base_name = Path(pptx_path).stem
            results['output_files'] = {
                'cleansed_text': os.path.join(output_dir, f"{base_name}_cleansed.txt"),
                'cleansed_pptx': os.path.join(output_dir, f"{base_name}_cleansed.pptx"),
                'analysis_report': os.path.join(output_dir, f"{base_name}_analysis.json")
            }
            
            # Save cleansed text
            with open(results['output_files']['cleansed_text'], 'w') as f:
                f.write(results['cleansed_content'])
            
            # Create cleansed PowerPoint
            self.create_cleansed_powerpoint(pptx_path, results, results['output_files']['cleansed_pptx'])
            
            # Save analysis report
            with open(results['output_files']['analysis_report'], 'w') as f:
                json.dump(results, f, indent=2)
            
            return results
            
        except Exception as e:
            logger.error(f"PowerPoint processing failed: {e}")
            return {'error': str(e)}
    
    def process_excel_file(self, excel_path: str, output_dir: str) -> Dict[str, Any]:
        """Process Excel files"""
        logger.info(f"Processing Excel: {excel_path}")
        
        try:
            df = pd.read_excel(excel_path)
            results = {
                'content_extracted': {},
                'pii_detected': {},
                'logos_detected': {},
                'security_elements': {},
                'cleansed_content': {},
                'output_files': {}
            }
            
            # Convert DataFrame to text
            excel_text = df.to_string()
            results['content_extracted']['main'] = excel_text
            
            # PII detection
            pii_detected = self.detect_pii_with_gemini(excel_text)
            if pii_detected:
                results['pii_detected']['main'] = pii_detected
            
            # Security analysis
            security_elements = self.analyze_security_content(excel_text)
            if security_elements:
                results['security_elements']['main'] = security_elements
            
            # Generate cleansed content
            results['cleansed_content'] = self.generate_cleansed_content(results)
            
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Save processed files
            base_name = Path(excel_path).stem
            results['output_files'] = {
                'cleansed_text': os.path.join(output_dir, f"{base_name}_cleansed.txt"),
                'cleansed_excel': os.path.join(output_dir, f"{base_name}_cleansed.xlsx"),
                'analysis_report': os.path.join(output_dir, f"{base_name}_analysis.json")
            }
            
            # Save cleansed text
            with open(results['output_files']['cleansed_text'], 'w') as f:
                f.write(results['cleansed_content'])
            
            # Create cleansed Excel
            self.create_cleansed_excel(excel_path, results, results['output_files']['cleansed_excel'])
            
            # Save analysis report
            with open(results['output_files']['analysis_report'], 'w') as f:
                json.dump(results, f, indent=2)
            
            return results
            
        except Exception as e:
            logger.error(f"Excel processing failed: {e}")
            return {'error': str(e)}
    
    def process_text_file(self, text_path: str, output_dir: str) -> Dict[str, Any]:
        """Process text files"""
        logger.info(f"Processing text file: {text_path}")
        
        try:
            with open(text_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            results = {
                'content_extracted': {'main': text},
                'pii_detected': {},
                'logos_detected': {},
                'security_elements': {},
                'cleansed_content': {},
                'output_files': {}
            }
            
            # PII detection
            pii_detected = self.detect_pii_with_gemini(text)
            if pii_detected:
                results['pii_detected']['main'] = pii_detected
            
            # Security analysis
            security_elements = self.analyze_security_content(text)
            if security_elements:
                results['security_elements']['main'] = security_elements
            
            # Generate cleansed content
            results['cleansed_content'] = self.generate_cleansed_content(results)
            
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Save processed files
            base_name = Path(text_path).stem
            results['output_files'] = {
                'cleansed_text': os.path.join(output_dir, f"{base_name}_cleansed.txt"),
                'analysis_report': os.path.join(output_dir, f"{base_name}_analysis.json")
            }
            
            # Save cleansed text
            with open(results['output_files']['cleansed_text'], 'w') as f:
                f.write(results['cleansed_content'])
            
            # Save analysis report
            with open(results['output_files']['analysis_report'], 'w') as f:
                json.dump(results, f, indent=2)
            
            return results
            
        except Exception as e:
            logger.error(f"Text file processing failed: {e}")
            return {'error': str(e)}
    
    def detect_pii_with_gemini(self, text: str) -> Dict[str, List[str]]:
        """Enhanced PII detection using Gemini AI"""
        if not self.gemini_model:
            return self._fallback_pii_detection(text)
        
        try:
            prompt = f"""
            Analyze the following text and identify all Personally Identifiable Information (PII) and client-specific information.
            Return ONLY a JSON object with the following structure:
            {{
                "names": ["list of person names"],
                "emails": ["list of email addresses"],
                "phones": ["list of phone numbers"],
                "addresses": ["list of addresses"],
                "ssn": ["list of social security numbers"],
                "credit_cards": ["list of credit card numbers"],
                "dates_of_birth": ["list of birth dates"],
                "client_names": ["list of company/client names"],
                "client_logos": ["list of logo references"],
                "other_pii": ["list of other sensitive information"]
            }}
            
            Text to analyze:
            {text}
            
            Return only the JSON object, no additional text.
            """
            
            response = self.gemini_model.generate_content(prompt)
            result = json.loads(response.text.strip())
            
            # Filter out empty categories
            return {k: v for k, v in result.items() if v}
            
        except Exception as e:
            logger.error(f"Gemini PII detection failed: {e}")
            return self._fallback_pii_detection(text)
    
    def _fallback_pii_detection(self, text: str) -> Dict[str, List[str]]:
        """Fallback PII detection using regex patterns"""
        import re
        
        pii_patterns = {
            'emails': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phones': r'\b(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}\b',
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'credit_cards': r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
            'client_names': r'\b[A-Z][a-z]+\s+(?:Inc|Corp|LLC|Ltd|Company|Co)\b'
        }
        
        detected = {}
        for pii_type, pattern in pii_patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                detected[pii_type] = matches
        
        return detected
    
    def detect_logos_in_image(self, img: np.ndarray) -> List[Dict]:
        """Detect logos in images using YOLO"""
        if not self.yolo_model:
            return []
        
        try:
            results = self.yolo_model(img)
            logos = []
            
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = box.conf[0].cpu().numpy()
                        
                        if confidence > 0.5:
                            logos.append({
                                'bbox': [int(x1), int(y1), int(x2), int(y2)],
                                'confidence': float(confidence),
                                'class': 'logo'
                            })
            
            return logos
            
        except Exception as e:
            logger.error(f"Logo detection failed: {e}")
            return []
    
    def analyze_security_content(self, text: str) -> Dict[str, List[str]]:
        """Analyze text for security-related content"""
        import re
        
        security_elements = {}
        
        for category, patterns in self.security_patterns.items():
            matches = []
            for pattern in patterns:
                found = re.findall(pattern, text, re.IGNORECASE)
                matches.extend(found)
            
            if matches:
                security_elements[category] = list(set(matches))
        
        return security_elements
    
    def generate_cleansed_content(self, results: Dict[str, Any]) -> str:
        """Generate cleansed content by removing PII and sensitive information"""
        cleansed_content = ""
        
        for section, content in results['content_extracted'].items():
            if content:
                # Remove PII
                cleansed_text = content
                
                # Replace PII with placeholders
                if section in results['pii_detected']:
                    pii_data = results['pii_detected'][section]
                    for pii_type, items in pii_data.items():
                        for item in items:
                            if pii_type == 'names':
                                cleansed_text = cleansed_text.replace(item, '[REDACTED_NAME]')
                            elif pii_type == 'emails':
                                cleansed_text = cleansed_text.replace(item, '[REDACTED_EMAIL]')
                            elif pii_type == 'phones':
                                cleansed_text = cleansed_text.replace(item, '[REDACTED_PHONE]')
                            elif pii_type == 'addresses':
                                cleansed_text = cleansed_text.replace(item, '[REDACTED_ADDRESS]')
                            elif pii_type == 'client_names':
                                cleansed_text = cleansed_text.replace(item, '[REDACTED_CLIENT]')
                            else:
                                cleansed_text = cleansed_text.replace(item, '[REDACTED]')
                
                cleansed_content += f"\n--- {section.upper()} ---\n{cleansed_text}\n"
        
        return cleansed_content.strip()
    
    def generate_security_analysis(self, files_processed: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive security analysis across all files"""
        analysis = {
            'iam_policies': [],
            'firewall_rules': [],
            'ids_ips_logs': [],
            'network_config': [],
            'summary': {}
        }
        
        for file_name, file_results in files_processed.items():
            if 'security_elements' in file_results:
                for section, elements in file_results['security_elements'].items():
                    for category, items in elements.items():
                        if category in analysis:
                            analysis[category].extend(items)
        
        # Remove duplicates and generate summary
        for category in analysis:
            if category != 'summary':
                analysis[category] = list(set(analysis[category]))
                analysis['summary'][f'{category}_count'] = len(analysis[category])
        
        return analysis
    
    def create_cleansed_pdf(self, original_pdf_path: str, results: Dict[str, Any], output_pdf_path: str):
        """Create a cleansed PDF with logos masked"""
        try:
            pdf_document = fitz.open(original_pdf_path)
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                
                # Mask logos if detected
                if f'page_{page_num}' in results.get('logos_detected', {}):
                    for logo in results['logos_detected'][f'page_{page_num}']:
                        bbox = logo['bbox']
                        rect = fitz.Rect(bbox[0], bbox[1], bbox[2], bbox[3])
                        page.add_redact_annot(rect, fill=(0, 0, 0))  # Black fill
                
                page.apply_redactions()
            
            pdf_document.save(output_pdf_path)
            pdf_document.close()
            
            logger.info(f"Cleansed PDF saved to: {output_pdf_path}")
            
        except Exception as e:
            logger.error(f"Failed to create cleansed PDF: {e}")
    
    def create_cleansed_excel(self, original_excel_path: str, results: Dict[str, Any], output_excel_path: str):
        """Create a cleansed Excel file with PII masked"""
        try:
            df = pd.read_excel(original_excel_path)
            
            # Apply PII masking to DataFrame
            if 'main' in results.get('pii_detected', {}):
                pii_data = results['pii_detected']['main']
                
                # Mask emails
                if 'emails' in pii_data:
                    for email in pii_data['emails']:
                        df = df.replace(email, '[REDACTED_EMAIL]')
                
                # Mask names
                if 'names' in pii_data:
                    for name in pii_data['names']:
                        df = df.replace(name, '[REDACTED_NAME]')
                
                # Mask phones
                if 'phones' in pii_data:
                    for phone in pii_data['phones']:
                        df = df.replace(phone, '[REDACTED_PHONE]')
            
            # Save cleansed Excel
            df.to_excel(output_excel_path, index=False)
            logger.info(f"Cleansed Excel saved to: {output_excel_path}")
            
        except Exception as e:
            logger.error(f"Failed to create cleansed Excel: {e}")
    
    def create_cleansed_powerpoint(self, original_pptx_path: str, results: Dict[str, Any], output_pptx_path: str):
        """Create a cleansed PowerPoint file with PII masked"""
        try:
            presentation = Presentation(original_pptx_path)
            
            # Apply PII masking to slides
            for slide_num, slide in enumerate(presentation.slides):
                if f'slide_{slide_num}' in results.get('pii_detected', {}):
                    pii_data = results['pii_detected'][f'slide_{slide_num}']
                    
                    for shape in slide.shapes:
                        if hasattr(shape, "text"):
                            text = shape.text
                            
                            # Apply masking
                            if 'emails' in pii_data:
                                for email in pii_data['emails']:
                                    text = text.replace(email, '[REDACTED_EMAIL]')
                            
                            if 'names' in pii_data:
                                for name in pii_data['names']:
                                    text = text.replace(name, '[REDACTED_NAME]')
                            
                            if 'phones' in pii_data:
                                for phone in pii_data['phones']:
                                    text = text.replace(phone, '[REDACTED_PHONE]')
                            
                            shape.text = text
            
            # Save cleansed PowerPoint
            presentation.save(output_pptx_path)
            logger.info(f"Cleansed PowerPoint saved to: {output_pptx_path}")
            
        except Exception as e:
            logger.error(f"Failed to create cleansed PowerPoint: {e}")
    
    def generate_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive summary of processing results"""
        summary = {
            'total_files': len(results['files_processed']),
            'files_by_type': {},
            'total_pii_items': 0,
            'total_logos': 0,
            'security_elements_found': 0,
            'processing_success_rate': 0
        }
        
        successful_files = 0
        
        for file_name, file_results in results['files_processed'].items():
            if 'error' not in file_results:
                successful_files += 1
                
                # Count by file type
                file_type = file_results.get('file_type', 'unknown')
                summary['files_by_type'][file_type] = summary['files_by_type'].get(file_type, 0) + 1
                
                # Count PII items
                if 'pii_detected' in file_results:
                    for section_pii in file_results['pii_detected'].values():
                        summary['total_pii_items'] += sum(len(items) for items in section_pii.values())
                
                # Count logos
                if 'logos_detected' in file_results:
                    summary['total_logos'] += sum(len(logos) for logos in file_results['logos_detected'].values())
                
                # Count security elements
                if 'security_elements' in file_results:
                    summary['security_elements_found'] += sum(
                        len(items) for section_elements in file_results['security_elements'].values()
                        for items in section_elements.values()
                    )
        
        summary['processing_success_rate'] = (successful_files / summary['total_files']) * 100 if summary['total_files'] > 0 else 0
        
        return summary

def main():
    """Main function for testing the comprehensive processor"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Comprehensive File Cleansing and Analysis System')
    parser.add_argument('input_file', help='Path to input file or zip file')
    parser.add_argument('--output-dir', help='Output directory')
    parser.add_argument('--gemini-key', help='Gemini API key')
    
    args = parser.parse_args()
    
    # Initialize processor
    processor = ComprehensiveFileProcessor(gemini_api_key=args.gemini_key)
    
    # Process file
    if args.input_file.endswith('.zip'):
        results = processor.process_zip_file(args.input_file, args.output_dir)
    else:
        results = processor.process_single_file(args.input_file, os.path.basename(args.input_file), args.output_dir)
    
    # Print results
    print("\n" + "="*60)
    print("COMPREHENSIVE FILE CLEANSING AND ANALYSIS RESULTS")
    print("="*60)
    print(f"Input File: {results['input_file']}")
    print(f"Summary: {results['summary']}")
    if 'report_path' in results:
        print(f"Report Path: {results['report_path']}")

if __name__ == "__main__":
    main()
