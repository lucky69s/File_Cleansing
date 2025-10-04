"""
Enhanced Text Detection and Masking for Images
Uses EasyOCR for text detection and visual masking
"""

import cv2
import numpy as np
import easyocr
from typing import List, Dict, Tuple
import logging

class EnhancedTextDetector:
    def __init__(self, languages=['en', 'hi']):
        """
        Initialize text detector with EasyOCR for multiple languages
        
        Args:
            languages: List of languages to detect (default: English and Hindi)
        """
        self.logger = logging.getLogger(__name__)
        try:
            self.reader = easyocr.Reader(languages)
            self.logger.info(f"EasyOCR initialized successfully for languages: {languages}")
        except Exception as e:
            self.logger.error(f"Failed to initialize EasyOCR: {e}")
            self.reader = None
    
    def detect_text_regions(self, image_path: str) -> List[Dict]:
        """
        Detect text regions in image using EasyOCR
        
        Args:
            image_path: Path to the image
            
        Returns:
            List of text regions with bounding boxes
        """
        if not self.reader:
            return []
        
        try:
            # Read image
            image = cv2.imread(image_path)
            if image is None:
                return []
            
            # Detect text
            results = self.reader.readtext(image_path)
            
            text_regions = []
            for (bbox, text, confidence) in results:
                # Convert bbox to standard format
                x_coords = [point[0] for point in bbox]
                y_coords = [point[1] for point in bbox]
                
                x = int(min(x_coords))
                y = int(min(y_coords))
                width = int(max(x_coords) - min(x_coords))
                height = int(max(y_coords) - min(y_coords))
                
                text_regions.append({
                    'text': text,
                    'confidence': confidence,
                    'location': {
                        'x': x,
                        'y': y,
                        'width': width,
                        'height': height
                    },
                    'bbox': bbox
                })
            
            return text_regions
            
        except Exception as e:
            self.logger.error(f"Text detection failed: {e}")
            return []
    
    def mask_text_regions(self, image_path: str, text_regions: List[Dict], 
                         method: str = 'black_mask') -> np.ndarray:
        """
        Mask detected text regions in image
        
        Args:
            image_path: Path to the image
            text_regions: List of detected text regions
            method: Masking method ('black_mask', 'white_mask', 'blur')
            
        Returns:
            Image with text regions masked
        """
        try:
            # Load image
            image = cv2.imread(image_path)
            if image is None:
                return None
            
            processed_image = image.copy()
            
            for region in text_regions:
                loc = region['location']
                x, y, w, h = loc['x'], loc['y'], loc['width'], loc['height']
                
                # Ensure coordinates are within bounds
                x = max(0, min(x, image.shape[1] - 1))
                y = max(0, min(y, image.shape[0] - 1))
                w = min(w, image.shape[1] - x)
                h = min(h, image.shape[0] - y)
                
                if method == 'black_mask':
                    processed_image[y:y+h, x:x+w] = (0, 0, 0)
                elif method == 'white_mask':
                    processed_image[y:y+h, x:x+w] = (255, 255, 255)
                elif method == 'blur':
                    roi = processed_image[y:y+h, x:x+w]
                    blurred_roi = cv2.GaussianBlur(roi, (15, 15), 0)
                    processed_image[y:y+h, x:x+w] = blurred_roi
            
            return processed_image
            
        except Exception as e:
            self.logger.error(f"Text masking failed: {e}")
            return None
    
    def detect_and_mask_sensitive_text(self, image_path: str, 
                                     pii_detector, method: str = 'black_mask') -> Tuple[np.ndarray, List[Dict]]:
        """
        Detect text, find PII, and mask sensitive text regions
        
        Args:
            image_path: Path to the image
            pii_detector: PII detector instance
            method: Masking method
            
        Returns:
            Tuple of (masked_image, sensitive_text_regions)
        """
        # Detect all text regions
        text_regions = self.detect_text_regions(image_path)
        
        if not text_regions:
            return None, []
        
        # Filter for sensitive text
        sensitive_regions = []
        for region in text_regions:
            text = region['text']
            
            # Check if text contains PII
            _, pii_detections = pii_detector.detect_and_mask_pii_enhanced(text)
            
            if pii_detections:
                region['pii_detections'] = pii_detections
                sensitive_regions.append(region)
        
        # Mask sensitive text regions
        if sensitive_regions:
            masked_image = self.mask_text_regions(image_path, sensitive_regions, method)
            return masked_image, sensitive_regions
        
        return None, []
    
    def visualize_text_detections(self, image_path: str, text_regions: List[Dict]) -> np.ndarray:
        """
        Visualize detected text regions with bounding boxes
        
        Args:
            image_path: Path to the image
            text_regions: List of detected text regions
            
        Returns:
            Image with text detection boxes
        """
        try:
            image = cv2.imread(image_path)
            if image is None:
                return None
            
            for region in text_regions:
                loc = region['location']
                x, y, w, h = loc['x'], loc['y'], loc['width'], loc['height']
                
                # Draw bounding box
                cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)
                
                # Draw text label
                label = f"{region['text'][:20]}... ({region['confidence']:.2f})"
                cv2.putText(image, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            
            return image
            
        except Exception as e:
            self.logger.error(f"Visualization failed: {e}")
            return None
