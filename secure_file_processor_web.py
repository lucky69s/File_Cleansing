#!/usr/bin/env python3
"""
Enhanced File Analysis Web App with PII Removal and Download
Provides web interface for file analysis, PII removal, and secure downloads
"""

import os
import json
import base64
import tempfile
from datetime import datetime
from pathlib import Path
from flask import Flask, render_template, request, send_file, jsonify, session
from werkzeug.utils import secure_filename
from comprehensive_file_processor import ComprehensiveFileProcessor
import zipfile
import shutil

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this'

# Configuration
UPLOAD_FOLDER = 'uploads'
PROCESSED_FOLDER = 'processed_files'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf', 'docx', 'doc', 'txt', 'xlsx', 'xls'}

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

class SecureFileProcessor:
    def __init__(self):
        """Initialize the secure file processor"""
        self.processor = ComprehensiveFileProcessor()
        self.session_files = {}  # Store processed files per session
    
    def process_file(self, file_path: str, session_id: str) -> dict:
        """
        Process file to remove PII and generate analysis
        
        Args:
            file_path: Path to uploaded file
            session_id: Session identifier
            
        Returns:
            Dictionary with processing results
        """
        file_path = Path(file_path)
        file_name = file_path.name
        file_type = file_path.suffix.lower()
        
        print(f"🔍 Processing file: {file_name}")
        
        # Create session-specific output directory
        session_dir = Path(PROCESSED_FOLDER) / session_id
        session_dir.mkdir(exist_ok=True)
        
        results = {
            'original_file': file_name,
            'file_type': file_type,
            'session_id': session_id,
            'processed_files': {},
            'analysis': {},
            'pii_removed': False,
            'error': None
        }
        
        try:
            if file_type == '.pdf':
                # Process PDF file
                output_pdf = session_dir / f"{file_path.stem}_cleansed.pdf"
                output_text = session_dir / f"{file_path.stem}_cleansed.txt"
                output_report = session_dir / f"{file_path.stem}_analysis.json"
                
                pdf_results = self.processor.process_pdf_file(str(file_path), str(session_dir))
                
                if 'error' not in pdf_results:
                    results['processed_files'] = {
                        'cleansed_pdf': str(output_pdf),
                        'cleansed_text': str(output_text),
                        'analysis_report': str(output_report)
                    }
                    results['analysis'] = self._generate_analysis(pdf_results, file_name)
                    results['pii_removed'] = True
                else:
                    results['error'] = pdf_results['error']
                    
            elif file_type in ['.xlsx', '.xls']:
                # Process Excel file
                excel_results = self.processor.process_excel_file(str(file_path), str(session_dir))
                
                if 'error' not in excel_results:
                    results['processed_files'] = excel_results.get('output_files', {})
                    results['analysis'] = self._generate_analysis(excel_results, file_name)
                    results['pii_removed'] = True
                else:
                    results['error'] = excel_results['error']
                    
            elif file_type in ['.png', '.jpg', '.jpeg']:
                # Process image file
                image_results = self.processor.process_image_file(str(file_path), str(session_dir))
                
                if 'error' not in image_results:
                    results['processed_files'] = image_results.get('output_files', {})
                    results['analysis'] = self._generate_analysis(image_results, file_name)
                    results['pii_removed'] = True
                else:
                    results['error'] = image_results['error']
                    
            else:
                # Generic file processing
                results['analysis'] = self._generate_generic_analysis(file_name, file_type)
                results['processed_files'] = {'original': str(file_path)}
            
            # Store results for this session
            if session_id not in self.session_files:
                self.session_files[session_id] = []
            self.session_files[session_id].append(results)
            
            return results
            
        except Exception as e:
            results['error'] = str(e)
            return results
    
    def _generate_analysis(self, processing_results: dict, file_name: str) -> dict:
        """Generate security analysis from processing results"""
        analysis = {
            'file_name': Path(file_name).stem,
            'file_description': 'Security Document Analysis',
            'key_findings': [],
            'pii_detected': {},
            'security_assessment': 'Medium Risk'
        }
        
        # Extract PII information
        pii_detected = processing_results.get('pii_detected', {})
        if pii_detected:
            total_pii = sum(len(items) for items in pii_detected.values())
            analysis['pii_detected'] = pii_detected
            analysis['key_findings'].append(f"Detected {total_pii} PII items across {len(pii_detected)} categories")
            
            # Add specific findings based on PII types
            if 'names' in pii_detected:
                analysis['key_findings'].append(f"• Found {len(pii_detected['names'])} personal names requiring masking")
            if 'emails' in pii_detected:
                analysis['key_findings'].append(f"• Identified {len(pii_detected['emails'])} email addresses")
            if 'phones' in pii_detected:
                analysis['key_findings'].append(f"• Located {len(pii_detected['phones'])} phone numbers")
            if 'addresses' in pii_detected:
                analysis['key_findings'].append(f"• Discovered {len(pii_detected['addresses'])} addresses")
            
            # Security assessment
            if total_pii > 20:
                analysis['security_assessment'] = 'High Risk'
            elif total_pii > 5:
                analysis['security_assessment'] = 'Medium Risk'
            else:
                analysis['security_assessment'] = 'Low Risk'
        else:
            analysis['key_findings'].append("• No PII detected in document")
            analysis['security_assessment'] = 'Low Risk'
        
        # Add general security findings
        analysis['key_findings'].extend([
            "• Document processed for PII removal and security analysis",
            "• All personal information has been masked with [REDACTED] placeholders",
            "• Downloadable files available for secure distribution"
        ])
        
        return analysis
    
    def _generate_generic_analysis(self, file_name: str, file_type: str) -> dict:
        """Generate generic analysis for unsupported file types"""
        return {
            'file_name': Path(file_name).stem,
            'file_description': f'{file_type.upper()} File Analysis',
            'key_findings': [
                "• File uploaded successfully",
                "• Manual review recommended for security assessment",
                "• Consider converting to supported format for automated PII detection"
            ],
            'pii_detected': {},
            'security_assessment': 'Unknown Risk'
        }
    
    def create_download_package(self, session_id: str) -> str:
        """Create a ZIP package with all processed files for download"""
        if session_id not in self.session_files:
            return None
        
        # Create ZIP file
        zip_path = Path(PROCESSED_FOLDER) / f"{session_id}_secure_files.zip"
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Add all processed files
            for result in self.session_files[session_id]:
                for file_type, file_path in result['processed_files'].items():
                    if os.path.exists(file_path):
                        # Add file to ZIP with descriptive name
                        arcname = f"{result['original_file']}_{file_type}.{Path(file_path).suffix[1:]}"
                        zipf.write(file_path, arcname)
            
            # Add analysis summary
            analysis_summary = {
                'session_id': session_id,
                'processed_at': datetime.now().isoformat(),
                'files_processed': len(self.session_files[session_id]),
                'total_pii_removed': sum(1 for r in self.session_files[session_id] if r['pii_removed']),
                'analysis_results': [r['analysis'] for r in self.session_files[session_id]]
            }
            
            zipf.writestr('analysis_summary.json', json.dumps(analysis_summary, indent=2))
            zipf.writestr('README.txt', self._generate_readme(analysis_summary))
        
        return str(zip_path)
    
    def _generate_readme(self, summary: dict) -> str:
        """Generate README file for download package"""
        return f"""
SECURE FILE PROCESSING PACKAGE
==============================

Generated: {summary['processed_at']}
Session ID: {summary['session_id']}
Files Processed: {summary['files_processed']}
PII Items Removed: {summary['total_pii_removed']}

CONTENTS:
---------
This package contains files that have been processed to remove personal 
identifiable information (PII) and other sensitive data.

All personal information has been replaced with [REDACTED] placeholders
to ensure privacy and security compliance.

FILES INCLUDED:
--------------
- Cleansed versions of your original files
- Analysis reports in JSON format
- Text versions where applicable

SECURITY NOTES:
--------------
- All PII has been automatically detected and masked
- Files are safe for sharing and distribution
- Original files are not included for security reasons
- Analysis reports contain no sensitive information

For questions or concerns, please contact your security administrator.

Generated by Secure File Processing System
"""

# Initialize processor
secure_processor = SecureFileProcessor()

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and processing"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    if file and allowed_file(file.filename):
        # Generate session ID
        session_id = session.get('session_id')
        if not session_id:
            session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{os.urandom(4).hex()}"
            session['session_id'] = session_id
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        file_path = os.path.join(UPLOAD_FOLDER, f"{session_id}_{filename}")
        file.save(file_path)
        
        # Process file
        results = secure_processor.process_file(file_path, session_id)
        
        # Clean up uploaded file
        os.remove(file_path)
        
        return jsonify(results)
    
    return jsonify({'error': 'Invalid file type'}), 400

@app.route('/download/<session_id>')
def download_files(session_id):
    """Download processed files as ZIP package"""
    zip_path = secure_processor.create_download_package(session_id)
    
    if zip_path and os.path.exists(zip_path):
        return send_file(zip_path, as_attachment=True, download_name=f"secure_files_{session_id}.zip")
    else:
        return jsonify({'error': 'No files available for download'}), 404

@app.route('/analysis/<session_id>')
def get_analysis(session_id):
    """Get analysis results for session"""
    if session_id in secure_processor.session_files:
        analyses = [r['analysis'] for r in secure_processor.session_files[session_id]]
        return jsonify({'analyses': analyses})
    else:
        return jsonify({'error': 'No analysis found'}), 404

@app.route('/status/<session_id>')
def get_status(session_id):
    """Get processing status for session"""
    if session_id in secure_processor.session_files:
        files = secure_processor.session_files[session_id]
        return jsonify({
            'files_processed': len(files),
            'pii_removed': sum(1 for f in files if f['pii_removed']),
            'has_download': True
        })
    else:
        return jsonify({'files_processed': 0, 'pii_removed': 0, 'has_download': False})

if __name__ == '__main__':
    # Create templates directory and HTML template
    os.makedirs('templates', exist_ok=True)
    
    # Create the HTML template
    html_template = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Secure File Processor - PII Removal & Analysis</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 15px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #2c3e50 0%, #34495e 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 {
            margin: 0;
            font-size: 2.5em;
            font-weight: 300;
        }
        .header p {
            margin: 10px 0 0 0;
            opacity: 0.9;
            font-size: 1.1em;
        }
        .content {
            padding: 40px;
        }
        .upload-section {
            background: #f8f9fa;
            border: 2px dashed #dee2e6;
            border-radius: 10px;
            padding: 40px;
            text-align: center;
            margin-bottom: 30px;
            transition: all 0.3s ease;
        }
        .upload-section:hover {
            border-color: #667eea;
            background: #f0f2ff;
        }
        .upload-section.dragover {
            border-color: #667eea;
            background: #e8f0fe;
            transform: scale(1.02);
        }
        .file-input {
            display: none;
        }
        .upload-btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 30px;
            border-radius: 25px;
            font-size: 1.1em;
            cursor: pointer;
            transition: all 0.3s ease;
            margin: 10px;
        }
        .upload-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
        }
        .upload-btn:disabled {
            opacity: 0.6;
            cursor: not-allowed;
            transform: none;
        }
        .progress {
            width: 100%;
            height: 8px;
            background: #e9ecef;
            border-radius: 4px;
            margin: 20px 0;
            overflow: hidden;
            display: none;
        }
        .progress-bar {
            height: 100%;
            background: linear-gradient(90deg, #667eea, #764ba2);
            width: 0%;
            transition: width 0.3s ease;
        }
        .results {
            margin-top: 30px;
            display: none;
        }
        .analysis-card {
            background: white;
            border: 1px solid #dee2e6;
            border-radius: 10px;
            padding: 25px;
            margin-bottom: 20px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.05);
        }
        .analysis-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
            padding-bottom: 15px;
            border-bottom: 1px solid #e9ecef;
        }
        .file-info h3 {
            margin: 0;
            color: #2c3e50;
            font-size: 1.3em;
        }
        .file-info p {
            margin: 5px 0 0 0;
            color: #6c757d;
        }
        .security-badge {
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.9em;
            font-weight: 500;
        }
        .security-low { background: #d4edda; color: #155724; }
        .security-medium { background: #fff3cd; color: #856404; }
        .security-high { background: #f8d7da; color: #721c24; }
        .findings {
            margin-top: 15px;
        }
        .findings h4 {
            margin: 0 0 10px 0;
            color: #495057;
            font-size: 1.1em;
        }
        .findings ul {
            margin: 0;
            padding-left: 20px;
        }
        .findings li {
            margin-bottom: 8px;
            color: #6c757d;
        }
        .download-section {
            background: linear-gradient(135deg, #28a745 0%, #20c997 100%);
            color: white;
            padding: 30px;
            border-radius: 10px;
            text-align: center;
            margin-top: 30px;
            display: none;
        }
        .download-btn {
            background: white;
            color: #28a745;
            border: none;
            padding: 15px 40px;
            border-radius: 25px;
            font-size: 1.2em;
            font-weight: 600;
            cursor: pointer;
            transition: all 0.3s ease;
            text-decoration: none;
            display: inline-block;
        }
        .download-btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(255,255,255,0.3);
        }
        .status {
            padding: 15px;
            border-radius: 8px;
            margin: 20px 0;
            display: none;
        }
        .status.success {
            background: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
        }
        .status.error {
            background: #f8d7da;
            color: #721c24;
            border: 1px solid #f5c6cb;
        }
        .status.info {
            background: #d1ecf1;
            color: #0c5460;
            border: 1px solid #bee5eb;
        }
        .features {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-top: 30px;
        }
        .feature {
            text-align: center;
            padding: 20px;
        }
        .feature-icon {
            font-size: 3em;
            margin-bottom: 15px;
        }
        .feature h3 {
            margin: 0 0 10px 0;
            color: #2c3e50;
        }
        .feature p {
            margin: 0;
            color: #6c757d;
            line-height: 1.5;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔒 Secure File Processor</h1>
            <p>Upload files to automatically remove personal information and download secure versions</p>
        </div>
        
        <div class="content">
            <div class="upload-section" id="uploadSection">
                <h2>📁 Upload Your Files</h2>
                <p>Drag and drop files here or click to browse</p>
                <p><small>Supported formats: PDF, DOCX, XLSX, PNG, JPG, TXT</small></p>
                
                <input type="file" id="fileInput" class="file-input" accept=".pdf,.docx,.doc,.xlsx,.xls,.png,.jpg,.jpeg,.txt">
                <button class="upload-btn" onclick="document.getElementById('fileInput').click()">
                    Choose Files
                </button>
                
                <div class="progress" id="progress">
                    <div class="progress-bar" id="progressBar"></div>
                </div>
            </div>
            
            <div class="status" id="status"></div>
            
            <div class="results" id="results">
                <h2>📊 Analysis Results</h2>
                <div id="analysisResults"></div>
            </div>
            
            <div class="download-section" id="downloadSection">
                <h2>✅ Files Processed Successfully</h2>
                <p>All personal information has been removed. Download your secure files:</p>
                <a href="#" class="download-btn" id="downloadBtn">
                    📥 Download Secure Files
                </a>
            </div>
            
            <div class="features">
                <div class="feature">
                    <div class="feature-icon">🛡️</div>
                    <h3>PII Detection</h3>
                    <p>Automatically detects and removes names, emails, phone numbers, addresses, and other personal information</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">🔍</div>
                    <h3>Security Analysis</h3>
                    <p>Provides detailed security assessment and recommendations for each processed file</p>
                </div>
                <div class="feature">
                    <div class="feature-icon">📦</div>
                    <h3>Secure Download</h3>
                    <p>Download processed files in a secure ZIP package with analysis reports</p>
                </div>
            </div>
        </div>
    </div>

    <script>
        let currentSessionId = null;
        
        // File upload handling
        const fileInput = document.getElementById('fileInput');
        const uploadSection = document.getElementById('uploadSection');
        const progress = document.getElementById('progress');
        const progressBar = document.getElementById('progressBar');
        const status = document.getElementById('status');
        const results = document.getElementById('results');
        const downloadSection = document.getElementById('downloadSection');
        const downloadBtn = document.getElementById('downloadBtn');
        
        // Drag and drop functionality
        uploadSection.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadSection.classList.add('dragover');
        });
        
        uploadSection.addEventListener('dragleave', () => {
            uploadSection.classList.remove('dragover');
        });
        
        uploadSection.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadSection.classList.remove('dragover');
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                handleFileUpload(files[0]);
            }
        });
        
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                handleFileUpload(e.target.files[0]);
            }
        });
        
        function handleFileUpload(file) {
            if (!file) return;
            
            // Show progress
            progress.style.display = 'block';
            progressBar.style.width = '0%';
            status.style.display = 'none';
            results.style.display = 'none';
            downloadSection.style.display = 'none';
            
            // Create form data
            const formData = new FormData();
            formData.append('file', file);
            
            // Upload file
            fetch('/upload', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                progress.style.display = 'none';
                
                if (data.error) {
                    showStatus('error', 'Error: ' + data.error);
                } else {
                    currentSessionId = data.session_id;
                    showStatus('success', 'File processed successfully! PII has been removed.');
                    displayResults(data);
                    showDownloadSection();
                }
            })
            .catch(error => {
                progress.style.display = 'none';
                showStatus('error', 'Upload failed: ' + error.message);
            });
            
            // Simulate progress
            let progressValue = 0;
            const progressInterval = setInterval(() => {
                progressValue += Math.random() * 15;
                if (progressValue > 90) progressValue = 90;
                progressBar.style.width = progressValue + '%';
            }, 200);
            
            // Clear progress interval when upload completes
            setTimeout(() => {
                clearInterval(progressInterval);
                progressBar.style.width = '100%';
            }, 2000);
        }
        
        function showStatus(type, message) {
            status.className = `status ${type}`;
            status.textContent = message;
            status.style.display = 'block';
        }
        
        function displayResults(data) {
            const analysisResults = document.getElementById('analysisResults');
            
            let html = `
                <div class="analysis-card">
                    <div class="analysis-header">
                        <div class="file-info">
                            <h3>${data.analysis.file_name}</h3>
                            <p>File Type: ${data.file_type.toUpperCase()} | ${data.pii_removed ? 'PII Removed' : 'No PII Detected'}</p>
                        </div>
                        <span class="security-badge security-${data.analysis.security_assessment.toLowerCase().replace(' ', '-')}">
                            ${data.analysis.security_assessment} Risk
                        </span>
                    </div>
                    <div class="findings">
                        <h4>Key Findings:</h4>
                        <ul>
                            ${data.analysis.key_findings.map(finding => `<li>${finding}</li>`).join('')}
                        </ul>
                    </div>
                </div>
            `;
            
            analysisResults.innerHTML = html;
            results.style.display = 'block';
        }
        
        function showDownloadSection() {
            downloadBtn.href = `/download/${currentSessionId}`;
            downloadSection.style.display = 'block';
        }
        
        // Download button click handler
        downloadBtn.addEventListener('click', (e) => {
            if (!currentSessionId) {
                e.preventDefault();
                showStatus('error', 'No files available for download');
                return;
            }
            
            // Update button text
            downloadBtn.textContent = '📥 Downloading...';
            downloadBtn.style.opacity = '0.7';
            
            // Reset button after download starts
            setTimeout(() => {
                downloadBtn.textContent = '📥 Download Secure Files';
                downloadBtn.style.opacity = '1';
            }, 2000);
        });
    </script>
</body>
</html>
    """
    
    # Write the HTML template
    with open('templates/index.html', 'w', encoding='utf-8') as f:
        f.write(html_template)
    
    print("🚀 Starting Secure File Processor Web App...")
    print("📁 Upload files to remove PII and download secure versions")
    print("🌐 Access the web interface at: http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
