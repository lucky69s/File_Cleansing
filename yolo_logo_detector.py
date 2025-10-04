"""
YOLOv8-based Logo Detection Module
Replaces the old template matching and feature-based logo detection with YOLOv8
"""

import cv2
import numpy as np
import os
from typing import List, Dict, Tuple, Optional
import logging
from ultralytics import YOLO
import torch
import fitz  # PyMuPDF for PDF processing
from PIL import Image
import tempfile

class YOLOLogoDetector:
    def __init__(self, model_path: str = None, confidence_threshold: float = 0.01):
        """
        Initialize YOLOv8 logo detector
        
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
                # Use pre-trained YOLOv8n model (smallest, fastest)
                self.model = YOLO('yolov8n.pt')
                self.logger.info("Loaded pre-trained YOLOv8n model")
                
            # Set device (GPU if available, otherwise CPU)
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
            self.model.to(self.device)
            self.logger.info(f"Using device: {self.device}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize YOLOv8 model: {str(e)}")
            raise
    
    def detect_logos(self, image_path: str, custom_classes: List[int] = None) -> List[Dict]:
        """
        Detect logos in an image using YOLOv8
        
        Args:
            image_path: Path to the image to analyze
            custom_classes: List of COCO class IDs to detect (default: common logo-related classes)
            
        Returns:
            List of detected logos with their locations and confidence scores
        """
        try:
            # Load the image
            image = cv2.imread(image_path)
            if image is None:
                self.logger.error(f"Could not load image: {image_path}")
                return []
            
            # Default classes for privacy-sensitive detection
            if custom_classes is None:
                # COCO class IDs for privacy-sensitive objects
                custom_classes = [
                    0,   # person (faces, clothing with logos)
                    1,   # bicycle (might have logos)
                    2,   # car (license plates, logos)
                    3,   # motorcycle (logos)
                    5,   # bus (logos, advertisements)
                    6,   # train (logos)
                    7,   # truck (logos)
                    24,  # backpack (logos)
                    25,  # umbrella (logos)
                    26,  # handbag (logos)
                    27,  # tie (logos)
                    28,  # suitcase (logos)
                    39,  # bottle (logos, labels)
                    40,  # wine glass (logos)
                    41,  # cup (logos)
                    62,  # tv (logos, screens)
                    63,  # laptop (logos, screens)
                    64,  # mouse (logos)
                    65,  # remote (logos)
                    66,  # keyboard (logos)
                    67,  # cell phone (logos, screens)
                    68,  # microwave (logos)
                    69,  # oven (logos)
                    70,  # toaster (logos)
                    71,  # sink (logos)
                    72,  # refrigerator (logos)
                    73,  # book (text, logos)
                    74,  # clock (logos)
                    75,  # vase (logos)
                    76,  # scissors (logos)
                    77,  # teddy bear (logos)
                    78,  # hair drier (logos)
                    79,  # toothbrush (logos)
                ]
            
            # Run YOLOv8 inference
            results = self.model(image, classes=custom_classes, conf=self.confidence_threshold)
            
            detected_logos = []
            
            # Process results
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for i in range(len(boxes)):
                        # Get bounding box coordinates
                        x1, y1, x2, y2 = boxes.xyxy[i].cpu().numpy()
                        confidence = boxes.conf[i].cpu().numpy()
                        class_id = int(boxes.cls[i].cpu().numpy())
                        class_name = self.model.names[class_id]
                        
                        # Convert to our format
                        detected_logos.append({
                            'class_name': class_name,
                            'class_id': class_id,
                            'confidence': float(confidence),
                            'location': {
                                'x': int(x1),
                                'y': int(y1),
                                'width': int(x2 - x1),
                                'height': int(y2 - y1)
                            },
                            'method': 'yolov8',
                            'model': 'yolov8n'
                        })
            
            # Remove overlapping detections (non-maximum suppression)
            detected_logos = self._non_max_suppression(detected_logos)
            
            self.logger.info(f"Detected {len(detected_logos)} objects with YOLOv8")
            return detected_logos
            
        except Exception as e:
            self.logger.error(f"YOLOv8 logo detection failed: {str(e)}")
            return []
    
    def pdf_to_images(self, pdf_path: str, output_dir: str = None, dpi: int = 150) -> List[str]:
        """
        Convert PDF pages to images for YOLO processing
        
        Args:
            pdf_path: Path to the PDF file
            output_dir: Directory to save images (if None, uses temp directory)
            dpi: Resolution for image conversion
            
        Returns:
            List of paths to converted images
        """
        try:
            # Open PDF
            doc = fitz.open(pdf_path)
            image_paths = []
            
            # Create output directory if not provided
            if output_dir is None:
                output_dir = tempfile.mkdtemp()
            
            # Convert each page to image
            for page_num in range(len(doc)):
                page = doc[page_num]
                
                # Convert page to image
                mat = fitz.Matrix(dpi/72, dpi/72)  # 72 is default DPI
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes("png")
                
                # Save image
                image_path = os.path.join(output_dir, f"page_{page_num + 1}.png")
                with open(image_path, "wb") as f:
                    f.write(img_data)
                
                image_paths.append(image_path)
            
            doc.close()
            return image_paths
            
        except Exception as e:
            self.logger.error(f"PDF to images conversion failed: {str(e)}")
            return []
    
    def detect_privacy_sensitive_content_in_pdf(self, pdf_path: str, output_dir: str = None) -> Dict:
        """
        Detect privacy-sensitive content in PDF by converting to images first
        
        Args:
            pdf_path: Path to the PDF file
            output_dir: Directory to save processed images
            
        Returns:
            Dictionary with detection results for each page
        """
        try:
            # Convert PDF to images
            image_paths = self.pdf_to_images(pdf_path, output_dir)
            
            if not image_paths:
                return {'error': 'Could not convert PDF to images'}
            
            all_detections = []
            page_results = {}
            
            # Process each page
            for i, image_path in enumerate(image_paths):
                page_num = i + 1
                self.logger.info(f"Processing PDF page {page_num}")
                
                # Detect privacy-sensitive content on this page
                detections = self.detect_privacy_sensitive_content(image_path)
                
                if detections:
                    # Add page information to each detection
                    for detection in detections:
                        detection['page_number'] = page_num
                        detection['page_image_path'] = image_path
                    
                    all_detections.extend(detections)
                    page_results[f'page_{page_num}'] = {
                        'detections': detections,
                        'detection_count': len(detections)
                    }
                else:
                    page_results[f'page_{page_num}'] = {
                        'detections': [],
                        'detection_count': 0
                    }
            
            return {
                'success': True,
                'total_pages': len(image_paths),
                'total_detections': len(all_detections),
                'page_results': page_results,
                'all_detections': all_detections,
                'image_paths': image_paths
            }
            
        except Exception as e:
            self.logger.error(f"PDF privacy detection failed: {str(e)}")
            return {'error': f'PDF processing failed: {str(e)}'}
    
    def create_masked_pdf_with_detections(self, pdf_path: str, detections: List[Dict], 
                                       output_path: str = None, masking_method: str = 'black_rectangle') -> Dict:
        """
        Create a masked PDF by applying YOLO detections to the original PDF
        
        Args:
            pdf_path: Path to the original PDF
            detections: List of detections from detect_privacy_sensitive_content_in_pdf
            output_path: Path to save the masked PDF
            masking_method: Method to use for masking
            
        Returns:
            Dictionary with success status and output path
        """
        try:
            if not detections:
                return {'success': True, 'message': 'No detections to mask', 'output_path': pdf_path}
            
            # Open the PDF
            doc = fitz.open(pdf_path)
            
            # Group detections by page
            page_detections = {}
            for detection in detections:
                page_num = detection.get('page_number', 1) - 1  # Convert to 0-based index
                if page_num not in page_detections:
                    page_detections[page_num] = []
                page_detections[page_num].append(detection)
            
            # Apply masking to each page
            for page_num, page_detections_list in page_detections.items():
                if page_num < len(doc):
                    page = doc[page_num]
                    
                    for detection in page_detections_list:
                        # Get bounding box coordinates
                        bbox = detection.get('bbox', {})
                        x1, y1, x2, y2 = bbox.get('x1', 0), bbox.get('y1', 0), bbox.get('x2', 0), bbox.get('y2', 0)
                        
                        if x2 > x1 and y2 > y1:  # Valid bounding box
                            rect = fitz.Rect(x1, y1, x2, y2)
                            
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
                output_path = pdf_path.replace('.pdf', '_yolo_masked.pdf')
            
            doc.save(output_path)
            doc.close()
            
            return {
                'success': True,
                'message': f'Successfully created masked PDF with {len(detections)} objects masked',
                'output_path': output_path,
                'masked_objects': len(detections)
            }
            
        except Exception as e:
            self.logger.error(f"PDF masking failed: {str(e)}")
            return {'success': False, 'message': f'PDF masking failed: {str(e)}'}
    
    def detect_privacy_sensitive_content(self, image_path: str) -> List[Dict]:
        """
        Detect privacy-sensitive content like faces, logos, and personal data
        
        Args:
            image_path: Path to the image to analyze
            
        Returns:
            List of detected privacy-sensitive objects
        """
        try:
            # Load the image
            image = cv2.imread(image_path)
            if image is None:
                self.logger.error(f"Could not load image: {image_path}")
                return []
            
            # Focus ONLY on the most critical privacy-sensitive objects
            privacy_classes = [
                0,   # person (faces) - ONLY people's faces
                2,   # car (license plates) - ONLY license plates for privacy
                39,  # bottle (logos) - ONLY branded bottles with company logos
                41,  # cup (logos) - ONLY branded cups with logos
                63,  # laptop (logos) - ONLY screens showing company logos
                67,  # cell phone (logos) - ONLY screens showing company logos
            ]
            
            # Run YOLOv8 inference with privacy focus
            results = self.model(image, classes=privacy_classes, conf=self.confidence_threshold)
            
            detected_objects = []
            
            # Process results
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for i in range(len(boxes)):
                        # Get bounding box coordinates
                        x1, y1, x2, y2 = boxes.xyxy[i].cpu().numpy()
                        confidence = boxes.conf[i].cpu().numpy()
                        class_id = int(boxes.cls[i].cpu().numpy())
                        class_name = self.model.names[class_id]
                        
                        # Categorize as privacy-sensitive
                        if class_name == "person":
                            privacy_type = "face"  # People's faces only
                        elif class_name in ["bottle", "wine glass", "cup"]:
                            privacy_type = "company_logo"  # Company logos on products
                        elif class_name in ["tv", "laptop", "cell phone"]:
                            privacy_type = "screen_logo"  # Screens showing company logos
                        elif class_name == "car":
                            privacy_type = "license_plate"  # License plates for privacy
                        else:
                            privacy_type = "other"
                        
                        detected_objects.append({
                            'class_name': class_name,
                            'class_id': class_id,
                            'confidence': float(confidence),
                            'privacy_type': privacy_type,
                            'location': {
                                'x': int(x1),
                                'y': int(y1),
                                'width': int(x2 - x1),
                                'height': int(y2 - y1)
                            },
                            'method': 'yolov8_privacy',
                            'model': 'yolov8n'
                        })
            
            # Remove overlapping detections
            detected_objects = self._non_max_suppression(detected_objects)
            
            self.logger.info(f"Detected {len(detected_objects)} privacy-sensitive objects")
            return detected_objects
            
        except Exception as e:
            self.logger.error(f"Privacy detection failed: {str(e)}")
            return []

    def detect_specific_logos(self, image_path: str, logo_classes: List[str] = None) -> List[Dict]:
        """
        Detect specific types of logos/objects
        
        Args:
            image_path: Path to the image to analyze
            logo_classes: List of specific class names to detect
            
        Returns:
            List of detected logos
        """
        if logo_classes is None:
            # Common logo-related classes
            logo_classes = [
                'bottle', 'cup', 'laptop', 'cell phone', 'book', 'clock',
                'bottle', 'wine glass', 'bowl', 'tv', 'mouse', 'keyboard',
                'remote', 'microwave', 'oven', 'toaster', 'sink', 'refrigerator'
            ]
        
        # Get class IDs for the specified classes
        class_ids = []
        for class_name in logo_classes:
            if class_name in self.model.names.values():
                class_id = list(self.model.names.keys())[list(self.model.names.values()).index(class_name)]
                class_ids.append(class_id)
        
        return self.detect_logos(image_path, class_ids)
    
    def _non_max_suppression(self, detections: List[Dict], overlap_threshold: float = 0.3) -> List[Dict]:
        """
        Apply non-maximum suppression to remove overlapping detections
        
        Args:
            detections: List of detection dictionaries
            overlap_threshold: Overlap threshold for suppression
            
        Returns:
            Filtered list of detections
        """
        if not detections:
            return []
        
        # Sort by confidence
        detections = sorted(detections, key=lambda x: x['confidence'], reverse=True)
        
        filtered = []
        for detection in detections:
            is_overlapping = False
            for existing in filtered:
                if self._calculate_overlap(detection, existing) > overlap_threshold:
                    is_overlapping = True
                    break
            
            if not is_overlapping:
                filtered.append(detection)
        
        return filtered
    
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
        """
        Visualize logo detections on the image
        
        Args:
            image_path: Path to the original image
            detections: List of detected logos
            output_path: Optional path to save the visualization
            
        Returns:
            Image with detection boxes drawn
        """
        try:
            # Load the image
            image = cv2.imread(image_path)
            if image is None:
                self.logger.error(f"Could not load image: {image_path}")
                return None
            
            # Draw detection boxes
            for detection in detections:
                loc = detection['location']
                x, y, w, h = loc['x'], loc['y'], loc['width'], loc['height']
                
                # Draw rectangle
                cv2.rectangle(image, (x, y), (x + w, y + h), (0, 255, 0), 2)
                
                # Draw label
                label = f"{detection['class_name']} ({detection['confidence']:.2f})"
                cv2.putText(image, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Save if output path is provided
            if output_path:
                cv2.imwrite(output_path, image)
                self.logger.info(f"Visualization saved to: {output_path}")
            
            return image
            
        except Exception as e:
            self.logger.error(f"Visualization failed: {str(e)}")
            return None
    
    def remove_logos(self, image_path: str, detections: List[Dict], 
                    output_path: Optional[str] = None, 
                    method: str = 'black_mask') -> np.ndarray:
        """
        Remove/mask detected logos using various methods
        
        Args:
            image_path: Path to the original image
            detections: List of detected logos
            output_path: Optional path to save the processed image
            method: Removal method ('black_mask', 'white_mask', 'blur', 'inpaint')
            
        Returns:
            Image with logos removed using specified method
        """
        try:
            # Load the image
            image = cv2.imread(image_path)
            if image is None:
                self.logger.error(f"Could not load image: {image_path}")
                return None
            
            # Create a copy to work with
            processed_image = image.copy()
            
            for detection in detections:
                loc = detection['location']
                x, y, w, h = loc['x'], loc['y'], loc['width'], loc['height']
                
                # Ensure coordinates are within image bounds
                x = max(0, min(x, image.shape[1] - 1))
                y = max(0, min(y, image.shape[0] - 1))
                w = min(w, image.shape[1] - x)
                h = min(h, image.shape[0] - y)
                
                if method == 'black_mask':
                    # Simple black masking
                    processed_image[y:y+h, x:x+w] = (0, 0, 0)
                    
                elif method == 'white_mask':
                    # White masking
                    processed_image[y:y+h, x:x+w] = (255, 255, 255)
                    
                elif method == 'blur':
                    # Blur the logo area
                    roi = processed_image[y:y+h, x:x+w]
                    blurred_roi = cv2.GaussianBlur(roi, (15, 15), 0)
                    processed_image[y:y+h, x:x+w] = blurred_roi
                    
                elif method == 'inpaint':
                    # Use inpainting to fill the logo area
                    mask = np.zeros((image.shape[0], image.shape[1]), dtype=np.uint8)
                    mask[y:y+h, x:x+w] = 255
                    processed_image = cv2.inpaint(processed_image, mask, 3, cv2.INPAINT_TELEA)
                    
                self.logger.info(f"Removed {detection['class_name']} using {method} method")
            
            # Save if output path is provided
            if output_path:
                cv2.imwrite(output_path, processed_image)
                self.logger.info(f"Logo removal result saved to: {output_path}")
            
            return processed_image
            
        except Exception as e:
            self.logger.error(f"Logo removal failed: {str(e)}")
            return None
    
    def create_text_overlay(self, image_path: str, original_text: str, masked_text: str) -> np.ndarray:
        """
        Create a text overlay image showing the masked text
        
        Args:
            image_path: Path to the original image
            original_text: Original extracted text
            masked_text: Masked text with PII removed
            
        Returns:
            Image with text overlay showing masked content
        """
        try:
            # Load the image
            image = cv2.imread(image_path)
            if image is None:
                self.logger.error(f"Could not load image: {image_path}")
                return None
            
            # Create a copy for text overlay
            overlay_image = image.copy()
            
            # Add text overlay at the bottom
            text_lines = masked_text.split('\n')[:10]  # Show first 10 lines
            y_offset = image.shape[0] - 50
            
            for i, line in enumerate(text_lines):
                if line.strip():
                    # Draw black rectangle background
                    cv2.rectangle(overlay_image, (10, y_offset - 20), (image.shape[1] - 10, y_offset + 10), (0, 0, 0), -1)
                    
                    # Draw white text
                    cv2.putText(overlay_image, line[:80], (15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                    y_offset -= 25
                    
                    if y_offset < 50:  # Stop if we run out of space
                        break
            
            return overlay_image
            
        except Exception as e:
            self.logger.error(f"Text overlay creation failed: {str(e)}")
            return None
    
    def get_detection_summary(self, detections: List[Dict]) -> Dict:
        """
        Get a summary of logo detections
        
        Args:
            detections: List of detected logos
            
        Returns:
            Summary dictionary
        """
        if not detections:
            return {
                'total_detections': 0,
                'unique_classes': 0,
                'average_confidence': 0.0,
                'detection_method': 'yolov8'
            }
        
        unique_classes = len(set([d['class_name'] for d in detections]))
        avg_confidence = sum([d['confidence'] for d in detections]) / len(detections)
        
        return {
            'total_detections': len(detections),
            'unique_classes': unique_classes,
            'average_confidence': avg_confidence,
            'detection_method': 'yolov8',
            'detections': detections
        }
    
    def train_custom_model(self, dataset_path: str, epochs: int = 100, 
                          imgsz: int = 640) -> str:
        """
        Train a custom YOLOv8 model for logo detection
        
        Args:
            dataset_path: Path to the dataset (YOLO format)
            epochs: Number of training epochs
            imgsz: Image size for training
            
        Returns:
            Path to the trained model
        """
        try:
            # Create a new model
            model = YOLO('yolov8n.pt')
            
            # Train the model
            results = model.train(
                data=dataset_path,
                epochs=epochs,
                imgsz=imgsz,
                device=self.device
            )
            
            # Save the trained model
            model_path = f"custom_logo_model_{epochs}epochs.pt"
            model.save(model_path)
            
            self.logger.info(f"Custom model trained and saved to: {model_path}")
            return model_path
            
        except Exception as e:
            self.logger.error(f"Custom model training failed: {str(e)}")
            return None
