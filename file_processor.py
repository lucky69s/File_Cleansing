"""
File Processing Engine for VIT File Cleansing System
Handles multiple file formats with OCR and text extraction
"""

import os
import PyPDF2
import pytesseract
from PIL import Image
import pandas as pd
from docx import Document
from pptx import Presentation
import openpyxl
import io
import tempfile
from enhanced_image_processor import EnhancedImageProcessor

class FileProcessor:
    def __init__(self):
        # Configure Tesseract path (adjust for your system)
        # For macOS with Homebrew: pytesseract.pytesseract.tesseract_cmd = '/opt/homebrew/bin/tesseract'
        # For Windows: pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        # Initialize enhanced image processor
        self.image_processor = EnhancedImageProcessor()
    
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