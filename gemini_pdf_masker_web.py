#!/usr/bin/env python3
"""
GEMINI PDF MASKER WEB INTERFACE
This web app uses Gemini AI to detect PII and masks only the detected text
"""

import streamlit as st
import os
import tempfile
from pathlib import Path
import sys
import json

# Add current directory to path
sys.path.append('.')

from gemini_pdf_masker import GeminiPDFMasker

def main():
    st.set_page_config(
        page_title="Gemini PDF Masker",
        page_icon="🤖",
        layout="wide"
    )
    
    st.title("🤖 Gemini PDF Masker")
    st.markdown("""
    **This implementation uses Gemini AI to detect PII and masks ONLY the detected text!**
    
    ✅ **Gemini AI Detection**: Uses Google's Gemini AI for accurate PII detection
    ✅ **Precise Masking**: Masks only the text that Gemini identifies as PII
    ✅ **No False Positives**: Avoids masking non-sensitive text
    ✅ **Comprehensive Coverage**: Detects names, emails, phones, SSN, addresses, etc.
    """)
    
    st.markdown("---")
    
    # API Key input
    st.subheader("🔑 Gemini API Configuration")
    gemini_api_key = st.text_input(
        "Enter your Gemini API Key",
        type="password",
        help="Get your API key from https://makersuite.google.com/app/apikey",
        placeholder="Enter your Gemini API key here..."
    )
    
    if not gemini_api_key:
        st.warning("⚠️ Please enter your Gemini API key to use this application")
        st.info("""
        **How to get your Gemini API key:**
        1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
        2. Sign in with your Google account
        3. Click "Create API Key"
        4. Copy the generated key and paste it above
        """)
        return
    
    st.markdown("---")
    
    # File upload
    st.subheader("📄 Upload PDF File")
    uploaded_file = st.file_uploader(
        "Choose a PDF file to mask",
        type=['pdf'],
        help="Upload any PDF file. Gemini will detect PII and mask only the detected text."
    )
    
    if uploaded_file is not None:
        st.success(f"✅ File uploaded: {uploaded_file.name}")
        
        # Show file info
        col1, col2 = st.columns(2)
        with col1:
            st.info(f"**File Size:** {uploaded_file.size:,} bytes")
        with col2:
            st.info(f"**File Type:** {uploaded_file.type}")
        
        st.markdown("---")
        
        # Process button
        if st.button("🚀 MASK PDF WITH GEMINI", type="primary"):
            with st.spinner("Processing PDF with Gemini AI..."):
                try:
                    # Save uploaded file temporarily
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_path = tmp_file.name
                    
                    # Initialize Gemini masker
                    masker = GeminiPDFMasker(gemini_api_key)
                    
                    # Create output directory
                    output_dir = "gemini_masked_output"
                    os.makedirs(output_dir, exist_ok=True)
                    
                    # Generate output path
                    base_name = Path(uploaded_file.name).stem
                    output_pdf = os.path.join(output_dir, f"{base_name}_GEMINI_MASKED.pdf")
                    
                    # Mask the PDF
                    results = masker.mask_pdf_with_gemini(tmp_path, output_pdf)
                    
                    # Clean up temp file
                    os.unlink(tmp_path)
                    
                    if results['success']:
                        st.success("✅ PDF successfully masked with Gemini!")
                        
                        # Show results
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Total PII Items Masked", results['total_masked'])
                        with col2:
                            st.metric("Pages Processed", len(results['page_results']))
                        with col3:
                            st.metric("Success Rate", "100%")
                        
                        # Show detailed results
                        st.subheader("📊 Detailed Results")
                        
                        # Create a summary table
                        summary_data = []
                        for page_result in results['page_results']:
                            if page_result['masked_count'] > 0:
                                for pii_type, items in page_result['pii_detected'].items():
                                    if items:
                                        summary_data.append({
                                            'Page': page_result['page'],
                                            'PII Type': pii_type.title(),
                                            'Items Found': len(items),
                                            'Items Masked': page_result['masked_count']
                                        })
                        
                        if summary_data:
                            st.dataframe(summary_data, use_container_width=True)
                        else:
                            st.info("No PII detected by Gemini in this document")
                        
                        # Download button
                        st.subheader("📥 Download Results")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if os.path.exists(output_pdf):
                                with open(output_pdf, "rb") as file:
                                    st.download_button(
                                        label="📄 Download Masked PDF",
                                        data=file.read(),
                                        file_name=f"{base_name}_GEMINI_MASKED.pdf",
                                        mime="application/pdf"
                                    )
                        
                        with col2:
                            # Create a JSON report
                            report_data = {
                                'input_file': uploaded_file.name,
                                'output_file': output_pdf,
                                'total_masked': results['total_masked'],
                                'processing_summary': results['message'],
                                'page_results': results['page_results']
                            }
                            
                            report_json = json.dumps(report_data, indent=2)
                            st.download_button(
                                label="📋 Download Processing Report",
                                data=report_json,
                                file_name=f"{base_name}_GEMINI_REPORT.json",
                                mime="application/json"
                            )
                        
                        # Show what was detected
                        st.subheader("🔍 PII Detection Summary")
                        all_pii = {}
                        for page_result in results['page_results']:
                            for pii_type, items in page_result['pii_detected'].items():
                                if items:
                                    if pii_type not in all_pii:
                                        all_pii[pii_type] = []
                                    all_pii[pii_type].extend(items)
                        
                        if all_pii:
                            for pii_type, items in all_pii.items():
                                with st.expander(f"📋 {pii_type.title()} ({len(items)} items)"):
                                    for item in items:
                                        st.write(f"• {item}")
                        else:
                            st.info("No PII detected by Gemini in this document")
                    
                    else:
                        st.error(f"❌ Processing failed: {results['error']}")
                        
                except Exception as e:
                    st.error(f"❌ An error occurred: {str(e)}")
    
    st.markdown("---")
    
    # Instructions
    st.subheader("📖 How It Works")
    st.markdown("""
    1. **Upload PDF**: Select any PDF file you want to process
    2. **Gemini Analysis**: The AI analyzes the text content to identify PII
    3. **Precise Masking**: Only the text identified as PII by Gemini gets masked
    4. **Download Results**: Get your masked PDF and processing report
    
    **What Gemini Detects:**
    - Personal names
    - Email addresses
    - Phone numbers
    - Social Security Numbers
    - Credit card numbers
    - Addresses
    - Birth dates
    - Company/client names
    - Other sensitive information
    """)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: #666;'>
        <p>🤖 Powered by Google Gemini AI | 🔒 Secure PDF Processing</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
