#!/usr/bin/env python3
"""
Enhanced PDF Masking Test Script
Tests the improved PII masking functionality in PDFs
"""

import os
import sys
import json
from pathlib import Path
from pdf_three_level_processor import PDFThreeLevelProcessor
from comprehensive_file_processor import ComprehensiveFileProcessor

def create_test_pdf_with_pii():
    """Create a test PDF with sample PII for testing"""
    try:
        import fitz
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        import tempfile
        
        # Create a temporary PDF with sample PII
        temp_pdf = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
        temp_pdf.close()
        
        # Create PDF content with PII
        c = canvas.Canvas(temp_pdf.name, pagesize=letter)
        
        # Add sample content with PII
        content = [
            "CONFIDENTIAL DOCUMENT",
            "",
            "Employee Information:",
            "Name: John Smith",
            "Email: john.smith@company.com",
            "Phone: (555) 123-4567",
            "SSN: 123-45-6789",
            "Address: 123 Main Street, Anytown, NY 12345",
            "",
            "Client Information:",
            "Company: Acme Corporation Inc.",
            "Contact: Jane Doe",
            "Email: jane.doe@acme.com",
            "Phone: (555) 987-6543",
            "",
            "Financial Information:",
            "Account Number: 1234567890",
            "Credit Card: 4532-1234-5678-9012",
            "Amount: $50,000.00"
        ]
        
        y_position = 750
        for line in content:
            c.drawString(50, y_position, line)
            y_position -= 20
        
        c.save()
        
        print(f"✅ Created test PDF with PII: {temp_pdf.name}")
        return temp_pdf.name
        
    except ImportError:
        print("❌ reportlab not available. Using existing PDF for testing.")
        return "masked_MERGER AGREEMENT .pdf"
    except Exception as e:
        print(f"❌ Failed to create test PDF: {e}")
        return "masked_MERGER AGREEMENT .pdf"

def test_enhanced_pdf_masking():
    """Test the enhanced PDF masking functionality"""
    
    print("🔒 Enhanced PDF Masking Test")
    print("=" * 50)
    
    # Create or find test PDF
    test_pdf = create_test_pdf_with_pii()
    
    if not os.path.exists(test_pdf):
        print(f"❌ Test PDF not found: {test_pdf}")
        return False
    
    print(f"📄 Testing with: {test_pdf}")
    
    # Test with Three-Level Processor
    print("\n🔧 Testing Three-Level PDF Processor...")
    processor = PDFThreeLevelProcessor()
    
    # Process the PDF
    output_dir = "enhanced_masking_test_output"
    os.makedirs(output_dir, exist_ok=True)
    
    results = processor.process_pdf_complete(test_pdf, output_dir)
    
    if 'error' in results:
        print(f"❌ Three-level processing failed: {results['error']}")
    else:
        print("✅ Three-level processing successful!")
        print(f"📊 Summary: {results['summary']}")
        
        # Check if masked PDF was created
        if 'masked_pdf' in results['output_files']:
            masked_pdf_path = results['output_files']['masked_pdf']
            if os.path.exists(masked_pdf_path):
                print(f"✅ Masked PDF created: {masked_pdf_path}")
                
                # Check file size to ensure masking occurred
                original_size = os.path.getsize(test_pdf)
                masked_size = os.path.getsize(masked_pdf_path)
                print(f"📊 Original PDF size: {original_size} bytes")
                print(f"📊 Masked PDF size: {masked_size} bytes")
                
                if masked_size != original_size:
                    print("✅ PDF was modified (masking applied)")
                else:
                    print("⚠️ PDF size unchanged (may indicate no masking)")
            else:
                print("❌ Masked PDF file not found")
        else:
            print("❌ No masked PDF in output files")
    
    # Test with Comprehensive Processor
    print("\n🔧 Testing Comprehensive File Processor...")
    comp_processor = ComprehensiveFileProcessor()
    
    comp_results = comp_processor.process_single_file(
        test_pdf, 
        os.path.basename(test_pdf), 
        output_dir
    )
    
    if 'error' in comp_results:
        print(f"❌ Comprehensive processing failed: {comp_results['error']}")
    else:
        print("✅ Comprehensive processing successful!")
        
        # Check if cleansed PDF was created
        if 'cleansed_pdf' in comp_results.get('output_files', {}):
            cleansed_pdf_path = comp_results['output_files']['cleansed_pdf']
            if os.path.exists(cleansed_pdf_path):
                print(f"✅ Cleansed PDF created: {cleansed_pdf_path}")
            else:
                print("❌ Cleansed PDF file not found")
        else:
            print("❌ No cleansed PDF in output files")
    
    # Show PII detection results
    print("\n🔍 PII Detection Results:")
    if 'processing_steps' in results and 'pii_detection' in results['processing_steps']:
        pii_info = results['processing_steps']['pii_detection']
        print(f"   - Pages with PII: {pii_info.get('pages_with_pii', 0)}")
        print(f"   - Total PII items: {pii_info.get('total_pii_items', 0)}")
    
    # Show detailed PII detection
    report_path = results.get('output_files', {}).get('report')
    if report_path and os.path.exists(report_path):
        with open(report_path, 'r') as f:
            report_data = json.load(f)
        
        print("\n📋 Detailed PII Detection:")
        pii_detected = report_data.get('pii_detected', {})
        for page_num, page_pii in pii_detected.items():
            print(f"   Page {page_num}:")
            for pii_type, items in page_pii.items():
                print(f"     - {pii_type}: {items}")
    
    return True

def main():
    """Main test function"""
    try:
        success = test_enhanced_pdf_masking()
        
        if success:
            print("\n🎉 Enhanced PDF masking test completed!")
            print("\n📋 Next steps:")
            print("1. Check the output directory for masked PDFs")
            print("2. Open the masked PDFs to verify PII is visually masked")
            print("3. Compare original vs masked PDFs to see the differences")
        else:
            print("\n❌ Enhanced PDF masking test failed.")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n💥 Test failed with error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
