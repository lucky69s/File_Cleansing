"""
Test script for enhanced image processing
"""

import os
from enhanced_image_processor import EnhancedImageProcessor

def test_image_processing():
    """Test the enhanced image processor"""
    processor = EnhancedImageProcessor()
    
    # Test with a sample image (if available)
    test_files = [
        "test_image.jpg",
        "test_image.png", 
        "sample_image.jpeg"
    ]
    
    for test_file in test_files:
        if os.path.exists(test_file):
            print(f"\n🔍 Testing: {test_file}")
            
            # Get image info
            info = processor.get_image_info(test_file)
            print(f"Image info: {info}")
            
            # Process image
            text, success = processor.process_image_robust(test_file)
            
            print(f"Success: {success}")
            print(f"Extracted text: {text[:200]}...")
            
            if success and text.strip():
                print("✅ OCR successful!")
            else:
                print("❌ OCR failed or no text detected")
        else:
            print(f"⚠️ Test file not found: {test_file}")
    
    print("\n🎯 Enhanced image processing test completed!")

if __name__ == "__main__":
    test_image_processing()
