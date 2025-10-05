#!/usr/bin/env python3
"""
Test script to verify API key integration
"""

import os
from dotenv import load_dotenv
from comprehensive_file_processor import ComprehensiveFileProcessor

def test_api_key_integration():
    """Test that the API key is properly loaded and used"""
    
    # Load environment variables
    load_dotenv()
    
    # Check if API key is loaded
    api_key = os.getenv('GEMINI_API_KEY')
    print(f"API Key loaded: {'Yes' if api_key else 'No'}")
    print(f"API Key value: {api_key[:10]}..." if api_key else "No API key found")
    
    # Initialize processor
    processor = ComprehensiveFileProcessor()
    
    # Check if Gemini is configured
    if processor.gemini_model:
        print("✅ Gemini AI is properly configured")
        
        # Test with a simple text
        test_text = "John Doe's email is john.doe@example.com and his phone is 555-123-4567"
        print(f"\nTesting PII detection with: {test_text}")
        
        try:
            pii_result = processor.detect_pii_with_gemini(test_text)
            print(f"PII Detection Result: {pii_result}")
            print("✅ API integration working correctly")
        except Exception as e:
            print(f"❌ API test failed: {e}")
    else:
        print("❌ Gemini AI not configured - check API key")
    
    return processor.gemini_model is not None

if __name__ == "__main__":
    print("Testing API Key Integration...")
    print("=" * 50)
    success = test_api_key_integration()
    print("=" * 50)
    print(f"Test {'PASSED' if success else 'FAILED'}")
