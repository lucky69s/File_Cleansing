"""
Quick Model Test for VIT File Cleansing System
Simple test to check model accuracy and performance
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

def test_pii_detection():
    """Test PII detection with simple samples"""
    print("\n🔍 Testing PII Detection...")
    
    try:
        pii_detector = PIIDetector()
        
        # Test samples
        test_samples = [
            "John Smith, email: john.smith@acmecorp.com, phone: (555) 123-4567",
            "Contact Sarah at sarah.j@techcorp.com or call +91-9876543210",
            "Employee: Michael Brown, Address: 123 Business Ave, New York, NY 10001"
        ]
        
        results = []
        for i, sample in enumerate(test_samples):
            print(f"  Sample {i+1}: {sample[:50]}...")
            
            start_time = time.time()
            masked_text, detections = pii_detector.detect_and_mask_pii_enhanced(sample)
            processing_time = time.time() - start_time
            
            results.append({
                'sample': sample,
                'masked_text': masked_text,
                'detections': detections,
                'processing_time': processing_time,
                'detection_count': len(detections)
            })
            
            print(f"    Detected {len(detections)} PII items in {processing_time:.3f}s")
            for detection in detections:
                print(f"      - {detection['type']}: {detection['text']}")
        
        return results
        
    except Exception as e:
        print(f"❌ PII detection test failed: {e}")
        return []

def test_yolo_detection():
    """Test YOLOv8 object detection"""
    print("\n🎯 Testing YOLOv8 Object Detection...")
    
    try:
        yolo_detector = YOLOLogoDetector()
        
        # Create a simple test image
        import cv2
        import numpy as np
        
        # Create test image
        test_image = np.ones((400, 600, 3), dtype=np.uint8) * 255
        cv2.putText(test_image, "Test Image", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)
        cv2.rectangle(test_image, (200, 150), (400, 300), (0, 255, 0), -1)
        cv2.circle(test_image, (500, 200), 50, (255, 0, 0), -1)
        
        test_image_path = 'quick_test_image.jpg'
        cv2.imwrite(test_image_path, test_image)
        
        start_time = time.time()
        
        # Test logo detection
        logo_detections = yolo_detector.detect_logos(test_image_path)
        processing_time = time.time() - start_time
        
        print(f"  Found {len(logo_detections)} objects in {processing_time:.3f}s")
        for detection in logo_detections:
            print(f"    - {detection['class_name']} (confidence: {detection['confidence']:.3f})")
        
        # Test privacy detection
        privacy_detections = yolo_detector.detect_privacy_sensitive_content(test_image_path)
        print(f"  Found {len(privacy_detections)} privacy-sensitive objects")
        
        # Clean up
        os.remove(test_image_path)
        
        return {
            'logo_detections': len(logo_detections),
            'privacy_detections': len(privacy_detections),
            'processing_time': processing_time,
            'success': True
        }
        
    except Exception as e:
        print(f"❌ YOLOv8 detection test failed: {e}")
        return {'success': False, 'error': str(e)}

def test_security_analysis():
    """Test security content analysis"""
    print("\n🛡️ Testing Security Content Analysis...")
    
    try:
        content_analyzer = ContentAnalyzer()
        
        # Test samples
        test_samples = [
            "Firewall Rules: allow tcp 192.168.1.0/24 any, deny tcp any 10.0.0.0/8",
            "IAM Policy: user john.doe group administrators, policy admin-role allow read-write",
            "Security Alert: alert 192.168.1.100 attempted intrusion, threat detected"
        ]
        
        results = []
        for i, sample in enumerate(test_samples):
            print(f"  Sample {i+1}: {sample[:50]}...")
            
            start_time = time.time()
            analysis = content_analyzer.analyze_content(sample)
            processing_time = time.time() - start_time
            
            # Count findings
            total_findings = 0
            for category, findings in analysis.items():
                if isinstance(findings, list):
                    total_findings += len(findings)
            
            results.append({
                'sample': sample,
                'analysis': analysis,
                'total_findings': total_findings,
                'processing_time': processing_time
            })
            
            print(f"    Found {total_findings} security items in {processing_time:.3f}s")
            for category, findings in analysis.items():
                if isinstance(findings, list) and findings:
                    print(f"      - {category}: {len(findings)} items")
        
        return results
        
    except Exception as e:
        print(f"❌ Security analysis test failed: {e}")
        return []

def test_ocr_extraction():
    """Test OCR text extraction"""
    print("\n📝 Testing OCR Text Extraction...")
    
    try:
        file_processor = FileProcessor()
        
        # Create a simple test image with text
        import cv2
        import numpy as np
        
        test_image = np.ones((300, 500, 3), dtype=np.uint8) * 255
        cv2.putText(test_image, "John Smith", (50, 80), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)
        cv2.putText(test_image, "john.smith@company.com", (50, 130), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(test_image, "Phone: (555) 123-4567", (50, 180), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        
        test_image_path = 'ocr_test_image.jpg'
        cv2.imwrite(test_image_path, test_image)
        
        start_time = time.time()
        extracted_text = file_processor._process_image(test_image_path)
        processing_time = time.time() - start_time
        
        print(f"  Extracted text in {processing_time:.3f}s")
        print(f"  Text: {extracted_text[:100]}...")
        print(f"  Success: {len(extracted_text.strip()) > 0}")
        
        # Clean up
        os.remove(test_image_path)
        
        return {
            'extracted_text': extracted_text,
            'processing_time': processing_time,
            'success': len(extracted_text.strip()) > 0
        }
        
    except Exception as e:
        print(f"❌ OCR extraction test failed: {e}")
        return {'success': False, 'error': str(e)}

def run_quick_tests():
    """Run all quick tests"""
    print("🚀 Running Quick Model Tests...")
    print("=" * 50)
    
    results = {}
    
    # Run all tests
    results['pii_detection'] = test_pii_detection()
    results['yolo_detection'] = test_yolo_detection()
    results['security_analysis'] = test_security_analysis()
    results['ocr_extraction'] = test_ocr_extraction()
    
    # Generate summary
    print("\n📊 QUICK TEST SUMMARY")
    print("=" * 50)
    
    total_tests = 0
    successful_tests = 0
    
    for test_name, test_results in results.items():
        if isinstance(test_results, list) and test_results:
            total_tests += 1
            successful_tests += 1
            print(f"✅ {test_name.upper()}: {len(test_results)} samples processed")
        elif isinstance(test_results, dict) and test_results.get('success', False):
            total_tests += 1
            successful_tests += 1
            print(f"✅ {test_name.upper()}: Success")
        else:
            total_tests += 1
            print(f"❌ {test_name.upper()}: Failed")
    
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
    
    report_filename = f"quick_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_filename, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Report saved to: {report_filename}")
    
    return results

if __name__ == "__main__":
    print("🔒 VIT File Cleansing System - Quick Model Test")
    print("=" * 60)
    
    try:
        results = run_quick_tests()
        print("\n✅ Quick testing completed!")
    except Exception as e:
        print(f"\n❌ Testing failed: {e}")
        sys.exit(1)
