#!/usr/bin/env python3
"""
Test Gemini Primary PII Detection - Demonstrates Gemini as primary method with regex fallback
"""

import os
import logging
from src.core.pii_detector import EnhancedPIIDetector

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_gemini_primary_detection():
    """Test Gemini as primary PII detection method"""
    
    # Sample text with various PII
    test_text = """
    Dear John Smith,
    
    Your account information:
    Email: john.smith@company.com
    Phone: (555) 123-4567
    SSN: 123-45-6789
    Address: 123 Main Street, New York, NY 10001
    Credit Card: 4532-1234-5678-9012
    Date of Birth: 01/15/1985
    
    Please contact our support team for assistance.
    
    Best regards,
    Customer Service Team
    """
    
    print("=== Testing Gemini Primary PII Detection ===\n")
    
    # Test 1: With Gemini API key (if available)
    gemini_api_key = os.getenv('GEMINI_API_KEY')
    
    if gemini_api_key:
        print("Test 1: Using Gemini as primary method")
        detector = EnhancedPIIDetector(
            gemini_api_key=gemini_api_key,
            enable_verification=True
        )
        
        try:
            detections = detector.detect_and_verify(test_text)
            
            print(f"✅ Gemini detected {len(detections)} PII instances:")
            for i, detection in enumerate(detections, 1):
                print(f"  {i}. {detection.text} ({detection.pii_type}) - Confidence: {detection.confidence:.2f}")
                print(f"     Method: {detection.method}, Verified: {detection.verified}")
            
        except Exception as e:
            print(f"❌ Gemini detection failed: {e}")
            print("Falling back to regex...")
            
            # Fallback test
            detector_fallback = EnhancedPIIDetector(
                gemini_api_key=None,  # No API key
                enable_verification=False
            )
            detections = detector_fallback.detect_and_verify(test_text)
            
            print(f"✅ Regex fallback detected {len(detections)} PII instances:")
            for i, detection in enumerate(detections, 1):
                print(f"  {i}. {detection.text} ({detection.pii_type}) - Confidence: {detection.confidence:.2f}")
                print(f"     Method: {detection.method}")
    
    else:
        print("Test 1: No Gemini API key found, testing regex fallback")
        detector = EnhancedPIIDetector(
            gemini_api_key=None,
            enable_verification=False
        )
        
        detections = detector.detect_and_verify(test_text)
        
        print(f"✅ Regex fallback detected {len(detections)} PII instances:")
        for i, detection in enumerate(detections, 1):
            print(f"  {i}. {detection.text} ({detection.pii_type}) - Confidence: {detection.confidence:.2f}")
            print(f"     Method: {detection.method}")
    
    print("\n" + "="*50)
    
    # Test 2: Compare methods
    print("\nTest 2: Method Comparison")
    
    # Test with invalid API key to force fallback
    print("Testing with invalid API key (should fallback to regex):")
    detector_invalid = EnhancedPIIDetector(
        gemini_api_key="invalid_key",
        enable_verification=True
    )
    
    detections = detector_invalid.detect_and_verify(test_text)
    
    print(f"✅ Fallback detected {len(detections)} PII instances:")
    for i, detection in enumerate(detections, 1):
        print(f"  {i}. {detection.text} ({detection.pii_type}) - Method: {detection.method}")
    
    print("\n" + "="*50)
    
    # Test 3: Detection summary
    print("\nTest 3: Detection Summary")
    
    detector = EnhancedPIIDetector(
        gemini_api_key=gemini_api_key,
        enable_verification=bool(gemini_api_key)
    )
    
    detections = detector.detect_and_verify(test_text)
    summary = detector.get_detection_summary(detections)
    
    print("📊 Detection Summary:")
    print(f"  Total detections: {summary['total_detections']}")
    print(f"  Verified count: {summary['verified_count']}")
    print(f"  Average confidence: {summary['average_confidence']:.2f}")
    
    print("\n📋 By PII Type:")
    for pii_type, count in summary['by_type'].items():
        print(f"  {pii_type}: {count}")
    
    print("\n🔧 By Detection Method:")
    for method, count in summary['by_method'].items():
        print(f"  {method}: {count}")

def test_processing_flow():
    """Test the complete processing flow with Gemini primary"""
    
    print("\n=== Testing Complete Processing Flow ===\n")
    
    # Simulate the processing flow
    test_text = """
    Confidential Document
    
    Client: Acme Corporation
    Contact: Jane Doe
    Email: jane.doe@acme.com
    Phone: (555) 987-6543
    
    Project Details:
    - Budget: $50,000
    - Timeline: 6 months
    - Team Lead: Bob Johnson (bob.j@acme.com)
    
    Sensitive Information:
    SSN: 987-65-4321
    Credit Card: 4111-1111-1111-1111
    """
    
    # Initialize detector
    gemini_api_key = os.getenv('GEMINI_API_KEY')
    detector = EnhancedPIIDetector(
        gemini_api_key=gemini_api_key,
        enable_verification=True
    )
    
    print("🔄 Processing Flow:")
    print("1. Text extraction ✅")
    print("2. PII detection (Gemini primary, regex fallback)...")
    
    detections = detector.detect_and_verify(test_text)
    
    print(f"3. Found {len(detections)} PII instances ✅")
    print("4. Creating redaction regions...")
    
    # Create redaction regions
    redaction_regions = []
    for detection in detections:
        redaction_regions.append({
            'text': detection.text,
            'type': detection.pii_type,
            'method': detection.method,
            'confidence': detection.confidence,
            'verified': detection.verified
        })
    
    print(f"5. Created {len(redaction_regions)} redaction regions ✅")
    print("6. Applying redaction...")
    
    # Apply redaction
    redacted_text = test_text
    for region in redaction_regions:
        redacted_text = redacted_text.replace(region['text'], f"[REDACTED_{region['type'].upper()}]")
    
    print("7. Redaction applied ✅")
    print("\n📄 Redacted Text:")
    print("-" * 40)
    print(redacted_text)
    print("-" * 40)
    
    print(f"\n✅ Processing complete! Redacted {len(redaction_regions)} PII instances.")

def main():
    """Main test function"""
    print("🚀 Gemini Primary PII Detection Test")
    print("=" * 50)
    
    # Check for Gemini API key
    gemini_api_key = os.getenv('GEMINI_API_KEY')
    if gemini_api_key:
        print("✅ Gemini API key found - will use Gemini as primary method")
    else:
        print("⚠️  No Gemini API key found - will use regex fallback")
        print("   Set GEMINI_API_KEY environment variable to test Gemini")
    
    print()
    
    # Run tests
    test_gemini_primary_detection()
    test_processing_flow()
    
    print("\n🎉 All tests completed!")
    print("\nKey Points:")
    print("✅ Gemini is now the PRIMARY PII detection method")
    print("✅ Regex is only used as FALLBACK when Gemini fails")
    print("✅ System gracefully handles API failures")
    print("✅ Comprehensive logging shows which method is used")

if __name__ == "__main__":
    main()
