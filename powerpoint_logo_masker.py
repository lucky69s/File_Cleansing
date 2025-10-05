"""
PowerPoint Logo Masking System
Detects and masks logo-like images in PowerPoint presentations
"""

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import os
import tempfile
from typing import List, Dict, Tuple, Optional
import warnings
warnings.filterwarnings("ignore")

try:
    from pptx import Presentation
    from pptx.util import Inches
    PPTX_AVAILABLE = True
except ImportError:
    PPTX_AVAILABLE = False

try:
    import win32com.client
    WIN32_AVAILABLE = True
except ImportError:
    WIN32_AVAILABLE = False

class PowerPointLogoMasker:
    """
    PowerPoint Logo Masking System
    Detects and masks logo-like images in PowerPoint presentations
    """
    
    def __init__(self, confidence_threshold: float = 0.5):
        """Initialize the PowerPoint logo masker"""
        self.confidence_threshold = confidence_threshold
        self.logo_templates = []
        self.masking_methods = ['blur', 'black_box', 'white_box', 'pixelate']
        
        # Initialize logo detection parameters
        self._initialize_logo_detection()
        
        # Processing statistics
        self.stats = {
            'total_slides': 0,
            'total_images': 0,
            'logos_detected': 0,
            'logos_masked': 0,
            'processing_time': 0
        }
    
    def _initialize_logo_detection(self):
        """Initialize logo detection parameters"""
        # Logo detection parameters
        self.logo_params = {
            'min_area': 500,  # Minimum area for logo detection
            'max_area': 100000,  # Maximum area for logo detection
            'aspect_ratio_min': 0.3,  # Minimum aspect ratio
            'aspect_ratio_max': 5.0,  # Maximum aspect ratio
            'edge_threshold': 50,  # Edge detection threshold
            'color_variance_threshold': 2000,  # Color variance threshold
            'text_density_threshold': 0.05  # Text density threshold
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
    
    def detect_and_mask_ppt_logos(self, ppt_path: str, output_path: str = None, 
                                 masking_method: str = 'blur') -> Dict:
        """
        Detect and mask logos in PowerPoint presentation
        
        Args:
            ppt_path: Path to input PowerPoint file
            output_path: Path to output PowerPoint file (optional)
            masking_method: Method to use for masking ('blur', 'black_box', 'white_box', 'pixelate')
            
        Returns:
            Dictionary with processing results
        """
        if not os.path.exists(ppt_path):
            raise FileNotFoundError(f"PowerPoint file not found: {ppt_path}")
        
        # Determine file type
        file_ext = os.path.splitext(ppt_path)[1].lower()
        
        if file_ext == '.pptx':
            return self._process_pptx_file(ppt_path, output_path, masking_method)
        elif file_ext in ['.ppt', '.pps']:
            return self._process_ppt_file(ppt_path, output_path, masking_method)
        else:
            raise ValueError(f"Unsupported PowerPoint format: {file_ext}")
    
    def _process_pptx_file(self, ppt_path: str, output_path: str, masking_method: str) -> Dict:
        """Process PPTX file"""
        if not PPTX_AVAILABLE:
            return {
                'success': False,
                'error': 'python-pptx not available. Install with: pip install python-pptx',
                'logos_detected': 0,
                'logos_masked': 0
            }
        
        try:
            # Open presentation
            prs = Presentation(ppt_path)
            
            # Process each slide
            results = {
                'total_slides': len(prs.slides),
                'slides_processed': 0,
                'logos_detected': 0,
                'logos_masked': 0,
                'processing_errors': [],
                'masked_slides': []
            }
            
            for slide_num, slide in enumerate(prs.slides):
                try:
                    slide_logos = []
                    
                    # Process shapes in slide
                    for shape in slide.shapes:
                        if hasattr(shape, 'image'):
                            try:
                                # Get image data
                                image_stream = shape.image.blob
                                
                                # Convert to PIL Image
                                pil_image = Image.open(io.BytesIO(image_stream))
                                
                                # Detect if this is a logo
                                is_logo, confidence = self._detect_logo(pil_image)
                                
                                if is_logo and confidence >= self.confidence_threshold:
                                    # Mask the logo
                                    masked_image = self._mask_logo(pil_image, masking_method)
                                    
                                    # Replace image in presentation
                                    self._replace_image_in_shape(shape, masked_image)
                                    
                                    slide_logos.append({
                                        'shape_id': shape.shape_id,
                                        'confidence': confidence,
                                        'position': {
                                            'left': shape.left,
                                            'top': shape.top,
                                            'width': shape.width,
                                            'height': shape.height
                                        },
                                        'masking_method': masking_method
                                    })
                                    
                                    results['logos_masked'] += 1
                                    
                            except Exception as e:
                                results['processing_errors'].append(f"Slide {slide_num}, Shape {shape.shape_id}: {str(e)}")
                    
                    if slide_logos:
                        results['masked_slides'].append({
                            'slide_number': slide_num,
                            'logos_found': len(slide_logos),
                            'logos': slide_logos
                        })
                        results['logos_detected'] += len(slide_logos)
                    
                    results['slides_processed'] += 1
                    
                except Exception as e:
                    results['processing_errors'].append(f"Slide {slide_num}: {str(e)}")
            
            # Save masked presentation
            if output_path is None:
                output_path = ppt_path.replace('.pptx', '_logo_masked.pptx')
            
            prs.save(output_path)
            
            results['output_path'] = output_path
            results['success'] = True
            
            return results
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'logos_detected': 0,
                'logos_masked': 0
            }
    
    def _process_ppt_file(self, ppt_path: str, output_path: str, masking_method: str) -> Dict:
        """Process PPT file using COM automation"""
        if not WIN32_AVAILABLE:
            return {
                'success': False,
                'error': 'win32com not available. Install with: pip install pywin32',
                'logos_detected': 0,
                'logos_masked': 0
            }
        
        try:
            # Use COM automation for PPT files
            powerpoint = win32com.client.Dispatch("PowerPoint.Application")
            powerpoint.Visible = 1
            
            # Open presentation
            presentation = powerpoint.Presentations.Open(ppt_path)
            
            results = {
                'total_slides': presentation.Slides.Count,
                'slides_processed': 0,
                'logos_detected': 0,
                'logos_masked': 0,
                'processing_errors': [],
                'masked_slides': []
            }
            
            # Process each slide
            for slide_num in range(1, presentation.Slides.Count + 1):
                try:
                    slide = presentation.Slides(slide_num)
                    slide_logos = []
                    
                    # Process shapes in slide
                    for shape_num in range(1, slide.Shapes.Count + 1):
                        try:
                            shape = slide.Shapes(shape_num)
                            
                            # Check if shape has picture
                            if shape.Type == 13:  # msoPicture
                                # Extract image
                                image_data = self._extract_image_from_com_shape(shape)
                                
                                if image_data:
                                    # Convert to PIL Image
                                    pil_image = Image.open(io.BytesIO(image_data))
                                    
                                    # Detect if this is a logo
                                    is_logo, confidence = self._detect_logo(pil_image)
                                    
                                    if is_logo and confidence >= self.confidence_threshold:
                                        # Mask the logo
                                        masked_image = self._mask_logo(pil_image, masking_method)
                                        
                                        # Replace image in shape
                                        self._replace_image_in_com_shape(shape, masked_image)
                                        
                                        slide_logos.append({
                                            'shape_id': shape_num,
                                            'confidence': confidence,
                                            'position': {
                                                'left': shape.Left,
                                                'top': shape.Top,
                                                'width': shape.Width,
                                                'height': shape.Height
                                            },
                                            'masking_method': masking_method
                                        })
                                        
                                        results['logos_masked'] += 1
                                        
                        except Exception as e:
                            results['processing_errors'].append(f"Slide {slide_num}, Shape {shape_num}: {str(e)}")
                    
                    if slide_logos:
                        results['masked_slides'].append({
                            'slide_number': slide_num,
                            'logos_found': len(slide_logos),
                            'logos': slide_logos
                        })
                        results['logos_detected'] += len(slide_logos)
                    
                    results['slides_processed'] += 1
                    
                except Exception as e:
                    results['processing_errors'].append(f"Slide {slide_num}: {str(e)}")
            
            # Save masked presentation
            if output_path is None:
                output_path = ppt_path.replace('.ppt', '_logo_masked.ppt')
            
            presentation.SaveAs(output_path)
            presentation.Close()
            powerpoint.Quit()
            
            results['output_path'] = output_path
            results['success'] = True
            
            return results
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'logos_detected': 0,
                'logos_masked': 0
            }
    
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
            if edge_density > 0.03:  # 3% edge density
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
                if area < 50:  # Skip small contours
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
        return image.filter(ImageFilter.GaussianBlur(radius=15))
    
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
        small_size = (max(1, image.width // 8), max(1, image.height // 8))
        small_image = image.resize(small_size, Image.NEAREST)
        return small_image.resize(image.size, Image.NEAREST)
    
    def _replace_image_in_shape(self, shape, new_image: Image.Image):
        """Replace image in PPTX shape"""
        try:
            # Convert PIL image to bytes
            img_buffer = io.BytesIO()
            new_image.save(img_buffer, format='PNG')
            img_bytes = img_buffer.getvalue()
            
            # Replace the image
            shape.image.blob = img_bytes
            
        except Exception as e:
            print(f"Error replacing image in shape: {e}")
    
    def _extract_image_from_com_shape(self, shape) -> bytes:
        """Extract image data from COM shape"""
        try:
            # This is a simplified extraction - in practice, you'd need more complex COM handling
            return None
        except Exception:
            return None
    
    def _replace_image_in_com_shape(self, shape, new_image: Image.Image):
        """Replace image in COM shape"""
        try:
            # This is a simplified replacement - in practice, you'd need more complex COM handling
            pass
        except Exception as e:
            print(f"Error replacing image in COM shape: {e}")
    
    def get_processing_stats(self) -> Dict:
        """Get processing statistics"""
        return self.stats.copy()
    
    def set_confidence_threshold(self, threshold: float):
        """Set confidence threshold for logo detection"""
        self.confidence_threshold = max(0.0, min(1.0, threshold))


# Example usage and testing
if __name__ == "__main__":
    # Initialize PowerPoint logo masker
    masker = PowerPointLogoMasker(confidence_threshold=0.6)
    
    # Test with a sample PowerPoint file (if available)
    test_ppt = "sample_presentation.pptx"
    
    if os.path.exists(test_ppt):
        print("=== PowerPoint Logo Masking Test ===")
        
        # Detect and mask logos
        results = masker.detect_and_mask_ppt_logos(
            test_ppt, 
            "masked_presentation.pptx",
            masking_method='blur'
        )
        
        print(f"Results: {results}")
        print(f"Logos detected: {results['logos_detected']}")
        print(f"Logos masked: {results['logos_masked']}")
        print(f"Output saved to: {results['output_path']}")
        
    else:
        print("No test PowerPoint found. Create a sample presentation to test the logo masking feature.")
