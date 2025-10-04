"""
Model Accuracy Testing for VIT File Cleansing System
Tests PII detection, YOLOv8, OCR, and security analysis accuracy
"""

import os
import sys
import time
import json
import cv2
import numpy as np
from typing import Dict, List, Tuple
import pandas as pd
from datetime import datetime

# Import our modules
from pii_detector import PIIDetector
from yolo_logo_detector import YOLOLogoDetector
from content_analyzer import ContentAnalyzer
from file_processor import FileProcessor

class ModelAccuracyTest:
    def __init__(self):
        """Initialize accuracy testing"""
        self.results = {}
        
        # Initialize components
        try:
            self.pii_detector = PIIDetector()
            self.yolo_detector = YOLOLogoDetector()
            self.content_analyzer = ContentAnalyzer()
            self.file_processor = FileProcessor()
            print("✅ All models loaded successfully")
        except Exception as e:
            print(f"❌ Model loading failed: {e}")
            sys.exit(1)
    
    def test_pii_detection_accuracy(self):
        """Test PII detection with known samples"""
        print("\n🔍 Testing PII Detection Accuracy...")
        
        # Test samples with expected results
        test_samples = [
            {
                'text': 'John Smith, email: john.smith@acmecorp.com, phone: (555) 123-4567, SSN: 123-45-6789',
                'expected_pii': ['john.smith@acmecorp.com', '(555) 123-4567', '123-45-6789', 'John Smith'],
                'expected_types': ['email', 'phone', 'ssn', 'name']
            },
            {
                'text': 'Contact Sarah Johnson at sarah.j@techcorp.com or call +91-9876543210. Aadhaar: 1234-5678-9012',
                'expected_pii': ['sarah.j@techcorp.com', '+91-9876543210', '1234-5678-9012', 'Sarah Johnson'],
                'expected_types': ['email', 'phone', 'aadhaar', 'name']
            },
            {
                'text': 'Employee: Michael Brown, Address: 123 Business Ave, New York, NY 10001, Credit Card: 4532-1234-5678-9012',
                'expected_pii': ['Michael Brown', '123 Business Ave, New York, NY 10001', '4532-1234-5678-9012'],
                'expected_types': ['name', 'address', 'credit_card']
            },
            {
                'text': 'Dr. Emily Watson from MedCorp Inc. reported incident at 456 Healthcare St, Boston, MA 02101',
                'expected_pii': ['Dr. Emily Watson', 'MedCorp Inc.', '456 Healthcare St, Boston, MA 02101'],
                'expected_types': ['name', 'organization', 'address']
            }
        ]
        
        results = {
            'total_tests': len(test_samples),
            'correct_detections': 0,
            'false_positives': 0,
            'false_negatives': 0,
            'precision': 0,
            'recall': 0,
            'f1_score': 0,
            'detailed_results': []
        }
        
        for i, sample in enumerate(test_samples):
            print(f"  Testing sample {i+1}...")
            
            # Detect PII
            masked_text, detections = self.pii_detector.detect_and_mask_pii_enhanced(sample['text'])
            
            # Extract detected texts and types
            detected_texts = [d['text'] for d in detections]
            detected_types = [d['type'] for d in detections]
            
            # Calculate metrics
            true_positives = len(set(detected_texts) & set(sample['expected_pii']))
            false_positives = len(set(detected_texts) - set(sample['expected_pii']))
            false_negatives = len(set(sample['expected_pii']) - set(detected_texts))
            
            results['correct_detections'] += true_positives
            results['false_positives'] += false_positives
            results['false_negatives'] += false_negatives
            
            # Store detailed results
            results['detailed_results'].append({
                'sample_id': i+1,
                'original_text': sample['text'],
                'masked_text': masked_text,
                'expected_pii': sample['expected_pii'],
                'detected_pii': detected_texts,
                'expected_types': sample['expected_types'],
                'detected_types': detected_types,
                'true_positives': true_positives,
                'false_positives': false_positives,
                'false_negatives': false_negatives,
                'precision': true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0,
                'recall': true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
            })
        
        # Calculate overall metrics
        if results['correct_detections'] + results['false_positives'] > 0:
            results['precision'] = results['correct_detections'] / (results['correct_detections'] + results['false_positives'])
        if results['correct_detections'] + results['false_negatives'] > 0:
            results['recall'] = results['correct_detections'] / (results['correct_detections'] + results['false_negatives'])
        if results['precision'] + results['recall'] > 0:
            results['f1_score'] = 2 * (results['precision'] * results['recall']) / (results['precision'] + results['recall'])
        
        print(f"✅ PII Detection Results:")
        print(f"   Precision: {results['precision']:.3f}")
        print(f"   Recall: {results['recall']:.3f}")
        print(f"   F1 Score: {results['f1_score']:.3f}")
        print(f"   True Positives: {results['correct_detections']}")
        print(f"   False Positives: {results['false_positives']}")
        print(f"   False Negatives: {results['false_negatives']}")
        
        return results
    
    def test_yolo_detection_accuracy(self):
        """Test YOLOv8 object detection"""
        print("\n🎯 Testing YOLOv8 Object Detection...")
        
        results = {
            'total_detections': 0,
            'detection_confidence': [],
            'detected_classes': [],
            'processing_time': 0,
            'success': False,
            'error': None
        }
        
        try:
            # Create a test image with known objects
            test_image = self.create_test_image_with_objects()
            test_image_path = 'yolo_test_image.jpg'
            cv2.imwrite(test_image_path, test_image)
            
            start_time = time.time()
            
            # Test logo detection
            logo_detections = self.yolo_detector.detect_logos(test_image_path)
            results['total_detections'] = len(logo_detections)
            results['detected_classes'] = [d['class_name'] for d in logo_detections]
            results['detection_confidence'] = [d['confidence'] for d in logo_detections]
            
            # Test privacy-sensitive content detection
            privacy_detections = self.yolo_detector.detect_privacy_sensitive_content(test_image_path)
            
            results['processing_time'] = time.time() - start_time
            results['success'] = True
            
            print(f"✅ YOLOv8 Detection Results:")
            print(f"   Total detections: {results['total_detections']}")
            print(f"   Privacy-sensitive: {len(privacy_detections)}")
            print(f"   Processing time: {results['processing_time']:.3f}s")
            print(f"   Detected classes: {results['detected_classes']}")
            if results['detection_confidence']:
                print(f"   Average confidence: {np.mean(results['detection_confidence']):.3f}")
            
            # Clean up test image
            os.remove(test_image_path)
            
        except Exception as e:
            print(f"❌ YOLOv8 testing failed: {e}")
            results['error'] = str(e)
        
        return results
    
    def create_test_image_with_objects(self):
        """Create a test image with various objects"""
        # Create a 800x600 image
        image = np.ones((600, 800, 3), dtype=np.uint8) * 255
        
        # Add some text
        cv2.putText(image, "John Smith", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)
        cv2.putText(image, "john.smith@company.com", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        
        # Add some shapes that might be detected as objects
        cv2.rectangle(image, (300, 50), (500, 200), (0, 255, 0), -1)  # Green rectangle
        cv2.circle(image, (600, 150), 80, (255, 0, 0), -1)  # Blue circle
        cv2.rectangle(image, (100, 300), (300, 500), (0, 0, 255), -1)  # Red rectangle
        
        # Add some text in different areas
        cv2.putText(image, "Phone: (555) 123-4567", (50, 250), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(image, "Address: 123 Main St", (50, 300), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        
        return image
    
    def test_security_analysis_accuracy(self):
        """Test security content analysis"""
        print("\n🛡️ Testing Security Content Analysis...")
        
        # Test samples with expected security content
        test_samples = [
            {
                'text': 'Firewall Rules: allow tcp 192.168.1.0/24 any, deny tcp any 10.0.0.0/8',
                'expected_security': ['allow tcp 192.168.1.0/24 any', 'deny tcp any 10.0.0.0/8'],
                'expected_types': ['firewall_rules']
            },
            {
                'text': 'IAM Policy: user john.doe group administrators, policy admin-role allow read-write',
                'expected_security': ['user john.doe group administrators', 'policy admin-role allow read-write'],
                'expected_types': ['iam_policies']
            },
            {
                'text': 'Security Alert: alert 192.168.1.100 attempted intrusion, threat detected',
                'expected_security': ['alert 192.168.1.100 attempted intrusion', 'threat detected'],
                'expected_types': ['ids_ips_logs', 'security_incidents']
            },
            {
                'text': 'Network Config: interface eth0, ip address 192.168.1.1, subnet 192.168.1.0/24',
                'expected_security': ['interface eth0', 'ip address 192.168.1.1', 'subnet 192.168.1.0/24'],
                'expected_types': ['network_configs']
            }
        ]
        
        results = {
            'total_tests': len(test_samples),
            'correct_detections': 0,
            'false_positives': 0,
            'false_negatives': 0,
            'precision': 0,
            'recall': 0,
            'f1_score': 0,
            'detailed_results': []
        }
        
        for i, sample in enumerate(test_samples):
            print(f"  Testing security sample {i+1}...")
            
            # Analyze security content
            analysis = self.content_analyzer.analyze_content(sample['text'])
            
            # Extract all found security content
            found_content = []
            for category, findings in analysis.items():
                if isinstance(findings, list):
                    found_content.extend(findings)
            
            # Calculate metrics
            true_positives = len(set(found_content) & set(sample['expected_security']))
            false_positives = len(set(found_content) - set(sample['expected_security']))
            false_negatives = len(set(sample['expected_security']) - set(found_content))
            
            results['correct_detections'] += true_positives
            results['false_positives'] += false_positives
            results['false_negatives'] += false_negatives
            
            # Store detailed results
            results['detailed_results'].append({
                'sample_id': i+1,
                'original_text': sample['text'],
                'expected_security': sample['expected_security'],
                'detected_security': found_content,
                'analysis_results': analysis,
                'true_positives': true_positives,
                'false_positives': false_positives,
                'false_negatives': false_negatives
            })
        
        # Calculate overall metrics
        if results['correct_detections'] + results['false_positives'] > 0:
            results['precision'] = results['correct_detections'] / (results['correct_detections'] + results['false_positives'])
        if results['correct_detections'] + results['false_negatives'] > 0:
            results['recall'] = results['correct_detections'] / (results['correct_detections'] + results['false_negatives'])
        if results['precision'] + results['recall'] > 0:
            results['f1_score'] = 2 * (results['precision'] * results['recall']) / (results['precision'] + results['recall'])
        
        print(f"✅ Security Analysis Results:")
        print(f"   Precision: {results['precision']:.3f}")
        print(f"   Recall: {results['recall']:.3f}")
        print(f"   F1 Score: {results['f1_score']:.3f}")
        print(f"   True Positives: {results['correct_detections']}")
        print(f"   False Positives: {results['false_positives']}")
        print(f"   False Negatives: {results['false_negatives']}")
        
        return results
    
    def test_ocr_accuracy(self):
        """Test OCR text extraction"""
        print("\n📝 Testing OCR Text Extraction...")
        
        results = {
            'text_extracted': '',
            'extraction_success': False,
            'processing_time': 0,
            'error': None
        }
        
        try:
            # Create a test image with clear text
            test_image = self.create_test_image_with_text()
            test_image_path = 'ocr_test_image.jpg'
            cv2.imwrite(test_image_path, test_image)
            
            start_time = time.time()
            
            # Test OCR extraction
            extracted_text = self.file_processor._process_image(test_image_path)
            
            results['text_extracted'] = extracted_text
            results['extraction_success'] = len(extracted_text.strip()) > 0
            results['processing_time'] = time.time() - start_time
            
            print(f"✅ OCR Extraction Results:")
            print(f"   Success: {results['extraction_success']}")
            print(f"   Processing time: {results['processing_time']:.3f}s")
            print(f"   Extracted text: {extracted_text[:100]}...")
            
            # Clean up test image
            os.remove(test_image_path)
            
        except Exception as e:
            print(f"❌ OCR testing failed: {e}")
            results['error'] = str(e)
        
        return results
    
    def create_test_image_with_text(self):
        """Create a test image with clear text for OCR"""
        # Create a 600x400 image with white background
        image = np.ones((400, 600, 3), dtype=np.uint8) * 255
        
        # Add clear, readable text
        cv2.putText(image, "John Smith", (50, 80), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)
        cv2.putText(image, "john.smith@company.com", (50, 130), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(image, "Phone: (555) 123-4567", (50, 180), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(image, "Address: 123 Main Street", (50, 230), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(image, "City: New York, NY 10001", (50, 280), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        cv2.putText(image, "SSN: 123-45-6789", (50, 330), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
        
        return image
    
    def run_all_tests(self):
        """Run all accuracy tests"""
        print("🚀 Starting Model Accuracy Testing...")
        print("=" * 60)
        
        # Run all tests
        test_results = {}
        
        test_results['pii_detection'] = self.test_pii_detection_accuracy()
        test_results['yolo_detection'] = self.test_yolo_detection_accuracy()
        test_results['security_analysis'] = self.test_security_analysis_accuracy()
        test_results['ocr_extraction'] = self.test_ocr_accuracy()
        
        # Generate summary report
        self.generate_summary_report(test_results)
        
        return test_results
    
    def generate_summary_report(self, test_results):
        """Generate summary report of all tests"""
        print("\n📊 MODEL ACCURACY SUMMARY")
        print("=" * 60)
        
        # Calculate overall metrics
        total_precision = 0
        total_recall = 0
        total_f1 = 0
        valid_metrics = 0
        
        for test_name, results in test_results.items():
            if 'precision' in results and 'recall' in results and 'f1_score' in results:
                total_precision += results['precision']
                total_recall += results['recall']
                total_f1 += results['f1_score']
                valid_metrics += 1
                
                print(f"{test_name.upper():<20} | P: {results['precision']:.3f} | R: {results['recall']:.3f} | F1: {results['f1_score']:.3f}")
        
        if valid_metrics > 0:
            avg_precision = total_precision / valid_metrics
            avg_recall = total_recall / valid_metrics
            avg_f1 = total_f1 / valid_metrics
            
            print(f"\nOVERALL AVERAGE     | P: {avg_precision:.3f} | R: {avg_recall:.3f} | F1: {avg_f1:.3f}")
            
            # Generate recommendations
            print("\n💡 RECOMMENDATIONS:")
            if avg_f1 < 0.7:
                print("   - Consider improving model training data")
            if avg_precision < 0.8:
                print("   - High false positive rate - tune detection thresholds")
            if avg_recall < 0.8:
                print("   - High false negative rate - improve detection patterns")
            
            # Save detailed report
            report = {
                'timestamp': datetime.now().isoformat(),
                'test_results': test_results,
                'overall_metrics': {
                    'average_precision': avg_precision,
                    'average_recall': avg_recall,
                    'average_f1_score': avg_f1
                }
            }
            
            report_filename = f"model_accuracy_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            with open(report_filename, 'w') as f:
                json.dump(report, f, indent=2)
            
            print(f"\n📄 Detailed report saved to: {report_filename}")

def main():
    """Main function to run accuracy tests"""
    print("🔒 VIT File Cleansing System - Model Accuracy Testing")
    print("=" * 60)
    
    # Initialize test suite
    test_suite = ModelAccuracyTest()
    
    # Run all tests
    results = test_suite.run_all_tests()
    
    print("\n✅ Model accuracy testing completed!")
    print("Check the generated report for detailed results.")

if __name__ == "__main__":
    main()
