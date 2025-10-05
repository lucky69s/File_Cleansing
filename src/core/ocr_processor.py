#!/usr/bin/env python3
"""
OCR Processor - Handles text extraction from images and documents
"""

import io
import logging
from typing import Dict, Any, Optional, List, Tuple, Union
import cv2
import numpy as np
from PIL import Image
import pytesseract
from concurrent.futures import ThreadPoolExecutor, as_completed
import threading

logger = logging.getLogger(__name__)


class OCRProcessor:
    """OCR processor with enhanced accuracy and parallel processing"""
    
    def __init__(self, 
                 tesseract_path: Optional[str] = None,
                 languages: List[str] = None,
                 config: str = None,
                 enable_preprocessing: bool = True):
        """
        Initialize OCR processor
        
        Args:
            tesseract_path: Path to tesseract executable
            languages: List of languages for OCR (default: ['eng'])
            config: Tesseract configuration string
            enable_preprocessing: Enable image preprocessing for better accuracy
        """
        self.tesseract_path = tesseract_path
        self.languages = languages or ['eng']
        self.config = config or '--oem 3 --psm 6'
        self.enable_preprocessing = enable_preprocessing
        self._lock = threading.Lock()
        
        # Configure tesseract path if provided
        if self.tesseract_path:
            pytesseract.pytesseract.tesseract_cmd = self.tesseract_path
        
        # Enhanced configuration for better accuracy
        self.enhanced_config = '--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz.,!?@#$%^&*()_+-=[]{}|;:\'",.<>?/~` '
    
    def process_image(self, image_data: Union[np.ndarray, bytes, str], 
                     return_image: bool = False) -> Dict[str, Any]:
        """
        Process image for OCR text extraction
        
        Args:
            image_data: Image as numpy array, bytes, or file path
            return_image: Whether to return processed image
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            # Convert input to numpy array
            img = self._prepare_image(image_data)
            
            # Preprocess image for better OCR accuracy
            if self.enable_preprocessing:
                processed_img = self._preprocess_image(img)
            else:
                processed_img = img
            
            # Extract text using multiple methods for better accuracy
            results = self._extract_text_multiple_methods(processed_img)
            
            # Combine results and select best
            best_result = self._select_best_result(results)
            
            # Prepare return data
            result = {
                'text': best_result['text'],
                'confidence': best_result['confidence'],
                'method': best_result['method'],
                'processing_time': best_result['processing_time'],
                'word_count': len(best_result['text'].split()),
                'character_count': len(best_result['text'])
            }
            
            if return_image:
                result['image'] = processed_img
            
            return result
            
        except Exception as e:
            logger.error(f"OCR processing failed: {e}")
            return {
                'text': '',
                'confidence': 0,
                'error': str(e),
                'method': 'failed'
            }
    
    def process_batch(self, image_data_list: List[Union[np.ndarray, bytes, str]], 
                     max_workers: int = 4) -> List[Dict[str, Any]]:
        """
        Process multiple images in parallel
        
        Args:
            image_data_list: List of images to process
            max_workers: Maximum number of worker threads
            
        Returns:
            List of OCR results
        """
        results = []
        
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Submit all tasks
            future_to_index = {
                executor.submit(self.process_image, img_data): i 
                for i, img_data in enumerate(image_data_list)
            }
            
            # Collect results in order
            results = [None] * len(image_data_list)
            
            for future in as_completed(future_to_index):
                index = future_to_index[future]
                try:
                    result = future.result()
                    results[index] = result
                except Exception as e:
                    logger.error(f"Batch processing failed for image {index}: {e}")
                    results[index] = {
                        'text': '',
                        'confidence': 0,
                        'error': str(e)
                    }
        
        return results
    
    def _prepare_image(self, image_data: Union[np.ndarray, bytes, str]) -> np.ndarray:
        """Prepare image data for processing"""
        if isinstance(image_data, np.ndarray):
            return image_data.copy()
        elif isinstance(image_data, bytes):
            nparr = np.frombuffer(image_data, np.uint8)
            return cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        elif isinstance(image_data, str):
            return cv2.imread(image_data)
        else:
            raise ValueError(f"Unsupported image data type: {type(image_data)}")
    
    def _preprocess_image(self, img: np.ndarray) -> np.ndarray:
        """Preprocess image for better OCR accuracy"""
        try:
            # Convert to grayscale
            if len(img.shape) == 3:
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            else:
                gray = img.copy()
            
            # Apply denoising
            denoised = cv2.fastNlMeansDenoising(gray)
            
            # Apply adaptive thresholding
            thresh = cv2.adaptiveThreshold(
                denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
            
            # Morphological operations to clean up
            kernel = np.ones((1, 1), np.uint8)
            cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
            
            # Scale up for better OCR (2x)
            height, width = cleaned.shape
            scaled = cv2.resize(cleaned, (width * 2, height * 2), 
                              interpolation=cv2.INTER_CUBIC)
            
            return scaled
            
        except Exception as e:
            logger.warning(f"Image preprocessing failed: {e}")
            return img
    
    def _extract_text_multiple_methods(self, img: np.ndarray) -> List[Dict[str, Any]]:
        """Extract text using multiple OCR methods"""
        results = []
        
        # Method 1: Standard OCR
        try:
            start_time = cv2.getTickCount()
            text = pytesseract.image_to_string(img, lang='+'.join(self.languages), config=self.config)
            confidence_data = pytesseract.image_to_data(img, lang='+'.join(self.languages), config=self.config, output_type=pytesseract.Output.DICT)
            
            # Calculate average confidence
            confidences = [int(conf) for conf in confidence_data['conf'] if int(conf) > 0]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            end_time = cv2.getTickCount()
            processing_time = (end_time - start_time) / cv2.getTickFrequency()
            
            results.append({
                'text': text.strip(),
                'confidence': avg_confidence / 100.0,  # Convert to 0-1 scale
                'method': 'standard',
                'processing_time': processing_time
            })
        except Exception as e:
            logger.warning(f"Standard OCR failed: {e}")
        
        # Method 2: Enhanced OCR with different PSM
        try:
            start_time = cv2.getTickCount()
            enhanced_config = '--oem 3 --psm 3'
            text = pytesseract.image_to_string(img, lang='+'.join(self.languages), config=enhanced_config)
            confidence_data = pytesseract.image_to_data(img, lang='+'.join(self.languages), config=enhanced_config, output_type=pytesseract.Output.DICT)
            
            confidences = [int(conf) for conf in confidence_data['conf'] if int(conf) > 0]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            end_time = cv2.getTickCount()
            processing_time = (end_time - start_time) / cv2.getTickFrequency()
            
            results.append({
                'text': text.strip(),
                'confidence': avg_confidence / 100.0,
                'method': 'enhanced_psm3',
                'processing_time': processing_time
            })
        except Exception as e:
            logger.warning(f"Enhanced OCR failed: {e}")
        
        # Method 3: OCR with character whitelist
        try:
            start_time = cv2.getTickCount()
            text = pytesseract.image_to_string(img, lang='+'.join(self.languages), config=self.enhanced_config)
            confidence_data = pytesseract.image_to_data(img, lang='+'.join(self.languages), config=self.enhanced_config, output_type=pytesseract.Output.DICT)
            
            confidences = [int(conf) for conf in confidence_data['conf'] if int(conf) > 0]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
            
            end_time = cv2.getTickCount()
            processing_time = (end_time - start_time) / cv2.getTickFrequency()
            
            results.append({
                'text': text.strip(),
                'confidence': avg_confidence / 100.0,
                'method': 'whitelist',
                'processing_time': processing_time
            })
        except Exception as e:
            logger.warning(f"Whitelist OCR failed: {e}")
        
        return results
    
    def _select_best_result(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Select the best OCR result based on confidence and text length"""
        if not results:
            return {
                'text': '',
                'confidence': 0,
                'method': 'none',
                'processing_time': 0
            }
        
        # Filter out empty results
        valid_results = [r for r in results if r['text'].strip()]
        
        if not valid_results:
            return results[0]  # Return first result even if empty
        
        # Score results based on confidence and text length
        scored_results = []
        for result in valid_results:
            # Weight confidence more heavily than text length
            score = (result['confidence'] * 0.7) + (min(len(result['text']) / 1000, 1) * 0.3)
            scored_results.append((score, result))
        
        # Return highest scoring result
        scored_results.sort(key=lambda x: x[0], reverse=True)
        return scored_results[0][1]
    
    def extract_text_with_coordinates(self, img: np.ndarray) -> List[Dict[str, Any]]:
        """Extract text with bounding box coordinates"""
        try:
            data = pytesseract.image_to_data(
                img, 
                lang='+'.join(self.languages), 
                config=self.config,
                output_type=pytesseract.Output.DICT
            )
            
            text_boxes = []
            n_boxes = len(data['level'])
            
            for i in range(n_boxes):
                if int(data['conf'][i]) > 30:  # Confidence threshold
                    text_boxes.append({
                        'text': data['text'][i],
                        'confidence': int(data['conf'][i]) / 100.0,
                        'bbox': {
                            'x': data['left'][i],
                            'y': data['top'][i],
                            'width': data['width'][i],
                            'height': data['height'][i]
                        },
                        'level': data['level'][i],
                        'page_num': data['page_num'][i],
                        'block_num': data['block_num'][i],
                        'par_num': data['par_num'][i],
                        'line_num': data['line_num'][i],
                        'word_num': data['word_num'][i]
                    })
            
            return text_boxes
            
        except Exception as e:
            logger.error(f"Coordinate extraction failed: {e}")
            return []
    
    def get_supported_languages(self) -> List[str]:
        """Get list of supported languages"""
        try:
            langs = pytesseract.get_languages()
            return langs
        except Exception as e:
            logger.error(f"Failed to get supported languages: {e}")
            return ['eng']
    
    def validate_installation(self) -> Dict[str, Any]:
        """Validate OCR installation and configuration"""
        validation_result = {
            'tesseract_available': False,
            'tesseract_version': None,
            'supported_languages': [],
            'test_ocr': False,
            'errors': []
        }
        
        try:
            # Test tesseract availability
            version = pytesseract.get_tesseract_version()
            validation_result['tesseract_available'] = True
            validation_result['tesseract_version'] = version
            
            # Get supported languages
            validation_result['supported_languages'] = self.get_supported_languages()
            
            # Test OCR with simple image
            test_img = np.ones((100, 300, 3), dtype=np.uint8) * 255
            cv2.putText(test_img, 'Test OCR', (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
            
            test_result = self.process_image(test_img)
            validation_result['test_ocr'] = 'Test OCR' in test_result['text']
            
        except Exception as e:
            validation_result['errors'].append(str(e))
        
        return validation_result


class OCRBatchProcessor:
    """Batch OCR processor with progress tracking"""
    
    def __init__(self, ocr_processor: OCRProcessor, max_workers: int = 4):
        self.ocr_processor = ocr_processor
        self.max_workers = max_workers
    
    def process_with_progress(self, image_data_list: List[Union[np.ndarray, bytes, str]], 
                            progress_callback=None) -> List[Dict[str, Any]]:
        """Process images with progress callback"""
        results = []
        total = len(image_data_list)
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_index = {
                executor.submit(self.ocr_processor.process_image, img_data): i 
                for i, img_data in enumerate(image_data_list)
            }
            
            results = [None] * total
            completed = 0
            
            for future in as_completed(future_to_index):
                index = future_to_index[future]
                try:
                    result = future.result()
                    results[index] = result
                    completed += 1
                    
                    if progress_callback:
                        progress_callback(completed, total, index)
                        
                except Exception as e:
                    logger.error(f"Batch processing failed for image {index}: {e}")
                    results[index] = {
                        'text': '',
                        'confidence': 0,
                        'error': str(e)
                    }
                    completed += 1
        
        return results
