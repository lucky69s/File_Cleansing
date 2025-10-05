"""
Redaction Engine
Handles coordinate-based masking and PDF redaction
"""

import os
import cv2
import numpy as np
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import logging

# PDF processing imports
try:
    import fitz  # PyMuPDF
    PYMUPDF_AVAILABLE = True
except ImportError:
    PYMUPDF_AVAILABLE = False

try:
    from PIL import Image, ImageDraw, ImageFont
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

logger = logging.getLogger(__name__)

@dataclass
class RedactionBox:
    """Redaction box with coordinates and metadata"""
    x: int
    y: int
    width: int
    height: int
    confidence: float
    detection_type: str
    method: str = 'black_mask'
    page_number: Optional[int] = None

@dataclass
class RedactionResult:
    """Result of redaction operation"""
    success: bool
    output_path: str
    redaction_count: int
    processing_time: float
    error_message: Optional[str] = None
    metadata: Optional[Dict] = None

class BaseRedactor(ABC):
    """Abstract base class for redactors"""
    
    @abstractmethod
    def redact(self, input_path: str, output_path: str, redaction_boxes: List[RedactionBox]) -> RedactionResult:
        """Apply redaction to file"""
        pass

class ImageRedactor(BaseRedactor):
    """Image redactor using OpenCV"""
    
    def __init__(self, default_method: str = 'black_mask'):
        self.default_method = default_method
        self.supported_methods = ['black_mask', 'white_mask', 'blur', 'inpaint', 'pixelate']
    
    def redact(self, input_path: str, output_path: str, redaction_boxes: List[RedactionBox]) -> RedactionResult:
        """Apply redaction to image"""
        import time
        start_time = time.time()
        
        try:
            # Load image
            image = cv2.imread(input_path)
            if image is None:
                return RedactionResult(
                    success=False,
                    output_path="",
                    redaction_count=0,
                    processing_time=0,
                    error_message="Could not load image"
                )
            
            # Apply redactions
            redaction_count = 0
            for box in redaction_boxes:
                if self._apply_redaction_box(image, box):
                    redaction_count += 1
            
            # Save processed image
            cv2.imwrite(output_path, image)
            
            processing_time = time.time() - start_time
            
            return RedactionResult(
                success=True,
                output_path=output_path,
                redaction_count=redaction_count,
                processing_time=processing_time,
                metadata={'method': 'image_redaction'}
            )
            
        except Exception as e:
            logger.error(f"Image redaction failed: {e}")
            return RedactionResult(
                success=False,
                output_path="",
                redaction_count=0,
                processing_time=time.time() - start_time,
                error_message=str(e)
            )
    
    def _apply_redaction_box(self, image: np.ndarray, box: RedactionBox) -> bool:
        """Apply a single redaction box to image"""
        try:
            # Ensure coordinates are within bounds
            x = max(0, min(box.x, image.shape[1] - 1))
            y = max(0, min(box.y, image.shape[0] - 1))
            w = min(box.width, image.shape[1] - x)
            h = min(box.height, image.shape[0] - y)
            
            if w <= 0 or h <= 0:
                return False
            
            method = box.method or self.default_method
            
            if method == 'black_mask':
                image[y:y+h, x:x+w] = (0, 0, 0)
            elif method == 'white_mask':
                image[y:y+h, x:x+w] = (255, 255, 255)
            elif method == 'blur':
                roi = image[y:y+h, x:x+w]
                blurred_roi = cv2.GaussianBlur(roi, (15, 15), 0)
                image[y:y+h, x:x+w] = blurred_roi
            elif method == 'pixelate':
                roi = image[y:y+h, x:x+w]
                # Resize down and up to pixelate
                small = cv2.resize(roi, (8, 8), interpolation=cv2.INTER_LINEAR)
                pixelated = cv2.resize(small, (w, h), interpolation=cv2.INTER_NEAREST)
                image[y:y+h, x:x+w] = pixelated
            elif method == 'inpaint':
                mask = np.zeros((image.shape[0], image.shape[1]), dtype=np.uint8)
                mask[y:y+h, x:x+w] = 255
                image = cv2.inpaint(image, mask, 3, cv2.INPAINT_TELEA)
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to apply redaction box: {e}")
            return False

class PDFRedactor(BaseRedactor):
    """PDF redactor using PyMuPDF"""
    
    def __init__(self, default_method: str = 'black_mask', irreversible: bool = True):
        self.default_method = default_method
        self.irreversible = irreversible
        self.supported_methods = ['black_mask', 'white_mask', 'irreversible']
    
    def redact(self, input_path: str, output_path: str, redaction_boxes: List[RedactionBox]) -> RedactionResult:
        """Apply redaction to PDF"""
        import time
        start_time = time.time()
        
        if not PYMUPDF_AVAILABLE:
            return RedactionResult(
                success=False,
                output_path="",
                redaction_count=0,
                processing_time=0,
                error_message="PyMuPDF not available"
            )
        
        try:
            doc = fitz.open(input_path)
            redaction_count = 0
            
            # Group redaction boxes by page
            boxes_by_page = {}
            for box in redaction_boxes:
                page_num = box.page_number or 0
                if page_num not in boxes_by_page:
                    boxes_by_page[page_num] = []
                boxes_by_page[page_num].append(box)
            
            # Apply redactions to each page
            for page_num, boxes in boxes_by_page.items():
                if page_num < len(doc):
                    page = doc[page_num]
                    for box in boxes:
                        if self._apply_redaction_box(page, box):
                            redaction_count += 1
            
            # Apply redactions if irreversible
            if self.irreversible and redaction_count > 0:
                for page_num in boxes_by_page.keys():
                    if page_num < len(doc):
                        doc[page_num].apply_redactions()
            
            # Save PDF
            doc.save(output_path, garbage=4, deflate=True)
            doc.close()
            
            processing_time = time.time() - start_time
            
            return RedactionResult(
                success=True,
                output_path=output_path,
                redaction_count=redaction_count,
                processing_time=processing_time,
                metadata={'method': 'pdf_redaction', 'irreversible': self.irreversible}
            )
            
        except Exception as e:
            logger.error(f"PDF redaction failed: {e}")
            return RedactionResult(
                success=False,
                output_path="",
                redaction_count=0,
                processing_time=time.time() - start_time,
                error_message=str(e)
            )
    
    def _apply_redaction_box(self, page, box: RedactionBox) -> bool:
        """Apply a single redaction box to PDF page"""
        try:
            # Convert image coordinates to PDF coordinates
            page_rect = page.rect
            
            # Create PDF rectangle
            pdf_rect = fitz.Rect(box.x, box.y, box.x + box.width, box.y + box.height)
            
            method = box.method or self.default_method
            
            if method == 'irreversible' or self.irreversible:
                # Create redaction annotation
                redact_annot = page.add_redact_annot(pdf_rect)
                redact_annot.set_colors(stroke=(0, 0, 0), fill=(0, 0, 0))
                redact_annot.update()
            else:
                # Apply visual masking
                if method == 'black_mask':
                    page.draw_rect(pdf_rect, color=(0, 0, 0), fill=(0, 0, 0))
                elif method == 'white_mask':
                    page.draw_rect(pdf_rect, color=(1, 1, 1), fill=(1, 1, 1))
            
            return True
            
        except Exception as e:
            logger.error(f"Failed to apply PDF redaction box: {e}")
            return False

class CoordinateMapper:
    """Maps text detections to image/PDF coordinates"""
    
    def __init__(self, dpi: int = 150):
        self.dpi = dpi
    
    def map_text_to_coordinates(self, text: str, detections: List[Any], 
                               page_width: int, page_height: int) -> List[RedactionBox]:
        """Map text detections to coordinates"""
        redaction_boxes = []
        
        for detection in detections:
            # Simple text matching (can be improved with fuzzy matching)
            detection_text = detection.text
            start_pos = detection.start
            end_pos = detection.end
            
            # Estimate coordinates based on text position
            # This is a simplified approach - in practice, you'd use OCR word coordinates
            text_length = len(text)
            char_width = page_width / text_length if text_length > 0 else 0
            char_height = 20  # Approximate character height
            
            x = int(start_pos * char_width)
            y = int((start_pos / text_length) * page_height) if text_length > 0 else 0
            width = int((end_pos - start_pos) * char_width)
            height = int(char_height)
            
            # Ensure coordinates are within bounds
            x = max(0, min(x, page_width - 1))
            y = max(0, min(y, page_height - 1))
            width = min(width, page_width - x)
            height = min(height, page_height - y)
            
            if width > 0 and height > 0:
                redaction_boxes.append(RedactionBox(
                    x=x,
                    y=y,
                    width=width,
                    height=height,
                    confidence=detection.confidence,
                    detection_type=detection.type,
                    method='black_mask'
                ))
        
        return redaction_boxes
    
    def map_ocr_to_coordinates(self, ocr_words: List[Dict], detections: List[Any]) -> List[RedactionBox]:
        """Map OCR word coordinates to redaction boxes"""
        redaction_boxes = []
        
        for detection in detections:
            detection_text = detection.text
            matching_words = []
            
            # Find words that match the detection
            for word in ocr_words:
                if word['text'].lower() in detection_text.lower():
                    matching_words.append(word)
            
            if matching_words:
                # Calculate bounding box
                x0 = min(w['left'] for w in matching_words)
                y0 = min(w['top'] for w in matching_words)
                x1 = max(w['left'] + w['width'] for w in matching_words)
                y1 = max(w['top'] + w['height'] for w in matching_words)
                
                redaction_boxes.append(RedactionBox(
                    x=x0,
                    y=y0,
                    width=x1 - x0,
                    height=y1 - y0,
                    confidence=detection.confidence,
                    detection_type=detection.type,
                    method='black_mask'
                ))
        
        return redaction_boxes

class BoundingBoxMerger:
    """Merges overlapping bounding boxes for better redaction"""
    
    def __init__(self, overlap_threshold: float = 0.3):
        self.overlap_threshold = overlap_threshold
    
    def merge_boxes(self, boxes: List[RedactionBox]) -> List[RedactionBox]:
        """Merge overlapping bounding boxes"""
        if not boxes:
            return []
        
        # Sort boxes by confidence (highest first)
        sorted_boxes = sorted(boxes, key=lambda x: x.confidence, reverse=True)
        merged_boxes = []
        
        for box in sorted_boxes:
            merged = False
            
            # Check if this box overlaps with any existing merged box
            for existing_box in merged_boxes:
                if self._calculate_overlap(box, existing_box) > self.overlap_threshold:
                    # Merge the boxes
                    merged_box = self._merge_two_boxes(box, existing_box)
                    merged_boxes.remove(existing_box)
                    merged_boxes.append(merged_box)
                    merged = True
                    break
            
            if not merged:
                merged_boxes.append(box)
        
        return merged_boxes
    
    def _calculate_overlap(self, box1: RedactionBox, box2: RedactionBox) -> float:
        """Calculate overlap ratio between two boxes"""
        # Calculate intersection
        x1 = max(box1.x, box2.x)
        y1 = max(box1.y, box2.y)
        x2 = min(box1.x + box1.width, box2.x + box2.width)
        y2 = min(box1.y + box1.height, box2.y + box2.height)
        
        if x2 <= x1 or y2 <= y1:
            return 0.0
        
        intersection = (x2 - x1) * (y2 - y1)
        area1 = box1.width * box1.height
        area2 = box2.width * box2.height
        union = area1 + area2 - intersection
        
        return intersection / union if union > 0 else 0.0
    
    def _merge_two_boxes(self, box1: RedactionBox, box2: RedactionBox) -> RedactionBox:
        """Merge two overlapping boxes"""
        x = min(box1.x, box2.x)
        y = min(box1.y, box2.y)
        width = max(box1.x + box1.width, box2.x + box2.width) - x
        height = max(box1.y + box1.height, box2.y + box2.height) - y
        
        # Use higher confidence
        confidence = max(box1.confidence, box2.confidence)
        
        # Use the detection type from the higher confidence box
        detection_type = box1.detection_type if box1.confidence >= box2.confidence else box2.detection_type
        
        return RedactionBox(
            x=x,
            y=y,
            width=width,
            height=height,
            confidence=confidence,
            detection_type=detection_type,
            method=box1.method,
            page_number=box1.page_number
        )

class RedactionPipeline:
    """Main redaction pipeline"""
    
    def __init__(self, coordinate_mapper: CoordinateMapper = None, box_merger: BoundingBoxMerger = None):
        self.coordinate_mapper = coordinate_mapper or CoordinateMapper()
        self.box_merger = box_merger or BoundingBoxMerger()
        self.redactors = {
            'image': ImageRedactor(),
            'pdf': PDFRedactor()
        }
    
    def redact_file(self, input_path: str, output_path: str, detections: List[Any], 
                   file_type: str = 'image', method: str = 'black_mask') -> RedactionResult:
        """Redact file with detections"""
        try:
            # Map detections to coordinates
            if file_type == 'pdf':
                # For PDF, we need to process each page
                redaction_boxes = self._map_pdf_detections(input_path, detections)
            else:
                # For images, map directly
                redaction_boxes = self._map_image_detections(input_path, detections)
            
            # Merge overlapping boxes
            merged_boxes = self.box_merger.merge_boxes(redaction_boxes)
            
            # Apply redaction
            redactor = self.redactors.get(file_type)
            if not redactor:
                return RedactionResult(
                    success=False,
                    output_path="",
                    redaction_count=0,
                    processing_time=0,
                    error_message=f"Unsupported file type: {file_type}"
                )
            
            # Set method for all boxes
            for box in merged_boxes:
                box.method = method
            
            return redactor.redact(input_path, output_path, merged_boxes)
            
        except Exception as e:
            logger.error(f"Redaction pipeline failed: {e}")
            return RedactionResult(
                success=False,
                output_path="",
                redaction_count=0,
                processing_time=0,
                error_message=str(e)
            )
    
    def _map_image_detections(self, input_path: str, detections: List[Any]) -> List[RedactionBox]:
        """Map detections to image coordinates using OCR data"""
        redaction_boxes = []
        
        # Load image to get dimensions
        image = cv2.imread(input_path)
        if image is None:
            # Try alternative loading methods
            image = self._load_image_robust(input_path)
            if image is None:
                logger.error(f"Could not load image: {input_path}")
                return redaction_boxes
        
        height, width = image.shape[:2]
        
        # Map detections to coordinates
        for detection in detections:
            # Check if detection has OCR coordinates
            if hasattr(detection, 'coordinates') and detection.coordinates:
                coords = detection.coordinates
                x = int(coords.get('x', 0))
                y = int(coords.get('y', 0))
                w = int(coords.get('width', 100))
                h = int(coords.get('height', 20))
                
                # Ensure coordinates are within bounds
                x = max(0, min(x, width - 1))
                y = max(0, min(y, height - 1))
                w = min(w, width - x)
                h = min(h, height - y)
                
                if w > 0 and h > 0:
                    redaction_boxes.append(RedactionBox(
                        x=x, y=y, width=w, height=h,
                        confidence=detection.confidence,
                        detection_type=detection.type,
                        method='black_mask'
                    ))
            else:
                # Fallback: estimate coordinates from text position
                # This is less accurate but better than nothing
                text_length = len(detection.text)
                char_width = width / max(text_length, 1)
                char_height = height / 50  # Approximate line height
                
                x = int(detection.start * char_width) if hasattr(detection, 'start') else 0
                y = int((detection.start / max(len(str(detection)), 1)) * height) if hasattr(detection, 'start') else 0
                w = int(text_length * char_width)
                h = int(char_height)
                
                # Ensure coordinates are within bounds
                x = max(0, min(x, width - 1))
                y = max(0, min(y, height - 1))
                w = min(w, width - x)
                h = min(h, height - y)
                
                if w > 0 and h > 0:
                    redaction_boxes.append(RedactionBox(
                        x=x, y=y, width=w, height=h,
                        confidence=detection.confidence,
                        detection_type=detection.type,
                        method='black_mask'
                    ))
        
        return redaction_boxes
    
    def _load_image_robust(self, image_path: str) -> Optional[np.ndarray]:
        """Load image using multiple methods for better compatibility"""
        try:
            # Method 1: OpenCV
            image = cv2.imread(image_path)
            if image is not None:
                return image
            
            # Method 2: PIL + OpenCV
            from PIL import Image
            pil_image = Image.open(image_path)
            
            # Convert to RGB if necessary
            if pil_image.mode != 'RGB':
                pil_image = pil_image.convert('RGB')
            
            # Convert PIL to OpenCV format
            image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
            return image
            
        except Exception as e:
            logger.error(f"Robust image loading failed: {e}")
            return None
    
    def _map_pdf_detections(self, input_path: str, detections: List[Any]) -> List[RedactionBox]:
        """Map detections to PDF coordinates"""
        redaction_boxes = []
        
        if not PYMUPDF_AVAILABLE:
            return redaction_boxes
        
        try:
            doc = fitz.open(input_path)
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                page_rect = page.rect
                
                # Map detections to this page
                for detection in detections:
                    # Simple coordinate mapping
                    # In practice, you'd use OCR with word-level coordinates
                    x = int(detection.start * page_rect.width / 1000)
                    y = int(detection.end * page_rect.height / 1000)
                    w = int(len(detection.text) * page_rect.width / 100)
                    h = int(page_rect.height / 50)
                    
                    redaction_boxes.append(RedactionBox(
                        x=x,
                        y=y,
                        width=w,
                        height=h,
                        confidence=detection.confidence,
                        detection_type=detection.type,
                        method='black_mask',
                        page_number=page_num
                    ))
            
            doc.close()
            
        except Exception as e:
            logger.error(f"PDF coordinate mapping failed: {e}")
        
        return redaction_boxes

# Convenience functions
def redact_image(input_path: str, output_path: str, detections: List[Any], method: str = 'black_mask') -> RedactionResult:
    """Redact image with detections"""
    pipeline = RedactionPipeline()
    return pipeline.redact_file(input_path, output_path, detections, 'image', method)

def redact_pdf(input_path: str, output_path: str, detections: List[Any], method: str = 'black_mask') -> RedactionResult:
    """Redact PDF with detections"""
    pipeline = RedactionPipeline()
    return pipeline.redact_file(input_path, output_path, detections, 'pdf', method)
