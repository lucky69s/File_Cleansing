"""
Test Enhanced Logo Detection
Test the improved company logo detection system
"""

import os
import sys
import cv2
import numpy as np
from datetime import datetime

# Import enhanced logo detector
try:
    from enhanced_logo_detector import EnhancedLogoDetector
    print("✅ Enhanced Logo Detector imported successfully")
except Exception as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)

def create_test_image_with_logos():
    """Create a test image with company logos"""
    print("\n🖼️ Creating test image with company logos...")
    
    # Create a 800x600 image
    image = np.ones((600, 800, 3), dtype=np.uint8) * 255
    
    # Add company logos and text
    cv2.putText(image, "ACME CORPORATION", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)
    cv2.putText(image, "TECH SOLUTIONS INC", (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 2)
    cv2.putText(image, "GLOBAL ENTERPRISE", (50, 300), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 2)
    
    # Add some logo-like shapes
    cv2.rectangle(image, (400, 50), (500, 150), (0, 0, 255), -1)  # Red rectangle logo
    cv2.circle(image, (600, 100), 50, (0, 255, 0), -1)  # Green circle logo
    cv2.rectangle(image, (300, 200), (400, 300), (255, 0, 0), -1)  # Blue rectangle logo
    
    # Add some text that looks like company names
    cv2.putText(image, "INNOVATE TECH", (400, 400), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    cv2.putText(image, "DATA SYSTEMS LLC", (400, 450), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    
    # Save test image
    test_image_path = 'test_company_logos.jpg'
    cv2.imwrite(test_image_path, image)
    print(f"✅ Test image created: {test_image_path}")
    
    return test_image_path

def test_enhanced_logo_detection():
    """Test the enhanced logo detection system"""
    print("\n🔍 Testing Enhanced Logo Detection...")
    
    try:
        # Initialize enhanced logo detector
        logo_detector = EnhancedLogoDetector(confidence_threshold=0.2)
        
        # Create test image
        test_image_path = create_test_image_with_logos()
        
        # Detect company logos
        print("  Detecting company logos...")
        detections = logo_detector.detect_company_logos(test_image_path)
        
        print(f"  Found {len(detections)} logo detections")
        
        # Display results
        for i, detection in enumerate(detections):
            print(f"    Detection {i+1}:")
            print(f"      - Type: {detection.get('type', 'unknown')}")
            print(f"      - Class: {detection.get('class_name', 'unknown')}")
            print(f"      - Method: {detection.get('method', 'unknown')}")
            print(f"      - Confidence: {detection['confidence']:.3f}")
            print(f"      - Location: ({detection['location']['x']}, {detection['location']['y']})")
            print(f"      - Size: {detection['location']['width']} x {detection['location']['height']}")
            if 'text' in detection:
                print(f"      - Text: {detection['text']}")
        
        # Create visualization
        if detections:
            print("  Creating visualization...")
            visualization = logo_detector.visualize_detections(
                test_image_path, 
                detections, 
                'logo_detection_visualization.jpg'
            )
            if visualization is not None:
                print("  ✅ Visualization created: logo_detection_visualization.jpg")
        
        # Get summary
        summary = logo_detector.get_detection_summary(detections)
        print(f"\n  📊 Detection Summary:")
        print(f"    - Total detections: {summary['total_detections']}")
        print(f"    - Unique classes: {summary['unique_classes']}")
        print(f"    - Average confidence: {summary['average_confidence']:.3f}")
        print(f"    - Detection methods: {summary['detection_methods']}")
        
        # Clean up test image
        if os.path.exists(test_image_path):
            os.remove(test_image_path)
        
        return len(detections) > 0
        
    except Exception as e:
        print(f"❌ Enhanced logo detection test failed: {e}")
        return False

def test_with_real_image():
    """Test with a real image if available"""
    print("\n🖼️ Testing with Real Image...")
    
    # Look for existing test images
    test_images = [
        'sample_document_with_logos.jpg',
        'sample_with_logos.jpg',
        'demo_document_with_logos.jpg'
    ]
    
    for image_path in test_images:
        if os.path.exists(image_path):
            print(f"  Testing with {image_path}...")
            
            try:
                logo_detector = EnhancedLogoDetector(confidence_threshold=0.2)
                detections = logo_detector.detect_company_logos(image_path)
                
                print(f"    Found {len(detections)} logo detections")
                
                if detections:
                    for detection in detections:
                        print(f"      - {detection.get('class_name', 'unknown')} ({detection['confidence']:.3f})")
                
                return len(detections) > 0
                
            except Exception as e:
                print(f"    ❌ Failed: {e}")
                continue
    
    print("  No test images found")
    return False

def run_comprehensive_test():
    """Run comprehensive logo detection test"""
    print("🚀 Testing Enhanced Logo Detection System")
    print("=" * 60)
    
    # Test 1: Enhanced logo detection
    test1 = test_enhanced_logo_detection()
    
    # Test 2: Real image testing
    test2 = test_with_real_image()
    
    # Summary
    print("\n📊 LOGO DETECTION TEST SUMMARY")
    print("=" * 60)
    print(f"Enhanced Logo Detection: {'✅ PASS' if test1 else '❌ FAIL'}")
    print(f"Real Image Testing: {'✅ PASS' if test2 else '❌ FAIL'}")
    
    if test1 or test2:
        print("\n✅ Logo detection is working!")
        print("💡 The enhanced system uses multiple detection methods:")
        print("   - YOLOv8 object detection")
        print("   - OCR text analysis")
        print("   - Template matching")
        print("   - Contour analysis")
    else:
        print("\n❌ Logo detection needs improvement")
        print("💡 Consider:")
        print("   - Lowering confidence thresholds")
        print("   - Adding more training data")
        print("   - Using custom logo detection models")
    
    return test1 or test2

if __name__ == "__main__":
    print("🔍 Enhanced Logo Detection Testing")
    print("=" * 60)
    
    try:
        success = run_comprehensive_test()
        if success:
            print("\n✅ Enhanced logo detection testing completed successfully!")
        else:
            print("\n⚠️ Logo detection needs further improvement")
    except Exception as e:
        print(f"\n❌ Testing failed: {e}")
        sys.exit(1)
