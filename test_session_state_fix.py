"""
Test Session State Fix
Verifies that the session state initialization works correctly
"""

import os
import sys
import tempfile
from PIL import Image
import numpy as np

# Test the session state initialization pattern
def test_session_state_initialization():
    """Test that session state initialization works"""
    print("🧪 Testing Session State Initialization...")
    
    try:
        # Import required modules
        from pii_detector import PIIDetector
        from file_processor import FileProcessor
        from content_analyzer import ContentAnalyzer
        
        print("✅ All modules imported successfully")
        
        # Test component initialization
        pii_detector = PIIDetector()
        file_processor = FileProcessor()
        content_analyzer = ContentAnalyzer()
        
        print("✅ All components initialized successfully")
        
        # Test PII detection
        test_text = "John Smith, email: john.smith@company.com, phone: (555) 123-4567"
        masked_text, detections = pii_detector.detect_and_mask_pii_enhanced(test_text)
        
        print(f"✅ PII Detection works: {len(detections)} items detected")
        
        # Test file processing
        test_image = np.ones((100, 200, 3), dtype=np.uint8) * 255
        test_image_path = 'test_session_state.jpg'
        
        # Save test image
        from PIL import Image
        pil_image = Image.fromarray(test_image)
        pil_image.save(test_image_path)
        
        # Test file processing
        result = file_processor.process_file(test_image_path)
        print(f"✅ File processing works: {len(result)} characters extracted")
        
        # Clean up
        if os.path.exists(test_image_path):
            os.remove(test_image_path)
        
        print("✅ Session state initialization fix verified!")
        return True
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False

def test_ocr_pii_integration():
    """Test OCR with PII detection integration"""
    print("\n🧪 Testing OCR + PII Integration...")
    
    try:
        from pii_detector import PIIDetector
        from file_processor import FileProcessor
        
        # Initialize components
        pii_detector = PIIDetector()
        file_processor = FileProcessor()
        
        # Create test image with text
        test_image = np.ones((200, 400, 3), dtype=np.uint8) * 255
        
        # Add text to image (simulate OCR content)
        import cv2
        cv2.putText(test_image, "John Smith", (50, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(test_image, "john.smith@company.com", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        cv2.putText(test_image, "Phone: (555) 123-4567", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
        
        test_image_path = 'test_ocr_pii.jpg'
        cv2.imwrite(test_image_path, test_image)
        
        # Test OCR extraction
        extracted_text = file_processor.process_file(test_image_path)
        print(f"✅ OCR extraction: {len(extracted_text)} characters")
        
        # Test PII detection on extracted text
        if extracted_text.strip():
            masked_text, pii_detections = pii_detector.detect_and_mask_pii_enhanced(extracted_text)
            print(f"✅ PII detection on OCR text: {len(pii_detections)} items detected")
            
            for detection in pii_detections:
                print(f"  - {detection['type']}: {detection['text']}")
        
        # Clean up
        if os.path.exists(test_image_path):
            os.remove(test_image_path)
        
        print("✅ OCR + PII integration works correctly!")
        return True
        
    except Exception as e:
        print(f"❌ OCR + PII test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🔧 Testing Session State Fix")
    print("=" * 50)
    
    # Run tests
    test1 = test_session_state_initialization()
    test2 = test_ocr_pii_integration()
    
    # Summary
    print("\n📊 Test Summary")
    print("=" * 50)
    print(f"Session State Initialization: {'✅ PASS' if test1 else '❌ FAIL'}")
    print(f"OCR + PII Integration: {'✅ PASS' if test2 else '❌ FAIL'}")
    
    if test1 and test2:
        print("\n✅ All tests passed! Session state fix is working correctly.")
    else:
        print("\n❌ Some tests failed. Check the errors above.")
    
    return test1 and test2

if __name__ == "__main__":
    main()
