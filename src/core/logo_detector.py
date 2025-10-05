#!/usr/bin/env python3
"""
Logo Detector - Advanced logo detection using multiple methods
"""

import logging
from typing import Dict, Any, List, Optional, Tuple, Union
import cv2
import numpy as np
from ultralytics import YOLO
import torch
from concurrent.futures import ThreadPoolExecutor
import threading
from dataclasses import dataclass
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)


@dataclass
class LogoDetection:
    """Data class for logo detection results"""
    bbox: Tuple[int, int, int, int]  # x1, y1, x2, y2
    confidence: float
    class_name: str
    method: str
    area: int
    center: Tuple[int, int]


class LogoDetectorBase(ABC):
    """Abstract base class for logo detectors"""
    
    @abstractmethod
    def detect(self, image: np.ndarray) -> List[LogoDetection]:
        """Detect logos in image"""
        pass
    
    @abstractmethod
    def get_model_info(self) -> Dict[str, Any]:
        """Get model information"""
        pass


class ContourBasedLogoDetector(LogoDetectorBase):
    """
    Contour-based logo detector implementing the specified algorithm:
    1. Convert page to RGB image (2x zoom for quality)
    2. Grayscale conversion
    3. Canny edge detection (thresholds: 50, 150)
    4. Contour extraction
    5. Filter by: Area (1,000 - 100,000 pixels), Aspect ratio (0.5 - 3.0), Color uniqueness (<50 unique colors)
    6. Redact with black rectangles + labels
    """
    
    def __init__(self, 
                 area_min: int = 1000,
                 area_max: int = 100000,
                 aspect_ratio_min: float = 0.5,
                 aspect_ratio_max: float = 3.0,
                 max_unique_colors: int = 50,
                 canny_low: int = 50,
                 canny_high: int = 150,
                 zoom_factor: float = 2.0):
        """
        Initialize contour-based logo detector
        
        Args:
            area_min: Minimum contour area in pixels
            area_max: Maximum contour area in pixels
            aspect_ratio_min: Minimum aspect ratio (width/height)
            aspect_ratio_max: Maximum aspect ratio (width/height)
            max_unique_colors: Maximum number of unique colors in region
            canny_low: Lower threshold for Canny edge detection
            canny_high: Upper threshold for Canny edge detection
            zoom_factor: Zoom factor for quality enhancement
        """
        self.area_min = area_min
        self.area_max = area_max
        self.aspect_ratio_min = aspect_ratio_min
        self.aspect_ratio_max = aspect_ratio_max
        self.max_unique_colors = max_unique_colors
        self.canny_low = canny_low
        self.canny_high = canny_high
        self.zoom_factor = zoom_factor
        
        logger.info("Contour-based logo detector initialized")
    
    def detect(self, image: np.ndarray) -> List[LogoDetection]:
        """
        Detect logos using contour-based algorithm
        
        Args:
            image: Input image (BGR format)
            
        Returns:
            List of logo detections
        """
        try:
            # Step 1: Convert to RGB and apply 2x zoom for quality
            rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            height, width = rgb_image.shape[:2]
            
            # Apply zoom factor
            if self.zoom_factor != 1.0:
                new_width = int(width * self.zoom_factor)
                new_height = int(height * self.zoom_factor)
                rgb_image = cv2.resize(rgb_image, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
            
            # Step 2: Grayscale conversion
            gray_image = cv2.cvtColor(rgb_image, cv2.COLOR_RGB2GRAY)
            
            # Step 3: Canny edge detection with specified thresholds
            edges = cv2.Canny(gray_image, self.canny_low, self.canny_high)
            
            # Step 4: Contour extraction
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            # Step 5: Filter contours by area, aspect ratio, and color uniqueness
            detections = []
            
            for contour in contours:
                # Calculate contour area
                area = cv2.contourArea(contour)
                
                # Filter by area
                if not (self.area_min <= area <= self.area_max):
                    continue
                
                # Get bounding rectangle
                x, y, w, h = cv2.boundingRect(contour)
                
                # Calculate aspect ratio
                aspect_ratio = w / h if h > 0 else 0
                
                # Filter by aspect ratio
                if not (self.aspect_ratio_min <= aspect_ratio <= self.aspect_ratio_max):
                    continue
                
                # Extract region for color analysis
                region = rgb_image[y:y+h, x:x+w]
                
                # Calculate color uniqueness
                unique_colors = self._count_unique_colors(region)
                
                # Filter by color uniqueness
                if unique_colors > self.max_unique_colors:
                    continue
                
                # Calculate confidence based on multiple factors
                confidence = self._calculate_confidence(area, aspect_ratio, unique_colors)
                
                # Scale coordinates back to original image size if zoom was applied
                if self.zoom_factor != 1.0:
                    scale_factor = 1.0 / self.zoom_factor
                    x = int(x * scale_factor)
                    y = int(y * scale_factor)
                    w = int(w * scale_factor)
                    h = int(h * scale_factor)
                
                # Create detection
                detection = LogoDetection(
                    bbox=(x, y, x + w, y + h),
                    confidence=confidence,
                    class_name='contour_logo',
                    method='contour_based',
                    area=int(area / (self.zoom_factor ** 2)) if self.zoom_factor != 1.0 else int(area),
                    center=(x + w // 2, y + h // 2)
                )
                
                detections.append(detection)
            
            logger.info(f"Contour-based detection found {len(detections)} potential logos")
            return detections
            
        except Exception as e:
            logger.error(f"Contour-based detection failed: {e}")
            return []
    
    def _count_unique_colors(self, region: np.ndarray) -> int:
        """
        Count unique colors in a region
        
        Args:
            region: Image region (RGB format)
            
        Returns:
            Number of unique colors
        """
        if region.size == 0:
            return 0
        
        # Reshape to 2D array of pixels
        pixels = region.reshape(-1, 3)
        
        # Count unique color combinations
        unique_pixels = np.unique(pixels, axis=0)
        return len(unique_pixels)
    
    def _calculate_confidence(self, area: float, aspect_ratio: float, unique_colors: int) -> float:
        """
        Calculate confidence score based on multiple factors
        
        Args:
            area: Contour area
            aspect_ratio: Width/height ratio
            unique_colors: Number of unique colors
            
        Returns:
            Confidence score between 0 and 1
        """
        # Area score (prefer medium-sized logos)
        area_score = 1.0 - abs(area - (self.area_min + self.area_max) / 2) / ((self.area_max - self.area_min) / 2)
        area_score = max(0, min(1, area_score))
        
        # Aspect ratio score (prefer square-ish logos)
        aspect_score = 1.0 - abs(aspect_ratio - 1.0) / 2.0
        aspect_score = max(0, min(1, aspect_score))
        
        # Color score (prefer fewer unique colors - simpler logos)
        color_score = 1.0 - (unique_colors / self.max_unique_colors)
        color_score = max(0, min(1, color_score))
        
        # Weighted average
        confidence = (area_score * 0.4 + aspect_score * 0.3 + color_score * 0.3)
        return min(1.0, max(0.0, confidence))
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get contour detector information"""
        return {
            'method': 'contour_based',
            'area_range': (self.area_min, self.area_max),
            'aspect_ratio_range': (self.aspect_ratio_min, self.aspect_ratio_max),
            'max_unique_colors': self.max_unique_colors,
            'canny_thresholds': (self.canny_low, self.canny_high),
            'zoom_factor': self.zoom_factor,
            'status': 'loaded'
        }
    
    def create_redaction_mask(self, image: np.ndarray, detections: List[LogoDetection]) -> np.ndarray:
        """
        Create redaction mask with black rectangles and labels
        
        Args:
            image: Original image
            detections: List of logo detections
            
        Returns:
            Redacted image with black rectangles and labels
        """
        redacted_image = image.copy()
        
        for i, detection in enumerate(detections):
            x1, y1, x2, y2 = detection.bbox
            
            # Draw black rectangle
            cv2.rectangle(redacted_image, (x1, y1), (x2, y2), (0, 0, 0), -1)
            
            # Add label
            label = f"LOGO_{i+1}"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
            
            # Position label in center of rectangle
            label_x = x1 + (x2 - x1 - label_size[0]) // 2
            label_y = y1 + (y2 - y1 + label_size[1]) // 2
            
            cv2.putText(redacted_image, label, (label_x, label_y), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return redacted_image


class YOLOLogoDetector(LogoDetectorBase):
    """YOLO-based logo detector"""
    
    def __init__(self, 
                 model_path: str = 'yolov8n.pt',
                 confidence_threshold: float = 0.5,
                 nms_threshold: float = 0.4,
                 device: str = 'auto'):
        """
        Initialize YOLO logo detector
        
        Args:
            model_path: Path to YOLO model
            confidence_threshold: Minimum confidence for detections
            nms_threshold: Non-maximum suppression threshold
            device: Device to run inference on ('cpu', 'cuda', 'auto')
        """
        self.model_path = model_path
        self.confidence_threshold = confidence_threshold
        self.nms_threshold = nms_threshold
        self.device = device
        self.model = None
        self._lock = threading.Lock()
        
        self._load_model()
    
    def _load_model(self):
        """Load YOLO model"""
        try:
            # Import torch and set proper device handling
            import torch
            import os
            
            # Set environment variables to avoid torch class registration issues
            os.environ['TORCH_HOME'] = os.path.expanduser('~/.torch')
            os.environ['ULTRALYTICS_OFFLINE'] = '1'
            
            if self.device == 'auto':
                self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
            
            # Force CPU usage to avoid CUDA-related torch class issues if needed
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            self.model = YOLO(self.model_path)
            logger.info(f"YOLO model loaded successfully on {self.device}")
            
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            logger.warning("Continuing without YOLO model - logo detection will be disabled")
            self.model = None
    
    def detect(self, image: np.ndarray) -> List[LogoDetection]:
        """Detect logos using YOLO"""
        if self.model is None:
            logger.warning("YOLO model not loaded")
            return []
        
        try:
            with self._lock:
                results = self.model(image, conf=self.confidence_threshold, iou=self.nms_threshold)
            
            detections = []
            for result in results:
                if result.boxes is not None:
                    boxes = result.boxes.xyxy.cpu().numpy()
                    confidences = result.boxes.conf.cpu().numpy()
                    classes = result.boxes.cls.cpu().numpy()
                    
                    for i, (box, conf, cls) in enumerate(zip(boxes, confidences, classes)):
                        if conf >= self.confidence_threshold:
                            x1, y1, x2, y2 = map(int, box)
                            area = (x2 - x1) * (y2 - y1)
                            center = ((x1 + x2) // 2, (y1 + y2) // 2)
                            
                            detections.append(LogoDetection(
                                bbox=(x1, y1, x2, y2),
                                confidence=float(conf),
                                class_name=self.model.names[int(cls)],
                                method='yolo',
                                area=area,
                                center=center
                            ))
            
            return detections
            
        except Exception as e:
            logger.error(f"YOLO detection failed: {e}")
            return []
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get YOLO model information"""
        if self.model is None:
            return {'status': 'not_loaded'}
        
        return {
            'model_path': self.model_path,
            'model_name': self.model.model_name if hasattr(self.model, 'model_name') else 'unknown',
            'device': self.device,
            'classes': self.model.names if hasattr(self.model, 'names') else {},
            'confidence_threshold': self.confidence_threshold,
            'nms_threshold': self.nms_threshold,
            'status': 'loaded'
        }


class TemplateLogoDetector(LogoDetectorBase):
    """Template matching-based logo detector"""
    
    def __init__(self, 
                 template_paths: List[str] = None,
                 match_threshold: float = 0.8,
                 scale_range: Tuple[float, float] = (0.5, 2.0)):
        """
        Initialize template logo detector
        
        Args:
            template_paths: List of template image paths
            match_threshold: Template matching threshold
            scale_range: Range of scales to search
        """
        self.template_paths = template_paths or []
        self.match_threshold = match_threshold
        self.scale_range = scale_range
        self.templates = []
        
        self._load_templates()
    
    def _load_templates(self):
        """Load template images"""
        for template_path in self.template_paths:
            try:
                template = cv2.imread(template_path, cv2.IMREAD_GRAYSCALE)
                if template is not None:
                    self.templates.append({
                        'image': template,
                        'path': template_path,
                        'name': template_path.split('/')[-1].split('.')[0]
                    })
                    logger.info(f"Loaded template: {template_path}")
            except Exception as e:
                logger.error(f"Failed to load template {template_path}: {e}")
    
    def detect(self, image: np.ndarray) -> List[LogoDetection]:
        """Detect logos using template matching"""
        if not self.templates:
            return []
        
        detections = []
        gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
        
        for template_info in self.templates:
            template = template_info['image']
            template_name = template_info['name']
            
            # Multi-scale template matching
            scales = np.arange(self.scale_range[0], self.scale_range[1] + 0.1, 0.1)
            
            for scale in scales:
                if scale <= 0:
                    continue
                
                # Resize template
                h, w = template.shape
                new_h, new_w = int(h * scale), int(w * scale)
                
                if new_h <= 0 or new_w <= 0 or new_h > gray_image.shape[0] or new_w > gray_image.shape[1]:
                    continue
                
                resized_template = cv2.resize(template, (new_w, new_h))
                
                # Template matching
                result = cv2.matchTemplate(gray_image, resized_template, cv2.TM_CCOEFF_NORMED)
                
                # Find matches above threshold
                locations = np.where(result >= self.match_threshold)
                
                for pt in zip(*locations[::-1]):
                    x1, y1 = pt
                    x2, y2 = x1 + new_w, y1 + new_h
                    
                    # Calculate confidence and area
                    confidence = result[y1, x1]
                    area = new_w * new_h
                    center = ((x1 + x2) // 2, (y1 + y2) // 2)
                    
                    detections.append(LogoDetection(
                        bbox=(x1, y1, x2, y2),
                        confidence=float(confidence),
                        class_name=f'template_{template_name}',
                        method='template',
                        area=area,
                        center=center
                    ))
        
        return detections
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get template detector information"""
        return {
            'method': 'template_matching',
            'template_count': len(self.templates),
            'template_paths': self.template_paths,
            'match_threshold': self.match_threshold,
            'scale_range': self.scale_range,
            'status': 'loaded' if self.templates else 'no_templates'
        }


class FeatureLogoDetector(LogoDetectorBase):
    """Feature-based logo detector using SIFT/ORB"""
    
    def __init__(self, 
                 feature_type: str = 'sift',
                 match_threshold: float = 0.7,
                 max_features: int = 1000):
        """
        Initialize feature-based logo detector
        
        Args:
            feature_type: Type of features ('sift', 'orb', 'surf')
            match_threshold: Feature matching threshold
            max_features: Maximum number of features to extract
        """
        self.feature_type = feature_type.lower()
        self.match_threshold = match_threshold
        self.max_features = max_features
        
        # Initialize feature detector
        if self.feature_type == 'sift':
            self.detector = cv2.SIFT_create(nfeatures=max_features)
            self.matcher = cv2.BFMatcher()
        elif self.feature_type == 'orb':
            self.detector = cv2.ORB_create(nfeatures=max_features)
            self.matcher = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        else:
            logger.warning(f"Unsupported feature type: {feature_type}")
            self.detector = None
            self.matcher = None
    
    def detect(self, image: np.ndarray) -> List[LogoDetection]:
        """Detect logos using feature matching"""
        if self.detector is None:
            return []
        
        # This is a simplified implementation
        # In practice, you would need reference logo features
        detections = []
        
        try:
            gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY) if len(image.shape) == 3 else image
            
            # Extract features
            keypoints, descriptors = self.detector.detectAndCompute(gray_image, None)
            
            if descriptors is not None and len(keypoints) > 10:
                # Find regions with high feature density (potential logos)
                feature_density_map = self._calculate_feature_density(keypoints, image.shape[:2])
                
                # Find peaks in feature density
                peaks = self._find_peaks(feature_density_map)
                
                for peak in peaks:
                    x, y, radius = peak
                    confidence = min(feature_density_map[y, x] / 100.0, 1.0)
                    
                    detections.append(LogoDetection(
                        bbox=(x - radius, y - radius, x + radius, y + radius),
                        confidence=confidence,
                        class_name='feature_based_logo',
                        method='features',
                        area=radius * radius * 4,
                        center=(x, y)
                    ))
            
        except Exception as e:
            logger.error(f"Feature detection failed: {e}")
        
        return detections
    
    def _calculate_feature_density(self, keypoints, image_shape):
        """Calculate feature density map"""
        density_map = np.zeros(image_shape, dtype=np.float32)
        
        for kp in keypoints:
            x, y = int(kp.pt[0]), int(kp.pt[1])
            if 0 <= x < image_shape[1] and 0 <= y < image_shape[0]:
                # Create Gaussian around keypoint
                radius = int(kp.size)
                cv2.circle(density_map, (x, y), radius, 1.0, -1)
        
        return density_map
    
    def _find_peaks(self, density_map, min_distance=50):
        """Find peaks in density map"""
        peaks = []
        h, w = density_map.shape
        
        # Simple peak finding
        for y in range(min_distance, h - min_distance):
            for x in range(min_distance, w - min_distance):
                if density_map[y, x] > 5:  # Threshold
                    # Check if it's a local maximum
                    local_max = True
                    for dy in range(-min_distance//2, min_distance//2 + 1):
                        for dx in range(-min_distance//2, min_distance//2 + 1):
                            if (dx != 0 or dy != 0) and density_map[y + dy, x + dx] >= density_map[y, x]:
                                local_max = False
                                break
                        if not local_max:
                            break
                    
                    if local_max:
                        peaks.append((x, y, min_distance//2))
        
        return peaks
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get feature detector information"""
        return {
            'method': 'feature_based',
            'feature_type': self.feature_type,
            'match_threshold': self.match_threshold,
            'max_features': self.max_features,
            'status': 'loaded' if self.detector is not None else 'not_loaded'
        }


class MultiMethodLogoDetector:
    """Combines multiple logo detection methods"""
    
    def __init__(self, 
                 yolo_model_path: str = 'yolov8n.pt',
                 template_paths: List[str] = None,
                 enable_yolo: bool = True,
                 enable_template: bool = True,
                 enable_features: bool = False,
                 enable_contour: bool = True):
        """
        Initialize multi-method logo detector
        
        Args:
            yolo_model_path: Path to YOLO model
            template_paths: List of template image paths
            enable_yolo: Enable YOLO detection
            enable_template: Enable template matching
            enable_features: Enable feature-based detection
            enable_contour: Enable contour-based detection
        """
        self.detectors = []
        
        if enable_contour:
            try:
                contour_detector = ContourBasedLogoDetector()
                self.detectors.append(contour_detector)
                logger.info("Contour-based logo detector enabled")
            except Exception as e:
                logger.error(f"Failed to initialize contour detector: {e}")
        
        if enable_yolo:
            try:
                yolo_detector = YOLOLogoDetector(yolo_model_path)
                self.detectors.append(yolo_detector)
                logger.info("YOLO logo detector enabled")
            except Exception as e:
                logger.error(f"Failed to initialize YOLO detector: {e}")
        
        if enable_template and template_paths:
            try:
                template_detector = TemplateLogoDetector(template_paths)
                self.detectors.append(template_detector)
                logger.info("Template logo detector enabled")
            except Exception as e:
                logger.error(f"Failed to initialize template detector: {e}")
        
        if enable_features:
            try:
                feature_detector = FeatureLogoDetector()
                self.detectors.append(feature_detector)
                logger.info("Feature logo detector enabled")
            except Exception as e:
                logger.error(f"Failed to initialize feature detector: {e}")
    
    def detect(self, image: np.ndarray, 
               merge_overlapping: bool = True,
               overlap_threshold: float = 0.5) -> List[LogoDetection]:
        """
        Detect logos using multiple methods
        
        Args:
            image: Input image
            merge_overlapping: Whether to merge overlapping detections
            overlap_threshold: IoU threshold for merging
            
        Returns:
            List of logo detections
        """
        all_detections = []
        
        # Run all detectors
        for detector in self.detectors:
            try:
                detections = detector.detect(image)
                all_detections.extend(detections)
            except Exception as e:
                logger.error(f"Detection failed for {detector.__class__.__name__}: {e}")
        
        # Merge overlapping detections if requested
        if merge_overlapping and all_detections:
            all_detections = self._merge_overlapping_detections(all_detections, overlap_threshold)
        
        return all_detections
    
    def _merge_overlapping_detections(self, detections: List[LogoDetection], 
                                    overlap_threshold: float) -> List[LogoDetection]:
        """Merge overlapping detections"""
        if not detections:
            return []
        
        # Sort by confidence (highest first)
        detections.sort(key=lambda x: x.confidence, reverse=True)
        
        merged = []
        used = set()
        
        for i, det1 in enumerate(detections):
            if i in used:
                continue
            
            # Find overlapping detections
            overlapping = [i]
            for j, det2 in enumerate(detections[i+1:], i+1):
                if j in used:
                    continue
                
                iou = self._calculate_iou(det1.bbox, det2.bbox)
                if iou > overlap_threshold:
                    overlapping.append(j)
            
            # Merge overlapping detections
            if len(overlapping) > 1:
                merged_detection = self._merge_detections([detections[idx] for idx in overlapping])
                merged.append(merged_detection)
            else:
                merged.append(det1)
            
            used.update(overlapping)
        
        return merged
    
    def _calculate_iou(self, bbox1: Tuple[int, int, int, int], 
                      bbox2: Tuple[int, int, int, int]) -> float:
        """Calculate Intersection over Union (IoU)"""
        x1_1, y1_1, x2_1, y2_1 = bbox1
        x1_2, y1_2, x2_2, y2_2 = bbox2
        
        # Calculate intersection
        x1_i = max(x1_1, x1_2)
        y1_i = max(y1_1, y1_2)
        x2_i = min(x2_1, x2_2)
        y2_i = min(y2_1, y2_2)
        
        if x2_i <= x1_i or y2_i <= y1_i:
            return 0.0
        
        intersection = (x2_i - x1_i) * (y2_i - y1_i)
        
        # Calculate union
        area1 = (x2_1 - x1_1) * (y2_1 - y1_1)
        area2 = (x2_2 - x1_2) * (y2_2 - y1_2)
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    
    def _merge_detections(self, detections: List[LogoDetection]) -> LogoDetection:
        """Merge multiple detections into one"""
        if len(detections) == 1:
            return detections[0]
        
        # Calculate weighted average confidence
        total_weight = sum(d.confidence for d in detections)
        avg_confidence = sum(d.confidence * d.confidence for d in detections) / total_weight
        
        # Calculate bounding box union
        x1_min = min(d.bbox[0] for d in detections)
        y1_min = min(d.bbox[1] for d in detections)
        x2_max = max(d.bbox[2] for d in detections)
        y2_max = max(d.bbox[3] for d in detections)
        
        merged_bbox = (x1_min, y1_min, x2_max, y2_max)
        area = (x2_max - x1_min) * (y2_max - y1_min)
        center = ((x1_min + x2_max) // 2, (y1_min + y2_max) // 2)
        
        # Use the method of the highest confidence detection
        best_method = max(detections, key=lambda x: x.confidence).method
        
        return LogoDetection(
            bbox=merged_bbox,
            confidence=avg_confidence,
            class_name='merged_logo',
            method=f'merged_{best_method}',
            area=area,
            center=center
        )
    
    def get_detector_info(self) -> Dict[str, Any]:
        """Get information about all detectors"""
        info = {
            'total_detectors': len(self.detectors),
            'detectors': []
        }
        
        for detector in self.detectors:
            detector_info = detector.get_model_info()
            detector_info['class'] = detector.__class__.__name__
            info['detectors'].append(detector_info)
        
        return info
    
    def validate_detection(self, image: np.ndarray, 
                          expected_logos: List[Tuple[int, int, int, int]] = None) -> Dict[str, Any]:
        """Validate detection accuracy"""
        detections = self.detect(image)
        
        validation_result = {
            'total_detections': len(detections),
            'detections_by_method': {},
            'average_confidence': 0,
            'validation_score': 0
        }
        
        if not detections:
            return validation_result
        
        # Group by method
        for detection in detections:
            method = detection.method
            if method not in validation_result['detections_by_method']:
                validation_result['detections_by_method'][method] = 0
            validation_result['detections_by_method'][method] += 1
        
        # Calculate average confidence
        validation_result['average_confidence'] = sum(d.confidence for d in detections) / len(detections)
        
        # Calculate validation score if expected logos provided
        if expected_logos:
            true_positives = 0
            for expected in expected_logos:
                for detection in detections:
                    iou = self._calculate_iou(detection.bbox, expected)
                    if iou > 0.5:  # IoU threshold
                        true_positives += 1
                        break
            
            validation_result['validation_score'] = true_positives / len(expected_logos) if expected_logos else 0
        
        return validation_result
