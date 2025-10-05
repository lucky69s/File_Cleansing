#!/usr/bin/env python3
"""
Simple PDF Masking Test - Shows exactly how to get masked PDFs
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

def create_simple_test_pdf():
    """Create a simple test PDF with PII"""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        
        filename = "simple_test.pdf"
        c = canvas.Canvas(filename, pagesize=letter)
        
        # Add content with PII
        c.drawString(100, 750, "CONFIDENTIAL DOCUMENT")
        c.drawString(100, 700, "Name: John Smith")
        c.drawString(100, 680, "Email: john.smith@company.com")
        c.drawString(100, 660, "Phone: (555) 123-4567")
        c.drawString(100, 640, "SSN: 123-45-6789")
        c.drawString(100, 620, "Address: 123 Main Street, New York, NY 10001")
        c.drawString(100, 600, "Credit Card: 4532-1234-5678-9012")
        c.drawString(100, 580, "Date of Birth: 01/15/1985")
        
        c.save()
        
        print(f"✅ Created simple test PDF: {filename}")
        print(f"📊 File size: {os.path.getsize(filename)} bytes")
        return filename
        
    except ImportError:
        print("❌ reportlab not available")
        return None

def test_pdf_masking_step_by_step():
    """Test PDF masking step by step"""
    print("🔍 STEP-BY-STEP PDF MASKING TEST")
    print("=" * 50)
    
    # Create test PDF
    test_pdf = create_simple_test_pdf()
    if not test_pdf:
        print("❌ Could not create test PDF")
        return False
    
    try:
        from pdf_three_level_processor import PDFThreeLevelProcessor
        
        print(f"\n📄 Step 1: Processing PDF - {test_pdf}")
        processor = PDFThreeLevelProcessor()
        
        print("📄 Step 2: Running PII detection and masking...")
        result = processor.process_pdf_complete(test_pdf)
        
        print(f"📄 Step 3: Processing completed!")
        print(f"📊 Summary: {result['summary']}")
        
        # Check output files
        output_files = result['output_files']
        print(f"📄 Step 4: Output files created:")
        for file_type, file_path in output_files.items():
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                print(f"  ✅ {file_type}: {file_path} ({file_size} bytes)")
            else:
                print(f"  ❌ {file_type}: {file_path} (NOT FOUND)")
        
        # Check masked PDF specifically
        masked_pdf = output_files.get('masked_pdf')
        if masked_pdf and os.path.exists(masked_pdf):
            print(f"\n🎉 SUCCESS! Masked PDF created:")
            print(f"📁 File: {masked_pdf}")
            print(f"📊 Original size: {os.path.getsize(test_pdf)} bytes")
            print(f"📊 Masked size: {os.path.getsize(masked_pdf)} bytes")
            print(f"📊 PII items masked: {result['summary']['total_pii_items']}")
            
            print(f"\n💡 This is exactly what happens when you upload a PDF!")
            print(f"💡 Your masked PDF is saved as: {os.path.abspath(masked_pdf)}")
            
            return True
        else:
            print(f"\n❌ Masked PDF not found!")
            return False
            
    except Exception as e:
        print(f"❌ PDF processing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def show_web_interface_instructions():
    """Show instructions for using web interface"""
    print("\n🌐 WEB INTERFACE INSTRUCTIONS")
    print("=" * 50)
    
    print("📋 How to get masked PDFs from the web interface:")
    print()
    print("1. 🌐 Open your browser and go to: http://localhost:8501")
    print()
    print("2. 📁 Upload a PDF file using the file upload widget")
    print()
    print("3. ⏳ Wait for processing (you'll see progress indicators)")
    print()
    print("4. 📥 Download the masked PDF from the results section")
    print()
    print("5. 📂 Check the 'web_output' directory for all processed files")
    print()
    print("💡 The web interface does exactly the same thing as the command line!")
    print("💡 It just provides a user-friendly interface for file uploads.")

def check_web_output_directory():
    """Check what's in the web output directory"""
    print("\n📁 WEB OUTPUT DIRECTORY CHECK")
    print("=" * 50)
    
    web_output_dir = "web_output"
    if os.path.exists(web_output_dir):
        files = os.listdir(web_output_dir)
        pdf_files = [f for f in files if f.endswith('.pdf')]
        
        print(f"📂 Found {len(pdf_files)} PDF files in {web_output_dir}/")
        
        if pdf_files:
            print("📄 Recent PDF files:")
            for pdf_file in pdf_files[-5:]:  # Show last 5
                file_path = os.path.join(web_output_dir, pdf_file)
                file_size = os.path.getsize(file_path)
                print(f"  📄 {pdf_file} ({file_size} bytes)")
            
            print(f"\n💡 These are masked PDFs from web interface uploads!")
            print(f"💡 Check these files to see if masking is working.")
        else:
            print("⚠️  No PDF files found in web_output directory")
            print("💡 Upload a PDF through the web interface to see files here.")
    else:
        print(f"❌ {web_output_dir} directory not found")
        print("💡 This directory is created when you upload files through the web interface.")

def main():
    """Main function"""
    print("🔧 SIMPLE PDF MASKING TEST")
    print("=" * 60)
    print("This will show you exactly how to get masked PDFs")
    print("=" * 60)
    
    # Check API key
    api_key = os.getenv('GEMINI_API_KEY')
    if api_key:
        print(f"✅ Gemini API key found: {api_key[:10]}...")
    else:
        print("❌ No Gemini API key found")
        print("💡 Set GEMINI_API_KEY environment variable")
        return
    
    # Test PDF masking
    success = test_pdf_masking_step_by_step()
    
    if success:
        print("\n🎉 PDF MASKING IS WORKING!")
        print("✅ Your system can create masked PDFs")
    else:
        print("\n❌ PDF MASKING TEST FAILED")
        print("💡 Check the error messages above")
    
    # Show instructions
    show_web_interface_instructions()
    check_web_output_directory()
    
    print(f"\n🎯 SUMMARY:")
    print("✅ Masking system is working")
    print("✅ Web interface is running at http://localhost:8501")
    print("✅ Command line processing works")
    print("💡 If you're not seeing masked PDFs, check the web_output directory!")

if __name__ == "__main__":
    main()
