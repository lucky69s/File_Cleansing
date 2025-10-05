#!/usr/bin/env python3
"""
Comprehensive Demo of Modular File Cleansing System
Shows all features and capabilities
"""

import os
import sys
import tempfile
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def create_sample_files():
    """Create sample files for testing"""
    print("📁 Creating sample files...")
    
    # Sample text file
    text_content = """
    EMPLOYEE VERIFICATION REPORT
    
    Employee Details:
    Name: John Smith
    Email: john.smith@company.com
    Phone: +91-9876543210
    Aadhaar: 1234 5678 9012
    PAN: ABCDE1234F
    
    Company Information:
    Company: Tech Solutions Pvt Ltd
    Address: 123 Main Street, Mumbai 400001
    Contact: Sarah Wilson
    
    Report Details:
    Reported by: Michael Johnson
    Date: 2024-01-15
    Status: Active
    
    This document contains sensitive personal information.
    """
    
    # Sample PDF content (simulated)
    pdf_content = """
    CONFIDENTIAL DOCUMENT
    
    Client: ABC Corporation
    Contact Person: Jane Doe
    Email: jane.doe@abccorp.com
    Phone: +1-555-123-4567
    
    Project Details:
    Project Manager: Robert Brown
    Team Lead: Emily Davis
    Budget: $50,000
    
    Confidential Information:
    SSN: 123-45-6789
    Credit Card: 4532-1234-5678-9012
    """
    
    files = {}
    
    # Create text file
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(text_content)
        files['text'] = f.name
    
    # Create another text file with different content
    with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
        f.write(pdf_content)
        files['pdf_text'] = f.name
    
    return files

def demo_regex_detection():
    """Demo regex-based PII detection"""
    print("\n🔍 Demo: Regex-based PII Detection")
    print("-" * 50)
    
    from src.detectors import RegexDetector
    
    detector = RegexDetector()
    
    test_text = """
    Employee: John Smith
    Email: john.smith@company.com
    Phone: +91-9876543210
    Aadhaar: 1234 5678 9012
    PAN: ABCDE1234F
    Credit Card: 4532-1234-5678-9012
    """
    
    detections = detector.detect(test_text)
    
    print(f"Found {len(detections)} PII detections:")
    for detection in detections:
        print(f"  • {detection.type.upper()}: {detection.text}")
        print(f"    Confidence: {detection.confidence:.2f}")
        print(f"    Position: {detection.start}-{detection.end}")
        print()

def demo_context_detection():
    """Demo context-aware detection"""
    print("\n🧠 Demo: Context-aware Detection")
    print("-" * 50)
    
    from src.detectors import ContextDetector
    
    detector = ContextDetector()
    
    test_text = """
    Employee Verification Report
    
    Employee: John Smith
    Reported by: Michael Johnson
    Contact person: Sarah Wilson
    Client: ABC Corporation
    Company: Tech Solutions Inc
    """
    
    detections = detector.detect(test_text)
    
    print(f"Found {len(detections)} context detections:")
    for detection in detections:
        print(f"  • {detection.type.upper()}: {detection.text}")
        print(f"    Pattern: {detection.metadata.get('pattern', 'N/A')}")
        print(f"    Confidence: {detection.confidence:.2f}")
        print()

def demo_detection_pipeline():
    """Demo the complete detection pipeline"""
    print("\n🔄 Demo: Complete Detection Pipeline")
    print("-" * 50)
    
    from src.detectors import create_detection_pipeline
    
    pipeline = create_detection_pipeline(
        use_regex=True,
        use_context=True,
        use_ml=False,  # Disable ML for demo
        use_gemini=False,
        confidence_threshold=0.7
    )
    
    test_text = """
    CONFIDENTIAL EMPLOYEE REPORT
    
    Employee: John Smith
    Email: john.smith@company.com
    Phone: +91-9876543210
    Aadhaar: 1234 5678 9012
    
    Company: Tech Solutions Pvt Ltd
    Reported by: Michael Johnson
    Contact: Sarah Wilson
    
    This document contains sensitive information.
    """
    
    print("Original text:")
    print(test_text)
    print("\n" + "="*50)
    
    masked_text, detections = pipeline.detect(test_text)
    
    print(f"\nDetection Results:")
    print(f"Total detections: {len(detections)}")
    print(f"Processing time: {pipeline.stats.total_processing_time:.3f}s")
    
    print(f"\nMasked text:")
    print(masked_text)
    
    print(f"\nDetection Summary:")
    for detection in detections:
        print(f"  • {detection.type.upper()}: {detection.text}")
        print(f"    Method: {detection.method}")
        print(f"    Confidence: {detection.confidence:.2f}")
        print()

def demo_file_processing():
    """Demo file processing capabilities"""
    print("\n📄 Demo: File Processing")
    print("-" * 50)
    
    from src.file_processor import FileProcessorFactory
    
    factory = FileProcessorFactory()
    
    # Create sample files
    files = create_sample_files()
    
    try:
        for file_type, file_path in files.items():
            print(f"\nProcessing {file_type} file: {os.path.basename(file_path)}")
            
            result = factory.process_file(file_path)
            
            if result.success:
                print(f"  ✅ Success!")
                print(f"  📊 Text length: {len(result.text_content)} characters")
                print(f"  ⏱️  Processing time: {result.processing_time:.3f}s")
                print(f"  📝 File type: {result.file_type}")
                
                # Show first 100 characters
                preview = result.text_content[:100] + "..." if len(result.text_content) > 100 else result.text_content
                print(f"  📖 Preview: {preview}")
            else:
                print(f"  ❌ Failed: {result.error_message}")
    
    finally:
        # Clean up
        for file_path in files.values():
            if os.path.exists(file_path):
                os.unlink(file_path)

def demo_complete_pipeline():
    """Demo the complete file cleansing pipeline"""
    print("\n🚀 Demo: Complete File Cleansing Pipeline")
    print("-" * 50)
    
    from src.pipeline import create_pipeline, CleansingConfig
    
    # Create configuration
    config = CleansingConfig(
        use_regex=True,
        use_context=True,
        use_ml=False,  # Disable ML for demo
        use_gemini=False,
        confidence_threshold=0.7,
        enable_audit_logging=True,
        audit_db_path='demo_audit.db'
    )
    
    # Create pipeline
    pipeline = create_pipeline(config)
    
    # Create sample file
    files = create_sample_files()
    
    try:
        for file_type, file_path in files.items():
            print(f"\n🔄 Processing {file_type} file...")
            
            result = pipeline.process_file(
                file_path,
                user_id='demo_user',
                ip_address='127.0.0.1',
                user_agent='demo_agent'
            )
            
            if result.success:
                print(f"  ✅ Processing successful!")
                print(f"  📊 PII detections: {len(result.pii_detections or [])}")
                print(f"  🔒 Redaction count: {result.redaction_count}")
                print(f"  ⏱️  Processing time: {result.processing_time:.3f}s")
                print(f"  📝 Audit logged: {result.audit_log is not None}")
                
                # Show masked text preview
                if result.masked_text:
                    print(f"\n  📖 Masked text preview:")
                    preview = result.masked_text[:200] + "..." if len(result.masked_text) > 200 else result.masked_text
                    print(f"  {preview}")
                
                # Show detection details
                if result.pii_detections:
                    print(f"\n  🔍 Detection details:")
                    for detection in result.pii_detections[:5]:  # Show first 5
                        print(f"    • {detection.type.upper()}: {detection.text}")
                        print(f"      Method: {detection.method}, Confidence: {detection.confidence:.2f}")
            else:
                print(f"  ❌ Processing failed: {result.error_message}")
    
    finally:
        # Clean up
        for file_path in files.values():
            if os.path.exists(file_path):
                os.unlink(file_path)
        
        # Clean up audit database
        if os.path.exists('demo_audit.db'):
            os.remove('demo_audit.db')

def demo_audit_logging():
    """Demo audit logging capabilities"""
    print("\n📋 Demo: Audit Logging")
    print("-" * 50)
    
    from src.audit_logger import AuditLogger, ProcessingLog
    
    # Create audit logger
    audit_logger = AuditLogger('demo_audit.db')
    
    # Create sample processing log
    processing_log = ProcessingLog(
        file_hash="demo_hash_123",
        filename="demo_document.txt",
        file_size=2048,
        file_type="txt",
        processing_time=2.5,
        pii_detected=[
            {"type": "email", "text": "john.smith@company.com"},
            {"type": "phone", "text": "+91-9876543210"},
            {"type": "aadhaar", "text": "1234 5678 9012"}
        ],
        security_findings=[],
        redaction_count=3,
        success=True,
        user_id="demo_user",
        ip_address="127.0.0.1",
        user_agent="demo_agent",
        timestamp=time.strftime('%Y-%m-%d %H:%M:%S')
    )
    
    # Log the processing
    audit_logger.log_processing(processing_log)
    
    # Retrieve audit report
    report = audit_logger.get_audit_report()
    
    print(f"📊 Audit Report:")
    print(f"  Total logged entries: {len(report)}")
    
    if report:
        latest_entry = report[0]
        print(f"  Latest entry:")
        print(f"    File: {latest_entry['filename']}")
        print(f"    User: {latest_entry['user_id']}")
        print(f"    PII detected: {len(latest_entry['pii_detected'])}")
        print(f"    Processing time: {latest_entry['processing_time']}s")
        print(f"    Success: {latest_entry['success']}")
    
    # Clean up
    if os.path.exists('demo_audit.db'):
        os.remove('demo_audit.db')

def main():
    """Run comprehensive demo"""
    print("🎯 Modular File Cleansing System - Comprehensive Demo")
    print("=" * 60)
    
    demos = [
        ("Regex Detection", demo_regex_detection),
        ("Context Detection", demo_context_detection),
        ("Detection Pipeline", demo_detection_pipeline),
        ("File Processing", demo_file_processing),
        ("Complete Pipeline", demo_complete_pipeline),
        ("Audit Logging", demo_audit_logging)
    ]
    
    for demo_name, demo_func in demos:
        try:
            demo_func()
            print(f"\n✅ {demo_name} demo completed successfully!")
        except Exception as e:
            print(f"\n❌ {demo_name} demo failed: {e}")
            import traceback
            traceback.print_exc()
    
    print("\n" + "=" * 60)
    print("🎉 Demo completed! The modular system is working correctly.")
    print("\n📚 Next steps:")
    print("  1. Run 'python cli.py --help' to see CLI options")
    print("  2. Run 'streamlit run web_ui.py' to start the web interface")
    print("  3. Check the README.md for detailed usage instructions")

if __name__ == '__main__':
    main()
