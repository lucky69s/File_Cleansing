# Image Cleaning Solution - Complete Guide

## Overview

The Image Cleaning Solution provides comprehensive image processing capabilities to remove logos and personal information from images, outputting clean images suitable for secure document sharing.

## Features

### ✅ Logo Detection and Removal
- **Template Matching**: Detects logos using pre-defined templates
- **Feature Matching**: Uses SIFT/ORB features for robust detection
- **Multiple Removal Methods**:
  - Black masking
  - White masking  
  - Blur effect
  - Smart inpainting

### ✅ Personal Information (PII) Detection and Removal
- **Text Extraction**: Uses OCR to extract text from images
- **PII Detection**: Identifies names, emails, phone numbers, SSNs, addresses
- **Smart Masking**: Replaces PII with black boxes, white boxes, or blur

### ✅ Visual Comparison Tools
- **Side-by-side comparisons** of original vs cleaned images
- **Processing summaries** with detailed statistics
- **Multiple output formats** for different use cases

## Quick Start

### Basic Usage

```python
from image_cleaner import ImageCleaner

# Initialize the cleaner
cleaner = ImageCleaner()

# Clean an image (removes logos and PII)
result = cleaner.clean_image(
    input_path="document_with_logos.jpg",
    output_path="cleaned_document.jpg",
    enable_logo_removal=True,
    enable_pii_removal=True,
    logo_removal_method='black_mask',
    pii_masking_method='black_box'
)

if result['success']:
    print(f"Successfully cleaned image: {result['message']}")
    print(f"Logos removed: {len(result['logo_detections'])}")
    print(f"PII elements removed: {len(result['pii_detections'])}")
```

### Logo Removal Only

```python
# Remove only logos (faster, no OCR dependency)
result = cleaner.clean_image(
    input_path="document_with_logos.jpg",
    output_path="logos_removed.jpg",
    enable_logo_removal=True,
    enable_pii_removal=False,
    logo_removal_method='black_mask'
)
```

### Different Removal Methods

```python
# Black masking (default)
cleaner.clean_image(input_path, output_path, logo_removal_method='black_mask')

# White masking
cleaner.clean_image(input_path, output_path, logo_removal_method='white_mask')

# Blur effect
cleaner.clean_image(input_path, output_path, logo_removal_method='blur')

# Smart inpainting (best quality)
cleaner.clean_image(input_path, output_path, logo_removal_method='inpaint')
```

## Installation Requirements

### Core Dependencies
```bash
pip install opencv-python numpy pillow pytesseract
```

### OCR Setup (for PII detection)
```bash
# macOS
brew install tesseract

# Ubuntu/Debian
sudo apt-get install tesseract-ocr

# Windows
# Download from: https://github.com/UB-Mannheim/tesseract/wiki
```

## Usage Examples

### 1. Simple Logo Removal Demo
```bash
python simple_image_cleaner.py
```

This script demonstrates:
- Logo detection and removal
- Multiple removal methods
- Visual comparisons
- No OCR dependencies

### 2. Complete Image Cleaning Demo
```bash
python image_cleaning_demo.py
```

This script demonstrates:
- Logo removal
- PII detection and removal
- Multiple processing methods
- Comprehensive comparisons

### 3. Logo Removal Example
```bash
python logo_removal_example.py
```

This script demonstrates:
- Creating sample documents with logos
- Template-based logo detection
- Advanced removal techniques

## Output Files Generated

### From Simple Demo
- `sample_document_with_logos.jpg` - Original document
- `cleaned_simple.jpg` - Black masked logos
- `cleaned_white_mask.jpg` - White masked logos  
- `cleaned_blur.jpg` - Blurred logos
- `cleaned_inpaint.jpg` - Smart inpainting
- `comparison_*.jpg` - Side-by-side comparisons

### From Enhanced Demo
- `enhanced_sample_with_logos.jpg` - Complex document
- `enhanced_cleaned_*.jpg` - Various cleaning methods
- `enhanced_comparison_*.jpg` - Visual comparisons

## API Reference

### ImageCleaner Class

#### `clean_image(input_path, output_path, **options)`
Main method for cleaning images.

**Parameters:**
- `input_path` (str): Path to input image
- `output_path` (str): Path to save cleaned image
- `enable_logo_removal` (bool): Enable logo removal (default: True)
- `enable_pii_removal` (bool): Enable PII removal (default: True)
- `logo_removal_method` (str): Logo removal method (default: 'black_mask')
- `pii_masking_method` (str): PII masking method (default: 'black_box')

**Returns:**
- Dictionary with processing results and statistics

#### `create_comparison_visualization(original_path, cleaned_path, output_path)`
Create side-by-side comparison images.

**Parameters:**
- `original_path` (str): Path to original image
- `cleaned_path` (str): Path to cleaned image  
- `output_path` (str): Path to save comparison

**Returns:**
- Boolean indicating success

## Removal Methods Comparison

| Method | Speed | Quality | Use Case |
|--------|-------|---------|----------|
| Black Mask | Fast | Good | Quick removal, obvious masking |
| White Mask | Fast | Good | Clean appearance, obvious masking |
| Blur | Medium | Good | Subtle removal, less obvious |
| Inpaint | Slow | Best | Professional quality, seamless |

## Troubleshooting

### Common Issues

1. **Tesseract not found**
   ```
   ERROR: tesseract is not installed or it's not in your PATH
   ```
   **Solution**: Install Tesseract OCR (see Installation Requirements)

2. **No logos detected**
   - Ensure logo templates are in `logo_templates/` directory
   - Check template quality and similarity to target logos
   - Adjust detection threshold if needed

3. **Poor OCR results**
   - Ensure image quality is good
   - Try image preprocessing (contrast, noise reduction)
   - Check Tesseract language settings

### Performance Tips

1. **For logo removal only**: Set `enable_pii_removal=False`
2. **For batch processing**: Use `black_mask` method for speed
3. **For quality**: Use `inpaint` method for best results
4. **For large images**: Consider resizing before processing

## Advanced Usage

### Custom Logo Templates

```python
from logo_detector import LogoDetector

detector = LogoDetector()
detector.add_template("path/to/logo.png", "custom_logo")
```

### Batch Processing

```python
import os
from image_cleaner import ImageCleaner

cleaner = ImageCleaner()
input_dir = "input_images/"
output_dir = "cleaned_images/"

for filename in os.listdir(input_dir):
    if filename.lower().endswith(('.jpg', '.png', '.jpeg')):
        input_path = os.path.join(input_dir, filename)
        output_path = os.path.join(output_dir, f"cleaned_{filename}")
        
        result = cleaner.clean_image(input_path, output_path)
        print(f"Processed {filename}: {result['message']}")
```

## Security Considerations

- **Input Validation**: Always validate input file paths
- **Output Security**: Ensure cleaned images are stored securely
- **Template Security**: Protect logo templates from unauthorized access
- **Audit Logging**: Log all processing activities for compliance

## Support

For issues or questions:
1. Check the troubleshooting section
2. Review generated log files
3. Test with sample documents first
4. Verify all dependencies are installed correctly
