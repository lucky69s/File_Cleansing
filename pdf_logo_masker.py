"""
PDF Logo Masking System
Detects and masks logo-like images in PDF documents
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import fitz  # PyMuPDF
import io
import os
import tempfile
from typing import List, Dict, Tuple, Optional
import warnings
warnings.filterwarnings("ignore")

class PDFLogoMasker:
    """
    PDF Logo Masking System
    Detects and masks logo-like images in PDF documents
    """
    
    def __init__(self, confidence_threshold: float = 0.5):
        """Initialize the PDF logo masker"""
        self.confidence_threshold = confidence_threshold
        self.logo_templates = []
        self.masking_methods = ['blur', 'black_box', 'white_box', 'pixelate']
        
        # Initialize logo detection parameters
        self._initialize_logo_detection()
        
        # Processing statistics
        self.stats = {
            'total_images': 0,
            'logos_detected': 0,
            'logos_masked': 0,
            'processing_time': 0
        }
    
    def _initialize_logo_detection(self):
        """Initialize logo detection parameters"""
        # Logo detection parameters
        self.logo_params = {
            'min_area': 1000,  # Minimum area for logo detection
            'max_area': 50000,  # Maximum area for logo detection
            'aspect_ratio_min': 0.5,  # Minimum aspect ratio
            'aspect_ratio_max': 3.0,  # Maximum aspect ratio
            'edge_threshold': 50,  # Edge detection threshold
            'color_variance_threshold': 1000,  # Color variance threshold
            'text_density_threshold': 0.1  # Text density threshold
        }
        
        # Load logo templates if available
        self._load_logo_templates()
    
    def _load_logo_templates(self):
        """Load logo templates for matching"""
        template_dir = "logo_templates"
        if os.path.exists(template_dir):
            for filename in os.listdir(template_dir):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
                    template_path = os.path.join(template_dir, filename)
                    try:
                        template = cv2.imread(template_path, cv2.IMREAD_GRAYSCALE)
                        if template is not None:
                            self.logo_templates.append({
                                'name': filename,
                                'template': template,
                                'path': template_path
                            })
                    except Exception as e:
                        print(f"⚠️ Could not load template {filename}: {e}")
    
    def detect_and_mask_pdf_logos(self, pdf_path: str, output_path: str = None, 
                                 masking_method: str = 'blur') -> Dict:
        """
        Detect and mask logos in PDF document
        
        Args:
            pdf_path: Path to input PDF
            output_path: Path to output PDF (optional)
            masking_method: Method to use for masking ('blur', 'black_box', 'white_box', 'pixelate')
            
        Returns:
            Dictionary with processing results
        """
        if not os.path.exists(pdf_path):
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        # Open PDF document
        doc = fitz.open(pdf_path)
        
        # Process each page
        results = {
            'total_pages': len(doc),
            'pages_processed': 0,
            'logos_detected': 0,
            'logos_masked': 0,
            'processing_errors': [],
            'masked_pages': []
        }
        
        for page_num in range(len(doc)):
            try:
                page = doc[page_num]
                
                # Get page images
                image_list = page.get_images()
                
                if not image_list:
                    continue
                
                # Process each image on the page
                page_logos = []
                for img_index, img in enumerate(image_list):
                    try:
                        # Extract image
                        xref = img[0]
                        pix = fitz.Pixmap(doc, xref)
                        
                        if pix.n - pix.alpha < 4:  # GRAY or RGB
                            # Convert to PIL Image
                            img_data = pix.tobytes("png")
                            pil_image = Image.open(io.BytesIO(img_data))
                            
                            # Detect if this is a logo
                            is_logo, confidence = self._detect_logo(pil_image)
                            
                            if is_logo and confidence >= self.confidence_threshold:
                                # Get image position on page
                                img_rect = page.get_image_rects(xref)[0]
                                
                                # Mask the logo
                                masked_image = self._mask_logo(pil_image, masking_method)
                                
                                # Replace image in PDF
                                self._replace_image_in_pdf(page, xref, masked_image)
                                
                                page_logos.append({
                                    'image_index': img_index,
                                    'confidence': confidence,
                                    'position': {
                                        'x0': img_rect.x0,
                                        'y0': img_rect.y0,
                                        'x1': img_rect.x1,
                                        'y1': img_rect.y1
                                    },
                                    'masking_method': masking_method
                                })
                                
                                results['logos_masked'] += 1
                        
                        pix = None  # Free memory
                        
                    except Exception as e:
                        results['processing_errors'].append(f"Page {page_num}, Image {img_index}: {str(e)}")
                
                if page_logos:
                    results['masked_pages'].append({
                        'page_number': page_num,
                        'logos_found': len(page_logos),
                        'logos': page_logos
                    })
                    results['logos_detected'] += len(page_logos)
                
                results['pages_processed'] += 1
                
            except Exception as e:
                results['processing_errors'].append(f"Page {page_num}: {str(e)}")
        
        # Save masked PDF
        if output_path is None:
            output_path = pdf_path.replace('.pdf', '_logo_masked.pdf')
        
        doc.save(output_path)
        doc.close()
        
        results['output_path'] = output_path
        results['success'] = True
        
        return results
    
    def _detect_logo(self, image: Image.Image) -> Tuple[bool, float]:
        """
        Detect if an image is likely a logo
        
        Args:
            image: PIL Image to analyze
            
        Returns:
            Tuple of (is_logo, confidence)
        """
        try:
            # Convert to OpenCV format
            cv_image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2BGR)
            gray = cv2.cvtColor(cv_image, cv2.COLOR_BGR2GRAY)
            
            # Calculate image properties
            height, width = gray.shape
            area = height * width
            
            # Check size constraints
            if area < self.logo_params['min_area'] or area > self.logo_params['max_area']:
                return False, 0.0
            
            # Check aspect ratio
            aspect_ratio = width / height
            if (aspect_ratio < self.logo_params['aspect_ratio_min'] or 
                aspect_ratio > self.logo_params['aspect_ratio_max']):
                return False, 0.0
            
            # Calculate confidence based on multiple factors
            confidence = 0.0
            
            # 1. Edge density (logos typically have clear edges)
            edges = cv2.Canny(gray, 50, 150)
            edge_density = np.sum(edges > 0) / (height * width)
            if edge_density > 0.05:  # 5% edge density
                confidence += 0.3
            
            # 2. Color variance (logos often have limited color palette)
            color_variance = np.var(cv_image.reshape(-1, 3), axis=0).mean()
            if color_variance < self.logo_params['color_variance_threshold']:
                confidence += 0.2
            
            # 3. Template matching
            template_confidence = self._match_logo_templates(gray)
            confidence += template_confidence * 0.3
            
            # 4. Shape analysis (logos often have geometric shapes)
            shape_confidence = self._analyze_shapes(gray)
            confidence += shape_confidence * 0.2
            
            # 5. Text detection (logos often contain text)
            text_confidence = self._detect_text_in_image(gray)
            confidence += text_confidence * 0.1
            
            # Normalize confidence
            confidence = min(confidence, 1.0)
            
            # Determine if it's a logo
            is_logo = confidence >= self.confidence_threshold
            
            return is_logo, confidence
            
        except Exception as e:
            print(f"Error in logo detection: {e}")
            return False, 0.0
    
    def _match_logo_templates(self, gray_image: np.ndarray) -> float:
        """Match image against logo templates"""
        if not self.logo_templates:
            return 0.0
        
        max_confidence = 0.0
        
        for template_info in self.logo_templates:
            template = template_info['template']
            
            # Resize template to match image if needed
            if template.shape != gray_image.shape:
                template = cv2.resize(template, (gray_image.shape[1], gray_image.shape[0]))
            
            # Template matching
            result = cv2.matchTemplate(gray_image, template, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, _ = cv2.minMaxLoc(result)
            
            max_confidence = max(max_confidence, max_val)
        
        return max_confidence
    
    def _analyze_shapes(self, gray_image: np.ndarray) -> float:
        """Analyze geometric shapes in the image"""
        try:
            # Find contours
            contours, _ = cv2.findContours(gray_image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if not contours:
                return 0.0
            
            # Analyze contour properties
            shape_score = 0.0
            
            for contour in contours:
                area = cv2.contourArea(contour)
                if area < 100:  # Skip small contours
                    continue
                
                # Check for geometric shapes
                approx = cv2.approxPolyDP(contour, 0.02 * cv2.arcLength(contour, True), True)
                
                # Rectangle or square
                if len(approx) == 4:
                    shape_score += 0.3
                
                # Circle or ellipse
                elif len(approx) > 8:
                    shape_score += 0.2
                
                # Triangle
                elif len(approx) == 3:
                    shape_score += 0.1
            
            return min(shape_score, 1.0)
            
        except Exception:
            return 0.0
    
    def _detect_text_in_image(self, gray_image: np.ndarray) -> float:
        """Detect text content in the image"""
        try:
            # Use simple text detection based on horizontal lines
            # This is a simplified approach - in production, you'd use OCR
            
            # Detect horizontal lines (common in text)
            horizontal_kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (25, 1))
            horizontal_lines = cv2.morphologyEx(gray_image, cv2.MORPH_OPEN, horizontal_kernel)
            
            # Calculate text density
            text_pixels = np.sum(horizontal_lines > 0)
            total_pixels = gray_image.shape[0] * gray_image.shape[1]
            text_density = text_pixels / total_pixels
            
            if text_density > self.logo_params['text_density_threshold']:
                return 0.5  # Moderate confidence for text presence
            
            return 0.0
            
        except Exception:
            return 0.0
    
    def _mask_logo(self, image: Image.Image, method: str = 'blur') -> Image.Image:
        """
        Mask a logo using the specified method
        
        Args:
            image: PIL Image to mask
            method: Masking method ('blur', 'black_box', 'white_box', 'pixelate')
            
        Returns:
            Masked PIL Image
        """
        if method == 'blur':
            return self._blur_image(image)
        elif method == 'black_box':
            return self._black_box_image(image)
        elif method == 'white_box':
            return self._white_box_image(image)
        elif method == 'pixelate':
            return self._pixelate_image(image)
        else:
            return self._blur_image(image)  # Default to blur
    
    def _blur_image(self, image: Image.Image) -> Image.Image:
        """Apply heavy blur to the image"""
        return image.filter(ImageFilter.GaussianBlur(radius=20))
    
    def _black_box_image(self, image: Image.Image) -> Image.Image:
        """Replace image with black box"""
        black_image = Image.new('RGB', image.size, (0, 0, 0))
        return black_image
    
    def _white_box_image(self, image: Image.Image) -> Image.Image:
        """Replace image with white box"""
        white_image = Image.new('RGB', image.size, (255, 255, 255))
        return white_image
    
    def _pixelate_image(self, image: Image.Image) -> Image.Image:
        """Pixelate the image"""
        # Resize to very small size and back
        small_size = (max(1, image.width // 10), max(1, image.height // 10))
        small_image = image.resize(small_size, Image.NEAREST)
        return small_image.resize(image.size, Image.NEAREST)
    
    def _replace_image_in_pdf(self, page, xref: int, new_image: Image.Image):
        """Replace image in PDF page"""
        try:
            # Convert PIL image to bytes
            img_buffer = io.BytesIO()
            new_image.save(img_buffer, format='PNG')
            img_bytes = img_buffer.getvalue()
            
            # Replace the image
            page.delete_image(xref)
            page.insert_image(page.rect, stream=img_bytes)
            
        except Exception as e:
            print(f"Error replacing image: {e}")
    
    def get_processing_stats(self) -> Dict:
        """Get processing statistics"""
        return self.stats.copy()
    
    def set_confidence_threshold(self, threshold: float):
        """Set confidence threshold for logo detection"""
        self.confidence_threshold = max(0.0, min(1.0, threshold))


# Example usage and testing
if __name__ == "__main__":
    # Initialize PDF logo masker
    masker = PDFLogoMasker(confidence_threshold=0.6)
    
    # Test with a sample PDF (if available)
    test_pdf = "sample_document.pdf"
    
    if os.path.exists(test_pdf):
        print("=== PDF Logo Masking Test ===")
        
        # Detect and mask logos
        results = masker.detect_and_mask_pdf_logos(
            test_pdf, 
            "masked_document.pdf",
            masking_method='blur'
        )
        
        print(f"Results: {results}")
        print(f"Logos detected: {results['logos_detected']}")
        print(f"Logos masked: {results['logos_masked']}")
        print(f"Output saved to: {results['output_path']}")
        
    else:
        print("No test PDF found. Create a sample PDF to test the logo masking feature.")
