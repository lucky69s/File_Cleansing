#!/usr/bin/env python3
"""
Enhanced Web Interface for Comprehensive File Cleansing and Analysis
Case Study Solution for Security Consultants
"""

import streamlit as st
import os
import json
import zipfile
import tempfile
import io
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv
from comprehensive_file_processor import ComprehensiveFileProcessor

# Load environment variables from .env file
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="File Cleansing & Analysis System",
    page_icon="🔒",
    layout="wide"
)

# Title and description
st.title("🔒 Comprehensive File Cleansing & Analysis System")
st.markdown("""
**Security Consultant Case Study Solution**

**Automated File Cleansing Workflow:**
1. **Multi-Format Processing** - PDFs, Images, PowerPoint, Excel, Text files
2. **PII & Client Data Removal** - AI-powered sensitive information detection
3. **Logo Detection & Masking** - Automated logo identification and removal
4. **Security Content Analysis** - IAM policies, firewall rules, IDS/IPS logs
5. **Standardized Output** - Clean, anonymized data for consultant analysis

**File Analysis Workflow:**
- **Text Extraction**: OCR for images, parsing for documents
- **Content Interpretation**: Security policy identification
- **Preparation for Evaluation**: Standardized, cleansed output
""")

# Sidebar for configuration
st.sidebar.header("🔧 Configuration")

# Gemini API Key input
gemini_key = st.sidebar.text_input(
    "Gemini API Key (Optional)",
    type="password",
    value=os.getenv('GEMINI_API_KEY', ''),
    help="Enter your Google Gemini API key for enhanced PII detection and security analysis. Leave empty to use the key from .env file."
)

# Processing options
st.sidebar.header("⚙️ Processing Options")
enable_security_analysis = st.sidebar.checkbox("Enable Security Analysis", value=True, help="Analyze for IAM policies, firewall rules, IDS/IPS logs")
enable_logo_detection = st.sidebar.checkbox("Enable Logo Detection", value=True, help="Detect and mask company logos")
enable_pii_detection = st.sidebar.checkbox("Enable PII Detection", value=True, help="Detect and mask personally identifiable information")

# File upload section
st.header("📁 Upload Files for Processing")

# File type selection
upload_type = st.radio(
    "Select Upload Type:",
    ["Single File", "ZIP Archive"],
    help="Choose whether to upload a single file or a ZIP archive containing multiple files"
)

if upload_type == "Single File":
    uploaded_file = st.file_uploader(
        "Choose a file to process",
        type=['pdf', 'jpg', 'jpeg', 'png', 'pptx', 'xlsx', 'txt'],
        help="Supported formats: PDF, Images (JPG/PNG), PowerPoint, Excel, Text"
    )
    uploaded_files = [uploaded_file] if uploaded_file else []
else:
    uploaded_zip = st.file_uploader(
        "Choose a ZIP file containing multiple files",
        type=['zip'],
        help="Upload a ZIP file containing various file formats for batch processing"
    )
    uploaded_files = [uploaded_zip] if uploaded_zip else []

if uploaded_files and uploaded_files[0] is not None:
    # Display file info
    file = uploaded_files[0]
    st.success(f"✅ File uploaded: {file.name}")
    st.info(f"File size: {file.size / 1024:.1f} KB")
    
    # Process button
    if st.button("🚀 Process Files", type="primary"):
        with st.spinner("Processing files through comprehensive analysis pipeline..."):
            try:
                # Save uploaded file temporarily
                with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file.name).suffix) as tmp_file:
                    tmp_file.write(file.getvalue())
                    tmp_path = tmp_file.name
                
                # Initialize processor (use environment variable if no key provided)
                api_key = gemini_key if gemini_key else os.getenv('GEMINI_API_KEY')
                processor = ComprehensiveFileProcessor(gemini_api_key=api_key)
                
                # Process based on file type
                if upload_type == "ZIP Archive":
                    results = processor.process_zip_file(tmp_path)
                else:
                    # Create output directory
                    output_dir = "web_output"
                    os.makedirs(output_dir, exist_ok=True)
                    results = processor.process_single_file(tmp_path, file.name, output_dir)
                
                # Clean up temp file
                os.unlink(tmp_path)
                
                if 'error' in results:
                    st.error(f"❌ Processing failed: {results['error']}")
                else:
                    st.success("✅ Processing completed successfully!")
                    
                    # Display comprehensive results
                    st.header("📊 Processing Results")
                    
                    # Display file information
                    st.subheader("📄 File Information")
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("File Type", results.get('file_type', 'Unknown'))
                    
                    with col2:
                        st.metric("Processing Time", results.get('processing_timestamp', 'Unknown'))
                    
                    with col3:
                        st.metric("Original Name", results.get('original_name', 'Unknown'))
                    
                    # PII Detection Results
                    if 'pii_detected' in results and results['pii_detected']:
                        st.subheader("🔍 PII Detection Results")
                        
                        # Handle different PII data structures
                        if isinstance(results['pii_detected'], dict):
                            # Calculate total PII count across all pages
                            total_pii_count = 0
                            for page_key, page_pii in results['pii_detected'].items():
                                if isinstance(page_pii, dict):
                                    total_pii_count += sum(len(v) for v in page_pii.values() if isinstance(v, list))
                                elif isinstance(page_pii, list):
                                    total_pii_count += len(page_pii)
                            
                            st.metric("PII Items Found", total_pii_count)
                            
                            # Show detailed PII by page
                            for page_key, page_pii in results['pii_detected'].items():
                                if isinstance(page_pii, dict) and page_pii:
                                    st.write(f"**{page_key}:**")
                                    for pii_type, pii_items in page_pii.items():
                                        if pii_items and isinstance(pii_items, list):
                                            st.write(f"  *{pii_type}:*")
                                            for item in pii_items[:3]:  # Show first 3 items
                                                st.write(f"    • {item}")
                                            if len(pii_items) > 3:
                                                st.write(f"    ... and {len(pii_items) - 3} more")
                                        elif pii_items:
                                            st.write(f"  *{pii_type}:* {pii_items}")
                                elif isinstance(page_pii, list) and page_pii:
                                    st.write(f"**{page_key}:**")
                                    for item in page_pii[:3]:
                                        st.write(f"  • {item}")
                                    if len(page_pii) > 3:
                                        st.write(f"  ... and {len(page_pii) - 3} more")
                        
                        elif isinstance(results['pii_detected'], list):
                            pii_count = len(results['pii_detected'])
                            st.metric("PII Items Found", pii_count)
                            
                            # Show PII items
                            for i, item in enumerate(results['pii_detected'][:5]):
                                if isinstance(item, dict):
                                    st.write(f"• {item.get('text', str(item))}")
                                else:
                                    st.write(f"• {item}")
                            if len(results['pii_detected']) > 5:
                                st.write(f"... and {len(results['pii_detected']) - 5} more")
                    
                    # Logo Detection Results
                    if 'logos_detected' in results and results['logos_detected']:
                        st.subheader("🏢 Logo Detection Results")
                        
                        # Handle different logo data structures
                        if isinstance(results['logos_detected'], dict):
                            logo_count = sum(len(v) for v in results['logos_detected'].values())
                            st.metric("Logos Detected", logo_count)
                        elif isinstance(results['logos_detected'], list):
                            logo_count = len(results['logos_detected'])
                            st.metric("Logos Detected", logo_count)
                        else:
                            st.metric("Logos Detected", 0)
                    
                    # Security Elements
                    if 'security_elements' in results and results['security_elements']:
                        st.subheader("🔒 Security Elements")
                        
                        # Handle different security data structures
                        if isinstance(results['security_elements'], dict):
                            security_count = sum(len(v) for v in results['security_elements'].values())
                            st.metric("Security Elements Found", security_count)
                        elif isinstance(results['security_elements'], list):
                            security_count = len(results['security_elements'])
                            st.metric("Security Elements Found", security_count)
                        else:
                            st.metric("Security Elements Found", 0)
                    
                    # Content Preview
                    if 'cleansed_content' in results and results['cleansed_content']:
                        st.subheader("📝 Cleansed Content Preview")
                        content_preview = results['cleansed_content'][:500] + "..." if len(results['cleansed_content']) > 500 else results['cleansed_content']
                        st.text_area("Content", content_preview, height=200)
                    
                    # Download section
                    st.header("📥 Download Results")
                    
                    # Single file downloads
                    if 'output_files' in results:
                        st.subheader("📁 Download Processed Files")
                        
                        file_name = results.get('original_name', 'processed_file')
                        st.write(f"**{file_name}**")
                        
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            # Download PDF
                            if 'cleansed_pdf' in results['output_files']:
                                pdf_path = results['output_files']['cleansed_pdf']
                                if os.path.exists(pdf_path):
                                    with open(pdf_path, 'rb') as f:
                                        st.download_button(
                                            label="📄 Download Cleansed PDF",
                                            data=f.read(),
                                            file_name=f"{Path(file_name).stem}_cleansed.pdf",
                                            mime="application/pdf",
                                            key=f"pdf_single"
                                        )
                        
                        with col2:
                            # Download text version
                            if 'cleansed_text' in results['output_files']:
                                text_path = results['output_files']['cleansed_text']
                                if os.path.exists(text_path):
                                    with open(text_path, 'r') as f:
                                        st.download_button(
                                            label="📝 Download Cleansed Text",
                                            data=f.read(),
                                            file_name=f"{Path(file_name).stem}_cleansed.txt",
                                            mime="text/plain",
                                            key=f"text_single"
                                        )
                        
                        with col3:
                            # Download analysis report
                            if 'analysis_report' in results['output_files']:
                                report_path = results['output_files']['analysis_report']
                                if os.path.exists(report_path):
                                    with open(report_path, 'r') as f:
                                        st.download_button(
                                            label="📊 Download Analysis Report",
                                            data=f.read(),
                                            file_name=f"{Path(file_name).stem}_analysis.json",
                                            mime="application/json",
                                            key=f"report_single"
                                        )
                    
                    # Display detailed report
                    if st.checkbox("Show Detailed Processing Report"):
                        st.json(results)
                
            except Exception as e:
                st.error(f"❌ An error occurred: {str(e)}")

# Case Study Information
st.header("📖 Case Study Solution Overview")

st.markdown("""
### 🎯 Problem Statement Addressed

This system addresses the Security Consultant case study requirements:

**✅ File Cleansing Workflow:**
- **Multi-format Support**: PDFs, Images, PowerPoint, Excel, Text files
- **PII Detection**: Names, emails, phones, addresses, SSN, credit cards
- **Client Data Removal**: Company names, logos, client-specific information
- **Logo Masking**: Automated detection and removal of company logos

**✅ File Analysis Workflow:**
- **Text Extraction**: OCR for images, parsing for documents
- **Content Interpretation**: Security policy identification
- **Security Analysis**: IAM policies, firewall rules, IDS/IPS logs, network config
- **Standardized Output**: Clean, anonymized data for consultant evaluation

### 🔧 Technical Implementation

**Processing Pipeline:**
1. **File Type Detection** - Automatic format recognition
2. **Content Extraction** - OCR, parsing, text extraction
3. **PII Detection** - AI-powered sensitive information identification
4. **Logo Detection** - Computer vision-based logo identification
5. **Security Analysis** - Pattern matching for security elements
6. **Content Cleansing** - Removal and masking of sensitive data
7. **Output Generation** - Standardized, cleansed files

**Supported File Formats:**
- **PDFs**: Scanned and text-based documents
- **Images**: JPEG, PNG, BMP, TIFF (screenshots, scanned docs)
- **PowerPoint**: PPTX presentations
- **Excel**: XLSX/XLS spreadsheets
- **Text**: Plain text files
- **ZIP Archives**: Batch processing of multiple files

### 📊 Output Deliverables

**1. Cleansed Files:**
- Original content with PII and logos removed
- Standardized text format for analysis
- Individual files or batch ZIP download

**2. Comprehensive Analysis Report:**
- Detailed processing results
- Security element identification
- PII detection summary
- Processing statistics

**3. Security Analysis:**
- IAM policy statements
- Firewall rule entries
- IDS/IPS log snippets
- Network configuration details
""")

# Requirements and Setup
st.header("🔧 System Requirements")

st.markdown("""
### Required Dependencies:
- `PyMuPDF` (fitz) - PDF processing
- `pytesseract` - OCR text extraction
- `opencv-python` - Image processing
- `ultralytics` - YOLO logo detection
- `google-generativeai` - Gemini AI integration
- `pandas` - Excel processing
- `python-pptx` - PowerPoint processing
- `streamlit` - Web interface

### Installation:
```bash
pip install PyMuPDF pytesseract opencv-python ultralytics google-generativeai pandas python-pptx streamlit
```

### Optional:
- Google Gemini API key for enhanced PII detection
- YOLO model file (yolov8n.pt) for logo detection
""")

# Footer
st.markdown("---")
st.markdown("**Comprehensive File Cleansing & Analysis System** - Security Consultant Case Study Solution")
