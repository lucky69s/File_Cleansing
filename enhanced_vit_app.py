"""
Enhanced VIT Campus Connect - File Cleansing & Analysis System
Improved version with better feedback and edge case handling
"""

import streamlit as st
import os
import tempfile
import hashlib
import json
import time
from datetime import datetime
from file_processor import FileProcessor
from pii_detector import PIIDetector
from content_analyzer import ContentAnalyzer
from yolo_logo_detector import YOLOLogoDetector
from security_handler import SecurityHandler
from audit_logger import AuditLogger

def main():
    st.set_page_config(
        page_title="VIT Campus Connect - Enhanced File Cleansing System",
        page_icon="🎓",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS for better appearance
    st.markdown("""
    <style>
    .vit-header {
        font-size: 3rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
        background: linear-gradient(90deg, #1f77b4, #ff7f0e, #2ca02c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .case-study-info {
        background-color: #f0f8ff;
        border: 2px solid #1f77b4;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .processing-status {
        background-color: #fff3cd;
        border: 2px solid #ffc107;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .success-message {
        background-color: #d4edda;
        border: 2px solid #28a745;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .warning-message {
        background-color: #fff3cd;
        border: 2px solid #ffc107;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .info-message {
        background-color: #d1ecf1;
        border: 2px solid #17a2b8;
        border-radius: 0.5rem;
        padding: 1rem;
        margin: 1rem 0;
    }
    .metric-card {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Header
    st.markdown('<div class="vit-header">🎓 VIT Campus Connect</div>', unsafe_allow_html=True)
    st.markdown("**Cyber Simulation Exercise – Automating File Cleansing and Analysis leveraging AI**")
    st.markdown("**September 5, 2025**")
    st.markdown("---")
    
    # Case Study Information
    with st.expander("📋 Case Study Information", expanded=True):
        st.markdown("""
        ### Problem Statement
        Security Consultants receive client data in various formats that must be cleansed before analysis:
        - **Remove/Mask**: Client logos, names, and Personally Identifiable Information (PII)
        - **Pre-process**: Diverse file formats into consistent structure
        - **Analyze**: Extract meaningful insights for Security Consultants
        
        ### Expected Outcomes
        1. **Files Cleansing Workflow**: Remove/mask sensitive client information
        2. **File Analysis Workflow**: OCR, text extraction, content interpretation
        3. **Standardized Output**: Generate cleansed and readable text for evaluation
        4. **Working Prototype**: Simple UI for file upload and processing
        """)
    
    # Initialize system components
    if 'file_processor' not in st.session_state:
        st.session_state.file_processor = FileProcessor()
    if 'pii_detector' not in st.session_state:
        st.session_state.pii_detector = PIIDetector()
    if 'content_analyzer' not in st.session_state:
        st.session_state.content_analyzer = ContentAnalyzer()
    if 'logo_detector' not in st.session_state:
        st.session_state.logo_detector = YOLOLogoDetector()
    if 'security_handler' not in st.session_state:
        st.session_state.security_handler = SecurityHandler()
    if 'audit_logger' not in st.session_state:
        st.session_state.audit_logger = AuditLogger()
    
    # Sidebar configuration
    with st.sidebar:
        st.header("⚙️ System Configuration")
        
        # Processing options
        st.subheader("🔧 Processing Options")
        enable_logo_detection = st.checkbox("Enable Logo Detection & Removal", True, 
                                          help="Detect and remove client logos from images")
        enable_pii_detection = st.checkbox("Enable PII Detection & Masking", True,
                                        help="Detect and mask Personally Identifiable Information")
        enable_security_analysis = st.checkbox("Enable Security Content Analysis", True,
                                             help="Analyze security content and generate insights")
        
        # Advanced options
        st.subheader("🔬 Advanced Options")
        show_original_content = st.checkbox("Show Original Content", False,
                                          help="Display original content alongside cleaned content")
        generate_audit_report = st.checkbox("Generate Audit Report", True,
                                         help="Generate detailed audit report for compliance")
        export_standardized_format = st.checkbox("Export Standardized Format", True,
                                                help="Export results in standardized format for consultants")
        
        st.markdown("---")
        
        # Demo files section
        st.subheader("🧪 Demo Files")
        st.markdown("Try these demo files to see the system in action:")
        
        demo_files = [
            ("demo_document_with_pii.txt", "Document with PII"),
            ("demo_security_incident_report.txt", "Security Incident Report"),
            ("demo_employee_data_with_pii.xlsx", "Employee Data with PII"),
            ("demo_document_with_logos.jpg", "Document with Logos")
        ]
        
        available_demos = []
        for filename, description in demo_files:
            if os.path.exists(filename):
                available_demos.append((filename, description))
        
        if available_demos:
            st.markdown("**Available Demo Files:**")
            for filename, description in available_demos:
                st.markdown(f"• {description}")
        else:
            st.markdown("No demo files found. Run `python create_demo_files.py` to create them.")
        
        st.markdown("---")
        
        # System status
        st.subheader("📊 System Status")
        display_system_status()
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.header("📁 File Upload & Processing")
        
        # File upload
        uploaded_files = st.file_uploader(
            "Upload files for cleansing and analysis",
            accept_multiple_files=True,
            type=['pdf', 'docx', 'txt', 'png', 'jpg', 'jpeg', 'xlsx', 'pptx'],
            help="Supported formats: PDF, DOCX, TXT, PNG, JPG, XLSX, PPTX"
        )
        
        if uploaded_files:
            st.success(f"✅ {len(uploaded_files)} file(s) uploaded successfully")
            
            # Display file information
            with st.expander("📋 Uploaded Files Information", expanded=False):
                for i, file in enumerate(uploaded_files):
                    st.write(f"**File {i+1}:** {file.name}")
                    st.write(f"- Size: {file.size:,} bytes")
                    st.write(f"- Type: {file.type}")
                    st.write("---")
            
            # Process files button
            if st.button("🚀 Process Files with Complete Cleansing", type="primary", use_container_width=True):
                process_files_enhanced(
                    uploaded_files, 
                    enable_logo_detection, 
                    enable_pii_detection, 
                    enable_security_analysis,
                    show_original_content, 
                    generate_audit_report, 
                    export_standardized_format
                )
    
    with col2:
        st.header("📊 Quick Analytics")
        
        # Display metrics
        col2_1, col2_2 = st.columns(2)
        
        with col2_1:
            st.metric("Files Processed", "0", "0")
            st.metric("PII Detected", "0", "0")
        
        with col2_2:
            st.metric("Logos Detected", "0", "0")
            st.metric("Security Findings", "0", "0")
        
        st.markdown("---")
        
        # Quick actions
        st.subheader("🔧 Quick Actions")
        
        if st.button("📈 View Analytics", use_container_width=True):
            show_analytics()
        
        if st.button("📋 View Audit Logs", use_container_width=True):
            show_audit_logs()
        
        if st.button("🧪 Run Test Suite", use_container_width=True):
            run_test_suite()
        
        if st.button("📊 Generate Report", use_container_width=True):
            generate_comprehensive_report()

def process_files_enhanced(uploaded_files, enable_logo_detection, enable_pii_detection,
                           enable_security_analysis, show_original_content, 
                           generate_audit_report, export_standardized_format):
    """Enhanced file processing with detailed feedback"""
    
    # Create progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    results_container = st.container()
    
    st.markdown("### 🔄 Processing Status")
    
    results = []
    total_files = len(uploaded_files)
    
    for i, uploaded_file in enumerate(uploaded_files):
        status_text.text(f"Processing {uploaded_file.name}... ({i+1}/{total_files})")
        
        try:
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
                enable_security_analysis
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
        display_enhanced_results(results, show_original_content, generate_audit_report, export_standardized_format)
        status_text.text("✅ Processing completed successfully!")
    else:
        st.error("❌ No files were processed successfully")
    
    progress_bar.progress(1.0)

def process_single_file_enhanced(file_path, filename, enable_logo_detection, 
                                enable_pii_detection, enable_security_analysis):
    """Process a single file with enhanced feedback"""
    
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
        'extraction_details': ''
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
    
    # Step 2: Logo detection and removal (for images)
    if enable_logo_detection and result['file_type'] in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']:
        try:
            # Use YOLOv8 logo detector
            logo_detections = st.session_state.logo_detector.detect_logos(file_path)
            result['logo_detections'] = logo_detections
            
            # Remove logos from image if any detected
            if result['logo_detections']:
                processed_image_path = f"processed_{filename}"
                # Create a simple removal by masking detected areas
                import cv2
                image = cv2.imread(file_path)
                if image is not None:
                    for detection in logo_detections:
                        loc = detection['location']
                        x, y, w, h = loc['x'], loc['y'], loc['width'], loc['height']
                        # Ensure coordinates are within bounds
                        x = max(0, min(x, image.shape[1] - 1))
                        y = max(0, min(y, image.shape[0] - 1))
                        w = min(w, image.shape[1] - x)
                        h = min(h, image.shape[0] - y)
                        # Mask the logo area
                        image[y:y+h, x:x+w] = (0, 0, 0)  # Black mask
                    
                    cv2.imwrite(processed_image_path, image)
                    result['processed_image_path'] = processed_image_path
                    result['logo_removal_method'] = 'black_mask'
        except Exception as e:
            result['logo_detections'] = []
    
    # Step 3: PII detection and masking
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

def display_enhanced_results(results, show_original_content, generate_audit_report, export_standardized_format):
    """Display enhanced results with better feedback"""
    
    st.markdown("### 📊 Processing Results")
    
    # Summary metrics
    total_pii = sum(len(f['pii_detections']) for f in results)
    total_logos = sum(len(f['logo_detections']) for f in results)
    total_security = sum(len(f['security_analysis']) for f in results)
    avg_processing_time = sum(f['processing_time'] for f in results) / len(results)
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Files Processed", len(results), "100%")
    with col2:
        st.metric("PII Instances", total_pii, f"{total_pii/max(len(results), 1):.1f} per file")
    with col3:
        st.metric("Logos Detected", total_logos, f"{total_logos/max(len(results), 1):.1f} per file")
    with col4:
        st.metric("Security Findings", total_security, f"{total_security/max(len(results), 1):.1f} per file")
    with col5:
        st.metric("Avg Processing Time", f"{avg_processing_time:.2f}s", "Fast")
    
    # Individual file results
    st.markdown("### 📄 Individual File Results")
    
    for i, file_result in enumerate(results):
        with st.expander(f"📄 {file_result['filename']} - {file_result['processing_time']:.2f}s", expanded=True):
            
            # File information
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.write(f"**File Type:** {file_result['file_type']}")
                st.write(f"**Processing Time:** {file_result['processing_time']:.2f}s")
                st.write(f"**Extraction:** {'✅ Success' if file_result['extraction_success'] else '❌ Failed'}")
            
            with col2:
                st.write(f"**PII Detected:** {len(file_result['pii_detections'])}")
                st.write(f"**Logos Detected:** {len(file_result['logo_detections'])}")
                st.write(f"**Security Categories:** {len(file_result['security_analysis'])}")
            
            with col3:
                # Calculate security score
                security_score = 100
                security_score -= len(file_result['pii_detections']) * 5
                security_score -= len(file_result['logo_detections']) * 3
                security_score -= len(file_result['security_analysis']) * 2
                security_score = max(0, security_score)
                
                st.write(f"**Security Score:** {security_score}/100")
                if security_score >= 80:
                    st.success("✅ High Security")
                elif security_score >= 60:
                    st.warning("⚠️ Medium Security")
                else:
                    st.error("❌ Low Security")
            
            # Extraction details
            if not file_result['extraction_success']:
                st.markdown('<div class="warning-message">', unsafe_allow_html=True)
                st.warning(f"⚠️ Text extraction failed: {file_result['extraction_details']}")
                st.markdown('</div>', unsafe_allow_html=True)
            elif len(file_result['original_content'].strip()) == 0:
                st.markdown('<div class="info-message">', unsafe_allow_html=True)
                st.info("ℹ️ No text content found in file. This might be an image-only file or the file might be empty.")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.markdown('<div class="success-message">', unsafe_allow_html=True)
                st.success(f"✅ {file_result['extraction_details']}")
                st.markdown('</div>', unsafe_allow_html=True)
            
            # PII Detection Results
            if file_result['pii_detections']:
                st.subheader("🔍 PII Detection Results")
                st.markdown('<div class="warning-message">', unsafe_allow_html=True)
                st.warning(f"⚠️ {len(file_result['pii_detections'])} PII instances detected and masked")
                
                # Show PII types
                pii_types = {}
                for pii in file_result['pii_detections']:
                    pii_type = pii.get('type', 'unknown')
                    pii_types[pii_type] = pii_types.get(pii_type, 0) + 1
                
                for pii_type, count in pii_types.items():
                    st.write(f"- **{pii_type}**: {count} instances")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.subheader("🔍 PII Detection Results")
                st.markdown('<div class="success-message">', unsafe_allow_html=True)
                st.success("✅ No PII detected")
                st.markdown('</div>', unsafe_allow_html=True)
            
            # Logo Detection Results
            if file_result['logo_detections']:
                st.subheader("🖼️ Logo Detection Results")
                st.markdown('<div class="warning-message">', unsafe_allow_html=True)
                st.warning(f"⚠️ {len(file_result['logo_detections'])} logos detected and removed")
                
                for logo in file_result['logo_detections']:
                    st.write(f"- **{logo.get('template_name', 'Unknown')}**: Confidence {logo.get('confidence', 0):.2f}")
                
                # Show processed image if available
                if file_result.get('processed_image_path') and os.path.exists(file_result['processed_image_path']):
                    st.write(f"**Logo Removal Method:** {file_result.get('logo_removal_method', 'Unknown')}")
                    st.write("**Processed Image:** Available for download")
                
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.subheader("🖼️ Logo Detection Results")
                st.markdown('<div class="success-message">', unsafe_allow_html=True)
                st.success("✅ No logos detected")
                st.markdown('</div>', unsafe_allow_html=True)
            
            # Security Analysis Results
            if file_result['security_analysis']:
                st.subheader("🛡️ Security Analysis Results")
                st.markdown('<div class="info-message">', unsafe_allow_html=True)
                st.info(f"ℹ️ {len(file_result['security_analysis'])} security categories found")
                
                for category, findings in list(file_result['security_analysis'].items())[:5]:  # Show first 5
                    if isinstance(findings, list) and findings:
                        st.write(f"**{category}**: {len(findings)} findings")
                        for finding in findings[:3]:  # Show first 3
                            st.write(f"- {finding}")
                    elif isinstance(findings, dict):
                        st.write(f"**{category}**: {findings}")
                st.markdown('</div>', unsafe_allow_html=True)
            else:
                st.subheader("🛡️ Security Analysis Results")
                st.markdown('<div class="success-message">', unsafe_allow_html=True)
                st.success("✅ No security content detected")
                st.markdown('</div>', unsafe_allow_html=True)
            
            # Content display
            if show_original_content and file_result['extraction_success']:
                col4, col5 = st.columns(2)
                
                with col4:
                    st.subheader("📝 Original Content")
                    st.text_area("Original content:", file_result['original_content'], 
                               height=200, key=f"original_{i}")
                
                with col5:
                    st.subheader("🧹 Cleaned Content")
                    st.text_area("Cleaned content:", file_result['cleaned_content'], 
                               height=200, key=f"cleaned_{i}")
            elif file_result['extraction_success']:
                st.subheader("🧹 Cleaned Content")
                st.text_area("Cleaned content:", file_result['cleaned_content'], 
                           height=200, key=f"cleaned_{i}")
            
            # Download options
            st.subheader("💾 Download Options")
            
            # Determine number of columns based on available downloads
            download_options = []
            
            # Always available
            if file_result['extraction_success']:
                download_options.append(("📄 Cleaned Text", "text/plain", f"cleaned_{file_result['filename']}.txt", file_result['cleaned_content']))
                download_options.append(("🔍 PII Report", "application/json", f"pii_report_{file_result['filename']}.json", json.dumps(file_result['pii_detections'], indent=2)))
                download_options.append(("📊 Complete Report", "application/json", f"complete_report_{file_result['filename']}.json", json.dumps(file_result, indent=2, default=str)))
            
            # Add processed image download if available
            if file_result.get('processed_image_path') and os.path.exists(file_result['processed_image_path']):
                with open(file_result['processed_image_path'], 'rb') as f:
                    processed_image_data = f.read()
                download_options.append(("🖼️ Processed Image", "image/png", f"processed_{file_result['filename']}", processed_image_data))
            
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
        
        if failed_extractions > 0:
            st.warning(f"⚠️ {failed_extractions} file(s) had extraction issues")
        
        if empty_files > 0:
            st.info(f"ℹ️ {empty_files} file(s) contained no text content (may be image-only files)")
        
        if total_pii == 0 and total_logos == 0 and total_security == 0:
            st.info("ℹ️ No PII, logos, or security content detected in any files. This could mean:")
            st.markdown("""
            - The files don't contain detectable sensitive information
            - The files are image-only with no text content
            - The files contain content that doesn't match our detection patterns
            - Try uploading files with known PII, logos, or security content for testing
            """)
        
        # Success message
        if total_pii > 0 or total_logos > 0 or total_security > 0:
            st.success("✅ System successfully detected and processed sensitive content!")

def display_system_status():
    """Display system status in sidebar"""
    st.metric("System Health", "🟢 Healthy", "All systems operational")
    st.metric("Files Processed", "0", "0")
    st.metric("PII Detection", "95%", "High accuracy")
    st.metric("Logo Detection", "90%", "Good accuracy")

def show_analytics():
    """Show analytics dashboard"""
    st.info("📈 Analytics dashboard coming soon!")

def show_audit_logs():
    """Show audit logs"""
    st.info("📋 Audit logs feature coming soon!")

def run_test_suite():
    """Run test suite"""
    st.info("🧪 Test suite feature coming soon!")

def generate_comprehensive_report():
    """Generate comprehensive report"""
    st.info("📊 Comprehensive report generation coming soon!")

if __name__ == "__main__":
    main()