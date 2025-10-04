"""
Comprehensive Image Cleaner for VIT Enterprise Security Solution
Processes images to remove logos and personal information, outputting clean images
"""

import os
import cv2
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
from PIL import Image, ImageDraw, ImageFont
import pytesseract
from yolo_logo_detector import YOLOLogoDetector
from pii_detector import PIIDetector
from file_processor import FileProcessor

class ImageCleaner:
    """
    Comprehensive image cleaner that removes logos and PII from images
    """
    
    def __init__(self, template_dir: str = "logo_templates"):
        """
        Initialize the image cleaner with logo and PII detection capabilities
        
        Args:
            template_dir: Directory containing logo templates
        """
        self.logo_detector = YOLOLogoDetector()
        self.pii_detector = PIIDetector()
        self.file_processor = FileProcessor()
        self.logger = logging.getLogger(__name__)
        
        # Configure logging
        logging.basicConfig(level=logging.INFO)
        
    def clean_image(self, input_path: str, output_path: str, 
                   enable_logo_removal: bool = True,
                   enable_pii_removal: bool = True,
                   logo_removal_method: str = 'black_mask',
                   pii_masking_method: str = 'black_box') -> Dict:
        """
        Clean an image by removing logos and PII
        
        Args:
            input_path: Path to input image
            output_path: Path to save cleaned image
            enable_logo_removal: Whether to remove logos
            enable_pii_removal: Whether to remove PII
            logo_removal_method: Method for logo removal ('black_mask', 'white_mask', 'blur', 'inpaint')
            pii_masking_method: Method for PII masking ('black_box', 'white_box', 'blur')
            
        Returns:
            Dictionary with processing results
        """
        try:
            self.logger.info(f"Starting image cleaning for: {input_path}")
            
            # Load the original image
            original_image = cv2.imread(input_path)
            if original_image is None:
                return {'success': False, 'error': f'Could not load image: {input_path}'}
            
            # Start with a copy of the original
            cleaned_image = original_image.copy()
            processing_info = {
                'input_path': input_path,
                'output_path': output_path,
                'logo_detections': [],
                'pii_detections': [],
                'processing_steps': []
            }
            
            # Step 1: Logo Detection and Removal
            if enable_logo_removal:
                self.logger.info("Detecting and removing logos...")
                logo_result = self._remove_logos(cleaned_image, input_path, logo_removal_method)
                cleaned_image = logo_result['processed_image']
                processing_info['logo_detections'] = logo_result['detections']
                processing_info['processing_steps'].append('logo_removal')
                self.logger.info(f"Removed {len(logo_result['detections'])} logos")
            
            # Step 2: PII Detection and Removal
            if enable_pii_removal:
                self.logger.info("Detecting and removing PII...")
                pii_result = self._remove_pii_from_image(cleaned_image, pii_masking_method)
                cleaned_image = pii_result['processed_image']
                processing_info['pii_detections'] = pii_result['detections']
                processing_info['processing_steps'].append('pii_removal')
                self.logger.info(f"Removed {len(pii_result['detections'])} PII elements")
            
            # Step 3: Save the cleaned image
            success = cv2.imwrite(output_path, cleaned_image)
            if not success:
                return {'success': False, 'error': f'Failed to save cleaned image to: {output_path}'}
            
            processing_info['success'] = True
            processing_info['message'] = f'Successfully cleaned image. Logos: {len(processing_info["logo_detections"])}, PII: {len(processing_info["pii_detections"])}'
            
            self.logger.info(f"Image cleaning completed successfully: {output_path}")
            return processing_info
            
        except Exception as e:
            error_msg = f'Image cleaning failed: {str(e)}'
            self.logger.error(error_msg)
            return {'success': False, 'error': error_msg}
    
    def _remove_logos(self, image: np.ndarray, image_path: str, method: str) -> Dict:
        """
        Remove logos from the image
        
        Args:
            image: Input image array
            image_path: Path to original image (for detection)
            method: Removal method
            
        Returns:
            Dictionary with processed image and detection info
        """
        try:
            # Detect logos in the image using YOLOv8
            detections = self.logo_detector.detect_logos(image_path)
            
            if not detections:
                return {'processed_image': image, 'detections': []}
            
            # Remove logos using YOLOv8 detector
            processed_image = self.logo_detector.remove_logos(
                image_path, detections, method=method
            )
            
            if processed_image is None:
                return {'processed_image': image, 'detections': detections}
            
            return {'processed_image': processed_image, 'detections': detections}
            
        except Exception as e:
            self.logger.error(f"Logo removal failed: {str(e)}")
            return {'processed_image': image, 'detections': []}
    
    def _remove_pii_from_image(self, image: np.ndarray, method: str) -> Dict:
        """
        Remove PII from the image by detecting text and masking PII
        
        Args:
            image: Input image array
            method: Masking method
            
        Returns:
            Dictionary with processed image and detection info
        """
        try:
            # Extract text from image using OCR
            text = pytesseract.image_to_string(image)
            
            if not text.strip():
                return {'processed_image': image, 'detections': []}
            
            # Detect PII in the extracted text
            cleaned_text, pii_detections = self.pii_detector.detect_and_mask_pii_enhanced(text)
            
            if not pii_detections:
                return {'processed_image': image, 'detections': []}
            
            # Create mask for PII regions in the image
            processed_image = self._mask_pii_regions(image, text, pii_detections, method)
            
            return {'processed_image': processed_image, 'detections': pii_detections}
            
        except Exception as e:
            self.logger.error(f"PII removal failed: {str(e)}")
            return {'processed_image': image, 'detections': []}
    
    def _mask_pii_regions(self, image: np.ndarray, original_text: str, 
                         pii_detections: List[Dict], method: str) -> np.ndarray:
        """
        Mask PII regions in the image based on text detections
        
        Args:
            image: Input image
            original_text: Original text from OCR
            pii_detections: List of PII detections
            method: Masking method
            
        Returns:
            Image with PII regions masked
        """
        try:
            processed_image = image.copy()
            
            # Get text regions using OCR data
            ocr_data = pytesseract.image_to_data(image, output_type=pytesseract.Output.DICT)
            
            # Process each PII detection
            for detection in pii_detections:
                pii_text = detection['text']
                start_pos = detection['start']
                end_pos = detection['end']
                
                # Find corresponding text regions in the image
                text_regions = self._find_text_regions_in_image(ocr_data, pii_text, start_pos, end_pos)
                
                # Mask each region
                for region in text_regions:
                    x, y, w, h = region
                    
                    if method == 'black_box':
                        processed_image[y:y+h, x:x+w] = (0, 0, 0)
                    elif method == 'white_box':
                        processed_image[y:y+h, x:x+w] = (255, 255, 255)
                    elif method == 'blur':
                        roi = processed_image[y:y+h, x:x+w]
                        blurred_roi = cv2.GaussianBlur(roi, (15, 15), 0)
                        processed_image[y:y+h, x:x+w] = blurred_roi
            
            return processed_image
            
        except Exception as e:
            self.logger.error(f"PII masking failed: {str(e)}")
            return image
    
    def _find_text_regions_in_image(self, ocr_data: Dict, pii_text: str, 
                                  start_pos: int, end_pos: int) -> List[Tuple[int, int, int, int]]:
        """
        Find text regions in the image corresponding to PII text
        
        Args:
            ocr_data: OCR data from pytesseract
            pii_text: PII text to find
            start_pos: Start position in original text
            end_pos: End position in original text
            
        Returns:
            List of (x, y, width, height) tuples for text regions
        """
        regions = []
        
        try:
            # Get word-level data
            n_boxes = len(ocr_data['text'])
            
            for i in range(n_boxes):
                text = ocr_data['text'][i].strip()
                if text and text in pii_text:
                    x = ocr_data['left'][i]
                    y = ocr_data['top'][i]
                    w = ocr_data['width'][i]
                    h = ocr_data['height'][i]
                    regions.append((x, y, w, h))
            
            return regions
            
        except Exception as e:
            self.logger.error(f"Text region finding failed: {str(e)}")
            return []
    
    def create_comparison_visualization(self, original_path: str, cleaned_path: str, 
                                      output_path: str) -> bool:
        """
        Create a side-by-side comparison visualization
        
        Args:
            original_path: Path to original image
            cleaned_path: Path to cleaned image
            output_path: Path to save comparison image
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Load both images
            original = cv2.imread(original_path)
            cleaned = cv2.imread(cleaned_path)
            
            if original is None or cleaned is None:
                return False
            
            # Resize images to same height
            target_height = min(original.shape[0], cleaned.shape[0])
            original_resized = cv2.resize(original, (int(original.shape[1] * target_height / original.shape[0]), target_height))
            cleaned_resized = cv2.resize(cleaned, (int(cleaned.shape[1] * target_height / cleaned.shape[0]), target_height))
            
            # Create side-by-side image
            comparison = np.hstack([original_resized, cleaned_resized])
            
            # Add labels
            cv2.putText(comparison, "ORIGINAL", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(comparison, "CLEANED", (original_resized.shape[1] + 10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # Save comparison
            success = cv2.imwrite(output_path, comparison)
            return success
            
        except Exception as e:
            self.logger.error(f"Comparison visualization failed: {str(e)}")
            return False
    
    def get_processing_summary(self, processing_info: Dict) -> Dict:
        """
        Get a summary of the processing results
        
        Args:
            processing_info: Processing information dictionary
            
        Returns:
            Summary dictionary
        """
        return {
            'input_file': processing_info.get('input_path', ''),
            'output_file': processing_info.get('output_path', ''),
            'logos_removed': len(processing_info.get('logo_detections', [])),
            'pii_elements_removed': len(processing_info.get('pii_detections', [])),
            'processing_steps': processing_info.get('processing_steps', []),
            'success': processing_info.get('success', False),
            'message': processing_info.get('message', '')
        }
