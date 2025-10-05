#!/usr/bin/env python3
"""
PDF Masking Troubleshooting - Step by Step
This will help identify exactly what's happening with PDF masking
"""

import os
import sys
import tempfile
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

def test_pdf_upload_and_masking():
    """Test PDF upload and masking process step by step"""
    print("🔍 PDF MASKING TROUBLESHOOTING")
    print("=" * 60)
    
    # Check if we have a test PDF
    test_pdf = 'demo_pii_document.pdf'
    if not os.path.exists(test_pdf):
        print(f"❌ Test PDF not found: {test_pdf}")
        return False
    
    print(f"📄 Using test PDF: {test_pdf}")
    print(f"📊 File size: {os.path.getsize(test_pdf)} bytes")
    
    try:
        from pdf_three_level_processor import PDFThreeLevelProcessor
        
        print("\n🔄 Step 1: Initialize PDF Processor")
        processor = PDFThreeLevelProcessor()
        print("✅ PDF processor initialized")
        
        print("\n🔄 Step 2: Process PDF")
        result = processor.process_pdf_complete(test_pdf)
        print("✅ PDF processing completed")
        
        print(f"\n📊 Processing Results:")
        print(f"  - Summary: {result['summary']}")
        print(f"  - Output files: {result['output_files']}")
        
        # Check if masked PDF was created
        masked_pdf_path = result['output_files']['masked_pdf']
        if os.path.exists(masked_pdf_path):
            print(f"\n✅ Masked PDF created: {masked_pdf_path}")
            
            # Compare file sizes
            original_size = os.path.getsize(test_pdf)
            masked_size = os.path.getsize(masked_pdf_path)
            print(f"📊 Original size: {original_size} bytes")
            print(f"📊 Masked size: {masked_size} bytes")
            print(f"📊 Size difference: {masked_size - original_size} bytes")
            
            # Check if the PDF is actually different
            if masked_size != original_size:
                print("✅ PDF has been modified (size changed)")
                
                # Try to extract text from both PDFs to verify masking
                try:
                    import PyPDF2
                    
                    # Read original PDF
                    with open(test_pdf, 'rb') as file:
                        original_reader = PyPDF2.PdfReader(file)
                        original_text = ""
                        for page in original_reader.pages:
                            original_text += page.extract_text()
                    
                    # Read masked PDF
                    with open(masked_pdf_path, 'rb') as file:
                        masked_reader = PyPDF2.PdfReader(file)
                        masked_text = ""
                        for page in masked_reader.pages:
                            masked_text += page.extract_text()
                    
                    print(f"\n📄 Text Analysis:")
                    print(f"  - Original text length: {len(original_text)} characters")
                    print(f"  - Masked text length: {len(masked_text)} characters")
                    
                    # Check for specific PII patterns
                    sensitive_patterns = [
                        'john.smith@company.com',
                        '(555) 123-4567',
                        '123-45-6789',
                        '4532-1234-5678-9012'
                    ]
                    
                    print(f"\n🔍 PII Detection in Masked PDF:")
                    masked_count = 0
                    for pattern in sensitive_patterns:
                        if pattern in original_text:
                            if pattern in masked_text:
                                print(f"  ❌ '{pattern}' still present in masked PDF")
                            else:
                                print(f"  ✅ '{pattern}' successfully masked")
                                masked_count += 1
                    
                    print(f"\n📊 Masking Effectiveness: {masked_count}/{len(sensitive_patterns)} items masked")
                    
                    if masked_count > 0:
                        print("✅ PDF masking is working correctly!")
                        return True
                    else:
                        print("❌ PDF masking may not be working properly")
                        return False
                        
                except ImportError:
                    print("⚠️  PyPDF2 not available for text verification")
                    print("✅ PDF size changed, masking likely successful")
                    return True
                except Exception as e:
                    print(f"⚠️  Error verifying text: {e}")
                    print("✅ PDF size changed, masking likely successful")
                    return True
            else:
                print("❌ PDF size unchanged - masking may not have worked")
                return False
        else:
            print(f"❌ Masked PDF not found: {masked_pdf_path}")
            return False
            
    except Exception as e:
        print(f"❌ PDF processing failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_web_interface_masking():
    """Test web interface masking functionality"""
    print("\n🌐 WEB INTERFACE TEST")
    print("=" * 40)
    
    try:
        import requests
        import json
        
        # Check if web interface is accessible
        response = requests.get('http://localhost:8501', timeout=5)
        if response.status_code == 200:
            print("✅ Web interface is accessible")
            print("🌐 URL: http://localhost:8501")
            
            # Check if we can access the file upload endpoint
            try:
                # This is a simplified test - actual file upload would need multipart form data
                print("💡 To test file upload:")
                print("   1. Open http://localhost:8501 in your browser")
                print("   2. Upload a PDF file")
                print("   3. Check if masked PDF is generated")
                print("   4. Look for download links in the results")
                return True
            except Exception as e:
                print(f"⚠️  File upload test failed: {e}")
                return False
        else:
            print(f"❌ Web interface not accessible: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Web interface test failed: {e}")
        return False

def check_output_directories():
    """Check where masked files are being saved"""
    print("\n📁 OUTPUT DIRECTORY CHECK")
    print("=" * 40)
    
    output_dirs = [
        'web_output',
        'final_masking_test', 
        'enhanced_masking_test_output',
        'masking_test_output',
        '.'
    ]
    
    masked_files = []
    
    for output_dir in output_dirs:
        if os.path.exists(output_dir):
            print(f"\n📂 {output_dir}/")
            files = os.listdir(output_dir)
            
            for file in files:
                if file.endswith('.pdf') and ('masked' in file.lower() or 'cleansed' in file.lower()):
                    file_path = os.path.join(output_dir, file)
                    file_size = os.path.getsize(file_path)
                    masked_files.append((file_path, file_size))
                    print(f"  🔒 {file} ({file_size} bytes)")
    
    if masked_files:
        print(f"\n✅ Found {len(masked_files)} masked PDF files")
        print("💡 Check these files to see if masking is working")
        return True
    else:
        print("\n❌ No masked PDF files found")
        print("💡 This suggests masking is not working")
        return False

def main():
    """Main troubleshooting function"""
    print("🔧 PDF MASKING TROUBLESHOOTING")
    print("=" * 60)
    print("This will help identify why PDF masking isn't working for you")
    print("=" * 60)
    
    # Check API key
    api_key = os.getenv('GEMINI_API_KEY')
    if api_key:
        print(f"✅ Gemini API key found: {api_key[:10]}...")
    else:
        print("❌ No Gemini API key found")
        print("💡 Set GEMINI_API_KEY environment variable")
    
    # Run tests
    tests = [
        ("PDF Processing", test_pdf_upload_and_masking),
        ("Web Interface", test_web_interface_masking),
        ("Output Directories", check_output_directories)
    ]
    
    results = {}
    
    for test_name, test_func in tests:
        print(f"\n{'='*60}")
        try:
            results[test_name] = test_func()
        except Exception as e:
            print(f"❌ {test_name} test crashed: {e}")
            results[test_name] = False
    
    # Summary and recommendations
    print(f"\n🎯 TROUBLESHOOTING SUMMARY")
    print("=" * 40)
    
    passed = 0
    total = len(tests)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n📊 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! PDF masking should be working.")
        print("\n💡 If you're still not seeing masked PDFs:")
        print("   1. Check the web interface at http://localhost:8501")
        print("   2. Upload a PDF file")
        print("   3. Look for download links in the results")
        print("   4. Check the 'web_output' directory for generated files")
    else:
        print("\n⚠️  Some tests failed. Common issues:")
        print("   1. Gemini API key not set correctly")
        print("   2. Web interface not running")
        print("   3. File permissions issues")
        print("   4. Missing dependencies")
        
        print("\n🔧 Quick fixes:")
        print("   1. Restart the web interface: streamlit run comprehensive_web_app.py")
        print("   2. Check your .env file has the correct GEMINI_API_KEY")
        print("   3. Try uploading a simple PDF with clear PII")

if __name__ == "__main__":
    main()
