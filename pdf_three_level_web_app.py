#!/usr/bin/env python3
"""
Streamlit Web Interface for Three-Level PDF Processing
"""

import streamlit as st
import os
import json
from pathlib import Path
import tempfile
from pdf_three_level_processor import PDFThreeLevelProcessor

# Page configuration
st.set_page_config(
    page_title="Three-Level PDF Processor",
    page_icon="🔒",
    layout="wide"
)

# Title and description
st.title("🔒 Three-Level PDF Processing Pipeline")
st.markdown("""
**Complete PDF Security Processing:**
1. **OCR Text Extraction** - Extract all text from PDF pages
2. **Gemini PII Detection** - AI-powered personal information detection
3. **Logo Detection** - Identify and mask company logos
4. **Unified Output** - Generate masked PDF with processing report
""")

# Sidebar for configuration
st.sidebar.header("Configuration")

# Gemini API Key input
gemini_key = st.sidebar.text_input(
    "Gemini API Key (Optional)",
    type="password",
    help="Enter your Google Gemini API key for enhanced PII detection"
)

# File upload
st.header("📁 Upload PDF File")
uploaded_file = st.file_uploader(
    "Choose a PDF file",
    type=['pdf'],
    help="Upload a PDF file for processing"
)

if uploaded_file is not None:
    # Display file info
    st.success(f"✅ File uploaded: {uploaded_file.name}")
    st.info(f"File size: {uploaded_file.size / 1024:.1f} KB")
    
    # Process button
    if st.button("🚀 Process PDF", type="primary"):
        with st.spinner("Processing PDF through three levels..."):
            try:
                # Save uploaded file temporarily
                with tempfile.NamedTemporaryFile(delete=False, suffix='.pdf') as tmp_file:
                    tmp_file.write(uploaded_file.getvalue())
                    tmp_path = tmp_file.name
                
                # Initialize processor
                processor = PDFThreeLevelProcessor(gemini_api_key=gemini_key)
                
                # Process PDF
                results = processor.process_pdf_complete(tmp_path)
                
                # Clean up temp file
                os.unlink(tmp_path)
                
                if 'error' in results:
                    st.error(f"❌ Processing failed: {results['error']}")
                else:
                    st.success("✅ Processing completed successfully!")
                    
                    # Display results
                    st.header("📊 Processing Results")
                    
                    col1, col2, col3, col4 = st.columns(4)
                    
                    with col1:
                        st.metric("Total Pages", results['summary']['total_pages'])
                    
                    with col2:
                        st.metric("Pages with PII", results['summary']['pages_with_pii'])
                    
                    with col3:
                        st.metric("Pages with Logos", results['summary']['pages_with_logos'])
                    
                    with col4:
                        st.metric("Total PII Items", results['summary']['total_pii_items'])
                    
                    # Processing steps details
                    st.header("🔍 Processing Steps Details")
                    
                    # OCR Results
                    with st.expander("📝 OCR Text Extraction Results"):
                        ocr_data = results['processing_steps']['ocr']
                        st.write(f"**Status:** {ocr_data['status']}")
                        st.write(f"**Pages Processed:** {ocr_data['pages_processed']}")
                        st.write(f"**Total Characters:** {ocr_data['total_characters']}")
                    
                    # PII Detection Results
                    with st.expander("🔍 PII Detection Results"):
                        pii_data = results['processing_steps']['pii_detection']
                        st.write(f"**Status:** {pii_data['status']}")
                        st.write(f"**Pages with PII:** {pii_data['pages_with_pii']}")
                        st.write(f"**Total PII Items:** {pii_data['total_pii_items']}")
                    
                    # Logo Detection Results
                    with st.expander("🏢 Logo Detection Results"):
                        logo_data = results['processing_steps']['logo_detection']
                        st.write(f"**Status:** {logo_data['status']}")
                        st.write(f"**Pages with Logos:** {logo_data['pages_with_logos']}")
                        st.write(f"**Total Logos:** {logo_data['total_logos']}")
                    
                    # Download section
                    st.header("📥 Download Results")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if 'masked_pdf' in results['output_files']:
                            with open(results['output_files']['masked_pdf'], 'rb') as f:
                                st.download_button(
                                    label="📄 Download Masked PDF",
                                    data=f.read(),
                                    file_name=f"{Path(uploaded_file.name).stem}_masked.pdf",
                                    mime="application/pdf"
                                )
                    
                    with col2:
                        if 'report' in results['output_files']:
                            with open(results['output_files']['report'], 'r') as f:
                                report_data = f.read()
                                st.download_button(
                                    label="📋 Download Processing Report",
                                    data=report_data,
                                    file_name=f"{Path(uploaded_file.name).stem}_report.json",
                                    mime="application/json"
                                )
                    
                    # Display detailed report
                    if st.checkbox("Show Detailed Processing Report"):
                        with open(results['output_files']['report'], 'r') as f:
                            report = json.load(f)
                        
                        st.json(report)
                
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")

# Instructions
st.header("📖 How to Use")

st.markdown("""
### Step-by-Step Instructions:

1. **Upload PDF**: Click "Browse files" and select your PDF document
2. **Configure**: Optionally enter your Gemini API key for enhanced PII detection
3. **Process**: Click "Process PDF" to run the three-level pipeline
4. **Review**: Check the processing results and metrics
5. **Download**: Get your masked PDF and detailed processing report

### What Each Level Does:

**Level 1 - OCR Text Extraction:**
- Converts PDF pages to high-resolution images
- Uses Tesseract OCR to extract all text content
- Provides text data for PII analysis

**Level 2 - Gemini PII Detection:**
- Sends extracted text to Google Gemini AI
- Identifies personal information (names, emails, phones, etc.)
- Falls back to regex patterns if Gemini is unavailable

**Level 3 - Logo Detection:**
- Uses YOLO object detection on PDF pages
- Identifies company logos and branding elements
- Provides bounding box coordinates for masking

**Output Generation:**
- Creates masked PDF with logos redacted
- Generates detailed JSON report with all findings
- Provides comprehensive processing summary
""")

# Requirements
st.header("🔧 Requirements")

st.markdown("""
### Required Dependencies:
- `PyMuPDF` (fitz) - PDF processing
- `pytesseract` - OCR text extraction
- `opencv-python` - Image processing
- `ultralytics` - YOLO logo detection
- `google-generativeai` - Gemini AI integration
- `streamlit` - Web interface

### Optional:
- Google Gemini API key for enhanced PII detection
- YOLO model file (yolov8n.pt) for logo detection

### Installation:
```bash
pip install PyMuPDF pytesseract opencv-python ultralytics google-generativeai streamlit
```
""")

# Footer
st.markdown("---")
st.markdown("**Three-Level PDF Processing Pipeline** - Secure document processing with AI-powered detection")
