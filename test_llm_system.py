#!/usr/bin/env python3
"""
Test script for LLM-Enhanced Privacy Protection System
Tests all major components and features
"""

import os
import sys
import json
from datetime import datetime

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        import streamlit as st
        print("✅ Streamlit imported successfully")
    except ImportError as e:
        print(f"❌ Streamlit import failed: {e}")
        return False
    
    try:
        from llm_enhanced_pii_detector import LLMEnhancedPIIDetector
        print("✅ LLM Enhanced PII Detector imported successfully")
    except ImportError as e:
        print(f"❌ LLM Enhanced PII Detector import failed: {e}")
        return False
    
    try:
        from llm_content_analyzer import LLMContentAnalyzer
        print("✅ LLM Content Analyzer imported successfully")
    except ImportError as e:
        print(f"❌ LLM Content Analyzer import failed: {e}")
        return False
    
    try:
        from pii_detector import PIIDetector
        print("✅ Traditional PII Detector imported successfully")
    except ImportError as e:
        print(f"❌ Traditional PII Detector import failed: {e}")
        return False
    
    try:
        from file_processor import FileProcessor
        print("✅ File Processor imported successfully")
    except ImportError as e:
        print(f"❌ File Processor import failed: {e}")
        return False
    
    return True

def test_traditional_pii_detection():
    """Test traditional PII detection"""
    print("\n🔍 Testing traditional PII detection...")
    
    try:
        from pii_detector import PIIDetector
        detector = PIIDetector()
        
        test_text = """
        Employee: John Smith
        Email: john.smith@company.com
        Phone: +91-9876543210
        Aadhaar: 1234 5678 9012
        """
        
        masked_text, detections = detector.detect_and_mask_pii_enhanced(test_text)
        
        print(f"✅ Traditional PII detection completed")
        print(f"   Detections: {len(detections)}")
        print(f"   Masked text: {masked_text[:100]}...")
        
        return True
    except Exception as e:
        print(f"❌ Traditional PII detection failed: {e}")
        return False

def test_llm_pii_detection():
    """Test LLM-enhanced PII detection"""
    print("\n🔍 Testing LLM-enhanced PII detection...")
    
    try:
        from llm_enhanced_pii_detector import LLMEnhancedPIIDetector
        detector = LLMEnhancedPIIDetector()
        
        test_text = """
        Employee: John Smith
        Email: john.smith@company.com
        Phone: +91-9876543210
        Aadhaar: 1234 5678 9012
        """
        
        masked_text, detections = detector.detect_pii_with_llm(test_text)
        
        print(f"✅ LLM PII detection completed")
        print(f"   Detections: {len(detections)}")
        print(f"   Masked text: {masked_text[:100]}...")
        
        return True
    except Exception as e:
        print(f"❌ LLM PII detection failed: {e}")
        return False

def test_llm_content_analysis():
    """Test LLM content analysis"""
    print("\n🔍 Testing LLM content analysis...")
    
    try:
        from llm_content_analyzer import LLMContentAnalyzer
        analyzer = LLMContentAnalyzer()
        
        test_text = """
        Employee Performance Review - Q3 2024
        
        Employee: John Smith (ID: 12345)
        Department: Engineering
        Manager: Sarah Johnson
        
        Performance Summary:
        John has shown excellent performance this quarter, completing all assigned tasks on time.
        He has demonstrated strong technical skills and leadership qualities.
        """
        
        analysis = analyzer.analyze_content_with_llm(test_text)
        
        print(f"✅ LLM content analysis completed")
        print(f"   Analysis keys: {list(analysis.keys())}")
        
        return True
    except Exception as e:
        print(f"❌ LLM content analysis failed: {e}")
        return False

def test_file_processing():
    """Test file processing capabilities"""
    print("\n🔍 Testing file processing...")
    
    try:
        from file_processor import FileProcessor
        processor = FileProcessor()
        
        # Create a test text file
        test_content = """
        Test Document
        
        Employee: John Smith
        Email: john.smith@company.com
        Phone: +91-9876543210
        """
        
        test_file_path = "test_document.txt"
        with open(test_file_path, "w") as f:
            f.write(test_content)
        
        # Test file processing
        extracted_text = processor.process_file(test_file_path)
        
        print(f"✅ File processing completed")
        print(f"   Extracted text length: {len(extracted_text)}")
        
        # Clean up
        os.remove(test_file_path)
        
        return True
    except Exception as e:
        print(f"❌ File processing failed: {e}")
        return False

def test_llm_availability():
    """Test LLM availability"""
    print("\n🔍 Testing LLM availability...")
    
    try:
        import openai
        print("✅ OpenAI package available")
        
        # Check if API key is set
        api_key = os.getenv('OPENAI_API_KEY')
        if api_key:
            print("✅ OpenAI API key found in environment")
        else:
            print("⚠️ OpenAI API key not found in environment")
            print("   Set OPENAI_API_KEY environment variable for full LLM features")
        
        return True
    except ImportError:
        print("❌ OpenAI package not available")
        print("   Install with: pip install openai")
        return False

def run_all_tests():
    """Run all tests"""
    print("🚀 Starting LLM-Enhanced Privacy Protection System Tests")
    print("=" * 60)
    
    start_time = datetime.now()
    
    tests = [
        ("Import Test", test_imports),
        ("Traditional PII Detection", test_traditional_pii_detection),
        ("LLM PII Detection", test_llm_pii_detection),
        ("LLM Content Analysis", test_llm_content_analysis),
        ("File Processing", test_file_processing),
        ("LLM Availability", test_llm_availability)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            result = test_func()
            results[test_name] = result
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results[test_name] = False
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    end_time = datetime.now()
    duration = (end_time - start_time).total_seconds()
    print(f"Total time: {duration:.2f} seconds")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready to use.")
    else:
        print(f"\n⚠️ {total - passed} tests failed. Please check the issues above.")
    
    return passed == total

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
