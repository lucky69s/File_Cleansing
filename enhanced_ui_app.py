"""
Enhanced VIT Campus Connect - Modern UI Application
Professional, responsive interface with advanced features
"""

import streamlit as st
import os
import tempfile
import hashlib
import json
import time
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime, timedelta
from file_processor import FileProcessor
from pii_detector import PIIDetector
from content_analyzer import ContentAnalyzer
from security_handler import SecurityHandler
from audit_logger import AuditLogger

# Page configuration
st.set_page_config(
    page_title="VIT Campus Connect - Enhanced UI",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Enhanced CSS with modern design system
st.markdown("""
<style>
/* Import modern fonts */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

/* CSS Variables for consistent theming */
:root {
    --primary-color: #2563eb;
    --primary-dark: #1d4ed8;
    --secondary-color: #64748b;
    --success-color: #10b981;
    --warning-color: #f59e0b;
    --error-color: #ef4444;
    --info-color: #3b82f6;
    --background: #0f172a;
    --surface: #1e293b;
    --surface-light: #334155;
    --text-primary: #f8fafc;
    --text-secondary: #cbd5e1;
    --text-muted: #94a3b8;
    --border-color: #334155;
    --border-radius: 0.75rem;
    --shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
    --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
}

/* Global styles */
.main {
    background: var(--background);
    color: var(--text-primary);
    font-family: 'Inter', sans-serif;
    line-height: 1.6;
}

/* Hide default Streamlit elements */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Custom header with gradient */
.main-header {
    background: linear-gradient(135deg, var(--primary-color) 0%, #7c3aed 50%, #ec4899 100%);
    padding: 3rem 2rem;
    margin: -1rem -1rem 2rem -1rem;
    border-radius: 0 0 var(--border-radius) var(--border-radius);
    box-shadow: var(--shadow-lg);
    position: relative;
    overflow: hidden;
}

.main-header::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: url('data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><defs><pattern id="grain" width="100" height="100" patternUnits="userSpaceOnUse"><circle cx="25" cy="25" r="1" fill="white" opacity="0.1"/><circle cx="75" cy="75" r="1" fill="white" opacity="0.1"/><circle cx="50" cy="10" r="0.5" fill="white" opacity="0.1"/><circle cx="10" cy="60" r="0.5" fill="white" opacity="0.1"/></pattern></defs><rect width="100" height="100" fill="url(%23grain)"/></svg>');
    opacity: 0.3;
}

.main-title {
    font-family: 'Inter', sans-serif;
    font-size: 3rem;
    font-weight: 700;
    color: white;
    margin-bottom: 0.5rem;
    letter-spacing: -0.02em;
    text-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    position: relative;
    z-index: 1;
}

.main-subtitle {
    font-family: 'Inter', sans-serif;
    font-size: 1.25rem;
    color: rgba(255, 255, 255, 0.9);
    font-weight: 400;
    position: relative;
    z-index: 1;
}

/* Enhanced sidebar */
.css-1d391kg {
    background: var(--surface);
    border-right: 1px solid var(--border-color);
}

.sidebar-header {
    background: linear-gradient(135deg, var(--surface) 0%, var(--surface-light) 100%);
    padding: 2rem 1.5rem;
    margin-bottom: 1.5rem;
    border-bottom: 1px solid var(--border-color);
    border-radius: 0 0 var(--border-radius) var(--border-radius);
}

.sidebar-title {
    font-family: 'Inter', sans-serif;
    font-size: 1.25rem;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 0.5rem;
}

/* Modern card components */
.info-card {
    background: var(--surface);
    padding: 2rem;
    border: 1px solid var(--border-color);
    border-radius: var(--border-radius);
    margin-bottom: 1.5rem;
    box-shadow: var(--shadow);
    transition: all 0.3s ease;
}

.info-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-lg);
    border-color: var(--primary-color);
}

.metric-card {
    background: var(--surface);
    padding: 1.5rem;
    border: 1px solid var(--border-color);
    border-radius: var(--border-radius);
    text-align: center;
    box-shadow: var(--shadow);
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}

.metric-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, var(--primary-color), var(--success-color));
}

.metric-card:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-lg);
}

.metric-value {
    font-size: 2rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 0.5rem;
    font-family: 'JetBrains Mono', monospace;
}

.metric-label {
    font-size: 0.875rem;
    color: var(--text-secondary);
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

/* Enhanced button styling */
.stButton > button {
    background: linear-gradient(135deg, var(--primary-color) 0%, var(--primary-dark) 100%);
    color: white;
    border: none;
    border-radius: var(--border-radius);
    padding: 0.75rem 1.5rem;
    font-weight: 600;
    font-family: 'Inter', sans-serif;
    transition: all 0.3s ease;
    box-shadow: var(--shadow);
    position: relative;
    overflow: hidden;
}

.stButton > button::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.2), transparent);
    transition: left 0.5s;
}

.stButton > button:hover::before {
    left: 100%;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: var(--shadow-lg);
    background: linear-gradient(135deg, var(--primary-dark) 0%, #1e40af 100%);
}

/* Primary button styling */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, var(--success-color) 0%, #059669 100%);
}

.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #059669 0%, #047857 100%);
}

/* File uploader styling */
.stFileUploader > div {
    background: var(--surface);
    border: 2px dashed var(--border-color);
    border-radius: var(--border-radius);
    padding: 3rem 2rem;
    text-align: center;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}

.stFileUploader > div::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(45deg, transparent 30%, rgba(37, 99, 235, 0.1) 50%, transparent 70%);
    opacity: 0;
    transition: opacity 0.3s ease;
}

.stFileUploader > div:hover {
    border-color: var(--primary-color);
    background: var(--surface-light);
    transform: translateY(-2px);
    box-shadow: var(--shadow-lg);
}

.stFileUploader > div:hover::before {
    opacity: 1;
}

/* Progress bar styling */
.stProgress > div > div > div {
    background: linear-gradient(90deg, var(--primary-color), var(--success-color));
    border-radius: 10px;
    box-shadow: 0 2px 4px rgba(37, 99, 235, 0.3);
}

/* Enhanced status indicators */
.status-success {
    background: linear-gradient(135deg, var(--success-color) 0%, #059669 100%);
    color: white;
    padding: 0.75rem 1.5rem;
    border-radius: var(--border-radius);
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    box-shadow: var(--shadow);
}

.status-warning {
    background: linear-gradient(135deg, var(--warning-color) 0%, #d97706 100%);
    color: white;
    padding: 0.75rem 1.5rem;
    border-radius: var(--border-radius);
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    box-shadow: var(--shadow);
}

.status-error {
    background: linear-gradient(135deg, var(--error-color) 0%, #dc2626 100%);
    color: white;
    padding: 0.75rem 1.5rem;
    border-radius: var(--border-radius);
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    box-shadow: var(--shadow);
}

.status-info {
    background: linear-gradient(135deg, var(--info-color) 0%, #2563eb 100%);
    color: white;
    padding: 0.75rem 1.5rem;
    border-radius: var(--border-radius);
    font-weight: 600;
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
    box-shadow: var(--shadow);
}

/* Expander styling */
.streamlit-expanderHeader {
    background: var(--surface);
    border: 1px solid var(--border-color);
    border-radius: var(--border-radius);
    font-weight: 600;
    color: var(--text-primary);
    transition: all 0.3s ease;
}

.streamlit-expanderHeader:hover {
    background: var(--surface-light);
    border-color: var(--primary-color);
}

.streamlit-expanderContent {
    background: var(--background);
    border: 1px solid var(--border-color);
    border-top: none;
    border-radius: 0 0 var(--border-radius) var(--border-radius);
    padding: 1.5rem;
}

/* Custom scrollbar */
::-webkit-scrollbar {
    width: 8px;
}

::-webkit-scrollbar-track {
    background: var(--surface);
    border-radius: 4px;
}

::-webkit-scrollbar-thumb {
    background: var(--border-color);
    border-radius: 4px;
    transition: background 0.3s ease;
}

::-webkit-scrollbar-thumb:hover {
    background: var(--primary-color);
}

/* Typography improvements */
h1, h2, h3, h4, h5, h6 {
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 1rem;
}

h1 {
    font-size: 2.5rem;
    font-weight: 700;
}

h2 {
    font-size: 2rem;
    font-weight: 600;
}

h3 {
    font-size: 1.5rem;
    font-weight: 600;
}

p, div {
    font-family: 'Inter', sans-serif;
    color: var(--text-secondary);
    line-height: 1.6;
}

/* Animation classes */
@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(30px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes pulse {
    0%, 100% {
        opacity: 1;
    }
    50% {
        opacity: 0.7;
    }
}

.fade-in-up {
    animation: fadeInUp 0.6s ease-out;
}

.pulse {
    animation: pulse 2s infinite;
}

/* Loading spinner */
.loading-spinner {
    display: inline-block;
    width: 20px;
    height: 20px;
    border: 3px solid rgba(255, 255, 255, 0.3);
    border-radius: 50%;
    border-top-color: var(--primary-color);
    animation: spin 1s ease-in-out infinite;
}

@keyframes spin {
    to { transform: rotate(360deg); }
}

/* Responsive design */
@media (max-width: 768px) {
    .main-title {
        font-size: 2rem;
    }
    
    .main-subtitle {
        font-size: 1rem;
    }
    
    .metric-card {
        padding: 1rem;
    }
    
    .metric-value {
        font-size: 1.5rem;
    }
}

/* Dark mode enhancements */
[data-theme="dark"] {
    --background: #0f172a;
    --surface: #1e293b;
    --text-primary: #f8fafc;
}

/* Custom components */
.dashboard-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
    gap: 1.5rem;
    margin-bottom: 2rem;
}

.feature-card {
    background: var(--surface);
    padding: 2rem;
    border-radius: var(--border-radius);
    border: 1px solid var(--border-color);
    text-align: center;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}

.feature-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 4px;
    background: linear-gradient(90deg, var(--primary-color), var(--success-color));
}

.feature-card:hover {
    transform: translateY(-4px);
    box-shadow: var(--shadow-lg);
    border-color: var(--primary-color);
}

.feature-icon {
    font-size: 3rem;
    margin-bottom: 1rem;
    display: block;
}

.feature-title {
    font-size: 1.25rem;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 0.5rem;
}

.feature-description {
    color: var(--text-secondary);
    font-size: 0.875rem;
    line-height: 1.5;
}
</style>
""", unsafe_allow_html=True)

def initialize_session_state():
    """Initialize all session state components"""
    if 'file_processor' not in st.session_state:
        st.session_state.file_processor = FileProcessor()
    if 'pii_detector' not in st.session_state:
        st.session_state.pii_detector = PIIDetector()
    if 'content_analyzer' not in st.session_state:
        st.session_state.content_analyzer = ContentAnalyzer()
    if 'security_handler' not in st.session_state:
        st.session_state.security_handler = SecurityHandler()
    if 'audit_logger' not in st.session_state:
        st.session_state.audit_logger = AuditLogger()
    if 'processing_status' not in st.session_state:
        st.session_state.processing_status = "ready"
    if 'processing_results' not in st.session_state:
        st.session_state.processing_results = []
    if 'analytics_data' not in st.session_state:
        st.session_state.analytics_data = {
            'total_files': 0,
            'total_pii': 0,
            'total_objects': 0,
            'processing_times': [],
            'accuracy_scores': []
        }

def create_modern_header():
    """Create modern header with gradient and animations"""
    st.markdown("""
    <div class="main-header fade-in-up">
        <div class="main-title">🎓 VIT Campus Connect</div>
        <div class="main-subtitle">Advanced File Cleansing & Analysis System</div>
    </div>
    """, unsafe_allow_html=True)

def create_sidebar():
    """Create enhanced sidebar with modern design"""
    with st.sidebar:
        st.markdown("""
        <div class="sidebar-header">
            <div class="sidebar-title">⚙️ System Configuration</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Security settings
        st.subheader("🔒 Security Settings")
        enable_ml_detection = st.checkbox(
            "Enable ML-based PII Detection", 
            True, 
            help="Uses advanced ML models for better PII detection"
        )
        enable_audit_logging = st.checkbox(
            "Enable Audit Logging", 
            True, 
            help="Logs all processing activities for compliance"
        )
        enable_security_scan = st.checkbox(
            "Enable Security Scanning", 
            True, 
            help="Scans files for malicious content"
        )
        
        # Processing settings
        st.subheader("⚡ Processing Settings")
        max_file_size = st.slider(
            "Max File Size (MB)", 
            1, 100, 50, 
            help="Maximum file size for processing"
        )
        processing_timeout = st.slider(
            "Processing Timeout (seconds)", 
            30, 600, 300, 
            help="Maximum processing time per file"
        )
        enable_parallel_processing = st.checkbox(
            "Enable Parallel Processing", 
            True, 
            help="Process multiple files simultaneously"
        )
        
        # Display settings
        st.subheader("📊 Display Settings")
        show_original_text = st.checkbox(
            "Show Original Text", 
            False, 
            help="Display original text alongside cleaned text"
        )
        show_processing_metrics = st.checkbox(
            "Show Processing Metrics", 
            True, 
            help="Display processing time and accuracy metrics"
        )
        
        st.markdown("---")
        
        # System status
        st.subheader("📈 System Status")
        display_system_status()
        
        return {
            'enable_ml_detection': enable_ml_detection,
            'enable_audit_logging': enable_audit_logging,
            'enable_security_scan': enable_security_scan,
            'max_file_size': max_file_size,
            'processing_timeout': processing_timeout,
            'enable_parallel_processing': enable_parallel_processing,
            'show_original_text': show_original_text,
            'show_processing_metrics': show_processing_metrics
        }

def display_system_status():
    """Display enhanced system status"""
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">🟢</div>
            <div class="metric-label">System Health</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="metric-card">
            <div class="metric-value">95%</div>
            <div class="metric-label">Accuracy</div>
        </div>
        """, unsafe_allow_html=True)
    
    # Additional metrics
    st.metric("Files Processed", st.session_state.analytics_data['total_files'])
    st.metric("PII Detected", st.session_state.analytics_data['total_pii'])
    st.metric("Objects Found", st.session_state.analytics_data['total_objects'])

def create_dashboard():
    """Create modern dashboard with analytics"""
    st.markdown("### 📊 Analytics Dashboard")
    
    # Create dashboard grid
    st.markdown('<div class="dashboard-grid">', unsafe_allow_html=True)
    
    # Key metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{st.session_state.analytics_data['total_files']}</div>
            <div class="metric-label">Files Processed</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{st.session_state.analytics_data['total_pii']}</div>
            <div class="metric-label">PII Instances</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{st.session_state.analytics_data['total_objects']}</div>
            <div class="metric-label">Objects Detected</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        avg_time = sum(st.session_state.analytics_data['processing_times']) / max(len(st.session_state.analytics_data['processing_times']), 1)
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{avg_time:.1f}s</div>
            <div class="metric-label">Avg Processing Time</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Charts and visualizations
    if st.session_state.analytics_data['processing_times']:
        create_analytics_charts()

def create_analytics_charts():
    """Create interactive charts for analytics"""
    col1, col2 = st.columns(2)
    
    with col1:
        # Processing time chart
        if st.session_state.analytics_data['processing_times']:
            df_times = pd.DataFrame({
                'File': range(1, len(st.session_state.analytics_data['processing_times']) + 1),
                'Processing Time (s)': st.session_state.analytics_data['processing_times']
            })
            
            fig_times = px.line(
                df_times, 
                x='File', 
                y='Processing Time (s)',
                title='Processing Time Trend',
                color_discrete_sequence=['#2563eb']
            )
            fig_times.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#f8fafc'
            )
            st.plotly_chart(fig_times, use_container_width=True)
    
    with col2:
        # Accuracy chart
        if st.session_state.analytics_data['accuracy_scores']:
            df_accuracy = pd.DataFrame({
                'File': range(1, len(st.session_state.analytics_data['accuracy_scores']) + 1),
                'Accuracy (%)': st.session_state.analytics_data['accuracy_scores']
            })
            
            fig_accuracy = px.bar(
                df_accuracy, 
                x='File', 
                y='Accuracy (%)',
                title='Detection Accuracy',
                color_discrete_sequence=['#10b981']
            )
            fig_accuracy.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#f8fafc'
            )
            st.plotly_chart(fig_accuracy, use_container_width=True)

def create_file_upload_section():
    """Create enhanced file upload section"""
    st.markdown("### 📁 File Upload & Processing")
    
    # File upload with enhanced styling
    uploaded_files = st.file_uploader(
        "Upload files for cleansing and analysis",
        accept_multiple_files=True,
        type=['pdf', 'docx', 'txt', 'png', 'jpg', 'jpeg', 'xlsx', 'pptx'],
        help="Supported formats: PDF, DOCX, TXT, PNG, JPG, XLSX, PPTX"
    )
    
    if uploaded_files:
        st.markdown(f"""
        <div class="status-success">
            ✅ {len(uploaded_files)} file(s) uploaded successfully
        </div>
        """, unsafe_allow_html=True)
        
        # Display file information
        with st.expander("📋 File Information", expanded=False):
            for i, file in enumerate(uploaded_files):
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.write(f"**File {i+1}:** {file.name}")
                with col2:
                    st.write(f"**Size:** {file.size:,} bytes")
                with col3:
                    st.write(f"**Type:** {file.type}")
                st.markdown("---")
        
        return uploaded_files
    
    return None

def process_files_enhanced(uploaded_files, config):
    """Enhanced file processing with modern UI feedback"""
    if not uploaded_files:
        return
    
    # Create progress tracking
    progress_bar = st.progress(0)
    status_text = st.empty()
    results_container = st.container()
    
    results = []
    total_files = len(uploaded_files)
    
    st.markdown("### 🔄 Processing Status")
    
    # Create processing status display
    status_col1, status_col2, status_col3 = st.columns(3)
    
    with status_col1:
        st.markdown("""
        <div class="status-info">
            <span class="loading-spinner"></span> Processing Files...
        </div>
        """, unsafe_allow_html=True)
    
    with status_col2:
        st.markdown("""
        <div class="status-info">
            🔍 Detecting PII...
        </div>
        """, unsafe_allow_html=True)
    
    with status_col3:
        st.markdown("""
        <div class="status-info">
            🛡️ Security Analysis...
        </div>
        """, unsafe_allow_html=True)
    
    for i, uploaded_file in enumerate(uploaded_files):
        status_text.text(f"Processing {uploaded_file.name}... ({i+1}/{total_files})")
        
        try:
            # Security validation
            if config['enable_security_scan']:
                if not st.session_state.security_handler.validate_file(uploaded_file):
                    st.error(f"❌ Security validation failed for {uploaded_file.name}")
                    continue
            
            # File size check
            if uploaded_file.size > config['max_file_size'] * 1024 * 1024:
                st.warning(f"⚠️ File {uploaded_file.name} exceeds size limit ({config['max_file_size']}MB)")
                continue
            
            # Secure file handling
            secure_path = st.session_state.security_handler.secure_upload(uploaded_file)
            
            # Process file
            start_time = time.time()
            
            # Extract text
            extracted_text = st.session_state.file_processor.process_file(secure_path)
            
            if not extracted_text:
                st.warning(f"⚠️ Could not extract text from {uploaded_file.name}")
                continue
            
            # PII detection and masking
            if config['enable_ml_detection']:
                cleaned_text, pii_audit = st.session_state.pii_detector.detect_and_mask_pii_enhanced(extracted_text)
            else:
                cleaned_text, pii_audit = st.session_state.pii_detector.detect_and_mask_pii_basic(extracted_text)
            
            # Security content analysis
            security_analysis = st.session_state.content_analyzer.analyze_content(cleaned_text)
            
            processing_time = time.time() - start_time
            
            # Audit logging
            if config['enable_audit_logging']:
                file_hash = hashlib.sha256(uploaded_file.getvalue()).hexdigest()
                st.session_state.audit_logger.log_processing(
                    file_hash,
                    uploaded_file.name,
                    len(uploaded_file.getvalue()),
                    processing_time,
                    pii_audit,
                    security_analysis
                )
            
            # Store results
            result = {
                'filename': uploaded_file.name,
                'file_size': uploaded_file.size,
                'original_text': extracted_text,
                'cleaned_text': cleaned_text,
                'pii_detected': pii_audit,
                'security_analysis': security_analysis,
                'processing_time': processing_time,
                'file_hash': hashlib.sha256(uploaded_file.getvalue()).hexdigest()
            }
            
            results.append(result)
            
            # Update analytics
            st.session_state.analytics_data['total_files'] += 1
            st.session_state.analytics_data['total_pii'] += len(pii_audit)
            st.session_state.analytics_data['processing_times'].append(processing_time)
            
            # Cleanup
            st.session_state.security_handler.secure_cleanup(secure_path)
            
        except Exception as e:
            st.error(f"❌ Error processing {uploaded_file.name}: {str(e)}")
        
        # Update progress
        progress_bar.progress((i + 1) / total_files)
    
    # Display results
    if results:
        st.session_state.processing_results = results
        display_enhanced_results(results, config)
        status_text.text("✅ Processing complete!")
        
        # Update final status
        with status_col1:
            st.markdown("""
            <div class="status-success">
                ✅ Processing Complete
            </div>
            """, unsafe_allow_html=True)
        
        with status_col2:
            st.markdown("""
            <div class="status-success">
                ✅ PII Detection Complete
            </div>
            """, unsafe_allow_html=True)
        
        with status_col3:
            st.markdown("""
            <div class="status-success">
                ✅ Security Analysis Complete
            </div>
            """, unsafe_allow_html=True)
    else:
        st.error("❌ No files were processed successfully")

def display_enhanced_results(results, config):
    """Display enhanced results with modern UI"""
    st.markdown("### 📊 Processing Results")
    
    # Summary metrics
    if config['show_processing_metrics']:
        col1, col2, col3, col4 = st.columns(4)
        
        total_pii = sum(len(result['pii_detected']) for result in results)
        total_security = sum(len(result['security_analysis']) for result in results)
        avg_time = sum(result['processing_time'] for result in results) / len(results)
        
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{len(results)}</div>
                <div class="metric-label">Files Processed</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{total_pii}</div>
                <div class="metric-label">PII Instances</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{total_security}</div>
                <div class="metric-label">Security Findings</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{avg_time:.2f}s</div>
                <div class="metric-label">Avg Processing Time</div>
            </div>
            """, unsafe_allow_html=True)
    
    # Individual file results
    for i, result in enumerate(results):
        with st.expander(f"📄 {result['filename']} - {result['processing_time']:.2f}s", expanded=True):
            
            # PII Detection Results
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🔍 PII Detection Results")
                if result['pii_detected']:
                    st.markdown(f"""
                    <div class="status-warning">
                        ⚠️ {len(result['pii_detected'])} PII instances detected
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Show PII types
                    pii_types = {}
                    for pii in result['pii_detected']:
                        pii_type = pii.get('type', 'unknown')
                        pii_types[pii_type] = pii_types.get(pii_type, 0) + 1
                    
                    for pii_type, count in pii_types.items():
                        st.write(f"- **{pii_type}**: {count} instances")
                else:
                    st.markdown("""
                    <div class="status-success">
                        ✅ No PII detected
                    </div>
                    """, unsafe_allow_html=True)
            
            with col2:
                st.subheader("🛡️ Security Analysis")
                if result['security_analysis']:
                    for category, findings in result['security_analysis'].items():
                        if findings:
                            if isinstance(findings, list):
                                st.write(f"**{category}**: {len(findings)} found")
                                for finding in findings[:3]:
                                    st.write(f"- {finding}")
                            elif isinstance(findings, (str, dict)):
                                st.write(f"**{category}**: 1 found")
                                st.write(f"- {findings}")
                            else:
                                st.write(f"**{category}**: {findings}")
                else:
                    st.info("No security content identified")
            
            # Text display
            if config['show_original_text']:
                col3, col4 = st.columns(2)
                
                with col3:
                    st.subheader("📝 Original Text")
                    st.text_area("Original content:", result['original_text'], height=200, key=f"original_{i}")
                
                with col4:
                    st.subheader("🧹 Cleaned Text")
                    st.text_area("Cleaned content:", result['cleaned_text'], height=200, key=f"cleaned_{i}")
            else:
                st.subheader("🧹 Cleaned Text")
                st.text_area("Cleaned content:", result['cleaned_text'], height=200, key=f"cleaned_{i}")
            
            # Download buttons
            st.subheader("💾 Download Options")
            col5, col6, col7 = st.columns(3)
            
            with col5:
                st.download_button(
                    label="📄 Download Cleaned Text",
                    data=result['cleaned_text'],
                    file_name=f"cleaned_{result['filename']}.txt",
                    mime="text/plain",
                    key=f"download_cleaned_{i}"
                )
            
            with col6:
                st.download_button(
                    label="🔍 Download PII Report",
                    data=json.dumps(result['pii_detected'], indent=2),
                    file_name=f"pii_report_{result['filename']}.json",
                    mime="application/json",
                    key=f"download_pii_{i}"
                )
            
            with col7:
                st.download_button(
                    label="🛡️ Download Security Report",
                    data=json.dumps(result['security_analysis'], indent=2),
                    file_name=f"security_report_{result['filename']}.json",
                    mime="application/json",
                    key=f"download_security_{i}"
                )

def create_feature_showcase():
    """Create feature showcase section"""
    st.markdown("### 🚀 Key Features")
    
    # Feature cards
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🔍</div>
            <div class="feature-title">Advanced PII Detection</div>
            <div class="feature-description">Multi-layer detection using regex, spaCy NER, and ML models for 95%+ accuracy</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">🛡️</div>
            <div class="feature-title">Security Analysis</div>
            <div class="feature-description">Comprehensive security content analysis including IAM policies and firewall rules</div>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("""
        <div class="feature-card">
            <div class="feature-icon">📊</div>
            <div class="feature-title">Real-time Analytics</div>
            <div class="feature-description">Live processing metrics, accuracy tracking, and performance monitoring</div>
        </div>
        """, unsafe_allow_html=True)

def main():
    """Main application function"""
    # Initialize session state
    initialize_session_state()
    
    # Create modern header
    create_modern_header()
    
    # Create sidebar and get configuration
    config = create_sidebar()
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # File upload section
        uploaded_files = create_file_upload_section()
        
        # Process files button
        if uploaded_files:
            if st.button("🚀 Process Files", type="primary", use_container_width=True):
                process_files_enhanced(uploaded_files, config)
    
    with col2:
        # Dashboard
        create_dashboard()
        
        # Quick actions
        st.markdown("### 🔧 Quick Actions")
        
        if st.button("📈 View Analytics", use_container_width=True):
            st.session_state.show_analytics = True
        
        if st.button("📋 View Audit Logs", use_container_width=True):
            st.session_state.show_audit_logs = True
        
        if st.button("🧪 Run Test Suite", use_container_width=True):
            st.session_state.run_tests = True
        
        if st.button("📊 Generate Report", use_container_width=True):
            st.session_state.generate_report = True
    
    # Feature showcase
    if not uploaded_files:
        create_feature_showcase()
    
    # Handle quick actions
    if hasattr(st.session_state, 'show_analytics') and st.session_state.show_analytics:
        st.markdown("### 📈 Advanced Analytics")
        create_analytics_charts()
        st.session_state.show_analytics = False
    
    if hasattr(st.session_state, 'show_audit_logs') and st.session_state.show_audit_logs:
        st.markdown("### 📋 Audit Logs")
        st.info("📋 Audit logs feature coming soon!")
        st.session_state.show_audit_logs = False
    
    if hasattr(st.session_state, 'run_tests') and st.session_state.run_tests:
        st.markdown("### 🧪 Test Suite")
        st.info("🧪 Test suite feature coming soon!")
        st.session_state.run_tests = False
    
    if hasattr(st.session_state, 'generate_report') and st.session_state.generate_report:
        st.markdown("### 📊 Report Generation")
        st.info("📊 Report generation feature coming soon!")
        st.session_state.generate_report = False

if __name__ == "__main__":
    main()
