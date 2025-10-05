"""
Enhanced File Processing Engine for VIT File Cleansing System
Handles multiple file formats with OCR, text extraction, and advanced PDF redaction
"""

import os
import PyPDF2
import pytesseract
from PIL import Image, ImageDraw, ImageFont
import pandas as pd
from docx import Document
from pptx import Presentation
import openpyxl
import io
import tempfile
import re
import logging
from typing import Dict, List, Tuple, Optional
from enhanced_image_processor import EnhancedImageProcessor
from yolo_logo_detector import YOLOLogoDetector

# Try to import PyMuPDF, fallback if not available
try:
    import fitz  # PyMuPDF for advanced PDF manipulation
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False
    print("Warning: PyMuPDF not available. PDF masking will be limited to text-only.")

# Try to import enhanced ML models
try:
    import spacy
    SPACY_AVAILABLE = True
    # Try to load transformer model first, fallback to small model
    try:
        nlp = spacy.load("en_core_web_trf")
        print("✅ Loaded spaCy transformer model (en_core_web_trf)")
    except OSError:
        try:
            nlp = spacy.load("en_core_web_sm")
            print("✅ Loaded spaCy small model (en_core_web_sm)")
        except OSError:
            nlp = None
            print("⚠️ spaCy models not available")
except ImportError:
    SPACY_AVAILABLE = False
    nlp = None
    print("⚠️ spaCy not available")

# Try to import transformers for LayoutLM
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForTokenClassification
    import torch
    TRANSFORMERS_AVAILABLE = True
    print("✅ Transformers available for advanced ML models")
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    print("⚠️ Transformers not available")

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FileProcessor:
    def __init__(self):
        # Configure Tesseract path (adjust for your system)
        # For macOS with Homebrew: pytesseract.pytesseract.tesseract_cmd = '/opt/homebrew/bin/tesseract'
        # For Windows: pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        # Initialize enhanced image processor
        self.image_processor = EnhancedImageProcessor()
        
        # Initialize YOLOv8 logo detector
        self.logo_detector = YOLOLogoDetector()
        
        # Initialize enhanced ML models
        self.nlp = nlp
        self.transformer_model = None
        self._initialize_ml_models()
        
        # Enhanced regex patterns for structured PII
        self.regex_patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'(\+?91[-.\s]?)?\(?([6-9][0-9]{2})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',  # Indian phone numbers (starts with 6-9)
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
            'aadhaar': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'pan': r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b'
        }
        
        # Default confidence threshold
        self.confidence_threshold = 0.8
        
        # Whitelist for entities that should never be redacted
        self.whitelist = set()
    
    def process_file(self, file_path):
        """Process different file types and extract text"""
        file_extension = os.path.splitext(file_path)[1].lower()
        
        try:
            if file_extension == '.pdf':
                return self._process_pdf(file_path)
            elif file_extension in ['.docx']:
                return self._process_docx(file_path)
            elif file_extension in ['.txt']:
                return self._process_txt(file_path)
            elif file_extension in ['.png', '.jpg', '.jpeg']:
                return self._process_image(file_path)
            elif file_extension in ['.xlsx', '.xls']:
                return self._process_excel(file_path)
            elif file_extension in ['.pptx']:
                return self._process_powerpoint(file_path)
            else:
                return f"Unsupported file type: {file_extension}"
        except Exception as e:
            return f"Error processing file: {str(e)}"
    
    def _process_pdf(self, file_path):
        """Extract text from PDF files"""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            # If text extraction fails, try OCR
            return self._process_image(file_path)
        return text.strip()
    
    def create_masked_pdf(self, file_path, pii_detections, output_path=None, masking_method='black_rectangle'):
        """
        Create a masked PDF with sensitive information visually masked
        Enhanced version with better coordinate mapping and irreversible redaction
        
        Args:
            file_path: Path to the original PDF
            pii_detections: List of PII detections with positions
            output_path: Path to save the masked PDF
            masking_method: Method to use for masking ('black_rectangle', 'white_rectangle', 'blur', 'irreversible')
            
        Returns:
            Dictionary with success status and output path
        """
        try:
            if not PYMUPDF_AVAILABLE:
                return {'success': False, 'message': 'PyMuPDF not available. Cannot create visual PDF masks.'}
            
            if not pii_detections:
                return {'success': True, 'message': 'No PII detected to mask', 'output_path': file_path}
            
            logger.info(f"Creating masked PDF with {len(pii_detections)} detections")
            
            # Use enhanced processing if we have coordinate information
            if any('coordinates' in detection for detection in pii_detections):
                return self._create_enhanced_masked_pdf(file_path, pii_detections, output_path, masking_method)
            else:
                return self._create_legacy_masked_pdf(file_path, pii_detections, output_path, masking_method)
            
        except Exception as e:
            logger.error(f"PDF masking failed: {str(e)}")
            return {'success': False, 'message': f'PDF masking failed: {str(e)}'}
    
    def _create_enhanced_masked_pdf(self, file_path, pii_detections, output_path, masking_method):
        """Create masked PDF using enhanced coordinate mapping"""
        doc = fitz.open(file_path)
        redaction_count = 0
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            page_entities = [d for d in pii_detections if d.get('page_num') == page_num]
            
            for detection in page_entities:
                if 'coordinates' in detection:
                    coords = detection['coordinates']
                    
                    # Convert image coordinates to PDF coordinates
                    page_rect = page.rect
                    scale_x = page_rect.width / coords.get('page_width', 1000)
                    scale_y = page_rect.height / coords.get('page_height', 1000)
                    
                    # Create PDF rectangle
                    pdf_rect = fitz.Rect(
                        coords['x0'] * scale_x,
                        coords['y0'] * scale_y,
                        coords['x1'] * scale_x,
                        coords['y1'] * scale_y
                    )
                    
                    if masking_method == 'irreversible':
                        # Create redaction annotation
                        redact_annot = page.add_redact_annot(pdf_rect)
                        redact_annot.set_colors(stroke=(0, 0, 0), fill=(0, 0, 0))
                        redact_annot.update()
                        redaction_count += 1
                    else:
                        # Apply visual masking
                        if masking_method == 'black_rectangle':
                            page.draw_rect(pdf_rect, color=(0, 0, 0), fill=(0, 0, 0))
                        elif masking_method == 'white_rectangle':
                            page.draw_rect(pdf_rect, color=(1, 1, 1), fill=(1, 1, 1))
                        elif masking_method == 'blur':
                            page.draw_rect(pdf_rect, color=(0.5, 0.5, 0.5), fill=(0.5, 0.5, 0.5))
                        redaction_count += 1
        
        # Apply redactions if irreversible
        if masking_method == 'irreversible':
            for page_num in range(len(doc)):
                doc[page_num].apply_redactions()
        
        # Save the masked PDF
        if output_path is None:
            output_path = file_path.replace('.pdf', '_masked.pdf')
        
        doc.save(output_path, garbage=4, deflate=True)
        doc.close()
        
        return {
            'success': True,
            'message': f'Successfully created enhanced masked PDF with {redaction_count} redactions',
            'output_path': output_path,
            'masked_items': redaction_count,
            'method': masking_method
        }
    
    def _create_legacy_masked_pdf(self, file_path, pii_detections, output_path, masking_method):
        """Create masked PDF using legacy text search method"""
        doc = fitz.open(file_path)
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            # Create rectangles to mask PII
            for detection in pii_detections:
                if 'position' in detection:
                    # Use provided position
                    x, y, width, height = detection['position']
                    rect = fitz.Rect(x, y, x + width, y + height)
                else:
                    # Search for text and mask it
                    text_to_mask = detection.get('text', '')
                    if text_to_mask:
                        # Find text instances on the page
                        text_instances = page.search_for(text_to_mask)
                        for inst in text_instances:
                            rect = inst
                            break
                    else:
                        continue
                
                # Apply masking based on method
                if masking_method == 'black_rectangle':
                    page.draw_rect(rect, color=(0, 0, 0), fill=(0, 0, 0))
                elif masking_method == 'white_rectangle':
                    page.draw_rect(rect, color=(1, 1, 1), fill=(1, 1, 1))
                elif masking_method == 'blur':
                    # For blur, we'll use a semi-transparent rectangle
                    page.draw_rect(rect, color=(0.5, 0.5, 0.5), fill=(0.5, 0.5, 0.5))
                else:
                    # Default to black rectangle
                    page.draw_rect(rect, color=(0, 0, 0), fill=(0, 0, 0))
        
        # Save the masked PDF
        if output_path is None:
            output_path = file_path.replace('.pdf', '_masked.pdf')
        
        doc.save(output_path)
        doc.close()
        
        return {
            'success': True,
            'message': f'Successfully created legacy masked PDF with {len(pii_detections)} masked items',
            'output_path': output_path,
            'masked_items': len(pii_detections)
        }
    
    def process_pdf_with_masking(self, file_path, pii_detector, masking_method='black_rectangle',
                                confidence_threshold=0.8, whitelist=None, irreversible=True):
        """
        Process PDF file and create a masked version using enhanced detection
        
        Args:
            file_path: Path to the PDF file
            pii_detector: PII detector instance
            masking_method: Method to use for masking
            confidence_threshold: Minimum confidence for detection
            whitelist: List of words/entities to never redact
            irreversible: Whether to make redactions irreversible
            
        Returns:
            Dictionary containing processing results
        """
        try:
            logger.info(f"Processing PDF with enhanced masking: {file_path}")
            
            # Use enhanced PDF processing if PyMuPDF is available
            if PYMUPDF_AVAILABLE:
                output_path = file_path.replace('.pdf', '_enhanced_masked.pdf')
                
                # Use the enhanced processing pipeline
                result = self.process_pdf_enhanced(
                    file_path=file_path,
                    output_path=output_path,
                    confidence_threshold=confidence_threshold,
                    whitelist=whitelist,
                    irreversible=irreversible
                )
                
                if result['success']:
                    # Also extract text for compatibility
                    extracted_text = self._process_pdf(file_path)
                    cleaned_text, _ = pii_detector.detect_and_mask_pii_enhanced(extracted_text)
                    
                    return {
                        'success': True,
                        'message': f'Enhanced PDF processed with {result["total_entities_redacted"]} entities redacted',
                        'original_text': extracted_text,
                        'cleaned_text': cleaned_text,
                        'pii_detections': [],  # Enhanced processing doesn't return individual detections
                        'masked_pdf_path': result['output_path'],
                        'masked_items_count': result['total_entities_redacted'],
                        'pages_processed': result['pages_processed'],
                        'entities_by_type': result['entities_by_type'],
                        'confidence_threshold': confidence_threshold,
                        'irreversible': irreversible,
                        'method': 'enhanced'
                    }
                else:
                    return result
            else:
                # Fallback to legacy processing
                return self._process_pdf_legacy(file_path, pii_detector, masking_method)
            
        except Exception as e:
            logger.error(f"PDF processing with masking failed: {str(e)}")
            return {'error': f'PDF processing with masking failed: {str(e)}'}
    
    def _process_pdf_legacy(self, file_path, pii_detector, masking_method):
        """Legacy PDF processing for when PyMuPDF is not available"""
        try:
            # Extract text from PDF
            extracted_text = self._process_pdf(file_path)
            
            if not extracted_text:
                return {'error': 'Could not extract text from PDF'}
            
            # Detect PII in the text
            cleaned_text, pii_detections = pii_detector.detect_and_mask_pii_enhanced(extracted_text)
            
            if not pii_detections:
                return {
                    'success': True,
                    'message': 'No PII detected in PDF',
                    'original_text': extracted_text,
                    'cleaned_text': cleaned_text,
                    'pii_detections': [],
                    'masked_pdf_path': None
                }
            
            # Create masked PDF if PyMuPDF is available
            if PYMUPDF_AVAILABLE:
                masked_pdf_result = self.create_masked_pdf(
                    file_path, 
                    pii_detections, 
                    masking_method=masking_method
                )
                
                return {
                    'success': True,
                    'message': f'PDF processed with {len(pii_detections)} PII items detected',
                    'original_text': extracted_text,
                    'cleaned_text': cleaned_text,
                    'pii_detections': pii_detections,
                    'masked_pdf_path': masked_pdf_result.get('output_path'),
                    'masked_items_count': len(pii_detections)
                }
            else:
                # Fallback: return text-only results
                return {
                    'success': True,
                    'message': f'PDF processed with {len(pii_detections)} PII items detected (text-only masking)',
                    'original_text': extracted_text,
                    'cleaned_text': cleaned_text,
                    'pii_detections': pii_detections,
                    'masked_pdf_path': None,
                    'masked_items_count': len(pii_detections),
                    'note': 'Visual PDF masking not available. Install PyMuPDF for full PDF masking.'
                }
            
        except Exception as e:
            return {'error': f'Legacy PDF processing failed: {str(e)}'}
    
    def _process_docx(self, file_path):
        """Extract text from DOCX files"""
        doc = Document(file_path)
        text = ""
        for paragraph in doc.paragraphs:
            if paragraph.text.strip():
                text += paragraph.text + "\n"
        return text.strip()
    
    def _process_txt(self, file_path):
        """Extract text from TXT files"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # Try with different encoding
            try:
                with open(file_path, 'r', encoding='latin-1') as file:
                    return file.read()
            except:
                return "Error: Could not decode text file"
    
    def _process_image(self, file_path):
        """Extract text from images using enhanced OCR processing"""
        try:
            # Use enhanced image processor
            text, success = self.image_processor.process_image_robust(file_path)
            
            if success:
                return text
            else:
                return f"Enhanced OCR failed: {text}"
                
        except Exception as e:
            return f"Image processing failed: {str(e)}"
    
    def detect_logos_in_image(self, file_path, confidence_threshold=0.5, logo_classes=None):
        """
        Detect logos in image files using YOLOv8
        
        Args:
            file_path: Path to the image file
            confidence_threshold: Minimum confidence for detections (0.0 to 1.0)
            logo_classes: List of specific class names to detect (None for all)
            
        Returns:
            Dictionary containing detection results
        """
        try:
            # Validate file
            is_valid, message = self.validate_file(file_path)
            if not is_valid:
                return {'error': message}
            
            # Check if it's an image file
            file_extension = os.path.splitext(file_path)[1].lower()
            if file_extension not in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']:
                return {'error': 'File is not a supported image format'}
            
            # Update confidence threshold
            self.logo_detector.confidence_threshold = confidence_threshold
            
            # Perform logo detection using YOLOv8
            if logo_classes:
                detections = self.logo_detector.detect_specific_logos(file_path, logo_classes)
            else:
                detections = self.logo_detector.detect_logos(file_path)
            
            # Get detection summary
            summary = self.logo_detector.get_detection_summary(detections)
            
            return {
                'success': True,
                'file_path': file_path,
                'detection_method': 'yolov8',
                'summary': summary,
                'detections': detections
            }
            
        except Exception as e:
            return {'error': f'YOLOv8 logo detection failed: {str(e)}'}
    
    def process_file_with_logo_detection(self, file_path, include_logo_detection=True):
        """
        Process file with optional logo detection for images
        
        Args:
            file_path: Path to the file to process
            include_logo_detection: Whether to perform logo detection on images
            
        Returns:
            Dictionary containing text content and logo detection results
        """
        try:
            # Get basic file info
            file_info = self.get_file_info(file_path)
            
            # Process file for text content
            text_content = self.process_file(file_path)
            
            result = {
                'file_info': file_info,
                'text_content': text_content,
                'logo_detection': None
            }
            
            # Add logo detection for image files
            if include_logo_detection:
                file_extension = os.path.splitext(file_path)[1].lower()
                if file_extension in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']:
                    logo_results = self.detect_logos_in_image(file_path)
                    result['logo_detection'] = logo_results
            
            return result
            
        except Exception as e:
            return {'error': f'File processing with logo detection failed: {str(e)}'}
    
    def add_logo_template(self, template_path, template_name):
        """
        Add a new logo template for detection
        
        Args:
            template_path: Path to the template image
            template_name: Name to identify the template
            
        Returns:
            Success status and message
        """
        try:
            success = self.logo_detector.add_template(template_path, template_name)
            if success:
                return {'success': True, 'message': f'Template {template_name} added successfully'}
            else:
                return {'success': False, 'message': f'Failed to add template {template_name}'}
        except Exception as e:
            return {'success': False, 'message': f'Error adding template: {str(e)}'}
    
    def visualize_logo_detections(self, file_path, output_path=None):
        """
        Create visualization of logo detections
        
        Args:
            file_path: Path to the image file
            output_path: Optional path to save the visualization
            
        Returns:
            Success status and visualization path
        """
        try:
            # Detect logos first
            detection_results = self.detect_logos_in_image(file_path)
            
            if 'error' in detection_results:
                return detection_results
            
            detections = detection_results.get('detections', [])
            
            if not detections:
                return {'success': True, 'message': 'No logos detected', 'detections': 0}
            
            # Create visualization
            visualization = self.logo_detector.visualize_detections(
                file_path, detections, output_path
            )
            
            if visualization is not None:
                return {
                    'success': True,
                    'message': f'Visualization created with {len(detections)} detections',
                    'detections': len(detections),
                    'output_path': output_path
                }
            else:
                return {'success': False, 'message': 'Failed to create visualization'}
                
        except Exception as e:
            return {'success': False, 'message': f'Visualization failed: {str(e)}'}
    
    def remove_logos_from_image(self, file_path, output_path=None, method='black_mask', mask_color=(0, 0, 0)):
        """
        Remove/mask detected logos from an image
        
        Args:
            file_path: Path to the image file
            output_path: Optional path to save the processed image
            method: Removal method ('black_mask', 'white_mask', 'blur', 'inpaint')
            mask_color: Color for masking (BGR format, default: black)
            
        Returns:
            Success status and processed image path
        """
        try:
            # Detect logos first
            detection_results = self.detect_logos_in_image(file_path)
            
            if 'error' in detection_results:
                return detection_results
            
            detections = detection_results.get('detections', [])
            
            if not detections:
                return {'success': True, 'message': 'No logos detected to remove', 'detections': 0}
            
            # Remove logos using YOLOv8 detector
            processed_image = self.logo_detector.remove_logos(
                file_path, detections, output_path, method
            )
            
            if processed_image is not None:
                return {
                    'success': True,
                    'message': f'Successfully removed {len(detections)} logos using {method} method',
                    'detections': len(detections),
                    'output_path': output_path,
                    'method': method
                }
            else:
                return {'success': False, 'message': 'Failed to remove logos'}
                
        except Exception as e:
            return {'success': False, 'message': f'Logo removal failed: {str(e)}'}
    
    def process_image_with_logo_removal(self, file_path, output_path=None, method='black_mask'):
        """
        Process an image by detecting and removing logos
        
        Args:
            file_path: Path to the image file
            output_path: Optional path to save the processed image
            method: Removal method ('black_mask', 'white_mask', 'blur', 'inpaint')
            
        Returns:
            Dictionary containing processing results
        """
        try:
            # Get file info
            file_info = self.get_file_info(file_path)
            
            # Detect and remove logos
            removal_results = self.remove_logos_from_image(file_path, output_path, method)
            
            # Extract text content (OCR)
            text_content = self._process_image(file_path)
            
            result = {
                'file_info': file_info,
                'text_content': text_content,
                'logo_removal': removal_results
            }
            
            return result
            
        except Exception as e:
            return {'error': f'Image processing with logo removal failed: {str(e)}'}
    
    def _process_excel(self, file_path):
        """Extract text from Excel files"""
        text = ""
        try:
            # Try with openpyxl first
            workbook = openpyxl.load_workbook(file_path)
            for sheet_name in workbook.sheetnames:
                sheet = workbook[sheet_name]
                text += f"Sheet: {sheet_name}\n"
                for row in sheet.iter_rows(values_only=True):
                    if any(cell for cell in row if cell is not None):
                        row_text = "\t".join(str(cell) if cell is not None else "" for cell in row)
                        if row_text.strip():
                            text += row_text + "\n"
        except Exception as e:
            # Fallback to pandas
            try:
                df = pd.read_excel(file_path)
                text = df.to_string()
            except Exception as e2:
                return f"Excel processing failed: {str(e2)}"
        return text.strip()
    
    def _process_powerpoint(self, file_path):
        """Extract text from PowerPoint files"""
        prs = Presentation(file_path)
        text = ""
        for slide_num, slide in enumerate(prs.slides):
            text += f"Slide {slide_num + 1}:\n"
            for shape in slide.shapes:
                if hasattr(shape, "text") and shape.text.strip():
                    text += shape.text + "\n"
        return text.strip()
    
    def get_file_info(self, file_path):
        """Get file information"""
        try:
            stat = os.stat(file_path)
            return {
                'size': stat.st_size,
                'modified': stat.st_mtime,
                'extension': os.path.splitext(file_path)[1].lower()
            }
        except Exception as e:
            return {'error': str(e)}
    
    def validate_file(self, file_path):
        """Validate file before processing"""
        try:
            # Check if file exists
            if not os.path.exists(file_path):
                return False, "File does not exist"
            
            # Check file size (max 100MB)
            file_size = os.path.getsize(file_path)
            if file_size > 100 * 1024 * 1024:
                return False, "File too large (max 100MB)"
            
            # Check file extension
            valid_extensions = ['.pdf', '.docx', '.txt', '.png', '.jpg', '.jpeg', '.xlsx', '.pptx']
            file_ext = os.path.splitext(file_path)[1].lower()
            if file_ext not in valid_extensions:
                return False, f"Unsupported file type: {file_ext}"
            
            return True, "File is valid"
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    def _is_encrypted_file(self, file_path):
        """Check if file is encrypted by trying to read it as text"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read(100)  # Read first 100 characters
                # Check if content looks like encrypted data (base64-like)
                return len(content) > 50 and all(c.isalnum() or c in '_-+/=' for c in content)
        except:
            return True  # If we can't read it as text, assume it's encrypted
    
    def _decrypt_file(self, encrypted_path):
        """Decrypt file using the security handler"""
        try:
            # Import security handler to decrypt
            from security_handler import SecurityHandler
            security_handler = SecurityHandler()
            return security_handler.decrypt_file(encrypted_path)
        except Exception as e:
            # If decryption fails, try to read as plain text
            try:
                with open(encrypted_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    # If it's readable text, return the path as is
                    if len(content) > 0 and not all(c.isalnum() or c in '_-+/=' for c in content[:100]):
                        return encrypted_path
            except:
                pass
            raise Exception(f"Could not decrypt file: {str(e)}")
    
    def _initialize_ml_models(self):
        """Initialize ML models for enhanced entity detection"""
        logger.info("Initializing ML models for enhanced PII detection...")
        
        # Initialize transformer model if available
        if TRANSFORMERS_AVAILABLE:
            try:
                self.transformer_model = pipeline(
                    "token-classification",
                    model="dbmdz/bert-large-cased-finetuned-conll03-english",
                    aggregation_strategy="simple"
                )
                logger.info("✅ Transformer model loaded successfully")
            except Exception as e:
                logger.warning(f"⚠️ Transformer model failed to load: {e}")
                self.transformer_model = None
        
        logger.info("ML model initialization complete")
    
    def load_pdf(self, file_path: str) -> Optional[fitz.Document]:
        """
        Load PDF document using PyMuPDF
        
        Args:
            file_path: Path to PDF file
            
        Returns:
            PyMuPDF document object or None if failed
        """
        if not PYMUPDF_AVAILABLE:
            logger.error("PyMuPDF not available. Cannot load PDF.")
            return None
        
        try:
            doc = fitz.open(file_path)
            logger.info(f"Successfully loaded PDF: {file_path}")
            return doc
        except Exception as e:
            logger.error(f"Failed to load PDF {file_path}: {e}")
            return None
    
    def extract_text_boxes(self, page: fitz.Page, dpi: int = 150) -> Dict:
        """
        Extract text with word-level coordinates using OCR
        
        Args:
            page: PyMuPDF page object
            dpi: DPI for OCR processing
            
        Returns:
            Dictionary containing words with coordinates and text
        """
        logger.info(f"Extracting text boxes from page {page.number}")
        
        try:
            # Render page to image
            pix = page.get_pixmap(dpi=dpi)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            
            # OCR with word-level coordinates
            data = pytesseract.image_to_data(img, output_type=pytesseract.Output.DICT)
            
            words = []
            for i, text in enumerate(data['text']):
                if text.strip():
                    words.append({
                        'text': text,
                        'left': int(data['left'][i]),
                        'top': int(data['top'][i]),
                        'width': int(data['width'][i]),
                        'height': int(data['height'][i]),
                        'confidence': int(data['conf'][i]) / 100.0,  # Convert to 0-1 scale
                        'page_width': pix.width,
                        'page_height': pix.height
                    })
            
            logger.info(f"Extracted {len(words)} words from page")
            return {
                'words': words,
                'page_width': pix.width,
                'page_height': pix.height,
                'success': True
            }
            
        except Exception as e:
            logger.error(f"Failed to extract text boxes: {e}")
            return {'words': [], 'success': False, 'error': str(e)}
    
    def detect_sensitive_entities(self, words: List[Dict], model: str = 'hybrid', 
                                 regex: bool = True, whitelist: Optional[List[str]] = None,
                                 confidence_threshold: float = 0.8) -> List[Dict]:
        """
        Detect sensitive entities using hybrid approach (ML + regex)
        
        Args:
            words: List of word dictionaries with coordinates
            model: ML model to use ('spacy', 'transformer', 'hybrid')
            regex: Whether to use regex patterns
            whitelist: List of words/entities to never redact
            confidence_threshold: Minimum confidence for detection
            
        Returns:
            List of detected entities with coordinates
        """
        logger.info(f"Detecting sensitive entities using {model} model")
        
        # Combine words into text
        full_text = ' '.join([w['text'] for w in words])
        entities = []
        
        # Update whitelist
        if whitelist:
            self.whitelist.update(whitelist)
        
        # 1. Regex-based detection for structured PII
        if regex:
            regex_entities = self._detect_with_regex(full_text, words)
            entities.extend(regex_entities)
            logger.info(f"Regex detection found {len(regex_entities)} entities")
        
        # 2. ML-based detection
        if model in ['spacy', 'hybrid'] and self.nlp:
            spacy_entities = self._detect_with_spacy(full_text, words)
            entities.extend(spacy_entities)
            logger.info(f"spaCy detection found {len(spacy_entities)} entities")
        
        if model in ['transformer', 'hybrid'] and self.transformer_model:
            transformer_entities = self._detect_with_transformer(full_text, words)
            entities.extend(transformer_entities)
            logger.info(f"Transformer detection found {len(transformer_entities)} entities")
        
        # 3. Filter by confidence threshold
        filtered_entities = [
            e for e in entities 
            if e.get('confidence', 0) >= confidence_threshold
        ]
        
        # 4. Remove whitelisted entities
        final_entities = [
            e for e in filtered_entities 
            if e['text'].lower() not in [w.lower() for w in self.whitelist]
        ]
        
        logger.info(f"Final detection: {len(final_entities)} entities after filtering")
        return final_entities
    
    def _detect_with_regex(self, text: str, words: List[Dict]) -> List[Dict]:
        """Detect PII using regex patterns"""
        entities = []
        
        for pii_type, pattern in self.regex_patterns.items():
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                # Find corresponding word coordinates
                word_coords = self._find_word_coordinates(match.start(), match.end(), words)
                if word_coords:
                    entities.append({
                        'type': pii_type,
                        'text': match.group(),
                        'start': match.start(),
                        'end': match.end(),
                        'confidence': 0.95,  # High confidence for regex
                        'method': 'regex',
                        'coordinates': word_coords
                    })
        
        return entities
    
    def _detect_with_spacy(self, text: str, words: List[Dict]) -> List[Dict]:
        """Detect PII using spaCy NER"""
        if not self.nlp:
            return []
        
        entities = []
        doc = self.nlp(text)
        
        for ent in doc.ents:
            if ent.label_ in ['PERSON', 'ORG', 'GPE', 'MONEY', 'DATE']:
                # Check context to avoid false positives
                context = self._get_context(text, ent.start_char, ent.end_char)
                if self._is_personal_context(context, ent.text):
                    word_coords = self._find_word_coordinates(ent.start_char, ent.end_char, words)
                    if word_coords:
                        entities.append({
                            'type': ent.label_.lower(),
                            'text': ent.text,
                            'start': ent.start_char,
                            'end': ent.end_char,
                            'confidence': 0.85,
                            'method': 'spacy',
                            'coordinates': word_coords
                        })
        
        return entities
    
    def _detect_with_transformer(self, text: str, words: List[Dict]) -> List[Dict]:
        """Detect PII using transformer model"""
        if not self.transformer_model:
            return []
        
        entities = []
        try:
            results = self.transformer_model(text)
            
            for result in results:
                if result['entity_group'] in ['PER', 'ORG', 'LOC']:
                    context = self._get_context(text, result['start'], result['end'])
                    if self._is_personal_context(context, result['word']):
                        word_coords = self._find_word_coordinates(result['start'], result['end'], words)
                        if word_coords:
                            entities.append({
                                'type': result['entity_group'].lower(),
                                'text': result['word'],
                                'start': result['start'],
                                'end': result['end'],
                                'confidence': result['score'],
                                'method': 'transformer',
                                'coordinates': word_coords
                            })
        except Exception as e:
            logger.error(f"Transformer detection failed: {e}")
        
        return entities
    
    def _find_word_coordinates(self, start: int, end: int, words: List[Dict]) -> Optional[Dict]:
        """Find word coordinates for a text span"""
        # Simple approach: find words that overlap with the span
        overlapping_words = []
        current_pos = 0
        
        for word in words:
            word_start = current_pos
            word_end = current_pos + len(word['text'])
            
            if word_start < end and word_end > start:
                overlapping_words.append(word)
            
            current_pos = word_end + 1  # +1 for space
        
        if overlapping_words:
            # Calculate bounding box
            x0 = min(w['left'] for w in overlapping_words)
            y0 = min(w['top'] for w in overlapping_words)
            x1 = max(w['left'] + w['width'] for w in overlapping_words)
            y1 = max(w['top'] + w['height'] for w in overlapping_words)
            
            return {
                'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1,
                'words': overlapping_words
            }
        
        return None
    
    def _get_context(self, text: str, start: int, end: int, window: int = 50) -> str:
        """Get context around a detection"""
        context_start = max(0, start - window)
        context_end = min(len(text), end + window)
        return text[context_start:context_end].lower()
    
    def _is_personal_context(self, context: str, text: str) -> bool:
        """Check if detection is in personal context"""
        personal_indicators = [
            'reported', 'said', 'told', 'mentioned', 'contact', 'employee',
            'belongs to', 'owned by', 'client', 'customer'
        ]
        
        business_indicators = [
            'company', 'corporation', 'business', 'server', 'system',
            'database', 'network', 'software', 'application'
        ]
        
        # Check for personal context
        has_personal = any(indicator in context for indicator in personal_indicators)
        has_business = any(indicator in context for indicator in business_indicators)
        
        # Skip if it's clearly business context
        if has_business and not has_personal:
            return False
        
        # Skip common business terms
        business_terms = ['it', 'hr', 'finance', 'marketing', 'sales', 'operations']
        if text.lower().strip() in business_terms:
            return False
        
        return True
    
    def redact_page(self, page: fitz.Page, entities: List[Dict], 
                   irreversible: bool = True) -> Dict:
        """
        Redact sensitive entities from a PDF page
        
        Args:
            page: PyMuPDF page object
            entities: List of entities to redact
            irreversible: Whether to make redactions irreversible
            
        Returns:
            Dictionary with redaction results
        """
        logger.info(f"Redacting {len(entities)} entities from page {page.number}")
        
        try:
            redaction_count = 0
            
            for entity in entities:
                if 'coordinates' not in entity:
                    continue
                
                coords = entity['coordinates']
                
                # Convert image coordinates to PDF coordinates
                page_rect = page.rect
                scale_x = page_rect.width / coords.get('page_width', 1000)
                scale_y = page_rect.height / coords.get('page_height', 1000)
                
                # Create PDF rectangle
                pdf_rect = fitz.Rect(
                    coords['x0'] * scale_x,
                    coords['y0'] * scale_y,
                    coords['x1'] * scale_x,
                    coords['y1'] * scale_y
                )
                
                if irreversible:
                    # Create redaction annotation
                    redact_annot = page.add_redact_annot(pdf_rect)
                    redact_annot.set_colors(stroke=(0, 0, 0), fill=(0, 0, 0))
                    redact_annot.update()
                    redaction_count += 1
                else:
                    # Draw black rectangle (reversible)
                    page.draw_rect(pdf_rect, color=(0, 0, 0), fill=(0, 0, 0))
                    redaction_count += 1
            
            # Apply redactions if irreversible
            if irreversible and redaction_count > 0:
                page.apply_redactions()
                logger.info(f"Applied {redaction_count} irreversible redactions")
            
            return {
                'success': True,
                'redactions_applied': redaction_count,
                'irreversible': irreversible
            }
            
        except Exception as e:
            logger.error(f"Redaction failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def save_pdf(self, doc: fitz.Document, output_path: str) -> Dict:
        """
        Save PDF document
        
        Args:
            doc: PyMuPDF document object
            output_path: Path to save the PDF
            
        Returns:
            Dictionary with save results
        """
        try:
            doc.save(output_path, garbage=4, deflate=True)
            logger.info(f"Successfully saved PDF to {output_path}")
            return {'success': True, 'output_path': output_path}
        except Exception as e:
            logger.error(f"Failed to save PDF: {e}")
            return {'success': False, 'error': str(e)}
    
    def process_pdf_enhanced(self, file_path: str, output_path: str, 
                            confidence_threshold: float = 0.8,
                            whitelist: Optional[List[str]] = None,
                            irreversible: bool = True,
                            dpi: int = 150) -> Dict:
        """
        Enhanced PDF processing with improved redaction
        
        Args:
            file_path: Path to input PDF
            output_path: Path to output redacted PDF
            confidence_threshold: Minimum confidence for detection
            whitelist: List of words/entities to never redact
            irreversible: Whether to make redactions irreversible
            dpi: DPI for OCR processing
            
        Returns:
            Dictionary with processing results
        """
        logger.info(f"Starting enhanced PDF processing: {file_path}")
        
        try:
            # 1. Load PDF
            doc = self.load_pdf(file_path)
            if not doc:
                return {'success': False, 'error': 'Failed to load PDF'}
            
            total_entities = []
            pages_processed = 0
            
            # 2. Process each page
            for page_num in range(len(doc)):
                page = doc[page_num]
                logger.info(f"Processing page {page_num + 1}")
                
                # 3. Extract text with coordinates
                text_boxes = self.extract_text_boxes(page, dpi)
                if not text_boxes['success']:
                    logger.warning(f"Failed to extract text from page {page_num + 1}")
                    continue
                
                # 4. Detect sensitive entities
                entities = self.detect_sensitive_entities(
                    text_boxes['words'],
                    model='hybrid',
                    regex=True,
                    whitelist=whitelist,
                    confidence_threshold=confidence_threshold
                )
                
                if entities:
                    # 5. Redact page
                    redaction_result = self.redact_page(page, entities, irreversible)
                    if redaction_result['success']:
                        total_entities.extend(entities)
                        pages_processed += 1
                        logger.info(f"Redacted {len(entities)} entities from page {page_num + 1}")
            
            # 6. Save PDF
            save_result = self.save_pdf(doc, output_path)
            doc.close()
            
            if save_result['success']:
                return {
                    'success': True,
                    'output_path': output_path,
                    'pages_processed': pages_processed,
                    'total_entities_redacted': len(total_entities),
                    'entities_by_type': self._count_entities_by_type(total_entities),
                    'confidence_threshold': confidence_threshold,
                    'irreversible': irreversible
                }
            else:
                return save_result
                
        except Exception as e:
            logger.error(f"Enhanced PDF processing failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def _count_entities_by_type(self, entities: List[Dict]) -> Dict[str, int]:
        """Count entities by type"""
        counts = {}
        for entity in entities:
            entity_type = entity.get('type', 'unknown')
            counts[entity_type] = counts.get(entity_type, 0) + 1
        return counts
    
    def set_confidence_threshold(self, threshold: float):
        """Set confidence threshold for entity detection"""
        self.confidence_threshold = threshold
        logger.info(f"Confidence threshold set to {threshold}")
    
    def add_to_whitelist(self, words: List[str]):
        """Add words to whitelist (never redact these)"""
        self.whitelist.update(words)
        logger.info(f"Added {len(words)} words to whitelist")
    
    def remove_from_whitelist(self, words: List[str]):
        """Remove words from whitelist"""
        for word in words:
            self.whitelist.discard(word)
        logger.info(f"Removed {len(words)} words from whitelist")
    
    def get_whitelist(self) -> List[str]:
        """Get current whitelist"""
        return list(self.whitelist)