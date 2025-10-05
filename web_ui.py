#!/usr/bin/env python3
"""
Web UI for File Cleansing System
Lightweight Flask-based web interface
"""

import os
import sys
import tempfile
import json
from pathlib import Path
from flask import Flask, request, render_template, jsonify, send_file, flash, redirect, url_for
from werkzeug.utils import secure_filename
import logging

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.pipeline import FileCleansingPipeline, CleansingConfig, create_pipeline
from src.audit_logger import create_audit_logger

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')

# Configuration
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
ALLOWED_EXTENSIONS = {'pdf', 'docx', 'txt', 'png', 'jpg', 'jpeg', 'xlsx', 'pptx'}

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Global pipeline instance
pipeline = None

def init_pipeline():
    """Initialize the processing pipeline"""
    global pipeline
    config = CleansingConfig(
        use_regex=True,
        use_context=True,
        use_ml=True,
        use_gemini=False,  # Disabled by default for web UI
        confidence_threshold=0.7,
        redaction_method='black_mask',
        enable_audit_logging=True
    )
    pipeline = create_pipeline(config)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main page"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_files():
    """Handle file upload and processing"""
    try:
        if 'files' not in request.files:
            return jsonify({'error': 'No files provided'}), 400
        
        files = request.files.getlist('files')
        if not files or all(file.filename == '' for file in files):
            return jsonify({'error': 'No files selected'}), 400
        
        # Get processing options
        confidence = float(request.form.get('confidence', 0.7))
        method = request.form.get('method', 'black_mask')
        use_gemini = request.form.get('use_gemini') == 'true'
        gemini_api_key = request.form.get('gemini_api_key', '')
        
        # Update pipeline configuration
        if pipeline:
            pipeline.update_config(
                confidence_threshold=confidence,
                redaction_method=method,
                use_gemini=use_gemini and bool(gemini_api_key),
                gemini_api_key=gemini_api_key if use_gemini else None
            )
        
        results = []
        
        for file in files:
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                
                # Save uploaded file
                upload_path = os.path.join(UPLOAD_FOLDER, filename)
                file.save(upload_path)
                
                # Generate output path
                name, ext = os.path.splitext(filename)
                output_filename = f"{name}_cleaned{ext}"
                output_path = os.path.join(OUTPUT_FOLDER, output_filename)
                
                # Process file
                result = pipeline.process_file(
                    upload_path,
                    output_path,
                    user_id=request.remote_addr,
                    ip_address=request.remote_addr,
                    user_agent=request.headers.get('User-Agent')
                )
                
                # Clean up uploaded file
                os.remove(upload_path)
                
                # Prepare result for JSON response
                result_data = {
                    'filename': filename,
                    'success': result.success,
                    'pii_detections': len(result.pii_detections or []),
                    'logo_detections': len(result.logo_detections or []),
                    'redaction_count': result.redaction_count,
                    'processing_time': result.processing_time,
                    'error_message': result.error_message,
                    'output_file': output_filename if result.success and result.processed_file else None,
                    'masked_text': result.masked_text[:500] + '...' if result.masked_text and len(result.masked_text) > 500 else result.masked_text
                }
                
                results.append(result_data)
        
        return jsonify({
            'success': True,
            'results': results,
            'total_files': len(results),
            'successful_files': sum(1 for r in results if r['success'])
        })
        
    except Exception as e:
        logger.error(f"Upload processing failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_file(filename):
    """Download processed file"""
    try:
        file_path = os.path.join(OUTPUT_FOLDER, filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        logger.error(f"Download failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/stats')
def get_stats():
    """Get processing statistics"""
    try:
        stats = pipeline.get_processing_stats()
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Stats retrieval failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/report')
def generate_report():
    """Generate compliance report"""
    try:
        report_type = request.args.get('type', 'general')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        report = pipeline.generate_compliance_report(report_type, start_date, end_date)
        return jsonify(report)
    except Exception as e:
        logger.error(f"Report generation failed: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'pipeline_initialized': pipeline is not None,
        'upload_folder': os.path.exists(UPLOAD_FOLDER),
        'output_folder': os.path.exists(OUTPUT_FOLDER)
    })

# Error handlers
@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large'}), 413

@app.errorhandler(400)
def bad_request(e):
    return jsonify({'error': 'Bad request'}), 400

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Initialize pipeline
    init_pipeline()
    
    # Create templates directory and basic template
    templates_dir = Path('templates')
    templates_dir.mkdir(exist_ok=True)
    
    # Create basic HTML template
    template_content = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>File Cleansing System</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 {
            color: #333;
            text-align: center;
            margin-bottom: 30px;
        }
        .upload-area {
            border: 2px dashed #ccc;
            border-radius: 10px;
            padding: 40px;
            text-align: center;
            margin-bottom: 30px;
            transition: border-color 0.3s;
        }
        .upload-area:hover {
            border-color: #007bff;
        }
        .upload-area.dragover {
            border-color: #007bff;
            background-color: #f8f9fa;
        }
        .form-group {
            margin-bottom: 20px;
        }
        label {
            display: block;
            margin-bottom: 5px;
            font-weight: bold;
        }
        input, select {
            width: 100%;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            font-size: 16px;
        }
        button {
            background-color: #007bff;
            color: white;
            padding: 12px 30px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            margin-right: 10px;
        }
        button:hover {
            background-color: #0056b3;
        }
        button:disabled {
            background-color: #6c757d;
            cursor: not-allowed;
        }
        .results {
            margin-top: 30px;
            padding: 20px;
            background-color: #f8f9fa;
            border-radius: 5px;
            display: none;
        }
        .result-item {
            padding: 15px;
            margin-bottom: 10px;
            background: white;
            border-radius: 5px;
            border-left: 4px solid #28a745;
        }
        .result-item.error {
            border-left-color: #dc3545;
        }
        .progress {
            width: 100%;
            height: 20px;
            background-color: #e9ecef;
            border-radius: 10px;
            overflow: hidden;
            margin: 20px 0;
            display: none;
        }
        .progress-bar {
            height: 100%;
            background-color: #007bff;
            width: 0%;
            transition: width 0.3s;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 30px;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 2px 5px rgba(0,0,0,0.1);
        }
        .stat-value {
            font-size: 2em;
            font-weight: bold;
            color: #007bff;
        }
        .stat-label {
            color: #666;
            margin-top: 5px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🛡️ File Cleansing System</h1>
        
        <form id="uploadForm" enctype="multipart/form-data">
            <div class="upload-area" id="uploadArea">
                <p>📁 Drag and drop files here or click to select</p>
                <input type="file" id="fileInput" name="files" multiple accept=".pdf,.docx,.txt,.png,.jpg,.jpeg,.xlsx,.pptx" style="display: none;">
                <button type="button" onclick="document.getElementById('fileInput').click()">Choose Files</button>
            </div>
            
            <div class="form-group">
                <label for="confidence">Detection Confidence:</label>
                <input type="range" id="confidence" name="confidence" min="0.1" max="1.0" step="0.1" value="0.7">
                <span id="confidenceValue">0.7</span>
            </div>
            
            <div class="form-group">
                <label for="method">Redaction Method:</label>
                <select id="method" name="method">
                    <option value="black_mask">Black Mask</option>
                    <option value="white_mask">White Mask</option>
                    <option value="blur">Blur</option>
                    <option value="inpaint">Inpaint</option>
                </select>
            </div>
            
            <div class="form-group">
                <label>
                    <input type="checkbox" id="useGemini" name="use_gemini"> Use Google Gemini AI (requires API key)
                </label>
            </div>
            
            <div class="form-group" id="apiKeyGroup" style="display: none;">
                <label for="apiKey">Gemini API Key:</label>
                <input type="password" id="apiKey" name="gemini_api_key" placeholder="Enter your Gemini API key">
            </div>
            
            <button type="submit" id="processBtn">🚀 Process Files</button>
            <button type="button" onclick="loadStats()">📊 View Stats</button>
        </form>
        
        <div class="progress" id="progress">
            <div class="progress-bar" id="progressBar"></div>
        </div>
        
        <div class="results" id="results"></div>
        
        <div class="stats-grid" id="statsGrid" style="display: none;"></div>
    </div>

    <script>
        // File input handling
        const fileInput = document.getElementById('fileInput');
        const uploadArea = document.getElementById('uploadArea');
        const confidenceSlider = document.getElementById('confidence');
        const confidenceValue = document.getElementById('confidenceValue');
        const useGeminiCheckbox = document.getElementById('useGemini');
        const apiKeyGroup = document.getElementById('apiKeyGroup');
        
        // Update confidence display
        confidenceSlider.addEventListener('input', function() {
            confidenceValue.textContent = this.value;
        });
        
        // Show/hide API key field
        useGeminiCheckbox.addEventListener('change', function() {
            apiKeyGroup.style.display = this.checked ? 'block' : 'none';
        });
        
        // Drag and drop handling
        uploadArea.addEventListener('dragover', function(e) {
            e.preventDefault();
            uploadArea.classList.add('dragover');
        });
        
        uploadArea.addEventListener('dragleave', function(e) {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
        });
        
        uploadArea.addEventListener('drop', function(e) {
            e.preventDefault();
            uploadArea.classList.remove('dragover');
            fileInput.files = e.dataTransfer.files;
            updateFileList();
        });
        
        fileInput.addEventListener('change', updateFileList);
        
        function updateFileList() {
            const files = fileInput.files;
            if (files.length > 0) {
                uploadArea.innerHTML = `<p>📁 ${files.length} file(s) selected</p>`;
            }
        }
        
        // Form submission
        document.getElementById('uploadForm').addEventListener('submit', function(e) {
            e.preventDefault();
            
            const formData = new FormData();
            const files = fileInput.files;
            
            if (files.length === 0) {
                alert('Please select files to process');
                return;
            }
            
            // Add files
            for (let file of files) {
                formData.append('files', file);
            }
            
            // Add form data
            formData.append('confidence', confidenceSlider.value);
            formData.append('method', document.getElementById('method').value);
            formData.append('use_gemini', useGeminiCheckbox.checked);
            formData.append('gemini_api_key', document.getElementById('apiKey').value);
            
            // Show progress
            document.getElementById('progress').style.display = 'block';
            document.getElementById('processBtn').disabled = true;
            
            // Process files
            fetch('/upload', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                document.getElementById('progress').style.display = 'none';
                document.getElementById('processBtn').disabled = false;
                
                if (data.success) {
                    displayResults(data);
                } else {
                    alert('Error: ' + data.error);
                }
            })
            .catch(error => {
                document.getElementById('progress').style.display = 'none';
                document.getElementById('processBtn').disabled = false;
                alert('Error: ' + error.message);
            });
        });
        
        function displayResults(data) {
            const resultsDiv = document.getElementById('results');
            resultsDiv.style.display = 'block';
            
            let html = `<h3>📊 Processing Results</h3>`;
            html += `<p>Processed ${data.successful_files}/${data.total_files} files successfully</p>`;
            
            data.results.forEach(result => {
                const statusClass = result.success ? '' : 'error';
                const statusIcon = result.success ? '✅' : '❌';
                
                html += `
                    <div class="result-item ${statusClass}">
                        <h4>${statusIcon} ${result.filename}</h4>
                        <p>PII Detections: ${result.pii_detections}</p>
                        <p>Logo Detections: ${result.logo_detections}</p>
                        <p>Redactions Applied: ${result.redaction_count}</p>
                        <p>Processing Time: ${result.processing_time.toFixed(2)}s</p>
                        ${result.output_file ? `<a href="/download/${result.output_file}" download>📥 Download Processed File</a>` : ''}
                        ${result.error_message ? `<p style="color: red;">Error: ${result.error_message}</p>` : ''}
                    </div>
                `;
            });
            
            resultsDiv.innerHTML = html;
        }
        
        function loadStats() {
            fetch('/stats')
            .then(response => response.json())
            .then(data => {
                const statsGrid = document.getElementById('statsGrid');
                statsGrid.style.display = 'grid';
                
                let html = '';
                
                if (data.detection_stats) {
                    const stats = data.detection_stats;
                    html += `
                        <div class="stat-card">
                            <div class="stat-value">${stats.total_detections || 0}</div>
                            <div class="stat-label">Total Detections</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-value">${stats.high_confidence || 0}</div>
                            <div class="stat-label">High Confidence</div>
                        </div>
                        <div class="stat-card">
                            <div class="stat-value">${stats.false_positives_filtered || 0}</div>
                            <div class="stat-label">False Positives Filtered</div>
                        </div>
                    `;
                }
                
                statsGrid.innerHTML = html;
            })
            .catch(error => {
                alert('Error loading stats: ' + error.message);
            });
        }
    </script>
</body>
</html>'''
    
    with open(templates_dir / 'index.html', 'w') as f:
        f.write(template_content)
    
    # Run Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)
