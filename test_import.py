#!/usr/bin/env python3
"""
Test script to verify ComprehensiveFileProcessor import works
"""

import sys
import os

# Add current directory to path
sys.path.append('.')

try:
    from comprehensive_file_processor import ComprehensiveFileProcessor
    print("✅ Successfully imported ComprehensiveFileProcessor")
    
    # Test initialization
    processor = ComprehensiveFileProcessor()
    print("✅ Successfully initialized ComprehensiveFileProcessor")
    
    # Check if Gemini is available
    if hasattr(processor, 'gemini_available'):
        if processor.gemini_available:
            print("✅ Gemini AI is available")
        else:
            print("⚠️  Gemini AI is not available - using fallback PII detection")
    
    print("\n🎉 All imports working correctly!")
    
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("\nTroubleshooting steps:")
    print("1. Make sure you're in the correct directory")
    print("2. Check if all required packages are installed")
    print("3. Try running: pip install -r requirements.txt")
    
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nThe processor initialized but there might be configuration issues.")
