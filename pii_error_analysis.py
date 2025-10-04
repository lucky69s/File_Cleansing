"""
PII Detection Error Analysis and Reporting
Identifies false positives, false negatives, and accuracy issues
"""

import os
import sys
import time
import json
from datetime import datetime
from typing import Dict, List, Tuple
import pandas as pd

# Import our modules
try:
    from pii_detector import PIIDetector
    print("✅ PII Detector imported successfully")
except Exception as e:
    print(f"❌ Import failed: {e}")
    sys.exit(1)

class PIIErrorAnalyzer:
    def __init__(self):
        """Initialize PII error analyzer"""
        self.pii_detector = PIIDetector()
        self.error_report = {
            'timestamp': datetime.now().isoformat(),
            'false_positives': [],
            'false_negatives': [],
            'accuracy_issues': [],
            'pattern_issues': [],
            'recommendations': []
        }
    
    def create_test_cases(self):
        """Create comprehensive test cases for error analysis"""
        return {
            'true_positive_cases': [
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
            ],
            'false_positive_cases': [
                {
                    'text': 'The company reported quarterly earnings of $1.2 million',
                    'expected_pii': [],
                    'expected_types': [],
                    'description': 'Should not detect company names or financial data as PII'
                },
                {
                    'text': 'The meeting is scheduled for 3:00 PM on Monday',
                    'expected_pii': [],
                    'expected_types': [],
                    'description': 'Should not detect time/date as PII'
                },
                {
                    'text': 'The server IP address is 192.168.1.1',
                    'expected_pii': [],
                    'expected_types': [],
                    'description': 'Should not detect server IPs as PII'
                }
            ],
            'false_negative_cases': [
                {
                    'text': 'Dr. Emily Watson from MedCorp Inc. reported the incident',
                    'expected_pii': ['Dr. Emily Watson', 'MedCorp Inc.'],
                    'expected_types': ['name', 'organization'],
                    'description': 'Should detect doctor names and company names'
                },
                {
                    'text': 'The patient John Doe was admitted to the hospital',
                    'expected_pii': ['John Doe'],
                    'expected_types': ['name'],
                    'description': 'Should detect patient names'
                },
                {
                    'text': 'Credit card number 4532-1234-5678-9012 was compromised',
                    'expected_pii': ['4532-1234-5678-9012'],
                    'expected_types': ['credit_card'],
                    'description': 'Should detect credit card numbers'
                }
            ],
            'edge_cases': [
                {
                    'text': 'J. Smith from Acme Inc. reported the issue',
                    'expected_pii': ['J. Smith', 'Acme Inc.'],
                    'expected_types': ['name', 'organization'],
                    'description': 'Abbreviated names and company names'
                },
                {
                    'text': 'The email was sent to john.doe@company.com by admin@system.com',
                    'expected_pii': ['john.doe@company.com', 'admin@system.com'],
                    'expected_types': ['email', 'email'],
                    'description': 'Multiple emails in one sentence'
                },
                {
                    'text': 'Aadhaar number 1234-5678-9012 belongs to the applicant',
                    'expected_pii': ['1234-5678-9012'],
                    'expected_types': ['aadhaar'],
                    'description': 'Aadhaar number detection'
                }
            ]
        }
    
    def analyze_false_positives(self, test_cases):
        """Analyze false positive errors"""
        print("\n🔍 Analyzing False Positives...")
        
        false_positives = []
        
        for i, case in enumerate(test_cases['false_positive_cases']):
            print(f"  Testing false positive case {i+1}: {case['description']}")
            
            # Detect PII
            masked_text, detections = self.pii_detector.detect_and_mask_pii_enhanced(case['text'])
            
            # Check for false positives
            detected_texts = [d['text'] for d in detections]
            detected_types = [d['type'] for d in detections]
            
            if detected_texts:  # False positive found
                false_positives.append({
                    'case_id': i+1,
                    'original_text': case['text'],
                    'description': case['description'],
                    'detected_pii': detected_texts,
                    'detected_types': detected_types,
                    'severity': 'high' if len(detected_texts) > 2 else 'medium'
                })
                
                print(f"    ❌ FALSE POSITIVE: Detected {len(detected_texts)} items")
                for detection in detections:
                    print(f"      - {detection['type']}: {detection['text']}")
            else:
                print(f"    ✅ Correctly ignored non-PII content")
        
        self.error_report['false_positives'] = false_positives
        return false_positives
    
    def analyze_false_negatives(self, test_cases):
        """Analyze false negative errors"""
        print("\n🔍 Analyzing False Negatives...")
        
        false_negatives = []
        
        for i, case in enumerate(test_cases['false_negative_cases']):
            print(f"  Testing false negative case {i+1}: {case['description']}")
            
            # Detect PII
            masked_text, detections = self.pii_detector.detect_and_mask_pii_enhanced(case['text'])
            
            # Check for false negatives
            detected_texts = [d['text'] for d in detections]
            expected_pii = case['expected_pii']
            
            missed_items = []
            for expected in expected_pii:
                if expected not in detected_texts:
                    missed_items.append(expected)
            
            if missed_items:
                false_negatives.append({
                    'case_id': i+1,
                    'original_text': case['text'],
                    'description': case['description'],
                    'expected_pii': expected_pii,
                    'detected_pii': detected_texts,
                    'missed_items': missed_items,
                    'severity': 'high' if len(missed_items) > 1 else 'medium'
                })
                
                print(f"    ❌ FALSE NEGATIVE: Missed {len(missed_items)} items")
                for missed in missed_items:
                    print(f"      - Missed: {missed}")
            else:
                print(f"    ✅ Correctly detected all PII")
        
        self.error_report['false_negatives'] = false_negatives
        return false_negatives
    
    def analyze_pattern_issues(self, test_cases):
        """Analyze pattern-specific issues"""
        print("\n🔍 Analyzing Pattern Issues...")
        
        pattern_issues = []
        
        # Test specific patterns
        pattern_tests = [
            {
                'pattern': 'email',
                'test_cases': [
                    'john.smith@company.com',
                    'user@domain.co.uk',
                    'test.email+tag@example.org'
                ]
            },
            {
                'pattern': 'phone',
                'test_cases': [
                    '(555) 123-4567',
                    '+91-9876543210',
                    '555.123.4567'
                ]
            },
            {
                'pattern': 'name',
                'test_cases': [
                    'John Smith',
                    'Dr. Emily Watson',
                    'J. Smith'
                ]
            }
        ]
        
        for pattern_test in pattern_tests:
            pattern = pattern_test['pattern']
            issues = []
            
            for test_case in pattern_test['test_cases']:
                masked_text, detections = self.pii_detector.detect_and_mask_pii_enhanced(test_case)
                
                # Check if pattern was detected
                detected_types = [d['type'] for d in detections]
                if pattern not in detected_types:
                    issues.append({
                        'test_case': test_case,
                        'expected_type': pattern,
                        'detected_types': detected_types
                    })
            
            if issues:
                pattern_issues.append({
                    'pattern': pattern,
                    'issues': issues,
                    'total_tests': len(pattern_test['test_cases']),
                    'failed_tests': len(issues)
                })
                
                print(f"    ❌ {pattern.upper()} pattern issues: {len(issues)}/{len(pattern_test['test_cases'])} failed")
                for issue in issues:
                    print(f"      - '{issue['test_case']}' not detected as {issue['expected_type']}")
            else:
                print(f"    ✅ {pattern.upper()} pattern working correctly")
        
        self.error_report['pattern_issues'] = pattern_issues
        return pattern_issues
    
    def analyze_accuracy_issues(self, test_cases):
        """Analyze overall accuracy issues"""
        print("\n🔍 Analyzing Accuracy Issues...")
        
        accuracy_issues = []
        
        # Test true positive cases
        for i, case in enumerate(test_cases['true_positive_cases']):
            masked_text, detections = self.pii_detector.detect_and_mask_pii_enhanced(case['text'])
            
            detected_texts = [d['text'] for d in detections]
            expected_pii = case['expected_pii']
            
            # Calculate accuracy metrics
            true_positives = len(set(detected_texts) & set(expected_pii))
            false_positives = len(set(detected_texts) - set(expected_pii))
            false_negatives = len(set(expected_pii) - set(detected_texts))
            
            precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
            recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
            
            if precision < 0.8 or recall < 0.8:
                accuracy_issues.append({
                    'case_id': i+1,
                    'original_text': case['text'],
                    'precision': precision,
                    'recall': recall,
                    'true_positives': true_positives,
                    'false_positives': false_positives,
                    'false_negatives': false_negatives,
                    'severity': 'high' if precision < 0.5 or recall < 0.5 else 'medium'
                })
                
                print(f"    ❌ Accuracy issue in case {i+1}: P={precision:.3f}, R={recall:.3f}")
        
        self.error_report['accuracy_issues'] = accuracy_issues
        return accuracy_issues
    
    def generate_recommendations(self):
        """Generate recommendations based on error analysis"""
        print("\n💡 Generating Recommendations...")
        
        recommendations = []
        
        # Analyze false positives
        if self.error_report['false_positives']:
            recommendations.append({
                'category': 'False Positives',
                'issue': f"Found {len(self.error_report['false_positives'])} false positive cases",
                'recommendation': 'Refine regex patterns to reduce false positives. Consider adding negative lookahead patterns.',
                'priority': 'high'
            })
        
        # Analyze false negatives
        if self.error_report['false_negatives']:
            recommendations.append({
                'category': 'False Negatives',
                'issue': f"Found {len(self.error_report['false_negatives'])} false negative cases",
                'recommendation': 'Improve pattern coverage and add more comprehensive regex patterns.',
                'priority': 'high'
            })
        
        # Analyze pattern issues
        if self.error_report['pattern_issues']:
            for pattern_issue in self.error_report['pattern_issues']:
                recommendations.append({
                    'category': 'Pattern Issues',
                    'issue': f"{pattern_issue['pattern']} pattern has {pattern_issue['failed_tests']}/{pattern_issue['total_tests']} failures",
                    'recommendation': f"Review and improve {pattern_issue['pattern']} detection patterns.",
                    'priority': 'medium'
                })
        
        # Analyze accuracy issues
        if self.error_report['accuracy_issues']:
            recommendations.append({
                'category': 'Accuracy Issues',
                'issue': f"Found {len(self.error_report['accuracy_issues'])} accuracy issues",
                'recommendation': 'Consider implementing confidence scoring and threshold tuning.',
                'priority': 'medium'
            })
        
        # General recommendations
        recommendations.extend([
            {
                'category': 'General',
                'issue': 'Overall system performance',
                'recommendation': 'Implement machine learning-based PII detection for better accuracy.',
                'priority': 'low'
            },
            {
                'category': 'General',
                'issue': 'Context awareness',
                'recommendation': 'Improve context-aware detection using NLP techniques.',
                'priority': 'medium'
            }
        ])
        
        self.error_report['recommendations'] = recommendations
        return recommendations
    
    def run_comprehensive_analysis(self):
        """Run comprehensive PII error analysis"""
        print("🚀 Starting Comprehensive PII Error Analysis...")
        print("=" * 60)
        
        # Create test cases
        test_cases = self.create_test_cases()
        
        # Run all analyses
        false_positives = self.analyze_false_positives(test_cases)
        false_negatives = self.analyze_false_negatives(test_cases)
        pattern_issues = self.analyze_pattern_issues(test_cases)
        accuracy_issues = self.analyze_accuracy_issues(test_cases)
        recommendations = self.generate_recommendations()
        
        # Generate summary
        self.generate_summary_report()
        
        return self.error_report
    
    def generate_summary_report(self):
        """Generate summary report"""
        print("\n📊 PII ERROR ANALYSIS SUMMARY")
        print("=" * 60)
        
        # Count issues by category
        fp_count = len(self.error_report['false_positives'])
        fn_count = len(self.error_report['false_negatives'])
        pattern_count = len(self.error_report['pattern_issues'])
        accuracy_count = len(self.error_report['accuracy_issues'])
        
        print(f"False Positives: {fp_count}")
        print(f"False Negatives: {fn_count}")
        print(f"Pattern Issues: {pattern_count}")
        print(f"Accuracy Issues: {accuracy_count}")
        
        # Show top recommendations
        high_priority = [r for r in self.error_report['recommendations'] if r['priority'] == 'high']
        medium_priority = [r for r in self.error_report['recommendations'] if r['priority'] == 'medium']
        
        print(f"\nHigh Priority Issues: {len(high_priority)}")
        for rec in high_priority:
            print(f"  - {rec['category']}: {rec['issue']}")
        
        print(f"\nMedium Priority Issues: {len(medium_priority)}")
        for rec in medium_priority:
            print(f"  - {rec['category']}: {rec['issue']}")
        
        # Save detailed report
        report_filename = f"pii_error_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_filename, 'w') as f:
            json.dump(self.error_report, f, indent=2)
        
        print(f"\n📄 Detailed error report saved to: {report_filename}")
        
        return report_filename

def main():
    """Main function to run PII error analysis"""
    print("🔍 PII Detection Error Analysis")
    print("=" * 60)
    
    # Initialize analyzer
    analyzer = PIIErrorAnalyzer()
    
    # Run comprehensive analysis
    error_report = analyzer.run_comprehensive_analysis()
    
    print("\n✅ PII error analysis completed!")
    print("Check the generated report for detailed error information.")

if __name__ == "__main__":
    main()
