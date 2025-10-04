# Logo Detection with OpenCV

This guide explains how to use the logo detection functionality integrated into the VIT File Cleansing System.

## Overview

The logo detection system uses OpenCV to identify logos in images through two main approaches:

1. **Template Matching**: Fast and accurate for exact logo matches
2. **Feature-based Matching**: Robust detection for rotated, scaled, or partially obscured logos
3. **Combined Method**: Uses both approaches for maximum detection accuracy

## Features

- **Multiple Detection Methods**: Template matching, feature-based matching, and combined approach
- **Template Management**: Easy addition and management of logo templates
- **Visualization**: Generate images with detected logos highlighted
- **Integration**: Seamlessly integrated with the existing file processing system
- **Non-maximum Suppression**: Removes overlapping detections
- **Confidence Scoring**: Provides confidence scores for each detection

## Installation

The logo detection functionality is already integrated into the system. Required dependencies are included in `requirements.txt`:

```
opencv-python==4.8.1.78
numpy>=1.24.0
```

## Quick Start

### 1. Basic Logo Detection

```python
from file_processor import FileProcessor

# Initialize the processor
processor = FileProcessor()

# Detect logos in an image
result = processor.detect_logos_in_image('image.jpg', method='combined')

if 'error' not in result:
    print(f"Found {result['summary']['total_detections']} logo detections")
    for detection in result['detections']:
        print(f"Logo: {detection['template_name']} (confidence: {detection['confidence']:.3f})")
```

### 2. Process Files with Logo Detection

```python
# Process any file with automatic logo detection for images
result = processor.process_file_with_logo_detection('document.pdf')

print(f"Text content: {result['text_content']}")
if result['logo_detection']:
    print(f"Logo detection: {result['logo_detection']['summary']}")
```

### 3. Add Logo Templates

```python
# Add a new logo template
result = processor.add_logo_template('company_logo.png', 'company_logo')
print(result['message'])
```

### 4. Create Visualizations

```python
# Create visualization of detected logos
result = processor.visualize_logo_detections('image.jpg', 'output_with_logos.png')
print(result['message'])
```

## Detection Methods

### Template Matching (`method='template'`)

- **Best for**: Exact logo matches, high-quality templates
- **Speed**: Fast
- **Parameters**: `threshold` (0.0 to 1.0, default: 0.8)
- **Use case**: When you have high-quality logo templates and expect exact matches

```python
result = processor.detect_logos_in_image('image.jpg', method='template', threshold=0.8)
```

### Feature-based Matching (`method='feature'`)

- **Best for**: Rotated, scaled, or partially obscured logos
- **Speed**: Slower than template matching
- **Parameters**: `min_matches` (minimum feature matches, default: 10)
- **Use case**: When logos might be rotated, scaled, or partially visible

```python
result = processor.detect_logos_in_image('image.jpg', method='feature', min_matches=10)
```

### Combined Method (`method='combined'`)

- **Best for**: Maximum detection accuracy
- **Speed**: Slower (uses both methods)
- **Parameters**: Both `threshold` and `min_matches`
- **Use case**: When you want the best possible detection results

```python
result = processor.detect_logos_in_image('image.jpg', method='combined', threshold=0.8, min_matches=10)
```

## Template Management

### Adding Templates

Logo templates should be placed in the `logo_templates` directory or added programmatically:

```python
# Add template programmatically
result = processor.add_logo_template('path/to/logo.png', 'logo_name')

# Or place files directly in logo_templates/ directory
# Supported formats: .png, .jpg, .jpeg, .bmp, .tiff
```

### Template Requirements

- **Format**: PNG, JPG, JPEG, BMP, or TIFF
- **Quality**: High-quality, clear logo images work best
- **Size**: Templates should be reasonably sized (not too small or too large)
- **Background**: Transparent or solid color backgrounds work best

## API Reference

### FileProcessor Methods

#### `detect_logos_in_image(file_path, method='combined', threshold=0.8, min_matches=10)`

Detect logos in an image file.

**Parameters:**
- `file_path` (str): Path to the image file
- `method` (str): Detection method ('template', 'feature', 'combined')
- `threshold` (float): Template matching threshold (0.0 to 1.0)
- `min_matches` (int): Minimum feature matches for feature-based detection

**Returns:**
```python
{
    'success': True,
    'file_path': 'image.jpg',
    'detection_method': 'combined',
    'summary': {
        'total_detections': 2,
        'unique_logos': 1,
        'average_confidence': 0.85,
        'detection_methods': ['template_matching', 'feature_matching']
    },
    'detections': [
        {
            'template_name': 'company_logo',
            'confidence': 0.92,
            'location': {'x': 100, 'y': 50, 'width': 200, 'height': 100},
            'method': 'combined'
        }
    ]
}
```

#### `process_file_with_logo_detection(file_path, include_logo_detection=True)`

Process a file with optional logo detection for images.

**Parameters:**
- `file_path` (str): Path to the file to process
- `include_logo_detection` (bool): Whether to perform logo detection on images

**Returns:**
```python
{
    'file_info': {...},
    'text_content': '...',
    'logo_detection': {...}  # Only for image files
}
```

#### `add_logo_template(template_path, template_name)`

Add a new logo template for detection.

**Parameters:**
- `template_path` (str): Path to the template image
- `template_name` (str): Name to identify the template

**Returns:**
```python
{
    'success': True,
    'message': 'Template company_logo added successfully'
}
```

#### `visualize_logo_detections(file_path, output_path=None)`

Create visualization of logo detections.

**Parameters:**
- `file_path` (str): Path to the image file
- `output_path` (str, optional): Path to save the visualization

**Returns:**
```python
{
    'success': True,
    'message': 'Visualization created with 2 detections',
    'detections': 2,
    'output_path': 'output_with_logos.png'
}
```

## Advanced Usage

### Custom Detection Parameters

```python
# High precision template matching
result = processor.detect_logos_in_image('image.jpg', method='template', threshold=0.9)

# Robust feature matching
result = processor.detect_logos_in_image('image.jpg', method='feature', min_matches=15)

# Balanced combined approach
result = processor.detect_logos_in_image('image.jpg', method='combined', threshold=0.7, min_matches=8)
```

### Batch Processing

```python
import os

# Process multiple images
image_dir = 'images/'
results = []

for filename in os.listdir(image_dir):
    if filename.lower().endswith(('.png', '.jpg', '.jpeg')):
        file_path = os.path.join(image_dir, filename)
        result = processor.detect_logos_in_image(file_path)
        results.append((filename, result))

# Analyze results
for filename, result in results:
    if 'error' not in result:
        print(f"{filename}: {result['summary']['total_detections']} logos detected")
```

### Error Handling

```python
result = processor.detect_logos_in_image('image.jpg')

if 'error' in result:
    print(f"Detection failed: {result['error']}")
else:
    # Process successful detection
    summary = result['summary']
    print(f"Detection successful: {summary['total_detections']} logos found")
```

## Performance Tips

1. **Template Quality**: Use high-quality, clear logo templates
2. **Image Preprocessing**: Consider preprocessing images for better detection
3. **Method Selection**: Use template matching for speed, feature matching for robustness
4. **Threshold Tuning**: Adjust thresholds based on your specific use case
5. **Batch Processing**: Process multiple images in batches for efficiency

## Troubleshooting

### Common Issues

1. **No templates found**: Add logo templates to the `logo_templates` directory
2. **Low detection accuracy**: Try adjusting thresholds or using different templates
3. **Slow performance**: Use template matching for faster results
4. **Memory issues**: Process images in smaller batches

### Debug Mode

```python
import logging
logging.basicConfig(level=logging.INFO)

# Enable debug logging for logo detection
processor = FileProcessor()
result = processor.detect_logos_in_image('image.jpg')
```

## Examples

See `test_logo_detection.py` for comprehensive examples and testing functionality.

## Integration with VIT System

The logo detection functionality is fully integrated with the VIT File Cleansing System:

- Automatic logo detection for image files during processing
- Integration with existing file validation and processing pipeline
- Support for all image formats supported by the system
- Consistent error handling and logging

This makes logo detection a seamless part of the document analysis workflow.
