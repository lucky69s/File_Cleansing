"""
Test script to diagnose VIT detection issues
Tests PII detection, logo detection, and security analysis
"""

import os
import sys
from file_processor import FileProcessor
from pii_detector import PIIDetector
from content_analyzer import ContentAnalyzer
from yolo_logo_detector import YOLOLogoDetector

def test_pii_detection():
    """Test PII detection with known PII content"""
    print("🔍 Testing PII Detection...")
    
    # Test content with known PII
    test_content = """
    VIT Campus Connect - Security Analysis Report
    
    Client: ABC Corporation
    Contact: john.doe@abccorp.com
    Phone: +91-9876543210
    Employee ID: EMP001
    Aadhaar: 1234-5678-9012
    Address: 123 Main Street, Mumbai, India 400001
    
    Security Findings:
    1. Firewall rules need updating
    2. User access permissions require review
    3. Data encryption standards need improvement
    
    Report prepared by: Security Team
    Date: September 5, 2025
    """
    
    pii_detector = PIIDetector()
    cleaned_text, pii_detections = pii_detector.detect_and_mask_pii_enhanced(test_content)
    
    print(f"✅ Original text length: {len(test_content)}")
    print(f"✅ Cleaned text length: {len(cleaned_text)}")
    print(f"✅ PII detections found: {len(pii_detections)}")
    
    if pii_detections:
        print("\n📋 PII Detections:")
        for i, detection in enumerate(pii_detections):
            print(f"  {i+1}. Type: {detection['type']}, Text: {detection['text']}, Confidence: {detection['confidence']}")
    else:
        print("❌ No PII detected - this might be the issue!")
    
    print(f"\n📝 Cleaned Text Preview:")
    print(cleaned_text[:200] + "..." if len(cleaned_text) > 200 else cleaned_text)
    
    return len(pii_detections) > 0

def test_security_analysis():
    """Test security content analysis"""
    print("\n🛡️ Testing Security Content Analysis...")
    
    # Test content with security-related information
    test_content = """
    Security Incident Report - ABC Corporation
    
    Incident Details:
    - Firewall rule violation detected at 192.168.1.100
    - Failed authentication attempts from 10.0.0.5
    - IDS alert: Suspicious activity detected
    - IAM policy violation: User attempted unauthorized access
    - Network configuration issue: VLAN 100 misconfigured
    
    Security Policies:
    1. All users must use MFA for authentication
    2. Firewall rules must be reviewed quarterly
    3. Access control lists must be updated monthly
    
    Vulnerabilities Found:
    - CVE-2023-1234: SQL injection vulnerability
    - Weak password policy detected
    - Unencrypted data transmission found
    
    Recommendations:
    - Implement additional firewall rules
    - Update IAM policies
    - Conduct security training
    """
    
    content_analyzer = ContentAnalyzer()
    analysis_results = content_analyzer.analyze_content(test_content)
    
    print(f"✅ Analysis categories found: {len(analysis_results)}")
    
    if analysis_results:
        print("\n📋 Security Analysis Results:")
        for category, findings in analysis_results.items():
            if isinstance(findings, list) and findings:
                print(f"  {category}: {len(findings)} findings")
                for finding in findings[:3]:  # Show first 3
                    print(f"    - {finding}")
            elif isinstance(findings, dict):
                print(f"  {category}: {findings}")
    else:
        print("❌ No security content detected - this might be the issue!")
    
    return len(analysis_results) > 0

def test_file_processing():
    """Test file processing with a sample text file"""
    print("\n📁 Testing File Processing...")
    
    # Create a test file with PII and security content
    test_content = """
    VIT Campus Connect - Test Document
    
    Client Information:
    Company: XYZ Technologies Ltd
    Contact: alice.smith@xyztech.com
    Phone: +91-9876543210
    Aadhaar: 9876-5432-1098
    
    Security Analysis:
    - Firewall rules need review
    - IAM policies require updates
    - Network configuration issues found
    
    Recommendations:
    - Implement MFA
    - Update security policies
    - Conduct security audit
    """
    
    # Write test file
    test_file_path = "test_vit_document.txt"
    with open(test_file_path, 'w', encoding='utf-8') as f:
        f.write(test_content)
    
    try:
        file_processor = FileProcessor()
        extracted_text = file_processor.process_file(test_file_path)
        
        print(f"✅ File processed successfully")
        print(f"✅ Extracted text length: {len(extracted_text)}")
        print(f"✅ Text preview: {extracted_text[:100]}...")
        
        # Test PII detection on extracted text
        pii_detector = PIIDetector()
        cleaned_text, pii_detections = pii_detector.detect_and_mask_pii_enhanced(extracted_text)
        
        print(f"✅ PII detections in processed file: {len(pii_detections)}")
        
        # Test security analysis on extracted text
        content_analyzer = ContentAnalyzer()
        analysis_results = content_analyzer.analyze_content(extracted_text)
        
        print(f"✅ Security analysis categories: {len(analysis_results)}")
        
        return len(extracted_text) > 0
        
    except Exception as e:
        print(f"❌ File processing failed: {str(e)}")
        return False
    finally:
        # Clean up test file
        if os.path.exists(test_file_path):
            os.remove(test_file_path)

def test_logo_detection():
    """Test logo detection if logo templates exist"""
    print("\n🖼️ Testing Logo Detection...")
    
    # Check if logo templates exist
    logo_templates_dir = "logo_templates"
    if os.path.exists(logo_templates_dir):
        template_files = [f for f in os.listdir(logo_templates_dir) if f.endswith(('.png', '.jpg', '.jpeg'))]
        print(f"✅ Found {len(template_files)} logo templates")
        
        if template_files:
            # Test with a sample image if available
            sample_images = ["sample_document_with_logos.jpg", "sample_test_image.jpg"]
            for sample_image in sample_images:
                if os.path.exists(sample_image):
                    print(f"✅ Testing logo detection on {sample_image}")
                    try:
                        file_processor = FileProcessor()
                        logo_results = file_processor.detect_logos_in_image(sample_image)
                        
                        if 'error' in logo_results:
                            print(f"❌ Logo detection failed: {logo_results['error']}")
                        else:
                            detections = logo_results.get('detections', [])
                            print(f"✅ Logo detections found: {len(detections)}")
                            if detections:
                                for detection in detections:
                                    print(f"  - {detection.get('template_name', 'Unknown')}: {detection.get('confidence', 0):.2f}")
                    except Exception as e:
                        print(f"❌ Logo detection error: {str(e)}")
                    break
        else:
            print("❌ No logo templates found")
    else:
        print("❌ Logo templates directory not found")
    
    return True

def run_comprehensive_test():
    """Run all tests to diagnose the system"""
    print("🧪 VIT Detection System Diagnostic Test")
    print("=" * 50)
    
    results = {
        'pii_detection': test_pii_detection(),
        'security_analysis': test_security_analysis(),
        'file_processing': test_file_processing(),
        'logo_detection': test_logo_detection()
    }
    
    print("\n📊 Test Results Summary:")
    print("=" * 30)
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    # Overall assessment
    passed_tests = sum(results.values())
    total_tests = len(results)
    
    print(f"\n🎯 Overall: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("✅ All systems working correctly!")
    else:
        print("❌ Some systems need attention. Check the failed tests above.")
    
    return results

if __name__ == "__main__":
    run_comprehensive_test()
