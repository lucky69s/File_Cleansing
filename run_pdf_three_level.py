#!/usr/bin/env python3
"""
CLI Runner for Three-Level PDF Processing
"""

import sys
import os
from pathlib import Path
from pdf_three_level_processor import PDFThreeLevelProcessor

def main():
    """CLI interface for three-level PDF processing"""
    
    if len(sys.argv) < 2:
        print("Usage: python run_pdf_three_level.py <pdf_file> [--gemini-key <key>] [--output-dir <dir>]")
        print("\nExample:")
        print("  python run_pdf_three_level.py document.pdf")
        print("  python run_pdf_three_level.py document.pdf --gemini-key YOUR_API_KEY")
        print("  python run_pdf_three_level.py document.pdf --output-dir ./results")
        sys.exit(1)
    
    pdf_file = sys.argv[1]
    
    if not os.path.exists(pdf_file):
        print(f"❌ PDF file not found: {pdf_file}")
        sys.exit(1)
    
    # Parse optional arguments
    gemini_key = None
    output_dir = None
    
    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--gemini-key' and i + 1 < len(sys.argv):
            gemini_key = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--output-dir' and i + 1 < len(sys.argv):
            output_dir = sys.argv[i + 1]
            i += 2
        else:
            i += 1
    
    print("🔒 Three-Level PDF Processing Pipeline")
    print("=" * 50)
    print(f"📄 Input PDF: {pdf_file}")
    if gemini_key:
        print("🤖 Gemini API: Configured")
    else:
        print("🤖 Gemini API: Not configured (using fallback)")
    if output_dir:
        print(f"📁 Output Directory: {output_dir}")
    else:
        print(f"📁 Output Directory: {os.path.dirname(pdf_file)}")
    
    print("\n🚀 Starting processing...")
    
    try:
        # Initialize processor
        processor = PDFThreeLevelProcessor(gemini_api_key=gemini_key)
        
        # Process PDF
        results = processor.process_pdf_complete(pdf_file, output_dir)
        
        if 'error' in results:
            print(f"❌ Processing failed: {results['error']}")
            sys.exit(1)
        
        # Display results
        print("\n✅ Processing completed successfully!")
        print("\n📊 Results Summary:")
        print(f"   Total Pages: {results['summary']['total_pages']}")
        print(f"   Pages with PII: {results['summary']['pages_with_pii']}")
        print(f"   Pages with Logos: {results['summary']['pages_with_logos']}")
        print(f"   Total PII Items: {results['summary']['total_pii_items']}")
        print(f"   Total Logos: {results['summary']['total_logos']}")
        
        print("\n📁 Output Files:")
        for file_type, file_path in results['output_files'].items():
            print(f"   {file_type}: {file_path}")
        
        print("\n🎉 Processing complete!")
        
    except Exception as e:
        print(f"💥 Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
