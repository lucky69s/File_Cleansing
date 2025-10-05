#!/usr/bin/env python3
"""
Web Interface Integration for Complete PDF Processing
This adds the complete PDF processing option to your web interface
"""

import streamlit as st
import os
import tempfile
from pathlib import Path
import sys

# Add current directory to path
sys.path.append('.')

from complete_pdf_processor import CompletePDFProcessor

def main():
    st.set_page_config(
        page_title="Complete PDF Processor",
        page_icon="🔒",
        layout="wide"
    )
    
    st.title("🔒 Complete PDF Processing Pipeline")
    st.markdown("""
    **Complete Workflow:**
    1. 📄 Convert PDF to high-resolution images
    2. 🔍 Extract text using OCR
    3. 🎯 Detect PII in extracted text
    4. 🖤 Draw black rectangles over PII on images
    5. 📄 Merge images back to PDF
    6. 📝 Generate clean text with PII removed
    7. 📁 Provide both masked PDF and clean text
    """)
    
    st.markdown("---")
    
    # File upload
    uploaded_file = st.file_uploader(
        "Choose a PDF file for complete processing",
        type=['pdf'],
        help="Upload any PDF (text-based or image-based) for complete processing"
    )
    
    if uploaded_file is not None:
        st.success(f"✅ File uploaded: {uploaded_file.name}")
        st.info(f"File size: {uploaded_file.size / 1024:.1f} KB")
        
        # Processing options
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("🔧 Processing Options")
            mask_color = st.selectbox(
                "Mask Color",
                ["Black", "White", "Gray"],
                help="Color for masking sensitive data"
            )
            
            ocr_quality = st.selectbox(
                "OCR Quality",
                ["High (3x zoom)", "Medium (2x zoom)", "Fast (1x zoom)"],
                help="Higher quality = better OCR but slower processing"
            )
        
        with col2:
            st.subheader("📊 Expected Output")
            st.info("""
            **You will get:**
            - 📄 Masked PDF with black rectangles
            - 📝 Clean text file with [REDACTED]
            - 📊 Processing report
            - 🔍 PII detection summary
            """)
        
        # Process button
        if st.button("🚀 Start Complete Processing", type="primary"):
            with st.spinner("Processing PDF through complete pipeline..."):
                try:
                    # Save uploaded file temporarily
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_path = tmp_file.name
                    
                    # Initialize processor
                    processor = CompletePDFProcessor()
                    
                    # Create output directory
                    output_dir = "complete_processing_output"
                    os.makedirs(output_dir, exist_ok=True)
                    
                    # Generate output paths
                    base_name = Path(uploaded_file.name).stem
                    output_pdf = os.path.join(output_dir, f"{base_name}_complete_processed.pdf")
                    
                    # Process PDF
                    results = processor.process_pdf_complete(tmp_path, output_pdf)
                    
                    # Clean up temp file
                    os.unlink(tmp_path)
                    
                    if results['success']:
                        st.success("✅ Complete processing completed successfully!")
                        
                        # Display results
                        st.header("📊 Processing Results")
                        
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            st.metric("Pages Processed", results['total_pages'])
                        
                        with col2:
                            st.metric("PII Items Detected", results['total_pii_detected'])
                        
                        with col3:
                            st.metric("Images Created", results['processing_summary']['pdf_to_images'])
                        
                        with col4:
                            st.metric("Clean Text Length", f"{results['processing_summary']['clean_text_generated']} chars")
                        
                        # Download section
                        st.header("📥 Download Results")
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            # Download masked PDF
                            if os.path.exists(results['output_pdf']):
                                with open(results['output_pdf'], 'rb') as f:
                                    st.download_button(
                                        label="📄 Download Masked PDF",
                                        data=f.read(),
                                        file_name=f"{base_name}_masked.pdf",
                                        mime="application/pdf",
                                        help="PDF with black rectangles over sensitive data"
                                    )
                        
                        with col2:
                            # Download clean text
                            if os.path.exists(results['output_text']):
                                with open(results['output_text'], 'r', encoding='utf-8') as f:
                                    clean_text = f.read()
                                    st.download_button(
                                        label="📝 Download Clean Text",
                                        data=clean_text,
                                        file_name=f"{base_name}_clean_text.txt",
                                        mime="text/plain",
                                        help="Text file with PII replaced by [REDACTED]"
                                    )
                        
                        # Show processing summary
                        st.subheader("📋 Processing Summary")
                        
                        summary = results['processing_summary']
                        
                        st.json({
                            "PDF to Images": f"{summary['pdf_to_images']} pages converted",
                            "Images Processed": f"{summary['images_processed']} images analyzed",
                            "PII Items Masked": f"{summary['pii_items_masked']} sensitive items",
                            "Clean Text Generated": f"{summary['clean_text_generated']} characters",
                            "Output Files": [
                                results['output_pdf'],
                                results['output_text']
                            ]
                        })
                        
                        # Show clean text preview
                        if os.path.exists(results['output_text']):
                            st.subheader("📄 Clean Text Preview")
                            with open(results['output_text'], 'r', encoding='utf-8') as f:
                                clean_text = f.read()
                                st.text_area("Clean Text Content", clean_text, height=300)
                        
                    else:
                        st.error(f"❌ Processing failed: {results['error']}")
                        
                except Exception as e:
                    st.error(f"❌ Processing failed: {e}")
                    import traceback
                    st.code(traceback.format_exc())
    
    else:
        st.info("👆 Please upload a PDF file to start complete processing")
        
        # Show example
        st.subheader("📋 What This Does")
        
        st.markdown("""
        **For any PDF (text-based or image-based):**
        
        1. **📄 PDF → Images**: Converts each page to high-resolution images
        2. **🔍 OCR Extraction**: Extracts text from images using advanced OCR
        3. **🎯 PII Detection**: Finds sensitive information in extracted text
        4. **🖤 Visual Masking**: Draws black rectangles over PII on images
        5. **📄 Images → PDF**: Merges masked images back to PDF
        6. **📝 Clean Text**: Generates text with PII replaced by [REDACTED]
        
        **Output:**
        - Masked PDF with visual black rectangles
        - Clean text file for data analysis
        - Complete processing report
        """)
        
        # Show supported file types
        st.subheader("📁 Supported File Types")
        st.markdown("""
        - ✅ **Text-based PDFs**: Direct text extraction + masking
        - ✅ **Image-based PDFs**: OCR extraction + masking  
        - ✅ **Scanned PDFs**: OCR extraction + masking
        - ✅ **Mixed PDFs**: Both methods as needed
        """)

if __name__ == "__main__":
    main()
