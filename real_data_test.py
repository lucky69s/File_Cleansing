"""
Real Data Test for VIT File Cleansing System
Tests models with real sample files and data
"""

import os
import sys
import time
import json
from datetime import datetime

# Import our modules
try:
    from pii_detector import PIIDetector
    from yolo_logo_detector import YOLOLogoDetector
    from content_analyzer import ContentAnalyzer
    from file_processor import FileProcessor
    print("✅ All modules imported successfully")
except Exception as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)

def create_test_files():
    """Create test files with real data"""
    print("\n📁 Creating test files...")
    
    # Create test text file with PII
    test_text = """Employee Information:
Name: John Smith
Email: john.smith@acmecorp.com
Phone: (555) 123-4567
SSN: 123-45-6789
Address: 123 Business Avenue, New York, NY 10001
Company: ACME Corporation
Department: Engineering
Manager: Sarah Johnson (sarah.j@acmecorp.com)
Emergency Contact: Jane Smith, (555) 987-6543
Date of Birth: 01/15/1985
Salary: $75,000
"""
    
    with open('test_employee_data.txt', 'w') as f:
        f.write(test_text)
    
    # Create test security document
    security_text = """Security Configuration:
Firewall Rules:
allow tcp 192.168.1.0/24 any
deny tcp any 10.0.0.0/8
allow udp 192.168.1.100 53
deny tcp any 22

IAM Policies:
user john.doe group administrators
policy admin-role allow read-write
user sarah.smith group developers
policy dev-role allow read-only

Security Alerts:
alert 192.168.1.100 attempted intrusion
warning 10.0.0.5 suspicious activity
threat detected from 203.0.113.1
"""
    
    with open('test_security_config.txt', 'w') as f:
        f.write(security_text)
    
    # Create test image with text
    import cv2
    import numpy as np
    
    # Create image with text
    image = np.ones((400, 600, 3), dtype=np.uint8) * 255
    cv2.putText(image, "John Smith", (50, 80), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)
    cv2.putText(image, "john.smith@company.com", (50, 130), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    cv2.putText(image, "Phone: (555) 123-4567", (50, 180), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    cv2.putText(image, "Address: 123 Main St", (50, 230), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    cv2.putText(image, "SSN: 123-45-6789", (50, 280), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    cv2.putText(image, "Credit Card: 4532-1234-5678-9012", (50, 330), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    
    cv2.imwrite('test_document_with_pii.jpg', image)
    
    print("✅ Test files created successfully")

def test_pii_detection_with_real_data():
    """Test PII detection with real data"""
    print("\n🔍 Testing PII Detection with Real Data...")
    
    try:
        pii_detector = PIIDetector()
        
        # Test with employee data
        with open('test_employee_data.txt', 'r') as f:
            employee_text = f.read()
        
        print("  Testing employee data...")
        start_time = time.time()
        masked_text, detections = pii_detector.detect_and_mask_pii_enhanced(employee_text)
        processing_time = time.time() - start_time
        
        print(f"    Processing time: {processing_time:.3f}s")
        print(f"    Detected {len(detections)} PII items:")
        
        pii_by_type = {}
        for detection in detections:
            pii_type = detection['type']
            if pii_type not in pii_by_type:
                pii_by_type[pii_type] = 0
            pii_by_type[pii_type] += 1
            print(f"      - {pii_type}: {detection['text']}")
        
        print(f"    PII by type: {pii_by_type}")
        
        return {
            'detections': detections,
            'processing_time': processing_time,
            'pii_by_type': pii_by_type,
            'total_detections': len(detections)
        }
        
    except Exception as e:
        print(f"❌ PII detection test failed: {e}")
        return {'error': str(e)}

def test_security_analysis_with_real_data():
    """Test security analysis with real data"""
    print("\n🛡️ Testing Security Analysis with Real Data...")
    
    try:
        content_analyzer = ContentAnalyzer()
        
        # Test with security config
        with open('test_security_config.txt', 'r') as f:
            security_text = f.read()
        
        print("  Testing security configuration...")
        start_time = time.time()
        analysis = content_analyzer.analyze_content(security_text)
        processing_time = time.time() - start_time
        
        print(f"    Processing time: {processing_time:.3f}s")
        
        total_findings = 0
        for category, findings in analysis.items():
            if isinstance(findings, list):
                total_findings += len(findings)
                print(f"    {category}: {len(findings)} items")
                for finding in findings[:3]:  # Show first 3
                    print(f"      - {finding}")
        
        print(f"    Total security findings: {total_findings}")
        
        return {
            'analysis': analysis,
            'processing_time': processing_time,
            'total_findings': total_findings
        }
        
    except Exception as e:
        print(f"❌ Security analysis test failed: {e}")
        return {'error': str(e)}

def test_ocr_with_real_image():
    """Test OCR with real image"""
    print("\n📝 Testing OCR with Real Image...")
    
    try:
        file_processor = FileProcessor()
        
        if os.path.exists('test_document_with_pii.jpg'):
            print("  Testing OCR extraction...")
            start_time = time.time()
            extracted_text = file_processor._process_image('test_document_with_pii.jpg')
            processing_time = time.time() - start_time
            
            print(f"    Processing time: {processing_time:.3f}s")
            print(f"    Extracted text: {extracted_text[:200]}...")
            print(f"    Success: {len(extracted_text.strip()) > 0}")
            
            # Test PII detection on extracted text
            if extracted_text.strip():
                pii_detector = PIIDetector()
                masked_text, detections = pii_detector.detect_and_mask_pii_enhanced(extracted_text)
                print(f"    PII detected in image text: {len(detections)} items")
                for detection in detections:
                    print(f"      - {detection['type']}: {detection['text']}")
            
            return {
                'extracted_text': extracted_text,
                'processing_time': processing_time,
                'success': len(extracted_text.strip()) > 0,
                'pii_detections': len(detections) if 'detections' in locals() else 0
            }
        else:
            print("❌ Test image not found")
            return {'error': 'Test image not found'}
            
    except Exception as e:
        print(f"❌ OCR test failed: {e}")
        return {'error': str(e)}

def test_yolo_with_real_image():
    """Test YOLOv8 with real image"""
    print("\n🎯 Testing YOLOv8 with Real Image...")
    
    try:
        yolo_detector = YOLOLogoDetector()
        
        if os.path.exists('test_document_with_pii.jpg'):
            print("  Testing object detection...")
            start_time = time.time()
            
            # Test logo detection
            logo_detections = yolo_detector.detect_logos('test_document_with_pii.jpg')
            logo_time = time.time() - start_time
            
            # Test privacy detection
            privacy_start = time.time()
            privacy_detections = yolo_detector.detect_privacy_sensitive_content('test_document_with_pii.jpg')
            privacy_time = time.time() - privacy_start
            
            print(f"    Logo detection time: {logo_time:.3f}s")
            print(f"    Privacy detection time: {privacy_time:.3f}s")
            print(f"    Logo detections: {len(logo_detections)}")
            print(f"    Privacy detections: {len(privacy_detections)}")
            
            for detection in logo_detections:
                print(f"      - {detection['class_name']} (confidence: {detection['confidence']:.3f})")
            
            for detection in privacy_detections:
                print(f"      - {detection['class_name']} ({detection.get('privacy_type', 'unknown')}) (confidence: {detection['confidence']:.3f})")
            
            return {
                'logo_detections': len(logo_detections),
                'privacy_detections': len(privacy_detections),
                'logo_time': logo_time,
                'privacy_time': privacy_time,
                'success': True
            }
        else:
            print("❌ Test image not found")
            return {'error': 'Test image not found'}
            
    except Exception as e:
        print(f"❌ YOLOv8 test failed: {e}")
        return {'error': str(e)}

def test_file_processing():
    """Test file processing with real files"""
    print("\n📄 Testing File Processing...")
    
    try:
        file_processor = FileProcessor()
        
        results = {}
        
        # Test text file processing
        if os.path.exists('test_employee_data.txt'):
            print("  Testing text file processing...")
            start_time = time.time()
            text_content = file_processor.process_file('test_employee_data.txt')
            processing_time = time.time() - start_time
            
            print(f"    Text processing time: {processing_time:.3f}s")
            print(f"    Text length: {len(text_content)} characters")
            results['text_processing'] = {
                'success': len(text_content) > 0,
                'processing_time': processing_time,
                'content_length': len(text_content)
            }
        
        # Test image file processing
        if os.path.exists('test_document_with_pii.jpg'):
            print("  Testing image file processing...")
            start_time = time.time()
            image_content = file_processor.process_file('test_document_with_pii.jpg')
            processing_time = time.time() - start_time
            
            print(f"    Image processing time: {processing_time:.3f}s")
            print(f"    Extracted text length: {len(image_content)} characters")
            results['image_processing'] = {
                'success': len(image_content) > 0,
                'processing_time': processing_time,
                'content_length': len(image_content)
            }
        
        return results
        
    except Exception as e:
        print(f"❌ File processing test failed: {e}")
        return {'error': str(e)}

def run_real_data_tests():
    """Run all tests with real data"""
    print("🚀 Running Real Data Tests...")
    print("=" * 50)
    
    # Create test files
    create_test_files()
    
    # Run all tests
    results = {}
    
    results['pii_detection'] = test_pii_detection_with_real_data()
    results['security_analysis'] = test_security_analysis_with_real_data()
    results['ocr_extraction'] = test_ocr_with_real_image()
    results['yolo_detection'] = test_yolo_with_real_image()
    results['file_processing'] = test_file_processing()
    
    # Generate summary
    print("\n📊 REAL DATA TEST SUMMARY")
    print("=" * 50)
    
    total_tests = 0
    successful_tests = 0
    
    for test_name, test_results in results.items():
        if isinstance(test_results, dict) and not test_results.get('error'):
            total_tests += 1
            successful_tests += 1
            print(f"✅ {test_name.upper()}: Success")
            
            # Show key metrics
            if 'total_detections' in test_results:
                print(f"    Detections: {test_results['total_detections']}")
            if 'total_findings' in test_results:
                print(f"    Findings: {test_results['total_findings']}")
            if 'processing_time' in test_results:
                print(f"    Time: {test_results['processing_time']:.3f}s")
        else:
            total_tests += 1
            print(f"❌ {test_name.upper()}: Failed")
            if isinstance(test_results, dict) and 'error' in test_results:
                print(f"    Error: {test_results['error']}")
    
    print(f"\nOverall: {successful_tests}/{total_tests} tests passed")
    
    # Save results
    report = {
        'timestamp': datetime.now().isoformat(),
        'test_results': results,
        'summary': {
            'total_tests': total_tests,
            'successful_tests': successful_tests,
            'success_rate': successful_tests / total_tests if total_tests > 0 else 0
        }
    }
    
    report_filename = f"real_data_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_filename, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Report saved to: {report_filename}")
    
    # Clean up test files
    cleanup_files = [
        'test_employee_data.txt',
        'test_security_config.txt',
        'test_document_with_pii.jpg'
    ]
    
    for file in cleanup_files:
        if os.path.exists(file):
            os.remove(file)
    
    print("🧹 Test files cleaned up")
    
    return results

if __name__ == "__main__":
    print("🔒 VIT File Cleansing System - Real Data Test")
    print("=" * 60)
    
    try:
        results = run_real_data_tests()
        print("\n✅ Real data testing completed!")
    except Exception as e:
        print(f"\n❌ Testing failed: {e}")
        sys.exit(1)
