#!/usr/bin/env python3
"""
Logo Detection Algorithm Demonstration - Step-by-step visualization
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
from src.core.logo_detector import ContourBasedLogoDetector
import os

def create_demo_image():
    """Create a demo image with various shapes that could be logos"""
    # Create a white background
    img = np.ones((600, 800, 3), dtype=np.uint8) * 255
    
    # Add some text
    cv2.putText(img, "Company Logo", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    cv2.putText(img, "Document Title", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
    
    # Add some geometric shapes that could be logos
    # Rectangle logo
    cv2.rectangle(img, (100, 200), (200, 280), (0, 0, 255), -1)
    cv2.putText(img, "LOGO", (120, 250), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
    
    # Circle logo
    cv2.circle(img, (350, 240), 40, (0, 255, 0), -1)
    cv2.putText(img, "C", (340, 250), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    # Square logo
    cv2.rectangle(img, (500, 200), (580, 280), (255, 0, 0), -1)
    cv2.putText(img, "S", (550, 250), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    # Add some noise/text to make it more realistic
    cv2.putText(img, "This is a sample document with various logos", (50, 350), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
    cv2.putText(img, "The logos should be detected by the algorithm", (50, 380), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 1)
    
    # Add some smaller shapes that should be filtered out
    cv2.rectangle(img, (50, 450), (80, 470), (128, 128, 128), -1)  # Too small
    cv2.rectangle(img, (100, 450), (300, 460), (128, 128, 128), -1)  # Wrong aspect ratio
    
    return img

def demonstrate_algorithm_steps(image):
    """Demonstrate each step of the logo detection algorithm"""
    
    # Step 1: Convert to RGB and apply 2x zoom
    print("Step 1: Converting to RGB and applying 2x zoom...")
    rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    height, width = rgb_image.shape[:2]
    
    # Apply 2x zoom
    zoom_factor = 2.0
    new_width = int(width * zoom_factor)
    new_height = int(height * zoom_factor)
    rgb_zoomed = cv2.resize(rgb_image, (new_width, new_height), interpolation=cv2.INTER_CUBIC)
    
    # Step 2: Grayscale conversion
    print("Step 2: Converting to grayscale...")
    gray_image = cv2.cvtColor(rgb_zoomed, cv2.COLOR_RGB2GRAY)
    
    # Step 3: Canny edge detection
    print("Step 3: Applying Canny edge detection (thresholds: 50, 150)...")
    edges = cv2.Canny(gray_image, 50, 150)
    
    # Step 4: Contour extraction
    print("Step 4: Extracting contours...")
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Step 5: Filter contours
    print("Step 5: Filtering contours by area, aspect ratio, and color uniqueness...")
    
    # Algorithm parameters
    area_min = 1000
    area_max = 100000
    aspect_ratio_min = 0.5
    aspect_ratio_max = 3.0
    max_unique_colors = 50
    
    detections = []
    
    for i, contour in enumerate(contours):
        # Calculate contour area
        area = cv2.contourArea(contour)
        
        # Filter by area
        if not (area_min <= area <= area_max):
            continue
        
        # Get bounding rectangle
        x, y, w, h = cv2.boundingRect(contour)
        
        # Calculate aspect ratio
        aspect_ratio = w / h if h > 0 else 0
        
        # Filter by aspect ratio
        if not (aspect_ratio_min <= aspect_ratio <= aspect_ratio_max):
            continue
        
        # Extract region for color analysis
        region = rgb_zoomed[y:y+h, x:x+w]
        
        # Calculate color uniqueness
        if region.size > 0:
            pixels = region.reshape(-1, 3)
            unique_pixels = np.unique(pixels, axis=0)
            unique_colors = len(unique_pixels)
        else:
            unique_colors = 0
        
        # Filter by color uniqueness
        if unique_colors > max_unique_colors:
            continue
        
        # Scale coordinates back to original image size
        scale_factor = 1.0 / zoom_factor
        x_orig = int(x * scale_factor)
        y_orig = int(y * scale_factor)
        w_orig = int(w * scale_factor)
        h_orig = int(h * scale_factor)
        
        detections.append({
            'bbox': (x_orig, y_orig, x_orig + w_orig, y_orig + h_orig),
            'area': int(area / (zoom_factor ** 2)),
            'aspect_ratio': aspect_ratio,
            'unique_colors': unique_colors,
            'confidence': 0.8  # Simplified confidence calculation
        })
        
        print(f"  Detection {len(detections)}: area={area:.0f}, aspect_ratio={aspect_ratio:.2f}, colors={unique_colors}")
    
    print(f"Total detections after filtering: {len(detections)}")
    
    # Step 6: Create visualization
    print("Step 6: Creating visualization with redaction...")
    result_image = image.copy()
    
    for i, detection in enumerate(detections):
        x1, y1, x2, y2 = detection['bbox']
        
        # Draw black rectangle (redaction)
        cv2.rectangle(result_image, (x1, y1), (x2, y2), (0, 0, 0), -1)
        
        # Add label
        label = f"LOGO_{i+1}"
        label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)[0]
        
        # Position label in center
        label_x = x1 + (x2 - x1 - label_size[0]) // 2
        label_y = y1 + (y2 - y1 + label_size[1]) // 2
        
        cv2.putText(result_image, label, (label_x, label_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
    
    return {
        'original': image,
        'rgb_zoomed': rgb_zoomed,
        'grayscale': gray_image,
        'edges': edges,
        'result': result_image,
        'detections': detections
    }

def save_demonstration_images(results, output_dir="demo_output"):
    """Save all demonstration images"""
    os.makedirs(output_dir, exist_ok=True)
    
    # Save original image
    cv2.imwrite(os.path.join(output_dir, "1_original.jpg"), results['original'])
    
    # Save RGB zoomed image
    cv2.imwrite(os.path.join(output_dir, "2_rgb_zoomed.jpg"), 
               cv2.cvtColor(results['rgb_zoomed'], cv2.COLOR_RGB2BGR))
    
    # Save grayscale image
    cv2.imwrite(os.path.join(output_dir, "3_grayscale.jpg"), results['grayscale'])
    
    # Save edge detection
    cv2.imwrite(os.path.join(output_dir, "4_edges.jpg"), results['edges'])
    
    # Save final result
    cv2.imwrite(os.path.join(output_dir, "5_redacted_result.jpg"), results['result'])
    
    print(f"Demonstration images saved to: {output_dir}")

def main():
    """Main demonstration function"""
    print("=== Logo Detection Algorithm Demonstration ===\n")
    
    # Create demo image
    print("Creating demo image with various shapes...")
    demo_image = create_demo_image()
    
    # Run algorithm demonstration
    print("\nRunning logo detection algorithm...")
    results = demonstrate_algorithm_steps(demo_image)
    
    # Save results
    print("\nSaving demonstration images...")
    save_demonstration_images(results)
    
    # Print summary
    print(f"\n=== Summary ===")
    print(f"Total logos detected: {len(results['detections'])}")
    
    for i, detection in enumerate(results['detections']):
        print(f"Logo {i+1}: bbox={detection['bbox']}, area={detection['area']}, "
              f"aspect_ratio={detection['aspect_ratio']:.2f}, colors={detection['unique_colors']}")
    
    print(f"\nAlgorithm successfully completed!")
    print(f"Check the 'demo_output' directory for step-by-step visualization images.")

if __name__ == "__main__":
    main()
