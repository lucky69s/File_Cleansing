"""
Test PII Detection Improvements
Validates fixes for false positives and false negatives
"""

import os
import sys
import time
import json
from datetime import datetime

# Import improved PII detector
try:
    from pii_detector_improved import ImprovedPIIDetector
    print("✅ Improved PII Detector imported successfully")
except Exception as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)

def test_false_positive_fixes():
    """Test fixes for false positive issues"""
    print("\n🔍 Testing False Positive Fixes...")
    
    improved_detector = ImprovedPIIDetector()
    
    # Test cases that previously caused false positives
    test_cases = [
        {
            'text': 'The company reported quarterly earnings of $1.2 million',
            'expected_detections': 0,
            'description': 'Company financial data should not be detected as PII'
        },
        {
            'text': 'The server IP address is 192.168.1.1',
            'expected_detections': 0,
            'description': 'Server IP should not be detected as PII'
        },
        {
            'text': 'The meeting is scheduled for 3:00 PM on Monday',
            'expected_detections': 0,
            'description': 'Time/date should not be detected as PII'
        }
    ]
    
    results = []
    for i, case in enumerate(test_cases):
        print(f"  Testing case {i+1}: {case['description']}")
        
        masked_text, detections = improved_detector.detect_and_mask_pii_enhanced(case['text'])
        
        actual_detections = len(detections)
        expected_detections = case['expected_detections']
        
        if actual_detections == expected_detections:
            print(f"    ✅ PASS: {actual_detections} detections (expected {expected_detections})")
            results.append({'case': i+1, 'status': 'PASS', 'detections': actual_detections})
        else:
            print(f"    ❌ FAIL: {actual_detections} detections (expected {expected_detections})")
            for detection in detections:
                print(f"      - {detection['type']}: {detection['text']}")
            results.append({'case': i+1, 'status': 'FAIL', 'detections': actual_detections})
    
    return results

def test_false_negative_fixes():
    """Test fixes for false negative issues"""
    print("\n🔍 Testing False Negative Fixes...")
    
    improved_detector = ImprovedPIIDetector()
    
    # Test cases that previously caused false negatives
    test_cases = [
        {
            'text': 'Dr. Emily Watson from MedCorp Inc. reported the incident',
            'expected_detections': 2,
            'description': 'Should detect doctor name and company name'
        },
        {
            'text': 'Credit card number 4532-1234-5678-9012 was compromised',
            'expected_detections': 1,
            'description': 'Should detect credit card number'
        },
        {
            'text': 'The patient John Doe was admitted to the hospital',
            'expected_detections': 1,
            'description': 'Should detect patient name'
        }
    ]
    
    results = []
    for i, case in enumerate(test_cases):
        print(f"  Testing case {i+1}: {case['description']}")
        
        masked_text, detections = improved_detector.detect_and_mask_pii_enhanced(case['text'])
        
        actual_detections = len(detections)
        expected_detections = case['expected_detections']
        
        if actual_detections >= expected_detections:
            print(f"    ✅ PASS: {actual_detections} detections (expected {expected_detections})")
            for detection in detections:
                print(f"      - {detection['type']}: {detection['text']}")
            results.append({'case': i+1, 'status': 'PASS', 'detections': actual_detections})
        else:
            print(f"    ❌ FAIL: {actual_detections} detections (expected {expected_detections})")
            for detection in detections:
                print(f"      - {detection['type']}: {detection['text']}")
            results.append({'case': i+1, 'status': 'FAIL', 'detections': actual_detections})
    
    return results

def test_accuracy_improvements():
    """Test overall accuracy improvements"""
    print("\n🔍 Testing Accuracy Improvements...")
    
    improved_detector = ImprovedPIIDetector()
    
    # Test cases with known expected results
    test_cases = [
        {
            'text': 'John Smith, email: john.smith@acmecorp.com, phone: (555) 123-4567',
            'expected_pii': ['John Smith', 'john.smith@acmecorp.com', '(555) 123-4567'],
            'expected_types': ['name', 'email', 'phone']
        },
        {
            'text': 'Contact Sarah Johnson at sarah.j@techcorp.com or call +91-9876543210',
            'expected_pii': ['Sarah Johnson', 'sarah.j@techcorp.com', '+91-9876543210'],
            'expected_types': ['name', 'email', 'phone']
        },
        {
            'text': 'Employee: Michael Brown, SSN: 123-45-6789, Address: 123 Business Ave',
            'expected_pii': ['Michael Brown', '123-45-6789', '123 Business Ave'],
            'expected_types': ['name', 'ssn', 'address']
        }
    ]
    
    results = []
    for i, case in enumerate(test_cases):
        print(f"  Testing case {i+1}...")
        
        masked_text, detections = improved_detector.detect_and_mask_pii_enhanced(case['text'])
        
        # Calculate accuracy metrics
        detected_texts = [d['text'] for d in detections]
        expected_pii = case['expected_pii']
        
        true_positives = len(set(detected_texts) & set(expected_pii))
        false_positives = len(set(detected_texts) - set(expected_pii))
        false_negatives = len(set(expected_pii) - set(detected_texts))
        
        precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
        recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
        f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        print(f"    Precision: {precision:.3f}, Recall: {recall:.3f}, F1: {f1_score:.3f}")
        print(f"    True Positives: {true_positives}, False Positives: {false_positives}, False Negatives: {false_negatives}")
        
        results.append({
            'case': i+1,
            'precision': precision,
            'recall': recall,
            'f1_score': f1_score,
            'true_positives': true_positives,
            'false_positives': false_positives,
            'false_negatives': false_negatives
        })
    
    return results

def run_comprehensive_test():
    """Run comprehensive test of PII improvements"""
    print("🚀 Testing PII Detection Improvements...")
    print("=" * 60)
    
    # Run all tests
    false_positive_results = test_false_positive_fixes()
    false_negative_results = test_false_negative_fixes()
    accuracy_results = test_accuracy_improvements()
    
    # Generate summary
    print("\n📊 IMPROVEMENT TEST SUMMARY")
    print("=" * 60)
    
    # False positive results
    fp_passed = sum(1 for r in false_positive_results if r['status'] == 'PASS')
    fp_total = len(false_positive_results)
    print(f"False Positive Fixes: {fp_passed}/{fp_total} passed")
    
    # False negative results
    fn_passed = sum(1 for r in false_negative_results if r['status'] == 'PASS')
    fn_total = len(false_negative_results)
    print(f"False Negative Fixes: {fn_passed}/{fn_total} passed")
    
    # Accuracy results
    if accuracy_results:
        avg_precision = sum(r['precision'] for r in accuracy_results) / len(accuracy_results)
        avg_recall = sum(r['recall'] for r in accuracy_results) / len(accuracy_results)
        avg_f1 = sum(r['f1_score'] for r in accuracy_results) / len(accuracy_results)
        
        print(f"Average Precision: {avg_precision:.3f}")
        print(f"Average Recall: {avg_recall:.3f}")
        print(f"Average F1 Score: {avg_f1:.3f}")
    
    # Overall assessment
    total_tests = fp_total + fn_total
    total_passed = fp_passed + fn_passed
    
    print(f"\nOverall: {total_passed}/{total_tests} tests passed")
    
    if total_passed == total_tests:
        print("✅ All improvements working correctly!")
    else:
        print("⚠️ Some improvements need further refinement")
    
    # Save detailed results
    report = {
        'timestamp': datetime.now().isoformat(),
        'false_positive_results': false_positive_results,
        'false_negative_results': false_negative_results,
        'accuracy_results': accuracy_results,
        'summary': {
            'total_tests': total_tests,
            'passed_tests': total_passed,
            'success_rate': total_passed / total_tests if total_tests > 0 else 0
        }
    }
    
    report_filename = f"pii_improvement_test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(report_filename, 'w') as f:
        json.dump(report, f, indent=2)
    
    print(f"\n📄 Detailed report saved to: {report_filename}")
    
    return report

if __name__ == "__main__":
    print("🔍 PII Detection Improvement Testing")
    print("=" * 60)
    
    try:
        results = run_comprehensive_test()
        print("\n✅ PII improvement testing completed!")
    except Exception as e:
        print(f"\n❌ Testing failed: {e}")
        sys.exit(1)
