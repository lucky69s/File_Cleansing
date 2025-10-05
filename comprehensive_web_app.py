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
                    
                    # Summary metrics
                    if 'summary' in results:
                        summary = results['summary']
                        
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            st.metric("Total Files", summary.get('total_files', 0))
                        
                        with col2:
                            st.metric("PII Items Found", summary.get('total_pii_items', 0))
                        
                        with col3:
                            st.metric("Logos Detected", summary.get('total_logos', 0))
                        
                        with col4:
                            st.metric("Security Elements", summary.get('security_elements_found', 0))
                    
                    # File type breakdown
                    if 'files_by_type' in results.get('summary', {}):
                        st.subheader("📋 Files by Type")
                        file_types_df = pd.DataFrame(
                            list(results['summary']['files_by_type'].items()),
                            columns=['File Type', 'Count']
                        )
                        st.dataframe(file_types_df, use_container_width=True)
                    
                    # Security Analysis Results
                    if 'security_analysis' in results and results['security_analysis']:
                        st.header("🔍 Security Analysis Results")
                        
                        security_analysis = results['security_analysis']
                        
                        col1, col2 = st.columns(2)
                        
                        with col1:
                            st.subheader("IAM Policies")
                            if 'iam_policies' in security_analysis and security_analysis['iam_policies']:
                                for policy in security_analysis['iam_policies'][:5]:  # Show first 5
                                    st.write(f"• {policy}")
                                if len(security_analysis['iam_policies']) > 5:
                                    st.write(f"... and {len(security_analysis['iam_policies']) - 5} more")
                            else:
                                st.write("No IAM policies detected")
                        
                        with col2:
                            st.subheader("Firewall Rules")
                            if 'firewall_rules' in security_analysis and security_analysis['firewall_rules']:
                                for rule in security_analysis['firewall_rules'][:5]:  # Show first 5
                                    st.write(f"• {rule}")
                                if len(security_analysis['firewall_rules']) > 5:
                                    st.write(f"... and {len(security_analysis['firewall_rules']) - 5} more")
                            else:
                                st.write("No firewall rules detected")
                        
                        col3, col4 = st.columns(2)
                        
                        with col3:
                            st.subheader("IDS/IPS Logs")
                            if 'ids_ips_logs' in security_analysis and security_analysis['ids_ips_logs']:
                                for log in security_analysis['ids_ips_logs'][:5]:  # Show first 5
                                    st.write(f"• {log}")
                                if len(security_analysis['ids_ips_logs']) > 5:
                                    st.write(f"... and {len(security_analysis['ids_ips_logs']) - 5} more")
                            else:
                                st.write("No IDS/IPS logs detected")
                        
                        with col4:
                            st.subheader("Network Config")
                            if 'network_config' in security_analysis and security_analysis['network_config']:
                                for config in security_analysis['network_config'][:5]:  # Show first 5
                                    st.write(f"• {config}")
                                if len(security_analysis['network_config']) > 5:
                                    st.write(f"... and {len(security_analysis['network_config']) - 5} more")
                            else:
                                st.write("No network configuration detected")
                    
                    # Individual file results
                    if 'files_processed' in results:
                        st.header("📄 Individual File Results")
                        
                        for file_name, file_results in results['files_processed'].items():
                            with st.expander(f"📁 {file_name}"):
                                if 'error' in file_results:
                                    st.error(f"Error: {file_results['error']}")
                                else:
                                    # File type and processing status
                                    st.write(f"**File Type:** {file_results.get('file_type', 'Unknown')}")
                                    st.write(f"**Processing Time:** {file_results.get('processing_timestamp', 'Unknown')}")
                                    
                                    # PII Detection Results
                                    if 'pii_detected' in file_results and file_results['pii_detected']:
                                        st.write("**🔍 PII Detected:**")
                                        for section, pii_data in file_results['pii_detected'].items():
                                            st.write(f"  - {section}: {len(pii_data)} items")
                                    
                                    # Logo Detection Results
                                    if 'logos_detected' in file_results and file_results['logos_detected']:
                                        st.write("**🏢 Logos Detected:**")
                                        for section, logos in file_results['logos_detected'].items():
                                            st.write(f"  - {section}: {len(logos)} logos")
                                    
                                    # Security Elements
                                    if 'security_elements' in file_results and file_results['security_elements']:
                                        st.write("**🔒 Security Elements:**")
                                        for section, elements in file_results['security_elements'].items():
                                            st.write(f"  - {section}: {len(elements)} elements")
                    
                    # Download section
                    st.header("📥 Download Results")
                    
                    # Individual file downloads
                    if 'files_processed' in results:
                        # ZIP processing results
                        st.subheader("📁 Download Individual Files")
                        
                        for file_name, file_results in results['files_processed'].items():
                            if 'error' not in file_results and 'output_files' in file_results:
                                st.write(f"**{file_name}**")
                                
                                col1, col2, col3 = st.columns(3)
                                
                                with col1:
                                    # Download original format file
                                    if 'cleansed_pdf' in file_results['output_files']:
                                        pdf_path = file_results['output_files']['cleansed_pdf']
                                        if os.path.exists(pdf_path):
                                            with open(pdf_path, 'rb') as f:
                                                st.download_button(
                                                    label="📄 Download Cleansed PDF",
                                                    data=f.read(),
                                                    file_name=f"{Path(file_name).stem}_cleansed.pdf",
                                                    mime="application/pdf",
                                                    key=f"pdf_{file_name}"
                                                )
                                    
                                    elif 'cleansed_excel' in file_results['output_files']:
                                        excel_path = file_results['output_files']['cleansed_excel']
                                        if os.path.exists(excel_path):
                                            with open(excel_path, 'rb') as f:
                                                st.download_button(
                                                    label="📊 Download Cleansed Excel",
                                                    data=f.read(),
                                                    file_name=f"{Path(file_name).stem}_cleansed.xlsx",
                                                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                                    key=f"excel_{file_name}"
                                                )
                                    
                                    elif 'cleansed_pptx' in file_results['output_files']:
                                        pptx_path = file_results['output_files']['cleansed_pptx']
                                        if os.path.exists(pptx_path):
                                            with open(pptx_path, 'rb') as f:
                                                st.download_button(
                                                    label="📽️ Download Cleansed PowerPoint",
                                                    data=f.read(),
                                                    file_name=f"{Path(file_name).stem}_cleansed.pptx",
                                                    mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                                                    key=f"pptx_{file_name}"
                                                )
                    
                    elif 'output_files' in results and 'error' not in results:
                        # Single file processing results
                        st.subheader("📁 Download Processed Files")
                        
                        file_name = results.get('original_name', 'processed_file')
                        st.write(f"**{file_name}**")
                        
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            # Download original format file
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
                            
                            elif 'cleansed_excel' in results['output_files']:
                                excel_path = results['output_files']['cleansed_excel']
                                if os.path.exists(excel_path):
                                    with open(excel_path, 'rb') as f:
                                        st.download_button(
                                            label="📊 Download Cleansed Excel",
                                            data=f.read(),
                                            file_name=f"{Path(file_name).stem}_cleansed.xlsx",
                                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                            key=f"excel_single"
                                        )
                            
                            elif 'cleansed_pptx' in results['output_files']:
                                pptx_path = results['output_files']['cleansed_pptx']
                                if os.path.exists(pptx_path):
                                    with open(pptx_path, 'rb') as f:
                                        st.download_button(
                                            label="📽️ Download Cleansed PowerPoint",
                                            data=f.read(),
                                            file_name=f"{Path(file_name).stem}_cleansed.pptx",
                                            mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                                            key=f"pptx_single"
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
                    
                    # Batch downloads
                    st.subheader("📦 Batch Downloads")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        # Create cleansed files zip
                        cleansed_files = []
                        
                        if 'files_processed' in results:
                            # ZIP processing results
                            for file_name, file_results in results['files_processed'].items():
                                if 'output_files' in file_results:
                                    # Add original format files
                                    for file_type in ['cleansed_pdf', 'cleansed_excel', 'cleansed_pptx']:
                                        if file_type in file_results['output_files']:
                                            file_path = file_results['output_files'][file_type]
                                            if os.path.exists(file_path):
                                                ext = file_type.split('_')[1]  # pdf, excel, pptx
                                                cleansed_files.append((file_path, f"{Path(file_name).stem}_cleansed.{ext}"))
                                    
                                    # Add text files
                                    if 'cleansed_text' in file_results['output_files']:
                                        text_path = file_results['output_files']['cleansed_text']
                                        if os.path.exists(text_path):
                                            cleansed_files.append((text_path, f"{Path(file_name).stem}_cleansed.txt"))
                        
                        elif 'output_files' in results and 'error' not in results:
                            # Single file processing results
                            file_name = results.get('original_name', 'processed_file')
                            
                            # Add original format files
                            for file_type in ['cleansed_pdf', 'cleansed_excel', 'cleansed_pptx']:
                                if file_type in results['output_files']:
                                    file_path = results['output_files'][file_type]
                                    if os.path.exists(file_path):
                                        ext = file_type.split('_')[1]  # pdf, excel, pptx
                                        cleansed_files.append((file_path, f"{Path(file_name).stem}_cleansed.{ext}"))
                            
                            # Add text files
                            if 'cleansed_text' in results['output_files']:
                                text_path = results['output_files']['cleansed_text']
                                if os.path.exists(text_path):
                                    cleansed_files.append((text_path, f"{Path(file_name).stem}_cleansed.txt"))
                        
                        if cleansed_files:
                            # Create zip file
                            zip_buffer = io.BytesIO()
                            with zipfile.ZipFile(zip_buffer, 'w') as zip_file:
                                for file_path, file_name in cleansed_files:
                                    zip_file.write(file_path, file_name)
                            
                            zip_buffer.seek(0)
                            st.download_button(
                                label="📦 Download All Cleansed Files",
                                data=zip_buffer.getvalue(),
                                file_name="all_cleansed_files.zip",
                                mime="application/zip",
                                key="batch_cleansed"
                            )
                    
                    with col2:
                        # Download comprehensive report
                        if 'report_path' in results and os.path.exists(results['report_path']):
                            with open(results['report_path'], 'r') as f:
                                report_data = f.read()
                                st.download_button(
                                    label="📋 Download Comprehensive Report",
                                    data=report_data,
                                    file_name="comprehensive_analysis_report.json",
                                    mime="application/json"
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
