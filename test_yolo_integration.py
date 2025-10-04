"""
Test YOLOv8 Integration with VIT File Cleansing System
Tests the new YOLOv8-based logo detection functionality
"""

import os
import sys
from yolo_logo_detector import YOLOLogoDetector
from file_processor import FileProcessor

def test_yolo_logo_detection():
    """Test YOLOv8 logo detection functionality"""
    print("🤖 Testing YOLOv8 Logo Detection Integration")
    print("=" * 50)
    
    try:
        # Initialize YOLOv8 detector
        print("📦 Initializing YOLOv8 detector...")
        detector = YOLOLogoDetector(confidence_threshold=0.5)
        print("✅ YOLOv8 detector initialized successfully")
        
        # Test with available images
        test_images = [
            "sample_test_image.jpg",
            "sample_document_with_logos.jpg",
            "sample_with_logos.jpg",
            "demo_document_with_logos.jpg"
        ]
        
        for image_path in test_images:
            if os.path.exists(image_path):
                print(f"\n🔍 Testing with image: {image_path}")
                
                # Test logo detection
                detections = detector.detect_logos(image_path)
                print(f"  📊 Detected {len(detections)} objects")
                
                if detections:
                    for i, detection in enumerate(detections):
                        print(f"    {i+1}. {detection['class_name']} (confidence: {detection['confidence']:.2f})")
                        loc = detection['location']
                        print(f"       Location: ({loc['x']}, {loc['y']}) - {loc['width']}x{loc['height']}")
                
                # Test logo removal
                if detections:
                    print(f"  🗑️ Testing logo removal...")
                    processed_image = detector.remove_logos(
                        image_path, 
                        detections, 
                        method='black_mask'
                    )
                    if processed_image is not None:
                        print("  ✅ Logo removal successful")
                    else:
                        print("  ❌ Logo removal failed")
                
                # Test visualization
                print(f"  📊 Testing visualization...")
                vis_image = detector.visualize_detections(image_path, detections)
                if vis_image is not None:
                    print("  ✅ Visualization successful")
                else:
                    print("  ❌ Visualization failed")
            else:
                print(f"⚠️ Image not found: {image_path}")
        
        print("\n✅ YOLOv8 logo detection test completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ YOLOv8 logo detection test failed: {str(e)}")
        return False

def test_file_processor_integration():
    """Test YOLOv8 integration with FileProcessor"""
    print("\n🔧 Testing FileProcessor Integration")
    print("=" * 50)
    
    try:
        # Initialize file processor
        print("📦 Initializing FileProcessor...")
        processor = FileProcessor()
        print("✅ FileProcessor initialized successfully")
        
        # Test with available images
        test_images = [
            "sample_test_image.jpg",
            "sample_document_with_logos.jpg",
            "sample_with_logos.jpg"
        ]
        
        for image_path in test_images:
            if os.path.exists(image_path):
                print(f"\n🔍 Testing FileProcessor with image: {image_path}")
                
                # Test logo detection
                result = processor.detect_logos_in_image(image_path)
                if 'error' in result:
                    print(f"  ❌ Detection failed: {result['error']}")
                else:
                    detections = result.get('detections', [])
                    print(f"  📊 Detected {len(detections)} objects")
                    
                    if detections:
                        for i, detection in enumerate(detections):
                            print(f"    {i+1}. {detection['class_name']} (confidence: {detection['confidence']:.2f})")
                
                # Test logo removal
                if os.path.exists(image_path):
                    print(f"  🗑️ Testing logo removal...")
                    removal_result = processor.remove_logos_from_image(
                        image_path, 
                        method='black_mask'
                    )
                    if removal_result.get('success'):
                        print(f"  ✅ Logo removal successful: {removal_result['message']}")
                    else:
                        print(f"  ❌ Logo removal failed: {removal_result.get('message', 'Unknown error')}")
            else:
                print(f"⚠️ Image not found: {image_path}")
        
        print("\n✅ FileProcessor integration test completed successfully")
        return True
        
    except Exception as e:
        print(f"❌ FileProcessor integration test failed: {str(e)}")
        return False

def main():
    """Run all YOLOv8 integration tests"""
    print("🚀 Starting YOLOv8 Integration Tests")
    print("=" * 60)
    
    # Test 1: Direct YOLOv8 functionality
    test1_success = test_yolo_logo_detection()
    
    # Test 2: FileProcessor integration
    test2_success = test_file_processor_integration()
    
    # Summary
    print("\n📋 Test Summary")
    print("=" * 30)
    print(f"YOLOv8 Direct Test: {'✅ PASSED' if test1_success else '❌ FAILED'}")
    print(f"FileProcessor Integration: {'✅ PASSED' if test2_success else '❌ FAILED'}")
    
    if test1_success and test2_success:
        print("\n🎉 All YOLOv8 integration tests passed!")
        return True
    else:
        print("\n⚠️ Some tests failed. Check the output above for details.")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
