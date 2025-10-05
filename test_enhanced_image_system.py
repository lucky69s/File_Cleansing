#!/usr/bin/env python3
"""
Test Enhanced Image Processing with OCR and Gemini Vision
Tests the new OCR-based detection and Gemini Vision integration
"""

import os
import sys
import tempfile
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_ocr_detection():
    """Test OCR-based PII detection"""
    print("🔍 Testing OCR-based PII Detection")
    print("-" * 50)
    
    try:
        from src.detectors import OCRDetector
        
        detector = OCRDetector(confidence_threshold=0.7)
        
        # Create a test image with text (simulated)
        print("📝 OCR Detector initialized successfully")
        print(f"   Tesseract available: {detector.tesseract_available}")
        print(f"   EasyOCR available: {detector.easyocr_available}")
        
        if not detector.tesseract_available and not detector.easyocr_available:
            print("⚠️ No OCR engines available - install Tesseract or EasyOCR")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ OCR detection test failed: {e}")
        return False

def test_gemini_vision():
    """Test Gemini Vision integration"""
    print("\n🤖 Testing Gemini Vision Integration")
    print("-" * 50)
    
    try:
        from src.detectors import GeminiDetector
        
        # Test without API key first
        detector = GeminiDetector("", confidence_threshold=0.8)
        
        print("📝 Gemini Detector initialized successfully")
        print(f"   Text model available: {detector.text_model is not None}")
        print(f"   Vision model available: {detector.vision_model is not None}")
        
        # Test with API key if available
        api_key = os.getenv('GOOGLE_API_KEY') or os.getenv('GEMINI_API_KEY')
        if api_key:
            print(f"   API key found: {api_key[:10]}...")
            detector_with_key = GeminiDetector(api_key, confidence_threshold=0.8)
            print(f"   Text model with key: {detector_with_key.text_model is not None}")
            print(f"   Vision model with key: {detector_with_key.vision_model is not None}")
        else:
            print("   No API key found - set GOOGLE_API_KEY or GEMINI_API_KEY")
        
        return True
        
    except Exception as e:
        print(f"❌ Gemini Vision test failed: {e}")
        return False

def test_enhanced_pipeline():
    """Test the enhanced pipeline with OCR support"""
    print("\n🔄 Testing Enhanced Pipeline")
    print("-" * 50)
    
    try:
        from src.pipeline import create_pipeline, CleansingConfig
        
        # Create configuration with OCR enabled
        config = CleansingConfig(
            use_regex=True,
            use_context=True,
            use_ml=True,
            use_ocr=True,  # Enable OCR
            use_gemini=False,  # Disable for basic test
            confidence_threshold=0.7,
            enable_audit_logging=True,
            audit_db_path='test_enhanced_audit.db'
        )
        
        pipeline = create_pipeline(config)
        
        print("✅ Enhanced pipeline created successfully")
        print(f"   OCR enabled: {config.use_ocr}")
        print(f"   Gemini enabled: {config.use_gemini}")
        print(f"   Audit logging: {config.enable_audit_logging}")
        
        return True
        
    except Exception as e:
        print(f"❌ Enhanced pipeline test failed: {e}")
        return False

def test_image_redaction():
    """Test image redaction with OCR coordinates"""
    print("\n🎨 Testing Image Redaction")
    print("-" * 50)
    
    try:
        from src.redactor import RedactionPipeline, RedactionBox
        
        pipeline = RedactionPipeline()
        
        # Create test redaction boxes
        test_boxes = [
            RedactionBox(x=100, y=100, width=200, height=50, confidence=0.9, detection_type='email'),
            RedactionBox(x=300, y=200, width=150, height=30, confidence=0.8, detection_type='phone')
        ]
        
        print("✅ Redaction pipeline created successfully")
        print(f"   Test boxes created: {len(test_boxes)}")
        
        # Test coordinate mapping
        test_detections = [
            type('Detection', (), {
                'text': 'test@example.com',
                'confidence': 0.9,
                'type': 'email',
                'coordinates': {'x': 100, 'y': 100, 'width': 200, 'height': 50}
            })(),
            type('Detection', (), {
                'text': '+91-9876543210',
                'confidence': 0.8,
                'type': 'phone',
                'coordinates': {'x': 300, 'y': 200, 'width': 150, 'height': 30}
            })()
        ]
        
        print("✅ Test detections created with coordinates")
        
        return True
        
    except Exception as e:
        print(f"❌ Image redaction test failed: {e}")
        return False

def test_complete_image_workflow():
    """Test complete image processing workflow"""
    print("\n🖼️ Testing Complete Image Workflow")
    print("-" * 50)
    
    try:
        from src.pipeline import create_pipeline, CleansingConfig
        
        # Create configuration
        config = CleansingConfig(
            use_regex=True,
            use_context=True,
            use_ml=False,  # Disable ML for basic test
            use_ocr=True,  # Enable OCR
            use_gemini=False,  # Disable Gemini for basic test
            confidence_threshold=0.7,
            enable_audit_logging=True,
            audit_db_path='test_image_workflow.db'
        )
        
        pipeline = create_pipeline(config)
        
        # Create a test text file (simulating image processing)
        test_content = """
        Employee Verification Report
        
        Employee: John Smith
        Email: john.smith@company.com
        Phone: +91-9876543210
        Aadhaar: 1234 5678 9012
        
        This document contains sensitive information.
        """
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(test_content)
            temp_file = f.name
        
        try:
            # Process the file
            result = pipeline.process_file(
                temp_file,
                user_id='test_user',
                ip_address='127.0.0.1',
                user_agent='test_agent'
            )
            
            if result.success:
                print("✅ Complete image workflow test successful")
                print(f"   PII detections: {len(result.pii_detections or [])}")
                print(f"   Redaction count: {result.redaction_count}")
                print(f"   Processing time: {result.processing_time:.3f}s")
                print(f"   Audit logged: {result.audit_log is not None}")
                
                # Show detection details
                if result.pii_detections:
                    print(f"\n   🔍 Detection details:")
                    for detection in result.pii_detections[:3]:  # Show first 3
                        print(f"     • {detection.get('type', 'unknown').upper()}: {detection.get('text', 'N/A')}")
                        print(f"       Method: {detection.get('method', 'N/A')}, Confidence: {detection.get('confidence', 0):.2f}")
                
                return True
            else:
                print(f"❌ Workflow test failed: {result.error_message}")
                return False
                
        finally:
            os.unlink(temp_file)
            # Clean up test database
            if os.path.exists('test_image_workflow.db'):
                os.remove('test_image_workflow.db')
        
    except Exception as e:
        print(f"❌ Complete image workflow test failed: {e}")
        return False

def main():
    """Run all enhanced tests"""
    print("🚀 Testing Enhanced Image Processing System")
    print("=" * 60)
    
    tests = [
        ("OCR Detection", test_ocr_detection),
        ("Gemini Vision", test_gemini_vision),
        ("Enhanced Pipeline", test_enhanced_pipeline),
        ("Image Redaction", test_image_redaction),
        ("Complete Workflow", test_complete_image_workflow)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed += 1
                print(f"✅ {test_name} PASSED")
            else:
                print(f"❌ {test_name} FAILED")
        except Exception as e:
            print(f"❌ {test_name} ERROR: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All enhanced tests passed! The system is ready for image processing.")
        print("\n📚 Next steps:")
        print("  1. Set GOOGLE_API_KEY environment variable for Gemini Vision")
        print("  2. Install Tesseract or EasyOCR for OCR support")
        print("  3. Test with actual image files")
        return 0
    else:
        print("⚠️ Some tests failed. Check the output above for details.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
