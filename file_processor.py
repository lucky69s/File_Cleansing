"""
File Processing Engine for VIT File Cleansing System
Handles multiple file formats with OCR and text extraction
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
from enhanced_image_processor import EnhancedImageProcessor
from yolo_logo_detector import YOLOLogoDetector

# Try to import PyMuPDF, fallback if not available
try:
    import fitz  # PyMuPDF for advanced PDF manipulation
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False
    print("Warning: PyMuPDF not available. PDF masking will be limited to text-only.")

class FileProcessor:
    def __init__(self):
        # Configure Tesseract path (adjust for your system)
        # For macOS with Homebrew: pytesseract.pytesseract.tesseract_cmd = '/opt/homebrew/bin/tesseract'
        # For Windows: pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        # Initialize enhanced image processor
        self.image_processor = EnhancedImageProcessor()
        
        # Initialize YOLOv8 logo detector
        self.logo_detector = YOLOLogoDetector()
    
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
        
        Args:
            file_path: Path to the original PDF
            pii_detections: List of PII detections with positions
            output_path: Path to save the masked PDF
            masking_method: Method to use for masking ('black_rectangle', 'white_rectangle', 'blur')
            
        Returns:
            Dictionary with success status and output path
        """
        try:
            if not PYMUPDF_AVAILABLE:
                return {'success': False, 'message': 'PyMuPDF not available. Cannot create visual PDF masks.'}
            
            if not pii_detections:
                return {'success': True, 'message': 'No PII detected to mask', 'output_path': file_path}
            
            # Open the PDF with PyMuPDF
            doc = fitz.open(file_path)
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Get page dimensions
                page_rect = page.rect
                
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
                'message': f'Successfully created masked PDF with {len(pii_detections)} masked items',
                'output_path': output_path,
                'masked_items': len(pii_detections)
            }
            
        except Exception as e:
            return {'success': False, 'message': f'PDF masking failed: {str(e)}'}
    
    def process_pdf_with_masking(self, file_path, pii_detector, masking_method='black_rectangle'):
        """
        Process PDF file and create a masked version
        
        Args:
            file_path: Path to the PDF file
            pii_detector: PII detector instance
            masking_method: Method to use for masking
            
        Returns:
            Dictionary containing processing results
        """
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
            return {'error': f'PDF processing with masking failed: {str(e)}'}
    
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