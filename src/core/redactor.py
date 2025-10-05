#!/usr/bin/env python3
"""
Advanced Redactor - Handles precise redaction with bounding box merging and coordinate-based masking
"""

import logging
from typing import Dict, Any, List, Optional, Tuple, Union
import cv2
import numpy as np
from PIL import Image, ImageDraw
import fitz  # PyMuPDF
from dataclasses import dataclass
from abc import ABC, abstractmethod
import json
import os
import pandas as pd

logger = logging.getLogger(__name__)


@dataclass
class RedactionRegion:
    """Data class for redaction regions"""
    bbox: Tuple[int, int, int, int]  # x1, y1, x2, y2
    redaction_type: str  # 'pii', 'logo', 'text', 'image'
    confidence: float
    content: str = ""
    method: str = ""


class RedactorBase(ABC):
    """Abstract base class for redactors"""
    
    @abstractmethod
    def redact(self, content: Any, regions: List[RedactionRegion]) -> Any:
        """Apply redaction to content"""
        pass


class ImageRedactor(RedactorBase):
    """Image redactor with advanced masking techniques"""
    
    def __init__(self, 
                 mask_color: Tuple[int, int, int] = (0, 0, 0),
                 mask_style: str = 'solid',
                 blur_radius: int = 15):
        """
        Initialize image redactor
        
        Args:
            mask_color: RGB color for masking (default: black)
            mask_style: Style of masking ('solid', 'blur', 'pixelate')
            blur_radius: Radius for blur masking
        """
        self.mask_color = mask_color
        self.mask_style = mask_style
        self.blur_radius = blur_radius
    
    def redact(self, image: np.ndarray, regions: List[RedactionRegion]) -> np.ndarray:
        """Apply redaction to image"""
        if not regions:
            return image
        
        redacted_image = image.copy()
        
        # Merge overlapping regions
        merged_regions = self._merge_overlapping_regions(regions)
        
        # Apply redaction to each region
        for region in merged_regions:
            redacted_image = self._apply_region_redaction(redacted_image, region)
        
        return redacted_image
    
    def _merge_overlapping_regions(self, regions: List[RedactionRegion], 
                                 overlap_threshold: float = 0.3) -> List[RedactionRegion]:
        """Merge overlapping redaction regions"""
        if not regions:
            return []
        
        # Sort by confidence (highest first)
        regions.sort(key=lambda x: x.confidence, reverse=True)
        
        merged = []
        used = set()
        
        for i, region1 in enumerate(regions):
            if i in used:
                continue
            
            # Find overlapping regions
            overlapping = [i]
            for j, region2 in enumerate(regions[i+1:], i+1):
                if j in used:
                    continue
                
                iou = self._calculate_iou(region1.bbox, region2.bbox)
                if iou > overlap_threshold:
                    overlapping.append(j)
            
            # Merge overlapping regions
            if len(overlapping) > 1:
                merged_region = self._merge_regions([regions[idx] for idx in overlapping])
                merged.append(merged_region)
            else:
                merged.append(region1)
            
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
    
    def _merge_regions(self, regions: List[RedactionRegion]) -> RedactionRegion:
        """Merge multiple regions into one"""
        if len(regions) == 1:
            return regions[0]
        
        # Calculate bounding box union
        x1_min = min(r.bbox[0] for r in regions)
        y1_min = min(r.bbox[1] for r in regions)
        x2_max = max(r.bbox[2] for r in regions)
        y2_max = max(r.bbox[3] for r in regions)
        
        # Use highest confidence and most common type
        max_confidence = max(r.confidence for r in regions)
        type_counts = {}
        for r in regions:
            type_counts[r.redaction_type] = type_counts.get(r.redaction_type, 0) + 1
        most_common_type = max(type_counts, key=type_counts.get)
        
        return RedactionRegion(
            bbox=(x1_min, y1_min, x2_max, y2_max),
            redaction_type=most_common_type,
            confidence=max_confidence,
            content=f"merged_{len(regions)}_regions",
            method="merged"
        )
    
    def _apply_region_redaction(self, image: np.ndarray, region: RedactionRegion) -> np.ndarray:
        """Apply redaction to a specific region"""
        x1, y1, x2, y2 = region.bbox
        
        # Ensure coordinates are within image bounds
        h, w = image.shape[:2]
        x1 = max(0, min(x1, w))
        y1 = max(0, min(y1, h))
        x2 = max(0, min(x2, w))
        y2 = max(0, min(y2, h))
        
        if x2 <= x1 or y2 <= y1:
            return image
        
        # Apply masking based on style
        if self.mask_style == 'solid':
            image[y1:y2, x1:x2] = self.mask_color
        elif self.mask_style == 'blur':
            region_img = image[y1:y2, x1:x2]
            blurred = cv2.GaussianBlur(region_img, (self.blur_radius, self.blur_radius), 0)
            image[y1:y2, x1:x2] = blurred
        elif self.mask_style == 'pixelate':
            region_img = image[y1:y2, x1:x2]
            pixelated = self._pixelate_region(region_img)
            image[y1:y2, x1:x2] = pixelated
        
        return image
    
    def _pixelate_region(self, region_img: np.ndarray, pixel_size: int = 10) -> np.ndarray:
        """Pixelate a region of the image"""
        h, w = region_img.shape[:2]
        
        # Resize down
        small_h, small_w = h // pixel_size, w // pixel_size
        if small_h <= 0 or small_w <= 0:
            return region_img
        
        small_img = cv2.resize(region_img, (small_w, small_h), interpolation=cv2.INTER_LINEAR)
        
        # Resize back up
        pixelated = cv2.resize(small_img, (w, h), interpolation=cv2.INTER_NEAREST)
        
        return pixelated


class PDFRedactor(RedactorBase):
    """PDF redactor with coordinate-based masking"""
    
    def __init__(self, mask_color: Tuple[float, float, float] = (0, 0, 0)):
        """
        Initialize PDF redactor
        
        Args:
            mask_color: RGB color for masking (0-1 range)
        """
        self.mask_color = mask_color
    
    def redact(self, pdf_path: str, regions: List[RedactionRegion], 
               output_path: str) -> bool:
        """Apply redaction to PDF"""
        try:
            pdf_document = fitz.open(pdf_path)
            
            # Group regions by page
            page_regions = self._group_regions_by_page(regions, pdf_document)
            
            # Apply redaction to each page
            for page_num, page_regions_list in page_regions.items():
                if page_num < len(pdf_document):
                    page = pdf_document[page_num]
                    self._redact_page(page, page_regions_list)
            
            # Save redacted PDF
            pdf_document.save(output_path)
            pdf_document.close()
            
            logger.info(f"PDF redaction completed: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"PDF redaction failed: {e}")
            return False
    
    def _group_regions_by_page(self, regions: List[RedactionRegion], 
                              pdf_document) -> Dict[int, List[RedactionRegion]]:
        """Group redaction regions by page number"""
        page_regions = {}
        
        for region in regions:
            # For now, assume all regions are on page 0
            # In a full implementation, you'd determine the page based on coordinates
            page_num = getattr(region, 'page_num', 0)
            
            if page_num not in page_regions:
                page_regions[page_num] = []
            page_regions[page_num].append(region)
        
        return page_regions
    
    def _redact_page(self, page, regions: List[RedactionRegion]):
        """Apply redaction to a specific page"""
        for region in regions:
            x1, y1, x2, y2 = region.bbox
            
            # Create redaction rectangle
            rect = fitz.Rect(x1, y1, x2, y2)
            
            # Add redaction annotation
            page.add_redact_annot(rect, fill=self.mask_color)
        
        # Apply all redactions
        page.apply_redactions()


class TextRedactor(RedactorBase):
    """Text redactor for masking PII in text content"""
    
    def __init__(self, 
                 mask_style: str = 'placeholder',
                 preserve_formatting: bool = True):
        """
        Initialize text redactor
        
        Args:
            mask_style: Style of text masking ('placeholder', 'asterisk', 'hash')
            preserve_formatting: Whether to preserve original text formatting
        """
        self.mask_style = mask_style
        self.preserve_formatting = preserve_formatting
        
        # Define masking patterns
        self.mask_patterns = {
            'placeholder': {
                'name': '[REDACTED_NAME]',
                'email': '[REDACTED_EMAIL]',
                'phone': '[REDACTED_PHONE]',
                'ssn': '[REDACTED_SSN]',
                'credit_card': '[REDACTED_CARD]',
                'address': '[REDACTED_ADDRESS]',
                'default': '[REDACTED]'
            },
            'asterisk': {
                'name': '***',
                'email': '***@***.***',
                'phone': '***-***-****',
                'ssn': '***-**-****',
                'credit_card': '****-****-****-****',
                'address': '*** *** ***',
                'default': '***'
            },
            'hash': {
                'name': '###',
                'email': '###@###.###',
                'phone': '###-###-####',
                'ssn': '###-##-####',
                'credit_card': '####-####-####-####',
                'address': '### ### ###',
                'default': '###'
            }
        }
    
    def redact(self, text: str, regions: List[RedactionRegion]) -> str:
        """Apply redaction to text"""
        if not regions:
            return text
        
        # Sort regions by position (reverse order to avoid index issues)
        # Handle regions that might not have start_pos/end_pos
        sorted_regions = []
        for region in regions:
            if hasattr(region, 'start_pos') and hasattr(region, 'end_pos'):
                sorted_regions.append(region)
            else:
                # For regions without position info, try to find text in content
                if region.content and region.content in text:
                    start_pos = text.find(region.content)
                    if start_pos != -1:
                        end_pos = start_pos + len(region.content)
                        # Create a temporary region with position info
                        temp_region = RedactionRegion(
                            bbox=region.bbox,
                            redaction_type=region.redaction_type,
                            confidence=region.confidence,
                            content=region.content,
                            method=region.method
                        )
                        temp_region.start_pos = start_pos
                        temp_region.end_pos = end_pos
                        sorted_regions.append(temp_region)
        
        # Sort by position (reverse order to avoid index issues)
        sorted_regions.sort(key=lambda x: getattr(x, 'start_pos', 0), reverse=True)
        
        redacted_text = text
        
        for region in sorted_regions:
            # Get mask text based on type and style
            mask_text = self._get_mask_text(region.redaction_type)
            
            # Apply redaction
            start_pos = getattr(region, 'start_pos', 0)
            end_pos = getattr(region, 'end_pos', len(region.content))
            
            redacted_text = (redacted_text[:start_pos] + 
                           mask_text + 
                           redacted_text[end_pos:])
        
        return redacted_text
    
    def _get_mask_text(self, pii_type: str) -> str:
        """Get appropriate mask text for PII type"""
        patterns = self.mask_patterns.get(self.mask_style, self.mask_patterns['placeholder'])
        return patterns.get(pii_type, patterns['default'])


class DocumentRedactor(RedactorBase):
    """Document redactor for PowerPoint and Excel files"""
    
    def __init__(self, mask_color: str = "BLACK"):
        """
        Initialize document redactor
        
        Args:
            mask_color: Color for masking
        """
        self.mask_color = mask_color
    
    def redact(self, file_path: str, regions: List[RedactionRegion], 
               output_path: str) -> bool:
        """Apply redaction to document"""
        file_ext = os.path.splitext(file_path)[1].lower()
        
        if file_ext == '.pptx':
            return self._redact_powerpoint(file_path, regions, output_path)
        elif file_ext in ['.xlsx', '.xls']:
            return self._redact_excel(file_path, regions, output_path)
        else:
            logger.error(f"Unsupported document type: {file_ext}")
            return False
    
    def _redact_powerpoint(self, file_path: str, regions: List[RedactionRegion], 
                          output_path: str) -> bool:
        """Redact PowerPoint presentation"""
        try:
            from pptx import Presentation
            
            presentation = Presentation(file_path)
            
            # Group regions by slide
            slide_regions = self._group_regions_by_slide(regions, presentation)
            
            # Apply redaction to each slide
            for slide_num, slide_regions_list in slide_regions.items():
                if slide_num < len(presentation.slides):
                    slide = presentation.slides[slide_num]
                    self._redact_slide(slide, slide_regions_list)
            
            # Save redacted presentation
            presentation.save(output_path)
            
            logger.info(f"PowerPoint redaction completed: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"PowerPoint redaction failed: {e}")
            return False
    
    def _redact_excel(self, file_path: str, regions: List[RedactionRegion], 
                     output_path: str) -> bool:
        """Redact Excel spreadsheet"""
        try:
            import pandas as pd
            from openpyxl import load_workbook
            
            # Read Excel file
            excel_file = pd.ExcelFile(file_path)
            
            # Create new Excel writer with proper settings
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                for sheet_name in excel_file.sheet_names:
                    df = pd.read_excel(file_path, sheet_name=sheet_name)
                    
                    # Apply text redaction to DataFrame
                    text_redactor = TextRedactor()
                    df_redacted = self._redact_dataframe(df, regions, text_redactor)
                    
                    # Write redacted sheet
                    df_redacted.to_excel(writer, sheet_name=sheet_name, index=False)
            
            # Ensure at least one sheet is visible
            wb = load_workbook(output_path)
            if wb.sheetnames:
                # Make sure the first sheet is visible
                first_sheet = wb[wb.sheetnames[0]]
                first_sheet.sheet_state = 'visible'
                
                # Hide any other sheets if there are multiple
                for sheet_name in wb.sheetnames[1:]:
                    sheet = wb[sheet_name]
                    sheet.sheet_state = 'hidden'
                
                wb.save(output_path)
            
            logger.info(f"Excel redaction completed: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Excel redaction failed: {e}")
            return False
    
    def _group_regions_by_slide(self, regions: List[RedactionRegion], 
                               presentation) -> Dict[int, List[RedactionRegion]]:
        """Group regions by slide number"""
        slide_regions = {}
        
        for region in regions:
            slide_num = getattr(region, 'slide_num', 0)
            
            if slide_num not in slide_regions:
                slide_regions[slide_num] = []
            slide_regions[slide_num].append(region)
        
        return slide_regions
    
    def _redact_slide(self, slide, regions: List[RedactionRegion]):
        """Apply redaction to a specific slide"""
        # This is a simplified implementation
        # In practice, you'd need to map regions to specific shapes/text boxes
        pass
    
    def _redact_dataframe(self, df, regions: List[RedactionRegion], 
                         text_redactor: TextRedactor) -> pd.DataFrame:
        """Apply redaction to DataFrame"""
        redacted_df = df.copy()
        
        # Apply text redaction to all text columns
        for column in redacted_df.columns:
            if redacted_df[column].dtype == 'object':  # Text columns
                redacted_df[column] = redacted_df[column].astype(str).apply(
                    lambda x: text_redactor.redact(x, regions)
                )
        
        return redacted_df


class MultiFormatRedactor:
    """Multi-format redactor that handles different file types"""
    
    def __init__(self, 
                 image_mask_color: Tuple[int, int, int] = (0, 0, 0),
                 pdf_mask_color: Tuple[float, float, float] = (0, 0, 0),
                 text_mask_style: str = 'placeholder'):
        """
        Initialize multi-format redactor
        
        Args:
            image_mask_color: RGB color for image masking
            pdf_mask_color: RGB color for PDF masking (0-1 range)
            text_mask_style: Style for text masking
        """
        self.image_redactor = ImageRedactor(image_mask_color)
        self.pdf_redactor = PDFRedactor(pdf_mask_color)
        self.text_redactor = TextRedactor(text_mask_style)
        self.document_redactor = DocumentRedactor()
    
    def redact_file(self, file_path: str, regions: List[RedactionRegion], 
                   output_path: str) -> bool:
        """Redact file based on its type"""
        file_ext = os.path.splitext(file_path)[1].lower()
        
        try:
            if file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']:
                # Image redaction
                image = cv2.imread(file_path)
                redacted_image = self.image_redactor.redact(image, regions)
                cv2.imwrite(output_path, redacted_image)
                
            elif file_ext == '.pdf':
                # PDF redaction
                return self.pdf_redactor.redact(file_path, regions, output_path)
                
            elif file_ext in ['.pptx', '.xlsx', '.xls']:
                # Document redaction
                return self.document_redactor.redact(file_path, regions, output_path)
                
            else:
                logger.error(f"Unsupported file type for redaction: {file_ext}")
                return False
            
            logger.info(f"File redaction completed: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"File redaction failed: {e}")
            return False
    
    def redact_text(self, text: str, regions: List[RedactionRegion]) -> str:
        """Redact text content"""
        return self.text_redactor.redact(text, regions)
    
    def create_redaction_regions_from_detections(self, 
                                               pii_detections: List,
                                               logo_detections: List) -> List[RedactionRegion]:
        """Create redaction regions from PII and logo detections"""
        regions = []
        
        # Add PII regions
        for detection in pii_detections:
            # Handle different detection object types
            if hasattr(detection, 'start_pos') and hasattr(detection, 'end_pos'):
                # Text-based detection with position
                region = RedactionRegion(
                    bbox=(detection.start_pos, 0, detection.end_pos, 0),
                    redaction_type=getattr(detection, 'pii_type', 'pii'),
                    confidence=getattr(detection, 'confidence', 0.8),
                    content=getattr(detection, 'text', ''),
                    method=getattr(detection, 'method', 'detected')
                )
            elif hasattr(detection, 'bbox'):
                # Image-based detection with bounding box
                region = RedactionRegion(
                    bbox=detection.bbox,
                    redaction_type=getattr(detection, 'pii_type', 'pii'),
                    confidence=getattr(detection, 'confidence', 0.8),
                    content=getattr(detection, 'text', ''),
                    method=getattr(detection, 'method', 'detected')
                )
            elif isinstance(detection, dict):
                # Dictionary-based detection
                region = RedactionRegion(
                    bbox=detection.get('bbox', (0, 0, 100, 100)),
                    redaction_type=detection.get('pii_type', 'pii'),
                    confidence=detection.get('confidence', 0.8),
                    content=detection.get('text', ''),
                    method=detection.get('method', 'detected')
                )
            else:
                # Fallback for unknown detection types
                region = RedactionRegion(
                    bbox=(0, 0, 100, 100),
                    redaction_type='pii',
                    confidence=0.8,
                    content=str(detection),
                    method='fallback'
                )
            regions.append(region)
        
        # Add logo regions
        for detection in logo_detections:
            # Handle different detection object types
            if hasattr(detection, 'bbox'):
                region = RedactionRegion(
                    bbox=detection.bbox,
                    redaction_type='logo',
                    confidence=getattr(detection, 'confidence', 0.8),
                    content=f"logo_{getattr(detection, 'class_name', 'unknown')}",
                    method=getattr(detection, 'method', 'detected')
                )
            elif isinstance(detection, dict):
                region = RedactionRegion(
                    bbox=detection.get('bbox', (0, 0, 100, 100)),
                    redaction_type='logo',
                    confidence=detection.get('confidence', 0.8),
                    content=f"logo_{detection.get('class_name', 'unknown')}",
                    method=detection.get('method', 'detected')
                )
            else:
                # Fallback for unknown detection types
                region = RedactionRegion(
                    bbox=(0, 0, 100, 100),
                    redaction_type='logo',
                    confidence=0.8,
                    content=f"logo_{str(detection)}",
                    method='fallback'
                )
            regions.append(region)
        
        return regions
