#!/usr/bin/env python3
"""
Quick PDF Processing Command Line Tool
Usage: python quick_pdf_process.py input.pdf [output.pdf]
"""

import sys
import os
from pathlib import Path

def main():
    if len(sys.argv) < 2:
        print("🔧 QUICK PDF PROCESSING TOOL")
        print("=" * 50)
        print("Usage: python quick_pdf_process.py input.pdf [output.pdf]")
        print("")
        print("Examples:")
        print("  python quick_pdf_process.py document.pdf")
        print("  python quick_pdf_process.py document.pdf masked_document.pdf")
        print("")
        print("This will:")
        print("1. Convert PDF to images")
        print("2. Extract text with OCR")
        print("3. Detect and mask PII")
        print("4. Merge back to PDF")
        print("5. Generate clean text")
        return
    
    input_pdf = sys.argv[1]
    
    if len(sys.argv) >= 3:
        output_pdf = sys.argv[2]
    else:
        # Generate output name
        input_path = Path(input_pdf)
        output_pdf = str(input_path.parent / f"{input_path.stem}_complete_processed.pdf")
    
    if not os.path.exists(input_pdf):
        print(f"❌ Input PDF not found: {input_pdf}")
        return
    
    print(f"🔧 QUICK PDF PROCESSING")
    print(f"📄 Input: {input_pdf}")
    print(f"📄 Output: {output_pdf}")
    print("=" * 50)
    
    try:
        from complete_pdf_processor import CompletePDFProcessor
        
        # Initialize processor
        processor = CompletePDFProcessor()
        
        # Process PDF
        print("🚀 Starting complete processing...")
        results = processor.process_pdf_complete(input_pdf, output_pdf)
        
        if results['success']:
            print(f"✅ PROCESSING COMPLETED!")
            print(f"📁 Masked PDF: {results['output_pdf']}")
            print(f"📁 Clean Text: {results['output_text']}")
            print(f"📊 Pages: {results['total_pages']}")
            print(f"🔍 PII Items: {results['total_pii_detected']}")
            
            # Show file sizes
            input_size = os.path.getsize(input_pdf)
            output_size = os.path.getsize(output_pdf)
            print(f"📊 File sizes: {input_size} → {output_size} bytes")
            
        else:
            print(f"❌ Processing failed: {results['error']}")
            
    except ImportError:
        print("❌ Error: complete_pdf_processor module not found")
        print("Make sure complete_pdf_processor.py is in the same directory")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()
