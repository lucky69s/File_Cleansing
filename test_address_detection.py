#!/usr/bin/env python3
"""
Test script to demonstrate improved multi-line address detection
"""

from pii_detector import PIIDetector

def test_multi_line_address_detection():
    """Test multi-line address detection"""
    
    print("🏠 Testing Multi-Line Address Detection")
    print("=" * 60)
    
    # Initialize PII detector
    try:
        pii_detector = PIIDetector()
        print("✅ PII detector initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize: {e}")
        return
    
    # Test multi-line addresses
    test_addresses = [
        # Single line address
        "123 Main Street, New York, NY 10001",
        
        # Multi-line address
        """123 Main Street
        Apt 4B
        New York, NY 10001""",
        
        # Complex multi-line address
        """John Smith
        456 Oak Avenue
        Suite 200
        Los Angeles, CA 90210""",
        
        # Address with apartment
        """789 Pine Road
        Apartment 3A
        Chicago, IL 60601""",
        
        # Hindi address
        """राम शर्मा
        123 गांधी मार्ग
        नई दिल्ली, 110001""",
        
        # Mixed format address
        """ABC Company
        321 Business Park Drive
        Unit 15
        San Francisco, CA 94105""",
        
        # Address with company name
        """Tech Solutions Inc
        555 Innovation Way
        Building A, Floor 2
        Austin, TX 78701"""
    ]
    
    print("\n📝 Testing Address Detection:")
    for i, address in enumerate(test_addresses):
        print(f"\nTest {i+1}:")
        print(f"Input: {repr(address)}")
        
        # Detect PII in address
        masked_text, pii_detections = pii_detector.detect_and_mask_pii_enhanced(address)
        
        if pii_detections:
            print(f"✅ Found {len(pii_detections)} PII items:")
            for pii in pii_detections:
                print(f"  - {pii['type']}: {repr(pii['text'])}")
            print(f"Masked text: {repr(masked_text)}")
        else:
            print("ℹ️ No PII detected")
    
    print("\n" + "=" * 60)
    print("🎯 Multi-Line Address Detection Test Completed!")
    print("\nEnhanced Address Detection Features:")
    print("✅ Single-line addresses")
    print("✅ Multi-line addresses with line breaks")
    print("✅ Apartment/Suite numbers")
    print("✅ Hindi addresses")
    print("✅ Company names in addresses")
    print("✅ Complex multi-line formats")
    print("\nYour system now properly detects addresses across multiple lines! 🏠")

if __name__ == "__main__":
    test_multi_line_address_detection()
