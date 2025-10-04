"""
Enhanced Image Processing for VIT Enterprise Security Solution
Handles corrupted, unsupported, and problematic image formats
"""

import os
import tempfile
from PIL import Image, ImageOps
import pytesseract
import cv2
import numpy as np
from typing import Optional, Tuple
import warnings
warnings.filterwarnings("ignore")

class EnhancedImageProcessor:
    def __init__(self):
        """Initialize enhanced image processor"""
        self.supported_formats = {'.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.gif', '.webp'}
        self.max_image_size = (4000, 4000)  # Max dimensions
        self.min_image_size = (50, 50)       # Min dimensions
    
    def process_image_robust(self, file_path: str) -> Tuple[str, bool]:
        """
        Robustly process image with multiple fallback methods
        Returns: (extracted_text, success_flag)
        """
        try:
            # Step 1: Validate file
            if not self._validate_file(file_path):
                return "Error: Invalid or corrupted file", False
            
            # Step 2: Try multiple image loading methods
            image = self._load_image_multiple_methods(file_path)
            if image is None:
                return "Error: Could not load image with any method", False
            
            # Step 3: Preprocess image for better OCR
            processed_image = self._preprocess_image(image)
            
            # Step 4: Perform OCR with multiple strategies
            text = self._ocr_with_fallbacks(processed_image)
            
            return text, True
            
        except Exception as e:
            return f"Image processing failed: {str(e)}", False
    
    def _validate_file(self, file_path: str) -> bool:
        """Validate image file"""
        try:
            # Check if file exists and has content
            if not os.path.exists(file_path):
                return False
            
            file_size = os.path.getsize(file_path)
            if file_size == 0:
                return False
            
            # Check file extension
            ext = os.path.splitext(file_path)[1].lower()
            if ext not in self.supported_formats:
                return False
            
            return True
        except Exception:
            return False
    
    def _load_image_multiple_methods(self, file_path: str) -> Optional[Image.Image]:
        """Try multiple methods to load image"""
        methods = [
            self._load_with_pil,
            self._load_with_opencv,
            self._load_with_pil_force,
            self._load_with_opencv_force
        ]
        
        for method in methods:
            try:
                image = method(file_path)
                if image is not None:
                    return image
            except Exception:
                continue
        
        return None
    
    def _load_with_pil(self, file_path: str) -> Optional[Image.Image]:
        """Load image with PIL"""
        try:
            image = Image.open(file_path)
            image.verify()  # Verify the image
            return Image.open(file_path)  # Reopen after verification
        except Exception:
            return None
    
    def _load_with_opencv(self, file_path: str) -> Optional[Image.Image]:
        """Load image with OpenCV and convert to PIL"""
        try:
            cv_image = cv2.imread(file_path)
            if cv_image is not None:
                cv_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
                return Image.fromarray(cv_image)
        except Exception:
            pass
        return None
    
    def _load_with_pil_force(self, file_path: str) -> Optional[Image.Image]:
        """Force load with PIL, ignoring errors"""
        try:
            with open(file_path, 'rb') as f:
                data = f.read()
            
            # Try to create image from raw data
            image = Image.open(io.BytesIO(data))
            return image
        except Exception:
            return None
    
    def _load_with_opencv_force(self, file_path: str) -> Optional[Image.Image]:
        """Force load with OpenCV, handling various formats"""
        try:
            # Try different OpenCV flags
            flags = [cv2.IMREAD_COLOR, cv2.IMREAD_GRAYSCALE, cv2.IMREAD_UNCHANGED]
            
            for flag in flags:
                try:
                    cv_image = cv2.imread(file_path, flag)
                    if cv_image is not None:
                        if len(cv_image.shape) == 3:
                            cv_image = cv2.cvtColor(cv_image, cv2.COLOR_BGR2RGB)
                        return Image.fromarray(cv_image)
                except Exception:
                    continue
        except Exception:
            pass
        return None
    
    def _preprocess_image(self, image: Image.Image) -> Image.Image:
        """Preprocess image for better OCR results"""
        try:
            # Resize if too large or too small
            width, height = image.size
            
            if width > self.max_image_size[0] or height > self.max_image_size[1]:
                image.thumbnail(self.max_image_size, Image.Resampling.LANCZOS)
            
            if width < self.min_image_size[0] or height < self.min_image_size[1]:
                # Upscale small images
                scale_factor = max(
                    self.min_image_size[0] / width,
                    self.min_image_size[1] / height
                )
                new_size = (int(width * scale_factor), int(height * scale_factor))
                image = image.resize(new_size, Image.Resampling.LANCZOS)
            
            # Convert to RGB if necessary
            if image.mode not in ('RGB', 'L'):
                image = image.convert('RGB')
            
            # Enhance contrast and brightness
            image = ImageOps.autocontrast(image)
            
            # Convert to grayscale for better OCR
            if image.mode == 'RGB':
                image = image.convert('L')
            
            return image
            
        except Exception as e:
            # Return original image if preprocessing fails
            return image
    
    def _ocr_with_fallbacks(self, image: Image.Image) -> str:
        """Perform OCR with multiple fallback strategies"""
        ocr_configs = [
            '',  # Default
            '--psm 6',  # Uniform block of text
            '--psm 3',  # Fully automatic page segmentation
            '--psm 1',  # Automatic page segmentation with OSD
            '--psm 4',  # Assume a single column of text
            '--psm 8',  # Treat the image as a single word
            '--psm 13', # Raw line. Treat the image as a single text line
        ]
        
        for config in ocr_configs:
            try:
                if config:
                    text = pytesseract.image_to_string(image, config=config)
                else:
                    text = pytesseract.image_to_string(image)
                
                if text and text.strip():
                    return text.strip()
            except Exception:
                continue
        
        # If all OCR attempts fail, try with different image preprocessing
        try:
            # Convert back to RGB and try again
            if image.mode == 'L':
                rgb_image = image.convert('RGB')
                text = pytesseract.image_to_string(rgb_image)
                if text and text.strip():
                    return text.strip()
        except Exception:
            pass
        
        return "No text detected in image"
    
    def get_image_info(self, file_path: str) -> dict:
        """Get information about the image file"""
        try:
            with Image.open(file_path) as img:
                return {
                    'format': img.format,
                    'mode': img.mode,
                    'size': img.size,
                    'has_transparency': img.mode in ('RGBA', 'LA') or 'transparency' in img.info
                }
        except Exception as e:
            return {'error': str(e)}

# Example usage
if __name__ == "__main__":
    processor = EnhancedImageProcessor()
    
    # Test with a problematic image
    test_file = "test_image.jpg"
    if os.path.exists(test_file):
        text, success = processor.process_image_robust(test_file)
        print(f"Success: {success}")
        print(f"Text: {text}")
    else:
        print("Test image not found")
