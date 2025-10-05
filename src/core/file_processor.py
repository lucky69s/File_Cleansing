#!/usr/bin/env python3
"""
Core File Processor - Handles multiple file types with robust processing
"""

import os
import io
import logging
import json
from typing import Dict, Any, List, Optional, Union
from pathlib import Path
from abc import ABC, abstractmethod
import fitz  # PyMuPDF
import cv2
import numpy as np
from PIL import Image
import pandas as pd
from pptx import Presentation
import zipfile
import tempfile
from datetime import datetime


def safe_json_serialize(obj):
    """Safely serialize objects to JSON, handling pandas types and other non-serializable objects"""
    import pandas as pd
    import numpy as np
    from datetime import datetime, date
    
    if isinstance(obj, dict):
        return {k: safe_json_serialize(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [safe_json_serialize(item) for item in obj]
    elif isinstance(obj, tuple):
        return list(safe_json_serialize(item) for item in obj)
    elif isinstance(obj, (pd.Series, pd.DataFrame)):
        # Convert pandas objects to JSON-serializable format
        if isinstance(obj, pd.Series):
            return obj.tolist()
        else:  # DataFrame
            # Convert DataFrame to records and handle nested pandas types
            records = obj.to_dict('records')
            return safe_json_serialize(records)
    elif isinstance(obj, pd.Timestamp):
        # Handle pandas Timestamp objects
        return obj.isoformat() if not pd.isna(obj) else None
    elif hasattr(obj, 'dtype'):  # pandas/numpy types
        if hasattr(obj, 'item'):  # numpy scalar
            return obj.item()
        elif hasattr(obj, 'tolist'):  # numpy array
            return obj.tolist()
        else:
            return str(obj)
    elif isinstance(obj, (datetime, date)):
        return obj.isoformat()
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif pd.isna(obj):  # Handle pandas NaN values
        return None
    elif hasattr(obj, 'isoformat'):  # datetime objects
        return obj.isoformat()
    elif hasattr(obj, '__dict__'):  # custom objects
        return str(obj)
    else:
        return obj

logger = logging.getLogger(__name__)


class FileProcessor(ABC):
    """Abstract base class for file processors"""
    
    @abstractmethod
    def process(self, file_path: str, **kwargs) -> Dict[str, Any]:
        """Process a file and return results"""
        pass
    
    @abstractmethod
    def get_supported_extensions(self) -> List[str]:
        """Get list of supported file extensions"""
        pass


class PDFProcessor(FileProcessor):
    """PDF file processor with OCR and analysis capabilities"""
    
    def __init__(self, ocr_processor=None, logo_detector=None):
        self.ocr_processor = ocr_processor
        self.logo_detector = logo_detector
    
    def process(self, file_path: str, **kwargs) -> Dict[str, Any]:
        """Process PDF file"""
        logger.info(f"Processing PDF: {file_path}")
        
        try:
            pdf_document = fitz.open(file_path)
            results = {
                'file_type': 'pdf',
                'pages': {},
                'metadata': self._extract_metadata(pdf_document),
                'processing_timestamp': datetime.now().isoformat()
            }
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                page_results = self._process_page(page, page_num, **kwargs)
                results['pages'][f'page_{page_num}'] = page_results
            
            pdf_document.close()
            return results
            
        except Exception as e:
            logger.error(f"PDF processing failed: {e}")
            return {'error': str(e), 'file_type': 'pdf'}
    
    def _process_page(self, page, page_num: int, **kwargs) -> Dict[str, Any]:
        """Process individual PDF page"""
        page_results = {
            'page_number': page_num,
            'dimensions': (page.rect.width, page.rect.height),
            'content': {}
        }
        
        # Extract text using OCR if available
        if self.ocr_processor:
            try:
                # Convert page to image for OCR
                mat = fitz.Matrix(2.0, 2.0)  # High resolution
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes("png")
                
                # Process with OCR
                ocr_results = self.ocr_processor.process_image(img_data)
                page_results['content']['text'] = ocr_results.get('text', '')
                page_results['content']['ocr_confidence'] = ocr_results.get('confidence', 0)
                
                # Detect logos if detector available
                if self.logo_detector and ocr_results.get('image'):
                    logo_results = self.logo_detector.detect(ocr_results['image'])
                    page_results['content']['logos'] = logo_results
                
            except Exception as e:
                logger.error(f"Page {page_num} processing failed: {e}")
                page_results['content']['error'] = str(e)
        
        return page_results
    
    def _extract_metadata(self, pdf_document) -> Dict[str, Any]:
        """Extract PDF metadata"""
        metadata = pdf_document.metadata
        return {
            'title': metadata.get('title', ''),
            'author': metadata.get('author', ''),
            'subject': metadata.get('subject', ''),
            'creator': metadata.get('creator', ''),
            'producer': metadata.get('producer', ''),
            'creation_date': metadata.get('creationDate', ''),
            'modification_date': metadata.get('modDate', ''),
            'page_count': len(pdf_document)
        }
    
    def get_supported_extensions(self) -> List[str]:
        return ['.pdf']


class ImageProcessor(FileProcessor):
    """Image file processor for various formats"""
    
    def __init__(self, ocr_processor=None, logo_detector=None):
        self.ocr_processor = ocr_processor
        self.logo_detector = logo_detector
        self.supported_formats = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']
    
    def process(self, file_path: str, **kwargs) -> Dict[str, Any]:
        """Process image file"""
        logger.info(f"Processing image: {file_path}")
        
        try:
            # Load image
            img = cv2.imread(file_path)
            pil_img = Image.open(file_path)
            
            results = {
                'file_type': 'image',
                'dimensions': img.shape[:2] if img is not None else (0, 0),
                'format': Path(file_path).suffix.lower(),
                'processing_timestamp': datetime.now().isoformat(),
                'content': {}
            }
            
            # Process with OCR if available
            if self.ocr_processor:
                ocr_results = self.ocr_processor.process_image(img)
                results['content']['text'] = ocr_results.get('text', '')
                results['content']['ocr_confidence'] = ocr_results.get('confidence', 0)
            
            # Detect logos if detector available
            if self.logo_detector:
                logo_results = self.logo_detector.detect(img)
                results['content']['logos'] = logo_results
            
            return results
            
        except Exception as e:
            logger.error(f"Image processing failed: {e}")
            return {'error': str(e), 'file_type': 'image'}
    
    def get_supported_extensions(self) -> List[str]:
        return self.supported_formats


class PowerPointProcessor(FileProcessor):
    """PowerPoint file processor"""
    
    def process(self, file_path: str, **kwargs) -> Dict[str, Any]:
        """Process PowerPoint file"""
        logger.info(f"Processing PowerPoint: {file_path}")
        
        try:
            presentation = Presentation(file_path)
            results = {
                'file_type': 'powerpoint',
                'slides': {},
                'metadata': self._extract_metadata(presentation),
                'processing_timestamp': datetime.now().isoformat()
            }
            
            for slide_num, slide in enumerate(presentation.slides):
                slide_results = self._process_slide(slide, slide_num)
                results['slides'][f'slide_{slide_num}'] = slide_results
            
            return results
            
        except Exception as e:
            logger.error(f"PowerPoint processing failed: {e}")
            return {'error': str(e), 'file_type': 'powerpoint'}
    
    def _process_slide(self, slide, slide_num: int) -> Dict[str, Any]:
        """Process individual slide"""
        slide_results = {
            'slide_number': slide_num,
            'content': {
                'text': '',
                'shapes': []
            }
        }
        
        slide_text = ""
        for shape in slide.shapes:
            if hasattr(shape, "text") and shape.text:
                slide_text += shape.text + "\n"
                slide_results['content']['shapes'].append({
                    'type': shape.shape_type,
                    'text': shape.text
                })
        
        slide_results['content']['text'] = slide_text.strip()
        return slide_results
    
    def _extract_metadata(self, presentation) -> Dict[str, Any]:
        """Extract presentation metadata"""
        return {
            'slide_count': len(presentation.slides),
            'slide_size': (presentation.slide_width, presentation.slide_height) if hasattr(presentation, 'slide_width') else (0, 0)
        }
    
    def get_supported_extensions(self) -> List[str]:
        return ['.pptx', '.ppt']


class ExcelProcessor(FileProcessor):
    """Excel file processor"""
    
    def __init__(self, **kwargs):
        """Initialize Excel processor"""
        pass
    
    def process(self, file_path: str, **kwargs) -> Dict[str, Any]:
        """Process Excel file"""
        logger.info(f"Processing Excel: {file_path}")
        
        try:
            # Read all sheets
            excel_file = pd.ExcelFile(file_path)
            results = {
                'file_type': 'excel',
                'sheets': {},
                'metadata': {
                    'sheet_names': excel_file.sheet_names,
                    'sheet_count': len(excel_file.sheet_names)
                },
                'processing_timestamp': datetime.now().isoformat()
            }
            
            for sheet_name in excel_file.sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                sheet_results = self._process_sheet(df, sheet_name)
                results['sheets'][sheet_name] = sheet_results
            
            return results
            
        except Exception as e:
            logger.error(f"Excel processing failed: {e}")
            return {'error': str(e), 'file_type': 'excel'}
    
    def _process_sheet(self, df: pd.DataFrame, sheet_name: str) -> Dict[str, Any]:
        """Process individual sheet"""
        # Convert sample data to JSON-serializable format
        sample_data = []
        if not df.empty:
            try:
                # Convert to records and handle any non-serializable values
                sample_df = df.head(10).copy()
                
                # Handle ObjectDType columns and other problematic types
                for col in sample_df.columns:
                    if sample_df[col].dtype == 'object':
                        # Convert object columns to string, handling NaN values
                        sample_df[col] = sample_df[col].astype(str)
                        sample_df[col] = sample_df[col].replace('nan', None)
                    elif pd.api.types.is_datetime64_any_dtype(sample_df[col]):
                        # Convert datetime columns to ISO format strings
                        sample_df[col] = sample_df[col].dt.strftime('%Y-%m-%d %H:%M:%S')
                        sample_df[col] = sample_df[col].replace('NaT', None)
                    elif pd.api.types.is_numeric_dtype(sample_df[col]):
                        # Handle numeric columns with NaN values
                        sample_df[col] = sample_df[col].replace({np.nan: None})
                
                sample_data = sample_df.to_dict('records')
                # Apply safe serialization to handle any remaining non-serializable objects
                sample_data = safe_json_serialize(sample_data)
            except Exception as e:
                logger.warning(f"Could not serialize sample data for sheet {sheet_name}: {e}")
                sample_data = []
        
        return {
            'sheet_name': sheet_name,
            'dimensions': df.shape,
            'columns': df.columns.tolist(),
            'data_types': {col: str(dtype) for col, dtype in df.dtypes.items()},
            'content': {
                'text': df.to_string(),
                'sample_data': sample_data
            }
        }
    
    def get_supported_extensions(self) -> List[str]:
        return ['.xlsx', '.xls']


class TextProcessor(FileProcessor):
    """Text file processor"""
    
    def __init__(self, **kwargs):
        """Initialize text processor"""
        pass
    
    def process(self, file_path: str, **kwargs) -> Dict[str, Any]:
        """Process text file"""
        logger.info(f"Processing text file: {file_path}")
        
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            results = {
                'file_type': 'text',
                'content': {
                    'text': content,
                    'line_count': len(content.splitlines()),
                    'character_count': len(content),
                    'word_count': len(content.split())
                },
                'processing_timestamp': datetime.now().isoformat()
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Text processing failed: {e}")
            return {'error': str(e), 'file_type': 'text'}
    
    def get_supported_extensions(self) -> List[str]:
        return ['.txt', '.md', '.log']


class DocumentProcessor(FileProcessor):
    """Word document processor (basic implementation)"""
    
    def __init__(self, **kwargs):
        """Initialize document processor"""
        pass
    
    def process(self, file_path: str, **kwargs) -> Dict[str, Any]:
        """Process Word document"""
        logger.info(f"Processing Word document: {file_path}")
        
        try:
            # Basic text extraction - would need python-docx for full implementation
            results = {
                'file_type': 'document',
                'content': {
                    'text': 'Document processing not fully implemented',
                    'note': 'Requires python-docx library for full functionality'
                },
                'processing_timestamp': datetime.now().isoformat()
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Document processing failed: {e}")
            return {'error': str(e), 'file_type': 'document'}
    
    def get_supported_extensions(self) -> List[str]:
        return ['.docx', '.doc']


class FileProcessorFactory:
    """Factory for creating appropriate file processors"""
    
    def __init__(self):
        self.processors = {
            '.pdf': PDFProcessor,
            '.jpg': ImageProcessor,
            '.jpeg': ImageProcessor,
            '.png': ImageProcessor,
            '.bmp': ImageProcessor,
            '.tiff': ImageProcessor,
            '.tif': ImageProcessor,
            '.pptx': PowerPointProcessor,
            '.ppt': PowerPointProcessor,
            '.xlsx': ExcelProcessor,
            '.xls': ExcelProcessor,
            '.txt': TextProcessor,
            '.md': TextProcessor,
            '.log': TextProcessor,
            '.docx': DocumentProcessor,
            '.doc': DocumentProcessor
        }
    
    def create_processor(self, file_path: str, **kwargs) -> Optional[FileProcessor]:
        """Create appropriate processor for file"""
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext in self.processors:
            processor_class = self.processors[file_ext]
            return processor_class(**kwargs)
        
        logger.warning(f"No processor available for file type: {file_ext}")
        return None
    
    def get_supported_extensions(self) -> List[str]:
        """Get all supported file extensions"""
        return list(self.processors.keys())


class BatchProcessor:
    """Process multiple files in batch"""
    
    def __init__(self, factory: FileProcessorFactory):
        self.factory = factory
    
    def process_files(self, file_paths: List[str], **kwargs) -> Dict[str, Any]:
        """Process multiple files"""
        results = {
            'files_processed': {},
            'summary': {
                'total_files': len(file_paths),
                'successful': 0,
                'failed': 0,
                'processing_time': 0
            },
            'processing_timestamp': datetime.now().isoformat()
        }
        
        start_time = datetime.now()
        
        for file_path in file_paths:
            try:
                processor = self.factory.create_processor(file_path, **kwargs)
                if processor:
                    file_results = processor.process(file_path, **kwargs)
                    results['files_processed'][file_path] = file_results
                    
                    if 'error' not in file_results:
                        results['summary']['successful'] += 1
                    else:
                        results['summary']['failed'] += 1
                else:
                    results['files_processed'][file_path] = {'error': 'Unsupported file type'}
                    results['summary']['failed'] += 1
                    
            except Exception as e:
                logger.error(f"Failed to process {file_path}: {e}")
                results['files_processed'][file_path] = {'error': str(e)}
                results['summary']['failed'] += 1
        
        end_time = datetime.now()
        results['summary']['processing_time'] = (end_time - start_time).total_seconds()
        
        return results
    
    def process_zip(self, zip_path: str, **kwargs) -> Dict[str, Any]:
        """Process files from ZIP archive"""
        logger.info(f"Processing ZIP file: {zip_path}")
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                file_list = zip_ref.namelist()
                
                # Filter out directories
                file_paths = [f for f in file_list if not f.endswith('/')]
                
                # Extract files to temporary directory
                temp_dir = tempfile.mkdtemp()
                extracted_files = []
                
                for file_name in file_paths:
                    try:
                        # Extract file
                        zip_ref.extract(file_name, temp_dir)
                        extracted_path = os.path.join(temp_dir, file_name)
                        extracted_files.append(extracted_path)
                    except Exception as e:
                        logger.error(f"Failed to extract {file_name}: {e}")
                
                # Process extracted files
                results = self.process_files(extracted_files, **kwargs)
                
                # Clean up temporary files
                for file_path in extracted_files:
                    try:
                        os.unlink(file_path)
                    except:
                        pass
                
                try:
                    os.rmdir(temp_dir)
                except:
                    pass
                
                results['input_file'] = zip_path
                results['extracted_files'] = file_paths
                
                return results
                
        except Exception as e:
            logger.error(f"ZIP processing failed: {e}")
            return {'error': str(e), 'input_file': zip_path}
