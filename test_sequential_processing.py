#!/usr/bin/env python3
"""
Test script to demonstrate sequential YOLOv8 + Text Detection processing
"""

import cv2
import os
from yolo_logo_detector import YOLOLogoDetector
from enhanced_text_detector import EnhancedTextDetector
from pii_detector import PIIDetector

def test_sequential_processing():
    """Test the sequential processing: YOLOv8 -> Text Detection"""
    
    print("🔄 Testing Sequential Processing: YOLOv8 → Text Detection")
    print("=" * 70)
    
    # Initialize components
    try:
        yolo_detector = YOLOLogoDetector(confidence_threshold=0.5)
        text_detector = EnhancedTextDetector()
        pii_detector = PIIDetector()
        print("✅ All detectors initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        return
    
    # Test with available images
    test_images = [
        "sample_document_with_logos.jpg",
        "sample_test_image.jpg", 
        "demo_document_with_logos.jpg",
        "sample_with_logos.jpg"
    ]
    
    test_image = None
    for img_path in test_images:
        if os.path.exists(img_path):
            test_image = img_path
            break
    
    if not test_image:
        print("ℹ️ No test images found. Please add an image to test with.")
        return
    
    print(f"📸 Testing with image: {test_image}")
    
    # Step 1: YOLOv8 Object Detection
    print("\n🔍 Step 1: YOLOv8 Object Detection...")
    logo_detections = yolo_detector.detect_privacy_sensitive_content(test_image)
    
    if logo_detections:
        print(f"✅ YOLOv8 found {len(logo_detections)} objects:")
        for i, detection in enumerate(logo_detections):
            print(f"  {i+1}. {detection['class_name']} (confidence: {detection['confidence']:.2f})")
        
        # Apply YOLOv8 masking
        print("\n🎨 Step 1: Applying YOLOv8 masking...")
        yolo_processed_image = yolo_detector.remove_logos(test_image, logo_detections, method='black_mask')
        
        if yolo_processed_image is not None:
            yolo_output_path = "step1_yolo_output.jpg"
            cv2.imwrite(yolo_output_path, yolo_processed_image)
            print(f"✅ YOLOv8 output saved as: {yolo_output_path}")
            current_image = yolo_output_path
        else:
            print("❌ YOLOv8 processing failed")
            current_image = test_image
    else:
        print("ℹ️ No objects detected by YOLOv8")
        current_image = test_image
    
    # Step 2: Text Detection on YOLOv8 output
    print(f"\n📝 Step 2: Text Detection on YOLOv8 output...")
    text_masked_image, sensitive_text_regions = text_detector.detect_and_mask_sensitive_text(
        current_image, pii_detector, method='black_mask'
    )
    
    if text_masked_image is not None and sensitive_text_regions:
        final_output_path = "step2_final_output.jpg"
        cv2.imwrite(final_output_path, text_masked_image)
        print(f"✅ Final output saved as: {final_output_path}")
        print(f"✅ Found {len(sensitive_text_regions)} sensitive text regions")
        
        for i, region in enumerate(sensitive_text_regions):
            print(f"  {i+1}. '{region['text'][:30]}...' - {len(region.get('pii_detections', []))} PII items")
    else:
        print("ℹ️ No sensitive text detected")
        if text_masked_image is not None:
            final_output_path = "step2_final_output.jpg"
            cv2.imwrite(final_output_path, text_masked_image)
            print(f"✅ Final output saved as: {final_output_path}")
    
    print("\n" + "=" * 70)
    print("🎯 Sequential Processing Test Completed!")
    print("\nProcessing Flow:")
    print("1. Original Image → YOLOv8 → Objects Masked")
    print("2. YOLOv8 Output → Text Detection → Sensitive Text Masked")
    print("3. Final Result: Complete Privacy Protection")
    print("\nKey Benefits:")
    print("✅ YOLOv8 output becomes input for text detection")
    print("✅ Sequential processing ensures no conflicts")
    print("✅ Complete privacy protection in one workflow")
    print("✅ Each step builds on the previous step")

if __name__ == "__main__":
    test_sequential_processing()
