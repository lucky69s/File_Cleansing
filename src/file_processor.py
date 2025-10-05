"""
File Processing Engine
Handles multiple file formats with OCR and text extraction
"""

import os
import io
import tempfile
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import logging
import warnings
warnings.filterwarnings("ignore")

# File processing imports
try:
    import PyPDF2
    PYPDF2_AVAILABLE = True
except ImportError:
    PYPDF2_AVAILABLE = False

try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False

try:
    from docx import Document
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False

try:
    from pptx import Presentation
    PPTX_AVAILABLE = True
except ImportError:
    PPTX_AVAILABLE = False

try:
    import openpyxl
    OPENPYXL_AVAILABLE = True
except ImportError:
    OPENPYXL_AVAILABLE = False

try:
    import pytesseract
    from PIL import Image
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False

try:
    import pandas as pd
    PANDAS_AVAILABLE = True
except ImportError:
    PANDAS_AVAILABLE = False

logger = logging.getLogger(__name__)

@dataclass
class FileInfo:
    """File information container"""
    filename: str
    file_size: int
    file_type: str
    extension: str
    mime_type: Optional[str] = None
    created_at: Optional[str] = None
    modified_at: Optional[str] = None

@dataclass
class ProcessingResult:
    """File processing result"""
    success: bool
    text_content: str
    file_info: FileInfo
    processing_time: float
    error_message: Optional[str] = None
    metadata: Optional[Dict] = None

class BaseFileProcessor(ABC):
    """Abstract base class for file processors"""
    
    @abstractmethod
    def can_process(self, file_path: str) -> bool:
        """Check if this processor can handle the file"""
        pass
    
    @abstractmethod
    def process(self, file_path: str) -> ProcessingResult:
        """Process the file and extract text"""
        pass

class PDFProcessor(BaseFileProcessor):
    """PDF file processor with OCR support"""
    
    def __init__(self, use_ocr: bool = True, dpi: int = 150):
        self.use_ocr = use_ocr and TESSERACT_AVAILABLE
        self.dpi = dpi
    
    def can_process(self, file_path: str) -> bool:
        """Check if file is a PDF"""
        return file_path.lower().endswith('.pdf')
    
    def process(self, file_path: str) -> ProcessingResult:
        """Process PDF file"""
        start_time = os.path.getmtime(file_path)
        
        try:
            file_info = self._get_file_info(file_path)
            
            # Try text extraction first
            text_content = self._extract_text_pdf(file_path)
            
            # If no text or very little text, try OCR
            if not text_content or len(text_content.strip()) < 50:
                if self.use_ocr:
                    ocr_text = self._extract_text_ocr(file_path)
                    if ocr_text:
                        text_content = ocr_text
            
            processing_time = os.path.getmtime(file_path) - start_time
            
            return ProcessingResult(
                success=True,
                text_content=text_content,
                file_info=file_info,
                processing_time=processing_time,
                metadata={'method': 'pdf_extraction'}
            )
            
        except Exception as e:
            logger.error(f"PDF processing failed: {e}")
            return ProcessingResult(
                success=False,
                text_content="",
                file_info=self._get_file_info(file_path),
                processing_time=0,
                error_message=str(e)
            )
    
    def _extract_text_pdf(self, file_path: str) -> str:
        """Extract text from PDF using PyPDF2"""
        if not PYPDF2_AVAILABLE:
            return ""
        
        try:
            text = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text.strip()
        except Exception as e:
            logger.warning(f"PyPDF2 extraction failed: {e}")
            return ""
    
    def _extract_text_ocr(self, file_path: str) -> str:
        """Extract text from PDF using OCR"""
        if not TESSERACT_AVAILABLE or not PYMUPDF_AVAILABLE:
            return ""
        
        try:
            text = ""
            doc = fitz.open(file_path)
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                pix = page.get_pixmap(dpi=self.dpi)
                img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                
                page_text = pytesseract.image_to_string(img)
                if page_text:
                    text += page_text + "\n"
            
            doc.close()
            return text.strip()
        except Exception as e:
            logger.warning(f"OCR extraction failed: {e}")
            return ""
    
    def _get_file_info(self, file_path: str) -> FileInfo:
        """Get file information"""
        stat = os.stat(file_path)
        return FileInfo(
            filename=os.path.basename(file_path),
            file_size=stat.st_size,
            file_type='pdf',
            extension='.pdf',
            mime_type='application/pdf',
            modified_at=str(stat.st_mtime)
        )

class DOCXProcessor(BaseFileProcessor):
    """DOCX file processor"""
    
    def can_process(self, file_path: str) -> bool:
        """Check if file is a DOCX"""
        return file_path.lower().endswith('.docx')
    
    def process(self, file_path: str) -> ProcessingResult:
        """Process DOCX file"""
        start_time = os.path.getmtime(file_path)
        
        try:
            file_info = self._get_file_info(file_path)
            
            if not DOCX_AVAILABLE:
                raise Exception("python-docx not available")
            
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                if paragraph.text.strip():
                    text += paragraph.text + "\n"
            
            processing_time = os.path.getmtime(file_path) - start_time
            
            return ProcessingResult(
                success=True,
                text_content=text.strip(),
                file_info=file_info,
                processing_time=processing_time,
                metadata={'method': 'docx_extraction'}
            )
            
        except Exception as e:
            logger.error(f"DOCX processing failed: {e}")
            return ProcessingResult(
                success=False,
                text_content="",
                file_info=self._get_file_info(file_path),
                processing_time=0,
                error_message=str(e)
            )
    
    def _get_file_info(self, file_path: str) -> FileInfo:
        """Get file information"""
        stat = os.stat(file_path)
        return FileInfo(
            filename=os.path.basename(file_path),
            file_size=stat.st_size,
            file_type='docx',
            extension='.docx',
            mime_type='application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            modified_at=str(stat.st_mtime)
        )

class TXTProcessor(BaseFileProcessor):
    """Text file processor"""
    
    def can_process(self, file_path: str) -> bool:
        """Check if file is a text file"""
        return file_path.lower().endswith('.txt')
    
    def process(self, file_path: str) -> ProcessingResult:
        """Process text file"""
        start_time = os.path.getmtime(file_path)
        
        try:
            file_info = self._get_file_info(file_path)
            
            # Try different encodings
            encodings = ['utf-8', 'latin-1', 'cp1252', 'iso-8859-1']
            text_content = ""
            
            for encoding in encodings:
                try:
                    with open(file_path, 'r', encoding=encoding) as file:
                        text_content = file.read()
                    break
                except UnicodeDecodeError:
                    continue
            
            if not text_content:
                raise Exception("Could not decode text file")
            
            processing_time = os.path.getmtime(file_path) - start_time
            
            return ProcessingResult(
                success=True,
                text_content=text_content,
                file_info=file_info,
                processing_time=processing_time,
                metadata={'method': 'text_extraction'}
            )
            
        except Exception as e:
            logger.error(f"TXT processing failed: {e}")
            return ProcessingResult(
                success=False,
                text_content="",
                file_info=self._get_file_info(file_path),
                processing_time=0,
                error_message=str(e)
            )
    
    def _get_file_info(self, file_path: str) -> FileInfo:
        """Get file information"""
        stat = os.stat(file_path)
        return FileInfo(
            filename=os.path.basename(file_path),
            file_size=stat.st_size,
            file_type='txt',
            extension='.txt',
            mime_type='text/plain',
            modified_at=str(stat.st_mtime)
        )

class ImageProcessor(BaseFileProcessor):
    """Image file processor with OCR"""
    
    def __init__(self, dpi: int = 150):
        self.dpi = dpi
        self.supported_formats = ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']
    
    def can_process(self, file_path: str) -> bool:
        """Check if file is an image"""
        return any(file_path.lower().endswith(ext) for ext in self.supported_formats)
    
    def process(self, file_path: str) -> ProcessingResult:
        """Process image file with OCR"""
        start_time = os.path.getmtime(file_path)
        
        try:
            file_info = self._get_file_info(file_path)
            
            if not TESSERACT_AVAILABLE:
                raise Exception("Tesseract OCR not available")
            
            # Load image
            image = Image.open(file_path)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Extract text using OCR
            text_content = pytesseract.image_to_string(image)
            
            processing_time = os.path.getmtime(file_path) - start_time
            
            return ProcessingResult(
                success=True,
                text_content=text_content.strip(),
                file_info=file_info,
                processing_time=processing_time,
                metadata={'method': 'ocr_extraction', 'dpi': self.dpi}
            )
            
        except Exception as e:
            logger.error(f"Image processing failed: {e}")
            return ProcessingResult(
                success=False,
                text_content="",
                file_info=self._get_file_info(file_path),
                processing_time=0,
                error_message=str(e)
            )
    
    def _get_file_info(self, file_path: str) -> FileInfo:
        """Get file information"""
        stat = os.stat(file_path)
        extension = os.path.splitext(file_path)[1].lower()
        return FileInfo(
            filename=os.path.basename(file_path),
            file_size=stat.st_size,
            file_type='image',
            extension=extension,
            mime_type=f'image/{extension[1:]}',
            modified_at=str(stat.st_mtime)
        )

class ExcelProcessor(BaseFileProcessor):
    """Excel file processor"""
    
    def can_process(self, file_path: str) -> bool:
        """Check if file is an Excel file"""
        return file_path.lower().endswith(('.xlsx', '.xls'))
    
    def process(self, file_path: str) -> ProcessingResult:
        """Process Excel file"""
        start_time = os.path.getmtime(file_path)
        
        try:
            file_info = self._get_file_info(file_path)
            
            if not OPENPYXL_AVAILABLE and not PANDAS_AVAILABLE:
                raise Exception("Excel processing libraries not available")
            
            text_content = ""
            
            # Try with openpyxl first
            if OPENPYXL_AVAILABLE:
                try:
                    workbook = openpyxl.load_workbook(file_path)
                    for sheet_name in workbook.sheetnames:
                        sheet = workbook[sheet_name]
                        text_content += f"Sheet: {sheet_name}\n"
                        for row in sheet.iter_rows(values_only=True):
                            if any(cell for cell in row if cell is not None):
                                row_text = "\t".join(str(cell) if cell is not None else "" for cell in row)
                                if row_text.strip():
                                    text_content += row_text + "\n"
                except Exception as e:
                    logger.warning(f"OpenPyXL processing failed: {e}")
                    text_content = ""
            
            # Fallback to pandas
            if not text_content and PANDAS_AVAILABLE:
                try:
                    df = pd.read_excel(file_path)
                    text_content = df.to_string()
                except Exception as e:
                    logger.warning(f"Pandas processing failed: {e}")
            
            processing_time = os.path.getmtime(file_path) - start_time
            
            return ProcessingResult(
                success=True,
                text_content=text_content.strip(),
                file_info=file_info,
                processing_time=processing_time,
                metadata={'method': 'excel_extraction'}
            )
            
        except Exception as e:
            logger.error(f"Excel processing failed: {e}")
            return ProcessingResult(
                success=False,
                text_content="",
                file_info=self._get_file_info(file_path),
                processing_time=0,
                error_message=str(e)
            )
    
    def _get_file_info(self, file_path: str) -> FileInfo:
        """Get file information"""
        stat = os.stat(file_path)
        extension = os.path.splitext(file_path)[1].lower()
        return FileInfo(
            filename=os.path.basename(file_path),
            file_size=stat.st_size,
            file_type='excel',
            extension=extension,
            mime_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            modified_at=str(stat.st_mtime)
        )

class PowerPointProcessor(BaseFileProcessor):
    """PowerPoint file processor"""
    
    def can_process(self, file_path: str) -> bool:
        """Check if file is a PowerPoint file"""
        return file_path.lower().endswith(('.pptx', '.ppt'))
    
    def process(self, file_path: str) -> ProcessingResult:
        """Process PowerPoint file"""
        start_time = os.path.getmtime(file_path)
        
        try:
            file_info = self._get_file_info(file_path)
            
            if not PPTX_AVAILABLE:
                raise Exception("python-pptx not available")
            
            prs = Presentation(file_path)
            text_content = ""
            
            for slide_num, slide in enumerate(prs.slides):
                text_content += f"Slide {slide_num + 1}:\n"
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        text_content += shape.text + "\n"
            
            processing_time = os.path.getmtime(file_path) - start_time
            
            return ProcessingResult(
                success=True,
                text_content=text_content.strip(),
                file_info=file_info,
                processing_time=processing_time,
                metadata={'method': 'powerpoint_extraction'}
            )
            
        except Exception as e:
            logger.error(f"PowerPoint processing failed: {e}")
            return ProcessingResult(
                success=False,
                text_content="",
                file_info=self._get_file_info(file_path),
                processing_time=0,
                error_message=str(e)
            )
    
    def _get_file_info(self, file_path: str) -> FileInfo:
        """Get file information"""
        stat = os.stat(file_path)
        extension = os.path.splitext(file_path)[1].lower()
        return FileInfo(
            filename=os.path.basename(file_path),
            file_size=stat.st_size,
            file_type='powerpoint',
            extension=extension,
            mime_type='application/vnd.openxmlformats-officedocument.presentationml.presentation',
            modified_at=str(stat.st_mtime)
        )

class FileProcessorFactory:
    """Factory for creating file processors"""
    
    def __init__(self):
        self.processors = [
            PDFProcessor(),
            DOCXProcessor(),
            TXTProcessor(),
            ImageProcessor(),
            ExcelProcessor(),
            PowerPointProcessor()
        ]
    
    def get_processor(self, file_path: str) -> Optional[BaseFileProcessor]:
        """Get appropriate processor for file"""
        for processor in self.processors:
            if processor.can_process(file_path):
                return processor
        return None
    
    def process_file(self, file_path: str) -> ProcessingResult:
        """Process file using appropriate processor"""
        processor = self.get_processor(file_path)
        
        if not processor:
            return ProcessingResult(
                success=False,
                text_content="",
                file_info=self._get_basic_file_info(file_path),
                processing_time=0,
                error_message=f"Unsupported file type: {os.path.splitext(file_path)[1]}"
            )
        
        return processor.process(file_path)
    
    def _get_basic_file_info(self, file_path: str) -> FileInfo:
        """Get basic file information"""
        stat = os.stat(file_path)
        extension = os.path.splitext(file_path)[1].lower()
        return FileInfo(
            filename=os.path.basename(file_path),
            file_size=stat.st_size,
            file_type='unknown',
            extension=extension,
            modified_at=str(stat.st_mtime)
        )
    
    def get_supported_formats(self) -> List[str]:
        """Get list of supported file formats"""
        formats = []
        for processor in self.processors:
            if hasattr(processor, 'supported_formats'):
                formats.extend(processor.supported_formats)
            elif hasattr(processor, 'can_process'):
                # This is a simplified way to get formats
                if isinstance(processor, PDFProcessor):
                    formats.append('.pdf')
                elif isinstance(processor, DOCXProcessor):
                    formats.append('.docx')
                elif isinstance(processor, TXTProcessor):
                    formats.append('.txt')
                elif isinstance(processor, ImageProcessor):
                    formats.extend(['.png', '.jpg', '.jpeg', '.bmp', '.tiff'])
                elif isinstance(processor, ExcelProcessor):
                    formats.extend(['.xlsx', '.xls'])
                elif isinstance(processor, PowerPointProcessor):
                    formats.extend(['.pptx', '.ppt'])
        
        return list(set(formats))

# Convenience function
def process_file(file_path: str) -> ProcessingResult:
    """Process a file and return the result"""
    factory = FileProcessorFactory()
    return factory.process_file(file_path)
