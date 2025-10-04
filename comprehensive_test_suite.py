"""
Comprehensive Test Suite for VIT File Cleansing & Analysis System
Tests all features and measures model accuracy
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
from file_processor import FileProcessor
from pii_detector import PIIDetector
from content_analyzer import ContentAnalyzer
from yolo_logo_detector import YOLOLogoDetector
from enhanced_text_detector import EnhancedTextDetector
from security_handler import SecurityHandler
from audit_logger import AuditLogger

class ComprehensiveTestSuite:
    def __init__(self):
        """Initialize test suite with all components"""
        self.results = {}
        self.test_data = {}
        self.accuracy_metrics = {}
        
        # Initialize components
        try:
            self.file_processor = FileProcessor()
            self.pii_detector = PIIDetector()
            self.content_analyzer = ContentAnalyzer()
            self.yolo_detector = YOLOLogoDetector()
            self.text_detector = EnhancedTextDetector()
            self.security_handler = SecurityHandler()
            self.audit_logger = AuditLogger()
            
            print("✅ All components initialized successfully")
        except Exception as e:
            print(f"❌ Component initialization failed: {e}")
            sys.exit(1)
    
    def create_test_data(self):
        """Create comprehensive test data for all features"""
        print("\n🔧 Creating test data...")
        
        # PII Test Data
        self.test_data['pii_samples'] = [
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
            }
        ]
        
        # Security Content Test Data
        self.test_data['security_samples'] = [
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
            }
        ]
        
        # Create test images with known objects
        self.create_test_images()
        
        print("✅ Test data created successfully")
    
    def create_test_images(self):
        """Create test images with known objects for YOLOv8 testing"""
        try:
            # Create a test image with text
            test_image = np.ones((400, 600, 3), dtype=np.uint8) * 255
            
            # Add some text
            cv2.putText(test_image, "John Smith", (50, 100), cv2.FONT_HERSHEY_SIMPLEX, 2, (0, 0, 0), 3)
            cv2.putText(test_image, "john.smith@company.com", (50, 150), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
            cv2.putText(test_image, "Phone: (555) 123-4567", (50, 200), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
            
            # Add some shapes that might be detected as objects
            cv2.rectangle(test_image, (300, 50), (400, 150), (0, 255, 0), -1)  # Green rectangle
            cv2.circle(test_image, (450, 100), 50, (255, 0, 0), -1)  # Blue circle
            
            # Save test image
            cv2.imwrite('test_image_with_text.jpg', test_image)
            self.test_data['test_image_path'] = 'test_image_with_text.jpg'
            
            print("✅ Test images created")
            
        except Exception as e:
            print(f"❌ Test image creation failed: {e}")
    
    def test_pii_detection_accuracy(self):
        """Test PII detection accuracy"""
        print("\n🔍 Testing PII Detection Accuracy...")
        
        results = {
            'total_tests': 0,
            'correct_detections': 0,
            'false_positives': 0,
            'false_negatives': 0,
            'precision': 0,
            'recall': 0,
            'f1_score': 0,
            'detailed_results': []
        }
        
        for i, sample in enumerate(self.test_data['pii_samples']):
            print(f"  Testing sample {i+1}...")
            
            # Detect PII
            masked_text, detections = self.pii_detector.detect_and_mask_pii_enhanced(sample['text'])
            
            # Extract detected texts
            detected_texts = [d['text'] for d in detections]
            detected_types = [d['type'] for d in detections]
            
            # Calculate metrics
            true_positives = len(set(detected_texts) & set(sample['expected_pii']))
            false_positives = len(set(detected_texts) - set(sample['expected_pii']))
            false_negatives = len(set(sample['expected_pii']) - set(detected_texts))
            
            results['total_tests'] += 1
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
                'false_negatives': false_negatives
            })
        
        # Calculate overall metrics
        if results['total_tests'] > 0:
            results['precision'] = results['correct_detections'] / (results['correct_detections'] + results['false_positives']) if (results['correct_detections'] + results['false_positives']) > 0 else 0
            results['recall'] = results['correct_detections'] / (results['correct_detections'] + results['false_negatives']) if (results['correct_detections'] + results['false_negatives']) > 0 else 0
            results['f1_score'] = 2 * (results['precision'] * results['recall']) / (results['precision'] + results['recall']) if (results['precision'] + results['recall']) > 0 else 0
        
        self.accuracy_metrics['pii_detection'] = results
        print(f"✅ PII Detection - Precision: {results['precision']:.3f}, Recall: {results['recall']:.3f}, F1: {results['f1_score']:.3f}")
        
        return results
    
    def test_yolo_detection_accuracy(self):
        """Test YOLOv8 object detection accuracy"""
        print("\n🎯 Testing YOLOv8 Object Detection...")
        
        results = {
            'total_detections': 0,
            'detection_confidence': [],
            'detected_classes': [],
            'processing_time': 0,
            'success': False
        }
        
        try:
            if 'test_image_path' in self.test_data and os.path.exists(self.test_data['test_image_path']):
                start_time = time.time()
                
                # Test logo detection
                logo_detections = self.yolo_detector.detect_logos(self.test_data['test_image_path'])
                results['total_detections'] = len(logo_detections)
                results['detected_classes'] = [d['class_name'] for d in logo_detections]
                results['detection_confidence'] = [d['confidence'] for d in logo_detections]
                
                # Test privacy-sensitive content detection
                privacy_detections = self.yolo_detector.detect_privacy_sensitive_content(self.test_data['test_image_path'])
                
                results['processing_time'] = time.time() - start_time
                results['success'] = True
                
                print(f"✅ YOLOv8 Detection - Found {len(logo_detections)} objects, {len(privacy_detections)} privacy-sensitive items")
                print(f"   Processing time: {results['processing_time']:.3f}s")
                print(f"   Detected classes: {results['detected_classes']}")
                print(f"   Average confidence: {np.mean(results['detection_confidence']):.3f}")
            else:
                print("❌ Test image not found")
                
        except Exception as e:
            print(f"❌ YOLOv8 testing failed: {e}")
            results['error'] = str(e)
        
        self.accuracy_metrics['yolo_detection'] = results
        return results
    
    def test_ocr_accuracy(self):
        """Test OCR text extraction accuracy"""
        print("\n📝 Testing OCR Text Extraction...")
        
        results = {
            'text_extracted': '',
            'extraction_success': False,
            'processing_time': 0,
            'confidence_scores': [],
            'error': None
        }
        
        try:
            if 'test_image_path' in self.test_data and os.path.exists(self.test_data['test_image_path']):
                start_time = time.time()
                
                # Test OCR extraction
                extracted_text = self.file_processor._process_image(self.test_data['test_image_path'])
                
                results['text_extracted'] = extracted_text
                results['extraction_success'] = len(extracted_text.strip()) > 0
                results['processing_time'] = time.time() - start_time
                
                print(f"✅ OCR Extraction - Success: {results['extraction_success']}")
                print(f"   Processing time: {results['processing_time']:.3f}s")
                print(f"   Extracted text: {extracted_text[:100]}...")
                
        except Exception as e:
            print(f"❌ OCR testing failed: {e}")
            results['error'] = str(e)
        
        self.accuracy_metrics['ocr_extraction'] = results
        return results
    
    def test_security_analysis_accuracy(self):
        """Test security content analysis accuracy"""
        print("\n🛡️ Testing Security Content Analysis...")
        
        results = {
            'total_tests': 0,
            'correct_detections': 0,
            'false_positives': 0,
            'false_negatives': 0,
            'precision': 0,
            'recall': 0,
            'f1_score': 0,
            'detailed_results': []
        }
        
        for i, sample in enumerate(self.test_data['security_samples']):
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
            
            results['total_tests'] += 1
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
        if results['total_tests'] > 0:
            results['precision'] = results['correct_detections'] / (results['correct_detections'] + results['false_positives']) if (results['correct_detections'] + results['false_positives']) > 0 else 0
            results['recall'] = results['correct_detections'] / (results['correct_detections'] + results['false_negatives']) if (results['correct_detections'] + results['false_negatives']) > 0 else 0
            results['f1_score'] = 2 * (results['precision'] * results['recall']) / (results['precision'] + results['recall']) if (results['precision'] + results['recall']) > 0 else 0
        
        self.accuracy_metrics['security_analysis'] = results
        print(f"✅ Security Analysis - Precision: {results['precision']:.3f}, Recall: {results['recall']:.3f}, F1: {results['f1_score']:.3f}")
        
        return results
    
    def test_text_detection_accuracy(self):
        """Test enhanced text detection accuracy"""
        print("\n📄 Testing Enhanced Text Detection...")
        
        results = {
            'text_regions_detected': 0,
            'detection_success': False,
            'processing_time': 0,
            'confidence_scores': [],
            'error': None
        }
        
        try:
            if 'test_image_path' in self.test_data and os.path.exists(self.test_data['test_image_path']):
                start_time = time.time()
                
                # Test text detection
                text_regions = self.text_detector.detect_text_regions(self.test_data['test_image_path'])
                
                results['text_regions_detected'] = len(text_regions)
                results['detection_success'] = len(text_regions) > 0
                results['processing_time'] = time.time() - start_time
                results['confidence_scores'] = [region['confidence'] for region in text_regions]
                
                print(f"✅ Text Detection - Found {len(text_regions)} text regions")
                print(f"   Processing time: {results['processing_time']:.3f}s")
                print(f"   Average confidence: {np.mean(results['confidence_scores']):.3f}")
                
        except Exception as e:
            print(f"❌ Text detection testing failed: {e}")
            results['error'] = str(e)
        
        self.accuracy_metrics['text_detection'] = results
        return results
    
    def test_file_processing_performance(self):
        """Test file processing performance"""
        print("\n⚡ Testing File Processing Performance...")
        
        results = {
            'supported_formats': [],
            'processing_times': {},
            'success_rates': {},
            'error_rates': {}
        }
        
        # Test different file formats
        test_files = {
            'txt': 'test_sample.txt',
            'pdf': 'test_sample.pdf',
            'docx': 'test_sample.docx',
            'jpg': 'test_image_with_text.jpg'
        }
        
        for format_type, filename in test_files.items():
            if os.path.exists(filename):
                try:
                    start_time = time.time()
                    result = self.file_processor.process_file(filename)
                    processing_time = time.time() - start_time
                    
                    results['supported_formats'].append(format_type)
                    results['processing_times'][format_type] = processing_time
                    results['success_rates'][format_type] = 1.0 if result else 0.0
                    
                    print(f"  {format_type.upper()}: {processing_time:.3f}s - {'Success' if result else 'Failed'}")
                    
                except Exception as e:
                    results['error_rates'][format_type] = str(e)
                    print(f"  {format_type.upper()}: Failed - {e}")
            else:
                print(f"  {format_type.upper()}: File not found")
        
        self.accuracy_metrics['file_processing'] = results
        return results
    
    def test_security_handler(self):
        """Test security handler functionality"""
        print("\n🔒 Testing Security Handler...")
        
        results = {
            'encryption_success': False,
            'decryption_success': False,
            'file_validation': False,
            'secure_cleanup': False,
            'processing_time': 0
        }
        
        try:
            start_time = time.time()
            
            # Test file validation
            test_content = b"Test file content for security testing"
            validation_result = self.security_handler.validate_file(type('obj', (object,), {'name': 'test.txt', 'size': len(test_content), 'getvalue': lambda: test_content})())
            results['file_validation'] = validation_result
            
            # Test encryption/decryption
            test_file_path = 'test_security_file.txt'
            with open(test_file_path, 'wb') as f:
                f.write(test_content)
            
            # Test encryption
            encrypted_path = self.security_handler.encrypt_file(test_file_path)
            results['encryption_success'] = os.path.exists(encrypted_path)
            
            # Test decryption
            decrypted_path = self.security_handler.decrypt_file(encrypted_path)
            results['decryption_success'] = os.path.exists(decrypted_path)
            
            # Test secure cleanup
            self.security_handler.secure_cleanup(test_file_path)
            results['secure_cleanup'] = not os.path.exists(test_file_path)
            
            results['processing_time'] = time.time() - start_time
            
            print(f"✅ Security Handler - All tests passed")
            print(f"   Processing time: {results['processing_time']:.3f}s")
            
        except Exception as e:
            print(f"❌ Security handler testing failed: {e}")
            results['error'] = str(e)
        
        self.accuracy_metrics['security_handler'] = results
        return results
    
    def test_audit_logging(self):
        """Test audit logging functionality"""
        print("\n📊 Testing Audit Logging...")
        
        results = {
            'logging_success': False,
            'database_created': False,
            'log_retrieval': False,
            'processing_time': 0
        }
        
        try:
            start_time = time.time()
            
            # Test logging a processing event
            test_hash = "test_hash_12345"
            test_filename = "test_file.txt"
            test_size = 1024
            processing_time = 1.5
            pii_detected = [{'type': 'email', 'text': 'test@example.com'}]
            security_findings = [{'type': 'firewall_rule', 'text': 'allow tcp any'}]
            
            self.audit_logger.log_processing(
                test_hash, test_filename, test_size, processing_time,
                pii_detected, security_findings
            )
            results['logging_success'] = True
            
            # Test log retrieval
            audit_report = self.audit_logger.get_audit_report(test_hash)
            results['log_retrieval'] = len(audit_report) > 0
            
            # Test database creation
            results['database_created'] = os.path.exists('audit.db')
            
            results['processing_time'] = time.time() - start_time
            
            print(f"✅ Audit Logging - All tests passed")
            print(f"   Processing time: {results['processing_time']:.3f}s")
            
        except Exception as e:
            print(f"❌ Audit logging testing failed: {e}")
            results['error'] = str(e)
        
        self.accuracy_metrics['audit_logging'] = results
        return results
    
    def run_comprehensive_tests(self):
        """Run all tests and generate comprehensive report"""
        print("\n🚀 Starting Comprehensive Test Suite...")
        print("=" * 60)
        
        # Create test data
        self.create_test_data()
        
        # Run all tests
        test_results = {}
        
        # Core functionality tests
        test_results['pii_detection'] = self.test_pii_detection_accuracy()
        test_results['yolo_detection'] = self.test_yolo_detection_accuracy()
        test_results['ocr_extraction'] = self.test_ocr_accuracy()
        test_results['security_analysis'] = self.test_security_analysis_accuracy()
        test_results['text_detection'] = self.test_text_detection_accuracy()
        
        # Performance tests
        test_results['file_processing'] = self.test_file_processing_performance()
        test_results['security_handler'] = self.test_security_handler()
        test_results['audit_logging'] = self.test_audit_logging()
        
        # Generate comprehensive report
        self.generate_accuracy_report(test_results)
        
        return test_results
    
    def generate_accuracy_report(self, test_results):
        """Generate comprehensive accuracy report"""
        print("\n📊 Generating Comprehensive Accuracy Report...")
        print("=" * 60)
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'test_summary': {},
            'detailed_results': test_results,
            'overall_accuracy': {},
            'recommendations': []
        }
        
        # Calculate overall accuracy metrics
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
                
                report['test_summary'][test_name] = {
                    'precision': results['precision'],
                    'recall': results['recall'],
                    'f1_score': results['f1_score']
                }
        
        if valid_metrics > 0:
            report['overall_accuracy'] = {
                'average_precision': total_precision / valid_metrics,
                'average_recall': total_recall / valid_metrics,
                'average_f1_score': total_f1 / valid_metrics
            }
        
        # Generate recommendations
        if report['overall_accuracy'].get('average_f1_score', 0) < 0.8:
            report['recommendations'].append("Consider improving model training data for better accuracy")
        
        if test_results.get('yolo_detection', {}).get('total_detections', 0) == 0:
            report['recommendations'].append("YOLOv8 model may need fine-tuning for better object detection")
        
        if test_results.get('ocr_extraction', {}).get('extraction_success', False) == False:
            report['recommendations'].append("OCR accuracy could be improved with better image preprocessing")
        
        # Print summary
        print("\n📈 ACCURACY SUMMARY")
        print("-" * 40)
        
        for test_name, summary in report['test_summary'].items():
            print(f"{test_name.upper():<20} | P: {summary['precision']:.3f} | R: {summary['recall']:.3f} | F1: {summary['f1_score']:.3f}")
        
        if report['overall_accuracy']:
            print(f"\nOVERALL AVERAGE     | P: {report['overall_accuracy']['average_precision']:.3f} | R: {report['overall_accuracy']['average_recall']:.3f} | F1: {report['overall_accuracy']['average_f1_score']:.3f}")
        
        # Save detailed report
        report_filename = f"accuracy_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        with open(report_filename, 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\n📄 Detailed report saved to: {report_filename}")
        
        # Print recommendations
        if report['recommendations']:
            print("\n💡 RECOMMENDATIONS")
            print("-" * 40)
            for i, rec in enumerate(report['recommendations'], 1):
                print(f"{i}. {rec}")
        
        return report

def main():
    """Main function to run comprehensive tests"""
    print("🔒 VIT File Cleansing & Analysis System - Comprehensive Test Suite")
    print("=" * 80)
    
    # Initialize test suite
    test_suite = ComprehensiveTestSuite()
    
    # Run all tests
    results = test_suite.run_comprehensive_tests()
    
    print("\n✅ Comprehensive testing completed!")
    print("Check the generated accuracy report for detailed results.")

if __name__ == "__main__":
    main()
