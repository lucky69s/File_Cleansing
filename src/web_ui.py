#!/usr/bin/env python3
"""
Modern Web UI for File Processing Pipeline using Streamlit
"""

import streamlit as st
import os
import sys
import json
import time
import logging
from typing import List, Optional, Dict, Any
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import zipfile
import io

# Add src to path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from src.core.pipeline import FileProcessingPipeline
from src.core.audit_logger import AuditLogger
from src.core.reporting import ReportGenerator, ReportConfig

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Page configuration
st.set_page_config(
    page_title="File Processing Pipeline",
    page_icon="🔒",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .success-metric {
        border-left-color: #28a745;
    }
    .warning-metric {
        border-left-color: #ffc107;
    }
    .error-metric {
        border-left-color: #dc3545;
    }
    .stProgress > div > div > div > div {
        background: linear-gradient(90deg, #1f77b4, #28a745);
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'pipeline' not in st.session_state:
    st.session_state.pipeline = None
if 'processing_results' not in st.session_state:
    st.session_state.processing_results = None
if 'audit_logger' not in st.session_state:
    st.session_state.audit_logger = None


class WebUI:
    """Web UI for the file processing pipeline"""
    
    def __init__(self):
        """Initialize Web UI"""
        self.pipeline = None
        self.audit_logger = None
        self.report_generator = None
    
    def initialize_pipeline(self, 
                           gemini_api_key: str = None,
                           yolo_model_path: str = 'yolov8n.pt',
                           template_paths: List[str] = None,
                           audit_db_path: str = 'audit.db',
                           enable_verification: bool = True,
                           max_workers: int = 4) -> bool:
        """Initialize the processing pipeline"""
        try:
            self.pipeline = FileProcessingPipeline(
                gemini_api_key=gemini_api_key,
                yolo_model_path=yolo_model_path,
                template_paths=template_paths,
                audit_db_path=audit_db_path,
                enable_verification=enable_verification,
                enable_parallel_processing=True,
                max_workers=max_workers
            )
            
            self.audit_logger = AuditLogger(db_path=audit_db_path)
            self.report_generator = ReportGenerator()
            
            st.session_state.pipeline = self.pipeline
            st.session_state.audit_logger = self.audit_logger
            
            return True
            
        except Exception as e:
            st.error(f"Failed to initialize pipeline: {e}")
            return False
    
    def render_header(self):
        """Render page header"""
        st.markdown('<h1 class="main-header">🔒 File Processing Pipeline</h1>', unsafe_allow_html=True)
        st.markdown("""
        <div style="text-align: center; margin-bottom: 2rem;">
            <p style="font-size: 1.2rem; color: #666;">
                Comprehensive file processing with PII detection, logo masking, and security analysis
            </p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_sidebar(self):
        """Render sidebar configuration"""
        st.sidebar.header("⚙️ Configuration")
        
        # Gemini API Key
        gemini_key = st.sidebar.text_input(
            "Gemini API Key",
            type="password",
            value=os.getenv('GEMINI_API_KEY', ''),
            help="Enter your Google Gemini API key for enhanced verification"
        )
        
        # Processing options
        st.sidebar.header("🔧 Processing Options")
        enable_verification = st.sidebar.checkbox(
            "Enable Gemini Verification", 
            value=True,
            help="Use Gemini AI to verify detected PII and logos"
        )
        
        max_workers = st.sidebar.slider(
            "Max Workers",
            min_value=1,
            max_value=8,
            value=4,
            help="Maximum number of parallel processing workers"
        )
        
        # Advanced options
        with st.sidebar.expander("Advanced Options"):
            yolo_model_path = st.text_input(
                "YOLO Model Path",
                value="yolov8n.pt",
                help="Path to YOLO model for logo detection"
            )
            
            audit_db_path = st.text_input(
                "Audit Database Path",
                value="audit.db",
                help="Path to SQLite audit database"
            )
        
        return {
            'gemini_key': gemini_key,
            'enable_verification': enable_verification,
            'max_workers': max_workers,
            'yolo_model_path': yolo_model_path,
            'audit_db_path': audit_db_path
        }
    
    def render_file_upload(self):
        """Render file upload section"""
        st.header("📁 File Upload")
        
        # Debug information
        with st.expander("🔧 Debug Information", expanded=False):
            st.write("**Supported file types:**")
            supported_types = ['pdf', 'jpg', 'jpeg', 'png', 'bmp', 'tiff', 'pptx', 'xlsx', 'xls', 'txt', 'docx']
            st.write(f"`{supported_types}`")
            st.write("**If you can only upload PDF files, try:**")
            st.write("1. Hard refresh browser (Ctrl+F5 or Cmd+Shift+R)")
            st.write("2. Clear browser cache")
            st.write("3. Try incognito/private mode")
            st.write("4. Check browser console for errors")
        
        # File type selection
        upload_type = st.radio(
            "Select Upload Type:",
            ["Single File", "Multiple Files", "ZIP Archive"],
            help="Choose whether to upload a single file, multiple files, or a ZIP archive"
        )
        
        uploaded_files = []
        
        if upload_type == "Single File":
            uploaded_file = st.file_uploader(
                "Choose a file to process",
                type=['pdf', 'jpg', 'jpeg', 'png', 'bmp', 'tiff', 'pptx', 'xlsx', 'xls', 'txt', 'docx'],
                help="Supported formats: PDF, Images, PowerPoint, Excel, Text, Word",
                key="single_file_uploader"
            )
            if uploaded_file:
                uploaded_files = [uploaded_file]
        
        elif upload_type == "Multiple Files":
            uploaded_files = st.file_uploader(
                "Choose multiple files to process",
                type=['pdf', 'jpg', 'jpeg', 'png', 'bmp', 'tiff', 'pptx', 'xlsx', 'xls', 'txt', 'docx'],
                accept_multiple_files=True,
                help="Select multiple files for batch processing",
                key="multiple_file_uploader"
            )
        
        elif upload_type == "ZIP Archive":
            uploaded_zip = st.file_uploader(
                "Choose a ZIP file",
                type=['zip'],
                help="Upload a ZIP file containing multiple files"
            )
            if uploaded_zip:
                uploaded_files = [uploaded_zip]
        
        return uploaded_files, upload_type
    
    def process_files(self, uploaded_files: List, upload_type: str, config: Dict[str, Any]):
        """Process uploaded files"""
        if not uploaded_files:
            st.warning("Please upload files to process")
            return
        
        # Initialize pipeline if not already done
        if not st.session_state.pipeline:
            with st.spinner("Initializing pipeline..."):
                if not self.initialize_pipeline(
                    gemini_api_key=config['gemini_key'],
                    yolo_model_path=config['yolo_model_path'],
                    audit_db_path=config['audit_db_path'],
                    enable_verification=config['enable_verification'],
                    max_workers=config['max_workers']
                ):
                    st.error("Failed to initialize pipeline")
                    return
        
        # Create temporary directory for processing
        temp_dir = "temp_processing"
        os.makedirs(temp_dir, exist_ok=True)
        
        try:
            if upload_type == "Single File":
                self._process_single_file(uploaded_files[0], temp_dir)
            elif upload_type == "Multiple Files":
                self._process_multiple_files(uploaded_files, temp_dir)
            elif upload_type == "ZIP Archive":
                self._process_zip_file(uploaded_files[0], temp_dir)
        
        except Exception as e:
            st.error(f"Processing failed: {e}")
        finally:
            # Cleanup temporary files
            import shutil
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)
    
    def _process_single_file(self, uploaded_file, temp_dir: str):
        """Process a single uploaded file"""
        # Save uploaded file
        file_path = os.path.join(temp_dir, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
        
        # Process file
        with st.spinner(f"Processing {uploaded_file.name}..."):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            # Simulate progress updates
            for i in range(5):
                progress_bar.progress((i + 1) * 20)
                status_text.text(f"Processing step {i + 1}/5...")
                time.sleep(0.5)
            
            # Actual processing
            results = st.session_state.pipeline.process_single_file(file_path)
            
            progress_bar.progress(100)
            status_text.text("Processing completed!")
            
            if 'error' in results:
                st.error(f"Processing failed: {results['error']}")
            else:
                st.session_state.processing_results = results
                self._display_processing_results(results)
    
    def _process_multiple_files(self, uploaded_files: List, temp_dir: str):
        """Process multiple uploaded files"""
        # Save uploaded files
        file_paths = []
        for uploaded_file in uploaded_files:
            file_path = os.path.join(temp_dir, uploaded_file.name)
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            file_paths.append(file_path)
        
        # Process files
        with st.spinner(f"Processing {len(uploaded_files)} files..."):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            def progress_callback(completed, total, current_file):
                progress = (completed / total) * 100
                progress_bar.progress(progress / 100)
                status_text.text(f"Processing {completed}/{total}: {os.path.basename(current_file)}")
            
            results = st.session_state.pipeline.process_batch_files(
                file_paths=file_paths,
                progress_callback=progress_callback
            )
            
            progress_bar.progress(100)
            status_text.text("Batch processing completed!")
            
            st.session_state.processing_results = results
            self._display_batch_results(results)
    
    def _process_zip_file(self, uploaded_zip, temp_dir: str):
        """Process ZIP file"""
        # Save and extract ZIP file
        zip_path = os.path.join(temp_dir, uploaded_zip.name)
        with open(zip_path, "wb") as f:
            f.write(uploaded_zip.getbuffer())
        
        # Extract files
        extract_dir = os.path.join(temp_dir, "extracted")
        os.makedirs(extract_dir, exist_ok=True)
        
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        
        # Get extracted file paths
        file_paths = []
        for root, dirs, files in os.walk(extract_dir):
            for file in files:
                file_paths.append(os.path.join(root, file))
        
        # Process extracted files
        with st.spinner(f"Processing {len(file_paths)} files from ZIP..."):
            progress_bar = st.progress(0)
            status_text = st.empty()
            
            def progress_callback(completed, total, current_file):
                progress = (completed / total) * 100
                progress_bar.progress(progress / 100)
                status_text.text(f"Processing {completed}/{total}: {os.path.basename(current_file)}")
            
            results = st.session_state.pipeline.process_batch_files(
                file_paths=file_paths,
                progress_callback=progress_callback
            )
            
            progress_bar.progress(100)
            status_text.text("ZIP processing completed!")
            
            st.session_state.processing_results = results
            self._display_batch_results(results)
    
    def _display_processing_results(self, results: Dict[str, Any]):
        """Display single file processing results"""
        st.header("📊 Processing Results")
        
        # File info
        file_info = results.get('file_info', {})
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("File", file_info.get('filename', 'Unknown'))
        with col2:
            st.metric("Type", file_info.get('file_type', 'Unknown'))
        with col3:
            st.metric("Size", f"{file_info.get('file_size', 0):,} bytes")
        with col4:
            st.metric("Processing Time", f"{file_info.get('processing_time', 0):.2f}s")
        
        # Processing summary
        summary = results.get('processing_summary', {})
        st.subheader("Detection Summary")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("PII Detected", summary.get('total_pii_detected', 0))
        with col2:
            st.metric("Logos Detected", summary.get('total_logos_detected', 0))
        with col3:
            st.metric("Security Findings", summary.get('total_security_findings', 0))
        with col4:
            st.metric("Verification Accuracy", f"{summary.get('verification_accuracy', 0):.1%}")
        
        # Detailed results
        with st.expander("Detailed Results"):
            # PII detections
            pii_detections = results.get('pii_detections', [])
            if pii_detections:
                st.subheader("PII Detections")
                pii_df = pd.DataFrame(pii_detections)
                st.dataframe(pii_df, use_container_width=True)
            
            # Logo detections
            logo_detections = results.get('logo_detections', [])
            if logo_detections:
                st.subheader("Logo Detections")
                logo_df = pd.DataFrame(logo_detections)
                st.dataframe(logo_df, use_container_width=True)
            
            # Security findings
            security_findings = results.get('security_findings', [])
            if security_findings:
                st.subheader("Security Findings")
                security_df = pd.DataFrame(security_findings)
                st.dataframe(security_df, use_container_width=True)
        
        # Output files
        output_files = results.get('output_files', {})
        if output_files:
            st.subheader("Output Files")
            for file_type, file_path in output_files.items():
                if os.path.exists(file_path):
                    with open(file_path, 'rb') as f:
                        file_data = f.read()
                    
                    st.download_button(
                        label=f"Download {file_type}",
                        data=file_data,
                        file_name=os.path.basename(file_path),
                        mime=self._get_mime_type(file_path)
                    )
    
    def _display_batch_results(self, results: Dict[str, Any]):
        """Display batch processing results"""
        st.header("📊 Batch Processing Results")
        
        # Batch summary
        batch_info = results.get('batch_info', {})
        summary = results.get('summary', {})
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Files", batch_info.get('total_files', 0))
        with col2:
            st.metric("Successful", summary.get('successful', 0))
        with col3:
            st.metric("Failed", summary.get('failed', 0))
        with col4:
            st.metric("Success Rate", f"{summary.get('success_rate', 0):.1f}%")
        
        # Detection summary
        st.subheader("Detection Summary")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total PII Detected", summary.get('total_pii_detected', 0))
        with col2:
            st.metric("Total Logos Detected", summary.get('total_logos_detected', 0))
        with col3:
            st.metric("Total Security Findings", summary.get('total_security_findings', 0))
        
        # Processing time
        st.metric("Total Processing Time", f"{batch_info.get('total_processing_time', 0):.2f} seconds")
        
        # Individual file results
        files_processed = results.get('files_processed', {})
        if files_processed:
            st.subheader("Individual File Results")
            
            # Create summary dataframe
            file_summary = []
            for file_path, file_result in files_processed.items():
                filename = os.path.basename(file_path)
                if 'error' in file_result:
                    file_summary.append({
                        'File': filename,
                        'Status': 'Failed',
                        'Error': file_result['error'],
                        'PII': 0,
                        'Logos': 0,
                        'Security': 0
                    })
                else:
                    processing_summary = file_result.get('processing_summary', {})
                    file_summary.append({
                        'File': filename,
                        'Status': 'Success',
                        'Error': '',
                        'PII': processing_summary.get('total_pii_detected', 0),
                        'Logos': processing_summary.get('total_logos_detected', 0),
                        'Security': processing_summary.get('total_security_findings', 0)
                    })
            
            df = pd.DataFrame(file_summary)
            st.dataframe(df, use_container_width=True)
            
            # Visualization
            if len(file_summary) > 1:
                st.subheader("Processing Visualization")
                
                # Status pie chart
                status_counts = df['Status'].value_counts()
                fig_pie = px.pie(
                    values=status_counts.values,
                    names=status_counts.index,
                    title="Processing Status Distribution"
                )
                st.plotly_chart(fig_pie, use_container_width=True)
                
                # Detection bar chart
                detection_data = df[df['Status'] == 'Success'][['PII', 'Logos', 'Security']].sum()
                fig_bar = px.bar(
                    x=detection_data.index,
                    y=detection_data.values,
                    title="Total Detections by Type"
                )
                st.plotly_chart(fig_bar, use_container_width=True)
        
        # Batch report download
        batch_report_path = results.get('batch_report_path')
        if batch_report_path and os.path.exists(batch_report_path):
            with open(batch_report_path, 'r') as f:
                report_data = f.read()
            
            st.download_button(
                label="Download Batch Report",
                data=report_data,
                file_name="batch_processing_report.json",
                mime="application/json"
            )
    
    def render_dashboard(self):
        """Render analytics dashboard"""
        st.header("📈 Analytics Dashboard")
        
        if not st.session_state.audit_logger:
            st.warning("Audit logger not initialized. Please process some files first.")
            return
        
        # Date range selector
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", value=datetime.now() - timedelta(days=30), key="dashboard_start_date")
        with col2:
            end_date = st.date_input("End Date", value=datetime.now(), key="dashboard_end_date")
        
        # Get audit data
        try:
            audit_data = st.session_state.audit_logger.get_audit_report(
                start_date=start_date.isoformat(),
                end_date=end_date.isoformat()
            )
            
            if not audit_data:
                st.info("No data available for the selected date range.")
                return
            
            # Processing metrics
            st.subheader("Processing Metrics")
            
            total_files = len(audit_data)
            successful_files = sum(1 for event in audit_data if event['processing_status'] == 'completed')
            failed_files = total_files - successful_files
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric("Total Files", total_files)
            with col2:
                st.metric("Successful", successful_files)
            with col3:
                st.metric("Failed", failed_files)
            with col4:
                st.metric("Success Rate", f"{(successful_files/total_files*100):.1f}%" if total_files > 0 else "0%")
            
            # Detection metrics
            total_pii = sum(len(event['pii_detected']) for event in audit_data)
            total_logos = sum(len(event['logos_detected']) for event in audit_data)
            total_security = sum(len(event['security_findings']) for event in audit_data)
            
            st.subheader("Detection Metrics")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total PII Detected", total_pii)
            with col2:
                st.metric("Total Logos Detected", total_logos)
            with col3:
                st.metric("Total Security Findings", total_security)
            
            # Visualizations
            st.subheader("Visualizations")
            
            # Create dataframe for analysis
            df = pd.DataFrame(audit_data)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            # Processing timeline
            df_daily = df.groupby(df['timestamp'].dt.date).agg({
                'filename': 'count',
                'processing_time': 'mean',
                'pii_detected': lambda x: sum(len(p) for p in x),
                'logos_detected': lambda x: sum(len(p) for p in x)
            }).reset_index()
            
            df_daily.columns = ['Date', 'Files Processed', 'Avg Processing Time', 'PII Detected', 'Logos Detected']
            
            # Files processed over time
            fig_files = px.line(
                df_daily, 
                x='Date', 
                y='Files Processed',
                title="Files Processed Over Time"
            )
            st.plotly_chart(fig_files, use_container_width=True)
            
            # File type distribution
            file_types = df['file_type'].value_counts()
            fig_types = px.pie(
                values=file_types.values,
                names=file_types.index,
                title="File Type Distribution"
            )
            st.plotly_chart(fig_types, use_container_width=True)
            
            # Processing time distribution
            fig_time = px.histogram(
                df, 
                x='processing_time',
                title="Processing Time Distribution",
                nbins=20
            )
            st.plotly_chart(fig_time, use_container_width=True)
            
        except Exception as e:
            st.error(f"Failed to load dashboard data: {e}")
    
    def render_reports(self):
        """Render reports section"""
        st.header("📋 Reports")
        
        if not st.session_state.audit_logger:
            st.warning("Audit logger not initialized. Please process some files first.")
            return
        
        # Report configuration
        col1, col2 = st.columns(2)
        
        with col1:
            report_type = st.selectbox(
                "Report Type",
                ["processing", "security", "compliance"],
                help="Select the type of report to generate"
            )
        
        with col2:
            output_format = st.selectbox(
                "Output Format",
                ["json", "html"],
                help="Select the output format for the report"
            )
        
        # Date range
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", value=datetime.now() - timedelta(days=30), key="reports_start_date")
        with col2:
            end_date = st.date_input("End Date", value=datetime.now(), key="reports_end_date")
        
        # Generate report button
        if st.button("Generate Report", type="primary"):
            with st.spinner("Generating report..."):
                try:
                    report = st.session_state.pipeline.generate_comprehensive_report(
                        start_date=start_date.isoformat(),
                        end_date=end_date.isoformat(),
                        report_type=report_type
                    )
                    
                    st.success("Report generated successfully!")
                    
                    # Display report summary
                    st.subheader("Report Summary")
                    
                    metadata = report.get('report_metadata', {})
                    st.write(f"**Report Type:** {metadata.get('report_type', 'Unknown')}")
                    st.write(f"**Generated At:** {metadata.get('generated_at', 'Unknown')}")
                    st.write(f"**Total Records:** {metadata.get('total_records', 0)}")
                    
                    # Executive summary
                    executive_summary = report.get('executive_summary', {})
                    if executive_summary:
                        st.subheader("Executive Summary")
                        st.write(executive_summary.get('overview', 'No overview available'))
                        
                        highlights = executive_summary.get('highlights', [])
                        if highlights:
                            st.write("**Key Highlights:**")
                            for highlight in highlights:
                                st.write(f"• {highlight}")
                    
                    # Download report
                    report_path = report.get('report_path')
                    if report_path and os.path.exists(report_path):
                        with open(report_path, 'r') as f:
                            report_data = f.read()
                        
                        st.download_button(
                            label="Download Report",
                            data=report_data,
                            file_name=f"{report_type}_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                
                except Exception as e:
                    st.error(f"Failed to generate report: {e}")
    
    def render_pipeline_status(self):
        """Render pipeline status page"""
        st.header("🔧 Pipeline Status")
        
        if not st.session_state.pipeline:
            st.warning("Pipeline not initialized. Please configure and process files first.")
            return
        
        try:
            status = st.session_state.pipeline.get_pipeline_status()
            
            # Overall status
            st.subheader("Overall Status")
            pipeline_status = "✅ Initialized" if status.get('pipeline_initialized', False) else "❌ Not Initialized"
            st.markdown(f"**Pipeline Status:** {pipeline_status}")
            
            # Configuration
            st.subheader("Configuration")
            config = status.get('configuration', {})
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write(f"**Gemini API Key:** {'✅ Configured' if config.get('gemini_api_key_configured', False) else '❌ Not Configured'}")
                st.write(f"**Verification Enabled:** {'✅ Yes' if config.get('verification_enabled', False) else '❌ No'}")
            
            with col2:
                st.write(f"**Parallel Processing:** {'✅ Enabled' if config.get('parallel_processing_enabled', False) else '❌ Disabled'}")
                st.write(f"**Max Workers:** {config.get('max_workers', 0)}")
            
            # Component status
            st.subheader("Component Status")
            components = status.get('components', {})
            
            for component_name, component_status in components.items():
                if isinstance(component_status, dict):
                    status_text = component_status.get('status', 'Unknown')
                    if status_text == 'error':
                        st.error(f"**{component_name}:** ❌ Error - {component_status.get('error', 'Unknown error')}")
                    elif status_text in ['loaded', 'connected', 'available']:
                        st.success(f"**{component_name}:** ✅ {status_text.title()}")
                    else:
                        st.info(f"**{component_name}:** ℹ️ {status_text.title()}")
                else:
                    st.info(f"**{component_name}:** ℹ️ {component_status}")
        
        except Exception as e:
            st.error(f"Failed to get pipeline status: {e}")
    
    def _get_mime_type(self, file_path: str) -> str:
        """Get MIME type for file"""
        ext = Path(file_path).suffix.lower()
        mime_types = {
            '.pdf': 'application/pdf',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.png': 'image/png',
            '.txt': 'text/plain',
            '.json': 'application/json',
            '.xlsx': 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation'
        }
        return mime_types.get(ext, 'application/octet-stream')


def main():
    """Main web UI application"""
    ui = WebUI()
    
    # Render header
    ui.render_header()
    
    # Render sidebar
    config = ui.render_sidebar()
    
    # Main navigation
    tab1, tab2, tab3, tab4 = st.tabs(["📁 File Processing", "📈 Dashboard", "📋 Reports", "🔧 Status"])
    
    with tab1:
        # File upload and processing
        uploaded_files, upload_type = ui.render_file_upload()
        
        if st.button("Process Files", type="primary"):
            ui.process_files(uploaded_files, upload_type, config)
        
        # Display results if available
        if st.session_state.processing_results:
            if 'files_processed' in st.session_state.processing_results:
                ui._display_batch_results(st.session_state.processing_results)
            else:
                ui._display_processing_results(st.session_state.processing_results)
    
    with tab2:
        ui.render_dashboard()
    
    with tab3:
        ui.render_reports()
    
    with tab4:
        ui.render_pipeline_status()


if __name__ == "__main__":
    main()
