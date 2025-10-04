"""
Test the demo files with the VIT Campus Connect system
"""

import os
from file_processor import FileProcessor
from pii_detector import PIIDetector
from content_analyzer import ContentAnalyzer

def test_demo_file(file_path, expected_pii=0, expected_security=0):
    """Test a demo file and show results"""
    print(f"\n📄 Testing: {file_path}")
    print("-" * 40)
    
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return False
    
    try:
        # Process file
        file_processor = FileProcessor()
        extracted_text = file_processor.process_file(file_path)
        
        print(f"✅ Text extracted: {len(extracted_text)} characters")
        print(f"📝 Preview: {extracted_text[:100]}...")
        
        # Test PII detection
        pii_detector = PIIDetector()
        cleaned_text, pii_detections = pii_detector.detect_and_mask_pii_enhanced(extracted_text)
        
        print(f"🔍 PII detections: {len(pii_detections)}")
        if pii_detections:
            for i, detection in enumerate(pii_detections[:3]):  # Show first 3
                print(f"  {i+1}. {detection['type']}: {detection['text']}")
        
        # Test security analysis
        content_analyzer = ContentAnalyzer()
        analysis_results = content_analyzer.analyze_content(extracted_text)
        
        print(f"🛡️ Security categories: {len(analysis_results)}")
        if analysis_results:
            for category, findings in list(analysis_results.items())[:3]:  # Show first 3
                if isinstance(findings, list) and findings:
                    print(f"  {category}: {len(findings)} findings")
        
        # Check if expectations were met
        pii_met = len(pii_detections) >= expected_pii
        security_met = len(analysis_results) >= expected_security
        
        print(f"✅ PII expectation met: {pii_met} ({len(pii_detections)}/{expected_pii})")
        print(f"✅ Security expectation met: {security_met} ({len(analysis_results)}/{expected_security})")
        
        return pii_met and security_met
        
    except Exception as e:
        print(f"❌ Error processing file: {str(e)}")
        return False

def main():
    """Test all demo files"""
    print("🧪 Testing VIT Campus Connect with Demo Files")
    print("=" * 50)
    
    # Test files with expectations
    test_files = [
        ("demo_document_with_pii.txt", 5, 3),  # Expected: 5+ PII, 3+ security categories
        ("demo_security_incident_report.txt", 0, 8),  # Expected: 0+ PII, 8+ security categories
        ("demo_employee_data_with_pii.xlsx", 8, 0),  # Expected: 8+ PII, 0+ security categories
    ]
    
    results = []
    for file_path, expected_pii, expected_security in test_files:
        result = test_demo_file(file_path, expected_pii, expected_security)
        results.append((file_path, result))
    
    # Test image file separately (logo detection)
    print(f"\n🖼️ Testing Logo Detection: demo_document_with_logos.jpg")
    print("-" * 50)
    
    if os.path.exists("demo_document_with_logos.jpg"):
        try:
            file_processor = FileProcessor()
            logo_results = file_processor.detect_logos_in_image("demo_document_with_logos.jpg")
            
            if 'error' in logo_results:
                print(f"❌ Logo detection failed: {logo_results['error']}")
                results.append(("demo_document_with_logos.jpg", False))
            else:
                detections = logo_results.get('detections', [])
                print(f"✅ Logo detections: {len(detections)}")
                if detections:
                    for detection in detections:
                        print(f"  - {detection.get('template_name', 'Unknown')}: {detection.get('confidence', 0):.2f}")
                results.append(("demo_document_with_logos.jpg", len(detections) > 0))
        except Exception as e:
            print(f"❌ Logo detection error: {str(e)}")
            results.append(("demo_document_with_logos.jpg", False))
    else:
        print("❌ Image file not found")
        results.append(("demo_document_with_logos.jpg", False))
    
    # Summary
    print(f"\n📊 Test Results Summary:")
    print("=" * 30)
    
    passed = 0
    for file_path, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{file_path}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Overall: {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("✅ All demo files working correctly!")
        print("🎉 The VIT Campus Connect system is ready for demonstration!")
    else:
        print("❌ Some tests failed. Check the issues above.")

if __name__ == "__main__":
    main()
