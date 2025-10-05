"""
Enhanced Logo Detection System
Improved company logo detection using multiple approaches
"""

import cv2
import numpy as np
import os
from typing import List, Dict, Tuple, Optional
import logging
from ultralytics import YOLO
import torch
import easyocr

class EnhancedLogoDetector:
    def __init__(self, model_path: str = None, confidence_threshold: float = 0.3):
        """
        Initialize enhanced logo detector
        
        Args:
            model_path: Path to custom YOLOv8 model (if None, uses pre-trained COCO model)
            confidence_threshold: Minimum confidence for detections
        """
        self.confidence_threshold = confidence_threshold
        self.logger = logging.getLogger(__name__)
        
        try:
            if model_path and os.path.exists(model_path):
                # Load custom model
                self.model = YOLO(model_path)
                self.logger.info(f"Loaded custom YOLOv8 model from: {model_path}")
            else:
                # Use pre-trained YOLOv8n model
                self.model = YOLO('yolov8n.pt')
                self.logger.info("Loaded pre-trained YOLOv8n model")
                
            # Set device
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
            self.model.to(self.device)
            self.logger.info(f"Using device: {self.device}")
            
            # Initialize EasyOCR for text detection
            try:
                self.ocr_reader = easyocr.Reader(['en'])
                self.logger.info("EasyOCR initialized successfully")
            except Exception as e:
                self.logger.warning(f"EasyOCR not available: {e}")
                self.ocr_reader = None
                
        except Exception as e:
            self.logger.error(f"Failed to initialize enhanced logo detector: {str(e)}")
            raise
    
    def detect_company_logos(self, image_path: str) -> List[Dict]:
        """
        Detect company logos and faces - comprehensive privacy protection
        
        Args:
            image_path: Path to the image to analyze
            
        Returns:
            List of detected company logos and faces
        """
        try:
            # Load the image
            image = cv2.imread(image_path)
            if image is None:
                self.logger.error(f"Could not load image: {image_path}")
                return []
            
            all_detections = []
            
            # Method 1: Face detection for privacy protection
            face_detections = self._detect_faces(image)
            all_detections.extend(face_detections)
            
            # Method 2: Text-based logo detection using OCR
            if self.ocr_reader:
                text_detections = self._detect_text_logos(image_path)
                all_detections.extend(text_detections)
            
            # Remove duplicates and filter by confidence
            unique_detections = self._remove_duplicates(all_detections)
            filtered_detections = [d for d in unique_detections if d['confidence'] >= self.confidence_threshold]
            
            # Additional filtering: remove very small detections and low confidence
            final_detections = []
            for detection in filtered_detections:
                loc = detection['location']
                # Skip very small detections (likely noise)
                if loc['width'] < 30 or loc['height'] < 30:
                    continue
                # Skip very low confidence detections
                if detection['confidence'] < 0.3:
                    continue
                final_detections.append(detection)
            
            self.logger.info(f"Detected {len(final_detections)} privacy-sensitive items (faces + logos)")
            return final_detections
            
        except Exception as e:
            self.logger.error(f"Privacy detection failed: {str(e)}")
            return []
    
    def _detect_with_yolo(self, image: np.ndarray) -> List[Dict]:
        """Detect logo-related objects using YOLOv8"""
        detections = []
        
        try:
            # Use broader set of classes that might contain logos
            logo_classes = [
                39,  # bottle (branded products)
                41,  # cup (branded products)
                63,  # laptop (company logos on screens)
                67,  # cell phone (company logos on screens)
                73,  # book (company logos on covers)
                62,  # tv (company logos on screens)
                24,  # backpack (branded products)
                25,  # umbrella (branded products)
                26,  # handbag (branded products)
                27,  # tie (company logos)
                28,  # suitcase (branded products)
            ]
            
            # Run YOLOv8 inference with higher confidence for realistic detections
            results = self.model(image, classes=logo_classes, conf=0.5)  # Higher confidence for realistic detections
            
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for i in range(len(boxes)):
                        x1, y1, x2, y2 = boxes.xyxy[i].cpu().numpy()
                        confidence = boxes.conf[i].cpu().numpy()
                        class_id = int(boxes.cls[i].cpu().numpy())
                        class_name = self.model.names[class_id]
                        
                        detections.append({
                            'class_name': class_name,
                            'class_id': class_id,
                            'confidence': float(confidence),
                            'location': {
                                'x': int(x1),
                                'y': int(y1),
                                'width': int(x2 - x1),
                                'height': int(y2 - y1)
                            },
                            'method': 'yolo',
                            'type': 'logo_object'
                        })
            
        except Exception as e:
            self.logger.error(f"YOLOv8 detection failed: {e}")
        
        return detections
    
    def _detect_text_logos(self, image_path: str) -> List[Dict]:
        """Detect company logos by analyzing text content"""
        detections = []
        
        if not self.ocr_reader:
            return detections
        
        try:
            # Use EasyOCR to detect text
            results = self.ocr_reader.readtext(image_path)
            
            for (bbox, text, confidence) in results:
                # Check if text looks like a company name/logo
                if self._is_company_text(text):
                    # Convert bbox to standard format
                    x_coords = [point[0] for point in bbox]
                    y_coords = [point[1] for point in bbox]
                    
                    x = int(min(x_coords))
                    y = int(min(y_coords))
                    width = int(max(x_coords) - min(x_coords))
                    height = int(max(y_coords) - min(y_coords))
                    
                    detections.append({
                        'class_name': 'company_text',
                        'text': text,
                        'confidence': float(confidence),
                        'location': {
                            'x': x,
                            'y': y,
                            'width': width,
                            'height': height
                        },
                        'method': 'ocr',
                        'type': 'company_logo'
                    })
            
        except Exception as e:
            self.logger.error(f"Text logo detection failed: {e}")
        
        return detections
    
    def _is_company_text(self, text: str) -> bool:
        """Check if text looks like a company name/logo - VERY strict"""
        text = text.strip().upper()
        
        # Skip very short text or numbers
        if len(text) < 4 or text.isdigit():
            return False
        
        # Skip common document text that's not company names
        document_text = [
            'GOVERNMENT', 'INDIA', 'AADHAAR', 'CARD', 'YEAR', 'BIRTH', 'MALE', 'FEMALE',
            'ADDRESS', 'VILLAGE', 'DISTRICT', 'STATE', 'PIN', 'CODE', 'HELP', 'UIDAI',
            'GOV', 'IN', 'WWW', 'HTTP', 'HTTPS', 'EMAIL', 'PHONE', 'MOBILE',
            'SAMPLE', 'TEST', 'DOCUMENT', 'THIS', 'IS', 'A', 'AN', 'THE', 'AND', 'OR',
            'OF', 'TO', 'FOR', 'WITH', 'BY', 'FROM', 'IN', 'ON', 'AT', 'BY',
            'LOGO', 'IMAGE', 'PICTURE', 'PHOTO', 'SCAN', 'COPY', 'ORIGINAL'
        ]
        
        if any(doc_text in text for doc_text in document_text):
            return False
        
        # ONLY detect text that has clear company indicators
        company_indicators = [
            'CORP', 'INC', 'LLC', 'LTD', 'COMPANY', 'ENTERPRISE', 'SOLUTIONS',
            'TECHNOLOGIES', 'SYSTEMS', 'SERVICES', 'GROUP', 'PARTNERS',
            'ASSOCIATES', 'CONSULTING', 'INTERNATIONAL', 'GLOBAL'
        ]
        
        # MUST have at least one company indicator
        if not any(indicator in text for indicator in company_indicators):
            return False
        
        # Additional check: must be reasonable length for a company name
        if len(text) < 5 or len(text) > 50:
            return False
        
        # Must not be just common words
        common_words = ['THE', 'AND', 'OR', 'OF', 'TO', 'FOR', 'WITH', 'BY', 'FROM', 'IN', 'ON', 'AT']
        if text in common_words:
            return False
        
        return True
    
    def _detect_faces(self, image: np.ndarray) -> List[Dict]:
        """Detect faces in the image for privacy protection"""
        detections = []
        
        try:
            # Load the Haar cascade classifier for face detection
            face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
            
            # Convert to grayscale for face detection
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detect faces
            faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30),
                flags=cv2.CASCADE_SCALE_IMAGE
            )
            
            for (x, y, w, h) in faces:
                detections.append({
                    'class_name': 'face',
                    'class_id': 0,
                    'confidence': 0.9,  # High confidence for face detection
                    'location': {
                        'x': int(x),
                        'y': int(y),
                        'width': int(w),
                        'height': int(h)
                    },
                    'method': 'haar_cascade',
                    'type': 'person_face'
                })
            
            self.logger.info(f"Detected {len(faces)} faces")
            
        except Exception as e:
            self.logger.error(f"Face detection failed: {e}")
        
        return detections
    
    def _detect_with_templates(self, image: np.ndarray) -> List[Dict]:
        """Detect logos using template matching"""
        detections = []
        
        try:
            # Convert to grayscale for template matching
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Common logo shapes to look for
            logo_shapes = [
                # Circular logos
                (50, 50),
                (100, 100),
                (150, 150),
                # Rectangular logos
                (100, 50),
                (150, 75),
                (200, 100),
                # Square logos
                (75, 75),
                (100, 100),
                (125, 125)
            ]
            
            for width, height in logo_shapes:
                # Create template for different logo shapes
                template = np.ones((height, width), dtype=np.uint8) * 255
                
                # Template matching with higher threshold for realistic detections
                result = cv2.matchTemplate(gray, template, cv2.TM_CCOEFF_NORMED)
                locations = np.where(result >= 0.7)  # Higher threshold for realistic detections
                
                for pt in zip(*locations[::-1]):
                    detections.append({
                        'class_name': 'logo_shape',
                        'confidence': float(result[pt[1], pt[0]]),
                        'location': {
                            'x': int(pt[0]),
                            'y': int(pt[1]),
                            'width': width,
                            'height': height
                        },
                        'method': 'template',
                        'type': 'logo_shape'
                    })
            
        except Exception as e:
            self.logger.error(f"Template matching failed: {e}")
        
        return detections
    
    def _detect_with_contours(self, image: np.ndarray) -> List[Dict]:
        """Detect logos using contour analysis"""
        detections = []
        
        try:
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Apply edge detection
            edges = cv2.Canny(gray, 50, 150)
            
            # Find contours
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            for contour in contours:
                # Get bounding rectangle
                x, y, w, h = cv2.boundingRect(contour)
                
                # Filter by size (logos are usually not too small or too large) - more restrictive
                if 50 < w < 300 and 50 < h < 300:
                    # Calculate area ratio
                    area = cv2.contourArea(contour)
                    rect_area = w * h
                    area_ratio = area / rect_area if rect_area > 0 else 0
                    
                    # Logos typically have good area ratio - higher threshold
                    if area_ratio > 0.6:
                        detections.append({
                            'class_name': 'logo_contour',
                            'confidence': float(area_ratio),
                            'location': {
                                'x': x,
                                'y': y,
                                'width': w,
                                'height': h
                            },
                            'method': 'contour',
                            'type': 'logo_contour'
                        })
            
        except Exception as e:
            self.logger.error(f"Contour detection failed: {e}")
        
        return detections
    
    def _remove_duplicates(self, detections: List[Dict]) -> List[Dict]:
        """Remove duplicate detections based on overlap"""
        if not detections:
            return []
        
        # Sort by confidence
        detections = sorted(detections, key=lambda x: x['confidence'], reverse=True)
        
        unique_detections = []
        for detection in detections:
            is_duplicate = False
            for existing in unique_detections:
                if self._calculate_overlap(detection, existing) > 0.3:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                unique_detections.append(detection)
        
        return unique_detections
    
    def _calculate_overlap(self, det1: Dict, det2: Dict) -> float:
        """Calculate overlap ratio between two detections"""
        loc1 = det1['location']
        loc2 = det2['location']
        
        # Calculate intersection
        x1 = max(loc1['x'], loc2['x'])
        y1 = max(loc1['y'], loc2['y'])
        x2 = min(loc1['x'] + loc1['width'], loc2['x'] + loc2['width'])
        y2 = min(loc1['y'] + loc1['height'], loc2['y'] + loc2['height'])
        
        if x2 <= x1 or y2 <= y1:
            return 0.0
        
        intersection = (x2 - x1) * (y2 - y1)
        area1 = loc1['width'] * loc1['height']
        area2 = loc2['width'] * loc2['height']
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    
    def visualize_detections(self, image_path: str, detections: List[Dict], 
                           output_path: Optional[str] = None) -> np.ndarray:
        """Visualize logo detections on the image"""
        try:
            image = cv2.imread(image_path)
            if image is None:
                return None
            
            # Draw detection boxes
            for detection in detections:
                loc = detection['location']
                x, y, w, h = loc['x'], loc['y'], loc['width'], loc['height']
                
                # Draw rectangle
                cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)
                
                # Draw label
                label = f"{detection.get('class_name', 'logo')} ({detection['confidence']:.2f})"
                cv2.putText(image, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Save if output path is provided
            if output_path:
                cv2.imwrite(output_path, image)
                self.logger.info(f"Visualization saved to: {output_path}")
            
            return image
            
        except Exception as e:
            self.logger.error(f"Visualization failed: {str(e)}")
            return None
    
    def get_detection_summary(self, detections: List[Dict]) -> Dict:
        """Get summary of logo detections"""
        if not detections:
            return {
                'total_detections': 0,
                'unique_classes': 0,
                'average_confidence': 0.0,
                'detection_methods': []
            }
        
        unique_classes = len(set([d.get('class_name', 'unknown') for d in detections]))
        avg_confidence = sum([d['confidence'] for d in detections]) / len(detections)
        detection_methods = list(set([d.get('method', 'unknown') for d in detections]))
        
        return {
            'total_detections': len(detections),
            'unique_classes': unique_classes,
            'average_confidence': avg_confidence,
            'detection_methods': detection_methods,
            'detections': detections
        }
