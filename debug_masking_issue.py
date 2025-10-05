#!/usr/bin/env python3
"""
Debug Masking Issues - Comprehensive Test
Identifies exactly what's not working with the masking system
"""

import os
import sys
import tempfile
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

def test_text_masking():
    """Test text masking functionality"""
    print("🔤 TEXT MASKING TEST")
    print("=" * 50)
    
    try:
        from core.pii_detector import EnhancedPIIDetector
        from core.redactor import TextRedactor, RedactionRegion
        
        # Test text
        test_text = """
        CONFIDENTIAL DOCUMENT
        
        Client: John Smith
        Email: john.smith@company.com
        Phone: (555) 123-4567
        SSN: 123-45-6789
        Address: 123 Main Street, New York, NY 10001
        Credit Card: 4532-1234-5678-9012
        """
        
        print("📄 Original Text:")
        print("-" * 30)
        print(test_text)
        print("-" * 30)
        
        # Initialize detector
        detector = EnhancedPIIDetector(
            gemini_api_key=os.getenv('GEMINI_API_KEY'),
            enable_verification=True
        )
        
        # Detect PII
        detections = detector.detect_and_verify(test_text)
        print(f"\n🔍 Detected {len(detections)} PII instances:")
        for i, detection in enumerate(detections, 1):
            print(f"  {i}. '{detection.text}' ({detection.pii_type}) - Confidence: {detection.confidence:.2f}")
        
        # Apply masking
        redactor = TextRedactor(mask_style='placeholder')
        redaction_regions = []
        
        for detection in detections:
            start_pos = test_text.find(detection.text)
            if start_pos != -1:
                region = RedactionRegion(
                    bbox=(0, 0, 0, 0),
                    redaction_type=detection.pii_type,
                    confidence=detection.confidence,
                    content=detection.text,
                    method=detection.method
                )
                region.start_pos = start_pos
                region.end_pos = start_pos + len(detection.text)
                redaction_regions.append(region)
        
        redacted_text = redactor.redact(test_text, redaction_regions)
        
        print(f"\n🔒 Masked Text:")
        print("-" * 30)
        print(redacted_text)
        print("-" * 30)
        
        # Verify masking
        sensitive_items = ['john.smith@company.com', '(555) 123-4567', '123-45-6789', '4532-1234-5678-9012']
        masked_count = 0
        
        for item in sensitive_items:
            if item in test_text and item not in redacted_text:
                masked_count += 1
                print(f"✅ '{item}' successfully masked")
            elif item in test_text:
                print(f"❌ '{item}' NOT masked!")
        
        print(f"\n📊 Text Masking Results: {masked_count}/{len(sensitive_items)} items masked")
        return masked_count == len(sensitive_items)
        
    except Exception as e:
        print(f"❌ Text masking test failed: {e}")
        return False

def test_pdf_masking():
    """Test PDF masking functionality"""
    print("\n📄 PDF MASKING TEST")
    print("=" * 50)
    
    try:
        from pdf_three_level_processor import PDFThreeLevelProcessor
        
        # Test with demo PDF
        test_pdf = 'demo_pii_document.pdf'
        if not os.path.exists(test_pdf):
            print(f"❌ Test PDF not found: {test_pdf}")
            return False
        
        print(f"📄 Testing with: {test_pdf}")
        
        # Initialize processor
        processor = PDFThreeLevelProcessor()
        
        # Process PDF
        result = processor.process_pdf_complete(test_pdf)
        
        print(f"📊 Processing result: {result['summary']}")
        
        # Check masked PDF
        masked_pdf_path = result['output_files']['masked_pdf']
        if os.path.exists(masked_pdf_path):
            original_size = os.path.getsize(test_pdf)
            masked_size = os.path.getsize(masked_pdf_path)
            
            print(f"🔒 Masked PDF created: {masked_pdf_path}")
            print(f"📊 Original size: {original_size} bytes")
            print(f"📊 Masked size: {masked_size} bytes")
            print(f"📊 Size difference: {masked_size - original_size} bytes")
            
            # Check if size increased (indicates masking occurred)
            if masked_size > original_size:
                print("✅ PDF masking appears successful (file size increased)")
                return True
            else:
                print("⚠️  PDF masking may not have worked (file size didn't increase)")
                return False
        else:
            print("❌ Masked PDF not created")
            return False
            
    except Exception as e:
        print(f"❌ PDF masking test failed: {e}")
        return False

def test_web_interface():
    """Test web interface functionality"""
    print("\n🌐 WEB INTERFACE TEST")
    print("=" * 50)
    
    try:
        import requests
        
        # Check if web interface is running
        response = requests.get('http://localhost:8501', timeout=5)
        if response.status_code == 200:
            print("✅ Web interface is running")
            print("🌐 Access at: http://localhost:8501")
            return True
        else:
            print(f"⚠️  Web interface returned status: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Web interface not accessible")
        print("💡 Start with: streamlit run comprehensive_web_app.py")
        return False
    except Exception as e:
        print(f"❌ Web interface test failed: {e}")
        return False

def test_file_processing():
    """Test comprehensive file processing"""
    print("\n📁 FILE PROCESSING TEST")
    print("=" * 50)
    
    try:
        from comprehensive_file_processor import ComprehensiveFileProcessor
        
        # Initialize processor
        processor = ComprehensiveFileProcessor()
        
        # Test with demo PDF
        test_file = 'demo_pii_document.pdf'
        if not os.path.exists(test_file):
            print(f"❌ Test file not found: {test_file}")
            return False
        
        print(f"📄 Processing: {test_file}")
        
        # Process file
        result = processor.process_file(test_file)
        
        if result.get('success', False):
            print("✅ File processing successful")
            print(f"📊 PII detections: {len(result.get('pii_detections', []))}")
            
            if 'masked_pdf_path' in result:
                masked_path = result['masked_pdf_path']
                if os.path.exists(masked_path):
                    print(f"🔒 Masked PDF: {masked_path}")
                    return True
                else:
                    print("❌ Masked PDF file not found")
                    return False
            else:
                print("⚠️  No masked PDF path in result")
                return False
        else:
            print(f"❌ File processing failed: {result.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ File processing test failed: {e}")
        return False

def main():
    """Main debug function"""
    print("🔍 MASKING SYSTEM DEBUG")
    print("=" * 60)
    print("This script will identify exactly what's not working")
    print("=" * 60)
    
    # Check API key
    api_key = os.getenv('GEMINI_API_KEY')
    if api_key:
        print(f"✅ Gemini API key found: {api_key[:10]}...")
    else:
        print("❌ No Gemini API key found")
    
    # Run tests
    tests = [
        ("Text Masking", test_text_masking),
        ("PDF Masking", test_pdf_masking),
        ("Web Interface", test_web_interface),
        ("File Processing", test_file_processing)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results[test_name] = False
    
    # Summary
    print(f"\n🎯 DEBUG SUMMARY")
    print("=" * 30)
    
    passed = 0
    total = len(tests)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n📊 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Masking system is working correctly.")
        print("\n💡 If you're still experiencing issues, please specify:")
        print("   - What type of file you're trying to mask")
        print("   - What specific masking behavior you're seeing")
        print("   - What you expected to happen instead")
    else:
        print("⚠️  Some tests failed. Check the error messages above.")
        print("\n🔧 Common issues:")
        print("   - Gemini API key not set or invalid")
        print("   - Missing dependencies")
        print("   - File permissions")
        print("   - Web interface not running")

if __name__ == "__main__":
    main()
