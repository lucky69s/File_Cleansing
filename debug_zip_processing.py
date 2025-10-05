#!/usr/bin/env python3
"""
Quick debug script to help troubleshoot ZIP processing issues
"""

import os
import tempfile
import zipfile
import time
from pathlib import Path

def debug_zip_contents(zip_path):
    """Debug what's inside a ZIP file"""
    print(f"🔍 Debugging ZIP file: {zip_path}")
    
    try:
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            file_list = zip_ref.namelist()
            print(f"📁 Total entries in ZIP: {len(file_list)}")
            
            files_to_process = [f for f in file_list if not f.endswith('/')]
            print(f"📄 Files to process: {len(files_to_process)}")
            
            print("\n📋 File list:")
            for i, file_name in enumerate(files_to_process[:10]):  # Show first 10 files
                try:
                    file_info = zip_ref.getinfo(file_name)
                    print(f"  {i+1}. {file_name} ({file_info.file_size} bytes)")
                except Exception as e:
                    print(f"  {i+1}. {file_name} (Error: {e})")
            
            if len(files_to_process) > 10:
                print(f"  ... and {len(files_to_process) - 10} more files")
            
            # Check for potentially problematic files
            large_files = [f for f in files_to_process if zip_ref.getinfo(f).file_size > 10 * 1024 * 1024]  # > 10MB
            if large_files:
                print(f"\n⚠️  Large files detected (>10MB): {len(large_files)}")
                for f in large_files:
                    size_mb = zip_ref.getinfo(f).file_size / (1024 * 1024)
                    print(f"  - {f} ({size_mb:.1f} MB)")
            
            # Check file extensions
            extensions = {}
            for f in files_to_process:
                ext = Path(f).suffix.lower()
                extensions[ext] = extensions.get(ext, 0) + 1
            
            print(f"\n📊 File types:")
            for ext, count in sorted(extensions.items()):
                print(f"  {ext or 'no extension'}: {count} files")
                
    except Exception as e:
        print(f"❌ Error reading ZIP file: {e}")

def create_test_zip():
    """Create a small test ZIP for testing"""
    test_files = [
        ("test1.txt", "This is a simple text file for testing."),
        ("test2.txt", "Another test file with some content."),
        ("test3.txt", "Third test file with different content."),
    ]
    
    with tempfile.NamedTemporaryFile(suffix='.zip', delete=False) as tmp_zip:
        with zipfile.ZipFile(tmp_zip.name, 'w') as zf:
            for filename, content in test_files:
                zf.writestr(filename, content)
        
        print(f"✅ Test ZIP created: {tmp_zip.name}")
        return tmp_zip.name

if __name__ == "__main__":
    print("🔧 ZIP Processing Debug Tool")
    print("=" * 40)
    
    # Check if there's a ZIP file in the current directory
    zip_files = list(Path('.').glob('*.zip'))
    
    if zip_files:
        print(f"Found {len(zip_files)} ZIP file(s) in current directory:")
        for zip_file in zip_files:
            print(f"  - {zip_file}")
        
        # Debug the first ZIP file
        debug_zip_contents(zip_files[0])
    else:
        print("No ZIP files found in current directory")
        print("Creating a test ZIP file...")
        test_zip = create_test_zip()
        debug_zip_contents(test_zip)
        
        # Clean up test file
        os.unlink(test_zip)
        print(f"🧹 Cleaned up test file: {test_zip}")
    
    print("\n💡 Tips for troubleshooting:")
    print("1. Large files (>10MB) can cause processing delays")
    print("2. Many files can cause memory issues")
    print("3. Unsupported file types may cause errors")
    print("4. Use debug mode in the web app to limit file processing")
    print("5. Check the logs for specific error messages")
