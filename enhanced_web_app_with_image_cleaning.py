"""
Enhanced VIT Web App with Complete Image Cleaning Functionality
Integrates the ImageCleaner for proper image processing and downloads
"""

import streamlit as st
import os
import tempfile
import hashlib
import json
import time
from typing import List, Dict
import cv2
import numpy as np

# Import our custom modules
from image_cleaner import ImageCleaner
from file_processor import FileProcessor
from pii_detector import PIIDetector
from content_analyzer import ContentAnalyzer
from audit_logger import AuditLogger

def initialize_session_state():
    """Initialize session state with all required components"""
    if 'file_processor' not in st.session_state:
        st.session_state.file_processor = FileProcessor()
    
    if 'pii_detector' not in st.session_state:
        st.session_state.pii_detector = PIIDetector()
    
    if 'content_analyzer' not in st.session_state:
        st.session_state.content_analyzer = ContentAnalyzer()
    
    if 'audit_logger' not in st.session_state:
        st.session_state.audit_logger = AuditLogger()
    
    if 'image_cleaner' not in st.session_state:
        st.session_state.image_cleaner = ImageCleaner()

def main():
    """Main Streamlit application with enhanced image cleaning"""
    
    st.set_page_config(
        page_title="VIT File Cleansing & Analysis System",
        page_icon="🔒",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Initialize session state
    initialize_session_state()
    
    # Header
    st.markdown("""
    <div style='text-align: center; padding: 20px; background: linear-gradient(90deg, #1e3c72, #2a5298); color: white; border-radius: 10px; margin-bottom: 20px;'>
        <h1>🔒 VIT File Cleansing & Analysis System</h1>
        <h3>VIT Campus Connect - Cyber Simulation Exercise</h3>
        <p>Advanced file processing with logo removal and PII detection</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar configuration
    with st.sidebar:
        st.markdown("## ⚙️ System Configuration")
        
        st.markdown("### 🔒 Security Settings")
        enable_security_analysis = st.checkbox("Enable Security Analysis", value=True)
        enable_audit_logging = st.checkbox("Enable Audit Logging", value=True)
        
        st.markdown("### 🖼️ Image Processing")
        enable_logo_detection = st.checkbox("Enable Logo Detection & Removal", value=True)
        enable_pii_detection = st.checkbox("Enable PII Detection", value=True)
        
        logo_removal_method = st.selectbox(
            "Logo Removal Method",
            ["black_mask", "white_mask", "blur", "inpaint"],
            index=0,
            help="Choose how to remove detected logos"
        )
        
        pii_masking_method = st.selectbox(
            "PII Masking Method", 
            ["black_box", "white_box", "blur"],
            index=0,
            help="Choose how to mask detected PII"
        )
        
        st.markdown("### ⚡ Processing Settings")
        max_file_size = st.slider("Max File Size (MB)", 1, 100, 10)
        processing_timeout = st.slider("Processing Timeout (seconds)", 30, 600, 120)
        
        st.markdown("### 📊 Display Settings")
        show_original_content = st.checkbox("Show Original Content", value=False)
        show_processing_details = st.checkbox("Show Processing Details", value=True)
    
    # Main content area
    st.markdown("## 📁 File Upload & Processing")
    st.markdown("Upload files for cleansing and analysis")
    
    # File upload
    uploaded_files = st.file_uploader(
        "Drag and drop files here",
        type=['pdf', 'docx', 'txt', 'png', 'jpg', 'jpeg', 'xlsx', 'pptx'],
        accept_multiple_files=True,
        help="Limit 200MB per file • PDF, DOCX, TXT, PNG, JPG, JPEG, XLSX, PPTX"
    )
    
    if uploaded_files:
        st.success(f"✅ Uploaded {len(uploaded_files)} file(s)")
        
        # Display file information
        st.markdown("### 📋 File Information")
        for uploaded_file in uploaded_files:
            col1, col2, col3 = st.columns(3)
            with col1:
                st.write(f"**File:** {uploaded_file.name}")
            with col2:
                st.write(f"**Size:** {uploaded_file.size / 1024:.1f} KB")
            with col3:
                st.write(f"**Type:** {uploaded_file.type}")
        
        # Process files button
        if st.button("🚀 Process Files", type="primary", use_container_width=True):
            process_files_enhanced(
                uploaded_files,
                enable_logo_detection,
                enable_pii_detection,
                enable_security_analysis,
                logo_removal_method,
                pii_masking_method,
                show_original_content,
                show_processing_details,
                max_file_size,
                processing_timeout
            )

def process_files_enhanced(uploaded_files, enable_logo_detection, enable_pii_detection,
                          enable_security_analysis, logo_removal_method, pii_masking_method,
                          show_original_content, show_processing_details, max_file_size, timeout):
    """Enhanced file processing with image cleaning capabilities"""
    
    # Create progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    st.markdown("### 🔄 Processing Status")
    
    results = []
    total_files = len(uploaded_files)
    
    for i, uploaded_file in enumerate(uploaded_files):
        status_text.text(f"Processing {uploaded_file.name}... ({i+1}/{total_files})")
        
        try:
            # File size check
            if uploaded_file.size > max_file_size * 1024 * 1024:
                st.warning(f"⚠️ File {uploaded_file.name} exceeds size limit ({max_file_size}MB)")
                continue
            
            # Create secure temporary file
            with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(uploaded_file.name)[1]) as temp_file:
                temp_file.write(uploaded_file.getvalue())
                temp_path = temp_file.name
            
            # Process individual file
            file_result = process_single_file_enhanced(
                temp_path, 
                uploaded_file.name,
                enable_logo_detection,
                enable_pii_detection,
                enable_security_analysis,
                logo_removal_method,
                pii_masking_method,
                show_processing_details
            )
            
            results.append(file_result)
            
            # Cleanup temporary file
            os.unlink(temp_path)
            
        except Exception as e:
            st.error(f"❌ Error processing {uploaded_file.name}: {str(e)}")
            continue
        
        # Update progress
        progress_bar.progress((i + 1) / total_files)
    
    # Display results
    if results:
        display_enhanced_results(results, show_original_content)
        status_text.text("✅ Processing completed successfully!")
    else:
        st.error("❌ No files were processed successfully")
    
    progress_bar.progress(1.0)

def process_single_file_enhanced(file_path, filename, enable_logo_detection, 
                                enable_pii_detection, enable_security_analysis,
                                logo_removal_method, pii_masking_method, show_details):
    """Process a single file with enhanced image cleaning"""
    
    result = {
        'filename': filename,
        'file_type': os.path.splitext(filename)[1].lower(),
        'original_content': '',
        'cleaned_content': '',
        'logo_detections': [],
        'pii_detections': [],
        'security_analysis': {},
        'processing_time': 0,
        'file_hash': '',
        'processed_image_path': None,
        'logo_removal_method': None,
        'extraction_success': False,
        'extraction_details': '',
        'image_processing_success': False
    }
    
    start_time = time.time()
    
    # Step 1: Extract text content
    try:
        extracted_text = st.session_state.file_processor.process_file(file_path)
        result['original_content'] = extracted_text
        result['extraction_success'] = True
        
        if extracted_text and len(extracted_text.strip()) > 0:
            result['extraction_details'] = f"Successfully extracted {len(extracted_text)} characters"
        else:
            result['extraction_details'] = "No text content extracted - file may be image-only or empty"
            
    except Exception as e:
        result['extraction_details'] = f"Text extraction failed: {str(e)}"
        result['extraction_success'] = False
    
    # Step 2: Image processing (logo removal and PII masking)
    if result['file_type'] in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']:
        try:
            if show_details:
                st.info(f"🖼️ Processing image: {filename}")
            
            # Use ImageCleaner for comprehensive image processing
            output_path = f"cleaned_{filename}"
            
            cleaning_result = st.session_state.image_cleaner.clean_image(
                input_path=file_path,
                output_path=output_path,
                enable_logo_removal=enable_logo_detection,
                enable_pii_removal=enable_pii_detection,
                logo_removal_method=logo_removal_method,
                pii_masking_method=pii_masking_method
            )
            
            if cleaning_result['success']:
                result['processed_image_path'] = output_path
                result['logo_detections'] = cleaning_result.get('logo_detections', [])
                result['pii_detections'] = cleaning_result.get('pii_detections', [])
                result['logo_removal_method'] = logo_removal_method
                result['image_processing_success'] = True
                
                if show_details:
                    st.success(f"✅ Image processing completed: {cleaning_result['message']}")
            else:
                if show_details:
                    st.error(f"❌ Image processing failed: {cleaning_result.get('error', 'Unknown error')}")
                    
        except Exception as e:
            if show_details:
                st.error(f"❌ Image processing error: {str(e)}")
            result['logo_detections'] = []
            result['pii_detections'] = []
    
    # Step 3: PII detection and masking (for text content)
    if enable_pii_detection and result['extraction_success'] and result['original_content']:
        try:
            cleaned_text, pii_detections = st.session_state.pii_detector.detect_and_mask_pii_enhanced(result['original_content'])
            result['cleaned_content'] = cleaned_text
            result['pii_detections'] = pii_detections
        except Exception as e:
            result['cleaned_content'] = result['original_content']
            result['pii_detections'] = []
    else:
        result['cleaned_content'] = result['original_content']
        result['pii_detections'] = []
    
    # Step 4: Security content analysis
    if enable_security_analysis and result['extraction_success'] and result['cleaned_content']:
        try:
            security_analysis = st.session_state.content_analyzer.analyze_content(result['cleaned_content'])
            result['security_analysis'] = security_analysis
        except Exception as e:
            result['security_analysis'] = {}
    else:
        result['security_analysis'] = {}
    
    # Step 5: Generate file hash for audit
    try:
        with open(file_path, 'rb') as f:
            result['file_hash'] = hashlib.sha256(f.read()).hexdigest()
    except:
        result['file_hash'] = ''
    
    result['processing_time'] = time.time() - start_time
    
    return result

def display_enhanced_results(results, show_original_content):
    """Display enhanced results with image download options"""
    
    st.markdown("### 📊 Processing Results")
    
    # Summary statistics
    total_files = len(results)
    successful_extractions = sum(1 for r in results if r['extraction_success'])
    images_processed = sum(1 for r in results if r.get('image_processing_success', False))
    total_pii = sum(len(r['pii_detections']) for r in results)
    total_logos = sum(len(r['logo_detections']) for r in results)
    total_security = sum(len(r['security_analysis']) for r in results)
    avg_time = sum(r['processing_time'] for r in results) / len(results) if results else 0
    
    # Display metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Files Processed", total_files, "100%")
    
    with col2:
        st.metric("PII Instances", total_pii, f"{total_pii/total_files:.1f} per file" if total_files > 0 else "0.0 per file")
    
    with col3:
        st.metric("Security Findings", total_security, f"{total_security/total_files:.1f} per file" if total_files > 0 else "0.0 per file")
    
    with col4:
        st.metric("Avg Processing Time", f"{avg_time:.2f}s", "Fast" if avg_time < 1 else "Normal")
    
    # Individual file results
    for i, file_result in enumerate(results):
        st.markdown(f"### 📄 {file_result['filename']} - {file_result['processing_time']:.2f}s")
        
        # File type specific display
        if file_result['file_type'] in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']:
            # Image file processing
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown("#### 🖼️ Image Processing Results")
                
                if file_result.get('image_processing_success'):
                    st.success("✅ Image processing completed successfully")
                    
                    # Show logo detection results
                    if file_result['logo_detections']:
                        st.markdown(f"**🔍 Logo Detection Results:**")
                        for j, detection in enumerate(file_result['logo_detections']):
                            st.write(f"- Logo {j+1}: {detection['template_name']} (confidence: {detection['confidence']:.3f})")
                    else:
                        st.info("ℹ️ No logos detected")
                    
                    # Show PII detection results
                    if file_result['pii_detections']:
                        st.markdown(f"**🔒 PII Detection Results:**")
                        for j, detection in enumerate(file_result['pii_detections']):
                            st.write(f"- {detection['type']}: {detection['text']}")
                    else:
                        st.info("ℹ️ No PII detected in image")
                else:
                    st.warning("⚠️ Image processing not completed")
            
            with col2:
                # Show original image if available
                if os.path.exists(file_result['filename']):
                    st.image(file_result['filename'], caption="Original Image", use_column_width=True)
        
        else:
            # Text file processing
            st.markdown("#### 🔍 PII Detection Results")
            if file_result['pii_detections']:
                for detection in file_result['pii_detections']:
                    st.write(f"- **{detection['type']}**: {detection['text']}")
            else:
                st.info("✅ No PII detected")
            
            st.markdown("#### 🛡️ Security Analysis")
            if file_result['security_analysis']:
                st.json(file_result['security_analysis'])
            else:
                st.info("ℹ️ No security analysis available")
        
        # Content display
        if show_original_content:
            col4, col5 = st.columns(2)
            
            with col4:
                st.subheader("📝 Original Content")
                st.text_area("Original content:", file_result['original_content'], 
                           height=200, key=f"original_{i}")
            
            with col5:
                st.subheader("🧹 Cleaned Content")
                st.text_area("Cleaned content:", file_result['cleaned_content'], 
                           height=200, key=f"cleaned_{i}")
        else:
            st.subheader("🧹 Cleaned Content")
            st.text_area("Cleaned content:", file_result['cleaned_content'], 
                       height=200, key=f"cleaned_{i}")
        
        # Download options
        st.subheader("💾 Download Options")
        
        # Determine number of columns based on available downloads
        download_options = []
        
        # Always available
        download_options.append(("📄 Cleaned Text", "text/plain", f"cleaned_{file_result['filename']}.txt", file_result['cleaned_content']))
        download_options.append(("🔍 PII Report", "application/json", f"pii_report_{file_result['filename']}.json", json.dumps(file_result['pii_detections'], indent=2)))
        download_options.append(("📊 Complete Report", "application/json", f"complete_report_{file_result['filename']}.json", json.dumps(file_result, indent=2, default=str)))
        
        # Add processed image download if available
        if file_result.get('processed_image_path') and os.path.exists(file_result['processed_image_path']):
            with open(file_result['processed_image_path'], 'rb') as f:
                processed_image_data = f.read()
            download_options.append(("🖼️ Processed Image", "image/png", f"processed_{file_result['filename']}", processed_image_data))
        
        # Add original image download if it's an image file
        if file_result['file_type'] in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff'] and os.path.exists(file_result['filename']):
            with open(file_result['filename'], 'rb') as f:
                original_image_data = f.read()
            download_options.append(("📷 Original Image", "image/jpeg", f"original_{file_result['filename']}", original_image_data))
        
        # Create columns dynamically
        num_cols = len(download_options)
        if num_cols > 0:
            cols = st.columns(num_cols)
            
            for idx, (label, mime_type, filename, data) in enumerate(download_options):
                with cols[idx]:
                    if mime_type.startswith('image/'):
                        st.download_button(
                            label=label,
                            data=data,
                            file_name=filename,
                            mime=mime_type,
                            key=f"download_{i}_{idx}"
                        )
                    else:
                        st.download_button(
                            label=label,
                            data=data,
                            file_name=filename,
                            mime=mime_type,
                            key=f"download_{i}_{idx}"
                        )
    
    # Overall insights
    if results:
        st.markdown("### 🎯 Overall Processing Insights")
        
        # Check if any files had issues
        failed_extractions = sum(1 for f in results if not f['extraction_success'])
        empty_files = sum(1 for f in results if f['extraction_success'] and len(f['original_content'].strip()) == 0)
        successful_images = sum(1 for f in results if f.get('image_processing_success', False))
        
        if failed_extractions > 0:
            st.warning(f"⚠️ {failed_extractions} file(s) had extraction issues")
        
        if empty_files > 0:
            st.info(f"ℹ️ {empty_files} file(s) contained no text content (may be image-only files)")
        
        if successful_images > 0:
            st.success(f"✅ {successful_images} image(s) were successfully processed with logo removal")
        
        if total_pii == 0 and total_logos == 0 and total_security == 0:
            st.info("ℹ️ No PII, logos, or security content detected in any files. This could mean:")
            st.markdown("- Files are already clean")
            st.markdown("- Files contain no sensitive information")
            st.markdown("- Detection thresholds may need adjustment")

if __name__ == "__main__":
    main()
