#!/usr/bin/env python3
"""
Quick test to verify Excel download functionality is working
"""

import streamlit as st
import os
import tempfile
import pandas as pd
from pathlib import Path
from comprehensive_file_processor import ComprehensiveFileProcessor

st.title("✅ Excel Download Test - Fixed Version")

st.info("This test verifies that Excel download functionality is working correctly.")

# Create a test Excel file
if st.button("🧪 Test Excel Download"):
    test_data = {
        'Name': ['John Smith', 'Jane Doe', 'Bob Johnson'],
        'Email': ['john@example.com', 'jane@test.org', 'bob@company.net'],
        'Phone': ['555-123-4567', '555-987-6543', '555-555-5555'],
        'SSN': ['123-45-6789', '987-65-4321', '456-78-9012']
    }
    
    df = pd.DataFrame(test_data)
    
    # Create temporary Excel file
    with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp:
        df.to_excel(tmp.name, index=False)
        excel_path = tmp.name
    
    st.success(f"✅ Created test Excel file: {excel_path}")
    
    # Process the file exactly like the main web app
    processor = ComprehensiveFileProcessor()
    output_dir = "test_output"
    os.makedirs(output_dir, exist_ok=True)
    
    results = processor.process_single_file(excel_path, 'test_excel.xlsx', output_dir)
    
    st.write("📊 Processing Results:")
    st.json(results)
    
    # Test the download logic
    st.write("🔍 Download Logic Test:")
    
    if 'output_files' in results and 'error' not in results:
        st.success("✅ Download section should be shown")
        
        file_name = results.get('original_name', 'processed_file')
        st.write(f"📁 File name: {file_name}")
        
        # Check Excel download
        if 'cleansed_excel' in results['output_files']:
            excel_path = results['output_files']['cleansed_excel']
            st.write(f"📊 Excel path: {excel_path}")
            st.write(f"📁 File exists: {os.path.exists(excel_path)}")
            
            if os.path.exists(excel_path):
                st.success("✅ Excel download button should be shown!")
                
                # Show the download button
                with open(excel_path, 'rb') as f:
                    st.download_button(
                        label="📊 Download Cleansed Excel",
                        data=f.read(),
                        file_name=f"{Path(file_name).stem}_cleansed.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        key="test_excel_download"
                    )
            else:
                st.error("❌ Excel file does not exist")
        else:
            st.error("❌ cleansed_excel not in output_files")
    else:
        st.error("❌ Download section would not be shown")
    
    # Clean up
    os.unlink(excel_path)
    st.success("🧹 Cleaned up test file")

st.markdown("---")
st.markdown("**Instructions:**")
st.markdown("1. Click the 'Test Excel Download' button above")
st.markdown("2. You should see a download button for the cleansed Excel file")
st.markdown("3. If you see the download button, the fix is working!")
st.markdown("4. Now try uploading an Excel file to the main web app")
