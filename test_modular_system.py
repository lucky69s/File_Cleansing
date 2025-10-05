#!/usr/bin/env python3
"""
Test Script for Modular File Cleansing System
Tests the core functionality of the refactored system
"""

import os
import sys
import tempfile
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test that all modules can be imported"""
    print("🧪 Testing imports...")
    
    try:
        from src.detectors import RegexDetector, ContextDetector, MLDetector, DetectionPipeline
        print("✅ Detectors imported successfully")
    except Exception as e:
        print(f"❌ Detector import failed: {e}")
        return False
    
    try:
        from src.file_processor import FileProcessorFactory, PDFProcessor, TXTProcessor
        print("✅ File processors imported successfully")
    except Exception as e:
        print(f"❌ File processor import failed: {e}")
        return False
    
    try:
        from src.redactor import ImageRedactor, PDFRedactor, RedactionPipeline
        print("✅ Redactors imported successfully")
    except Exception as e:
        print(f"❌ Redactor import failed: {e}")
        return False
    
    try:
        from src.audit_logger import AuditLogger, ProcessingLog, AuditEvent
        print("✅ Audit logger imported successfully")
    except Exception as e:
        print(f"❌ Audit logger import failed: {e}")
        return False
    
    try:
        from src.pipeline import FileCleansingPipeline, CleansingConfig, create_pipeline
        print("✅ Pipeline imported successfully")
    except Exception as e:
        print(f"❌ Pipeline import failed: {e}")
        return False
    
    return True

def test_regex_detector():
    """Test regex-based PII detection"""
    print("\n🧪 Testing regex detector...")
    
    try:
        from src.detectors import RegexDetector
        
        detector = RegexDetector()
        test_text = """
        Employee: John Smith
        Email: john.smith@company.com
        Phone: +91-9876543210
        Aadhaar: 1234 5678 9012
        PAN: ABCDE1234F
        """
        
        detections = detector.detect(test_text)
        
        print(f"✅ Found {len(detections)} PII detections")
        for detection in detections:
            print(f"   - {detection.type}: {detection.text}")
        
        return len(detections) > 0
        
    except Exception as e:
        print(f"❌ Regex detector test failed: {e}")
        return False

def test_context_detector():
    """Test context-aware detection"""
    print("\n🧪 Testing context detector...")
    
    try:
        from src.detectors import ContextDetector
        
        detector = ContextDetector()
        test_text = """
        Reported by: Michael Johnson
        Contact person: Sarah Wilson
        Employee: David Brown
        """
        
        detections = detector.detect(test_text)
        
        print(f"✅ Found {len(detections)} context detections")
        for detection in detections:
            print(f"   - {detection.type}: {detection.text}")
        
        return len(detections) > 0
        
    except Exception as e:
        print(f"❌ Context detector test failed: {e}")
        return False

def test_file_processor():
    """Test file processing"""
    print("\n🧪 Testing file processor...")
    
    try:
        from src.file_processor import FileProcessorFactory
        
        factory = FileProcessorFactory()
        
        # Create a test text file
        test_content = """
        Test Document
        
        Employee: Jane Doe
        Email: jane.doe@test.com
        Phone: +91-9876543210
        
        This is a test document with PII information.
        """
        
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(test_content)
            temp_file = f.name
        
        try:
            result = factory.process_file(temp_file)
            
            if result.success:
                print(f"✅ File processed successfully")
                print(f"   Text length: {len(result.text_content)} characters")
                print(f"   Processing time: {result.processing_time:.2f}s")
                return True
            else:
                print(f"❌ File processing failed: {result.error_message}")
                return False
                
        finally:
            os.unlink(temp_file)
        
    except Exception as e:
        print(f"❌ File processor test failed: {e}")
        return False

def test_detection_pipeline():
    """Test the complete detection pipeline"""
    print("\n🧪 Testing detection pipeline...")
    
    try:
        from src.detectors import create_detection_pipeline
        
        pipeline = create_detection_pipeline(
            use_regex=True,
            use_context=True,
            use_ml=False,  # Disable ML for basic test
            use_gemini=False,
            confidence_threshold=0.7
        )
        
        test_text = """
        Employee Verification Report
        
        Employee: John Smith
        Email: john.smith@company.com
        Phone: +91-9876543210
        Aadhaar: 1234 5678 9012
        
        Reported by: Michael Johnson
        Contact: Sarah Wilson
        """
        
        masked_text, detections = pipeline.detect(test_text)
        
        print(f"✅ Pipeline processed text")
        print(f"   Original length: {len(test_text)} characters")
        print(f"   Masked length: {len(masked_text)} characters")
        print(f"   Detections: {len(detections)}")
        
        # Show masked text
        print(f"\n📝 Masked text preview:")
        print(masked_text[:200] + "..." if len(masked_text) > 200 else masked_text)
        
        return len(detections) > 0
        
    except Exception as e:
        print(f"❌ Detection pipeline test failed: {e}")
        return False

def test_audit_logger():
    """Test audit logging"""
    print("\n🧪 Testing audit logger...")
    
    try:
        from src.audit_logger import AuditLogger, ProcessingLog
        
        # Use temporary database for testing
        audit_logger = AuditLogger('test_audit.db')
        
        # Create a test processing log
        processing_log = ProcessingLog(
            file_hash="test_hash_123",
            filename="test_document.txt",
            file_size=1024,
            file_type="txt",
            processing_time=1.5,
            pii_detected=[{"type": "email", "text": "test@example.com"}],
            security_findings=[],
            redaction_count=1,
            success=True,
            user_id="test_user",
            ip_address="127.0.0.1",
            user_agent="test_agent",
            timestamp=time.strftime('%Y-%m-%d %H:%M:%S')
        )
        
        # Log the processing
        audit_logger.log_processing(processing_log)
        
        # Retrieve audit report
        report = audit_logger.get_audit_report()
        
        print(f"✅ Audit logging successful")
        print(f"   Logged entries: {len(report)}")
        
        # Clean up test database
        if os.path.exists('test_audit.db'):
            os.remove('test_audit.db')
        
        return len(report) > 0
        
    except Exception as e:
        print(f"❌ Audit logger test failed: {e}")
        return False

def test_complete_pipeline():
    """Test the complete file cleansing pipeline"""
    print("\n🧪 Testing complete pipeline...")
    
    try:
        from src.pipeline import create_pipeline, CleansingConfig
        
        # Create configuration
        config = CleansingConfig(
            use_regex=True,
            use_context=True,
            use_ml=False,  # Disable ML for basic test
            use_gemini=False,
            confidence_threshold=0.7,
            enable_audit_logging=True,
            audit_db_path='test_pipeline_audit.db'
        )
        
        # Create pipeline
        pipeline = create_pipeline(config)
        
        # Create test file
        test_content = """
        Employee Verification Report
        
        Employee: John Smith
        Email: john.smith@company.com
        Phone: +91-9876543210
        Aadhaar: 1234 5678 9012
        PAN: ABCDE1234F
        
        Company: Tech Solutions Pvt Ltd
        Address: 123 Main Street, Mumbai 400001
        
        Reported by: Michael Johnson
        Contact: Sarah Wilson
        
        This document contains sensitive personal information.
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
                print(f"✅ Complete pipeline test successful")
                print(f"   PII detections: {len(result.pii_detections or [])}")
                print(f"   Redaction count: {result.redaction_count}")
                print(f"   Processing time: {result.processing_time:.2f}s")
                print(f"   Audit logged: {result.audit_log is not None}")
                
                # Show masked text preview
                if result.masked_text:
                    print(f"\n📝 Masked text preview:")
                    preview = result.masked_text[:300] + "..." if len(result.masked_text) > 300 else result.masked_text
                    print(preview)
                
                return True
            else:
                print(f"❌ Pipeline processing failed: {result.error_message}")
                return False
                
        finally:
            os.unlink(temp_file)
            # Clean up test database
            if os.path.exists('test_pipeline_audit.db'):
                os.remove('test_pipeline_audit.db')
        
    except Exception as e:
        print(f"❌ Complete pipeline test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("🚀 Testing Modular File Cleansing System")
    print("=" * 50)
    
    tests = [
        ("Import Test", test_imports),
        ("Regex Detector", test_regex_detector),
        ("Context Detector", test_context_detector),
        ("File Processor", test_file_processor),
        ("Detection Pipeline", test_detection_pipeline),
        ("Audit Logger", test_audit_logger),
        ("Complete Pipeline", test_complete_pipeline)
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
    
    print("\n" + "=" * 50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The modular system is working correctly.")
        return 0
    else:
        print("⚠️ Some tests failed. Check the output above for details.")
        return 1

if __name__ == '__main__':
    sys.exit(main())
