#!/usr/bin/env python3
"""
Test script for Three-Level PDF Processing Pipeline
"""

import os
import sys
from pathlib import Path
from pdf_three_level_processor import PDFThreeLevelProcessor

def test_three_level_pipeline():
    """Test the three-level PDF processing pipeline"""
    
    print("🔒 Three-Level PDF Processing Pipeline Test")
    print("=" * 50)
    
    # Check if we have a test PDF
    test_pdf = "masked_MERGER AGREEMENT .pdf"  # Use existing PDF in the project
    
    if not os.path.exists(test_pdf):
        print(f"❌ Test PDF not found: {test_pdf}")
        print("Please ensure you have a PDF file to test with.")
        return False
    
    print(f"📄 Testing with: {test_pdf}")
    
    # Initialize processor
    print("\n🔧 Initializing processor...")
    processor = PDFThreeLevelProcessor()
    
    # Test Level 1: OCR
    print("\n📝 Level 1: Testing OCR Text Extraction...")
    page_texts = processor.extract_text_with_ocr(test_pdf)
    
    if page_texts:
        print(f"✅ OCR successful: {len(page_texts)} pages processed")
        total_chars = sum(len(text) for text in page_texts.values())
        print(f"📊 Total characters extracted: {total_chars}")
        
        # Show sample text from first page
        if 0 in page_texts and page_texts[0]:
            sample_text = page_texts[0][:200] + "..." if len(page_texts[0]) > 200 else page_texts[0]
            print(f"📖 Sample text (Page 1): {sample_text}")
    else:
        print("❌ OCR failed")
        return False
    
    # Test Level 2: PII Detection
    print("\n🔍 Level 2: Testing PII Detection...")
    if page_texts:
        # Test with first page text
        first_page_text = list(page_texts.values())[0]
        if first_page_text.strip():
            pii_detected = processor.detect_pii_with_gemini(first_page_text)
            if pii_detected:
                print(f"✅ PII detection successful: {len(pii_detected)} categories found")
                for category, items in pii_detected.items():
                    print(f"   - {category}: {len(items)} items")
            else:
                print("ℹ️ No PII detected in sample text")
        else:
            print("⚠️ No text to analyze for PII")
    
    # Test Level 3: Logo Detection
    print("\n🏢 Level 3: Testing Logo Detection...")
    logo_data = processor.detect_logos_in_pdf(test_pdf)
    
    if logo_data:
        total_logos = sum(len(logos) for logos in logo_data.values())
        print(f"✅ Logo detection successful: {total_logos} logos found across {len(logo_data)} pages")
        for page_num, logos in logo_data.items():
            if logos:
                print(f"   - Page {page_num + 1}: {len(logos)} logos")
    else:
        print("ℹ️ No logos detected (this is normal for text-only PDFs)")
    
    # Test Complete Pipeline
    print("\n🚀 Testing Complete Pipeline...")
    output_dir = "test_output"
    os.makedirs(output_dir, exist_ok=True)
    
    results = processor.process_pdf_complete(test_pdf, output_dir)
    
    if 'error' in results:
        print(f"❌ Complete pipeline failed: {results['error']}")
        return False
    
    print("✅ Complete pipeline successful!")
    print(f"📊 Summary: {results['summary']}")
    print(f"📁 Output files: {results['output_files']}")
    
    return True

def main():
    """Main test function"""
    try:
        success = test_three_level_pipeline()
        
        if success:
            print("\n🎉 All tests passed! Three-level pipeline is working correctly.")
            print("\n📋 Next steps:")
            print("1. Run the web interface: streamlit run pdf_three_level_web_app.py")
            print("2. Or use the CLI: python pdf_three_level_processor.py <pdf_file>")
            print("3. Add your Gemini API key for enhanced PII detection")
        else:
            print("\n❌ Some tests failed. Check the error messages above.")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n💥 Test failed with error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
