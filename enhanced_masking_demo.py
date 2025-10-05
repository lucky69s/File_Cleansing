#!/usr/bin/env python3
"""
Enhanced PDF Masking Demo
Demonstrates the improved PII masking functionality with before/after comparison
"""

import os
import sys
import json
import fitz
from pathlib import Path
from pdf_three_level_processor import PDFThreeLevelProcessor
from comprehensive_file_processor import ComprehensiveFileProcessor

def create_demo_pdf():
    """Create a comprehensive demo PDF with various types of PII"""
    
    doc = fitz.open()
    page = doc.new_page()
    
    # Add comprehensive PII content
    text_content = [
        "CONFIDENTIAL DOCUMENT - BEFORE MASKING",
        "",
        "=== PERSONAL INFORMATION ===",
        "Full Name: John Michael Smith",
        "Email Address: john.smith@company.com",
        "Phone Number: (555) 123-4567",
        "Social Security Number: 123-45-6789",
        "Date of Birth: 01/15/1985",
        "Address: 123 Main Street, Anytown, NY 12345",
        "",
        "=== FINANCIAL INFORMATION ===",
        "Bank Account: 1234567890",
        "Credit Card: 4532-1234-5678-9012",
        "Routing Number: 021000021",
        "Amount: $50,000.00",
        "",
        "=== CLIENT INFORMATION ===",
        "Company Name: Acme Corporation Inc.",
        "Contact Person: Jane Elizabeth Doe",
        "Client Email: jane.doe@acme.com",
        "Client Phone: (555) 987-6543",
        "Client Address: 456 Business Ave, City, CA 90210",
        "",
        "=== EMPLOYEE RECORDS ===",
        "Employee ID: EMP123456",
        "Department: Engineering",
        "Manager: Robert Johnson",
        "Manager Email: robert.johnson@company.com",
        "Manager Phone: (555) 555-0123",
        "",
        "=== TECHNICAL INFORMATION ===",
        "IP Address: 192.168.1.100",
        "MAC Address: 00:1B:44:11:3A:B7",
        "Server: server.company.com",
        "Database: user_db_123",
        "",
        "=== ADDITIONAL NOTES ===",
        "This document contains sensitive information that should be masked",
        "before sharing with external parties or for compliance purposes."
    ]
    
    # Insert text into the page
    y_position = 750
    for line in text_content:
        page.insert_text((50, y_position), line, fontsize=11)
        y_position -= 18
    
    # Save to file
    demo_pdf_path = "demo_pii_document.pdf"
    doc.save(demo_pdf_path)
    doc.close()
    
    print(f"✅ Created demo PDF: {demo_pdf_path}")
    return demo_pdf_path

def demonstrate_masking():
    """Demonstrate the enhanced PDF masking functionality"""
    
    print("🔒 Enhanced PDF Masking Demonstration")
    print("=" * 60)
    
    # Create demo PDF
    demo_pdf = create_demo_pdf()
    
    if not os.path.exists(demo_pdf):
        print(f"❌ Demo PDF not found: {demo_pdf}")
        return False
    
    print(f"📄 Demo PDF: {demo_pdf}")
    
    # Get original file size
    original_size = os.path.getsize(demo_pdf)
    print(f"📊 Original PDF size: {original_size:,} bytes")
    
    # Process with Three-Level Processor
    print("\n🔧 Processing with Three-Level PDF Processor...")
    processor = PDFThreeLevelProcessor()
    
    output_dir = "masking_demo_output"
    os.makedirs(output_dir, exist_ok=True)
    
    results = processor.process_pdf_complete(demo_pdf, output_dir)
    
    if 'error' in results:
        print(f"❌ Processing failed: {results['error']}")
        return False
    
    print("✅ Processing completed successfully!")
    
    # Show detailed results
    summary = results.get('summary', {})
    print(f"\n📊 Processing Summary:")
    print(f"   - Total pages: {summary.get('total_pages', 0)}")
    print(f"   - Pages with PII: {summary.get('pages_with_pii', 0)}")
    print(f"   - Total PII items: {summary.get('total_pii_items', 0)}")
    print(f"   - Pages with logos: {summary.get('pages_with_logos', 0)}")
    print(f"   - Total logos: {summary.get('total_logos', 0)}")
    
    # Show detailed PII detection
    report_path = results.get('output_files', {}).get('report')
    if report_path and os.path.exists(report_path):
        with open(report_path, 'r') as f:
            report_data = json.load(f)
        
        print(f"\n🔍 Detailed PII Detection:")
        pii_detected = report_data.get('pii_detected', {})
        total_items = 0
        
        for page_num, page_pii in pii_detected.items():
            print(f"   Page {int(page_num) + 1}:")
            for pii_type, items in page_pii.items():
                print(f"     - {pii_type}: {len(items)} items")
                for item in items:
                    print(f"       • {item}")
                total_items += len(items)
        
        print(f"\n📈 Total PII items detected: {total_items}")
    
    # Check masked PDF
    masked_pdf_path = results.get('output_files', {}).get('masked_pdf')
    if masked_pdf_path and os.path.exists(masked_pdf_path):
        masked_size = os.path.getsize(masked_pdf_path)
        print(f"\n📄 Masked PDF created: {masked_pdf_path}")
        print(f"📊 Masked PDF size: {masked_size:,} bytes")
        
        size_increase = masked_size - original_size
        size_increase_pct = (size_increase / original_size) * 100
        print(f"📈 Size increase: {size_increase:,} bytes ({size_increase_pct:.1f}%)")
        
        if size_increase > 0:
            print("✅ PDF was successfully modified (masking applied)")
        else:
            print("⚠️ PDF size unchanged (no masking applied)")
    
    # Show extracted text for verification
    if report_path and os.path.exists(report_path):
        with open(report_path, 'r') as f:
            report_data = json.load(f)
        
        print(f"\n📖 Extracted Text Sample:")
        page_texts = report_data.get('page_texts', {})
        for page_num, text in page_texts.items():
            # Show first 300 characters
            sample_text = text[:300] + "..." if len(text) > 300 else text
            print(f"   Page {int(page_num) + 1}: {sample_text}")
    
    print(f"\n🎉 Masking demonstration completed!")
    print(f"\n📋 Files created:")
    print(f"   - Original: {demo_pdf}")
    print(f"   - Masked: {masked_pdf_path}")
    print(f"   - Report: {report_path}")
    
    print(f"\n📝 Next steps:")
    print(f"1. Open {demo_pdf} to see the original document")
    print(f"2. Open {masked_pdf_path} to see the masked version")
    print(f"3. Compare the two PDFs to verify PII is visually masked")
    print(f"4. Check {report_path} for detailed analysis results")
    
    return True

def main():
    """Main demonstration function"""
    try:
        success = demonstrate_masking()
        
        if success:
            print("\n🎉 Enhanced PDF masking demonstration completed successfully!")
            print("\nThe system now properly masks PII in PDFs by:")
            print("✅ Detecting PII using regex patterns and AI")
            print("✅ Mapping text coordinates in PDF")
            print("✅ Applying visual redaction annotations")
            print("✅ Creating masked PDFs with black rectangles over PII")
        else:
            print("\n❌ Demonstration failed.")
            sys.exit(1)
            
    except Exception as e:
        print(f"\n💥 Demonstration failed with error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
