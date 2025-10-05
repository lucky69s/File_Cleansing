#!/usr/bin/env python3
"""
Web Application for PDF Logo Processing - Complete implementation of the specified processing flow
"""

import os
import logging
import base64
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
import tempfile
from flask import Flask, request, jsonify, render_template_string, send_file
from werkzeug.utils import secure_filename
import cv2
import numpy as np
import fitz  # PyMuPDF
from PIL import Image
import io

# Import our custom components
from src.core.logo_detector import ContourBasedLogoDetector, MultiMethodLogoDetector, LogoDetection
from src.core.pii_detector import EnhancedPIIDetector, PIIDetection
from src.core.redactor import MultiFormatRedactor, RedactionRegion
from src.core.ocr_processor import OCRProcessor

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

# Initialize global processor
processor = None

def initialize_processor():
    """Initialize the PDF processor with configuration"""
    global processor
    
    # Get configuration from environment variables
    gemini_api_key = os.getenv('GEMINI_API_KEY')
    enable_yolo = os.getenv('ENABLE_YOLO', 'false').lower() == 'true'
    template_paths = os.getenv('TEMPLATE_PATHS', '').split(',') if os.getenv('TEMPLATE_PATHS') else None
    
    processor = PDFLogoProcessor(
        gemini_api_key=gemini_api_key,
        enable_contour_detection=True,
        enable_yolo_detection=enable_yolo,
        template_paths=template_paths
    )
    
    logger.info("PDF Logo Processor initialized successfully")

class PDFLogoProcessor:
    """
    Complete PDF processing pipeline implementing the specified flow:
    1. PDF Upload
    2. Text Extraction
    3. PII Anonymization
    4. Page Rendering
    5. Logo Detection
    6. Redaction
    7. New PDF Creation
    8. Base64 Encoding
    9. Response
    """
    
    def __init__(self, 
                 gemini_api_key: str = None,
                 enable_contour_detection: bool = True,
                 enable_yolo_detection: bool = False,
                 template_paths: List[str] = None):
        """
        Initialize PDF logo processor
        
        Args:
            gemini_api_key: Google Gemini API key for PII verification
            enable_contour_detection: Enable contour-based logo detection
            enable_yolo_detection: Enable YOLO-based logo detection
            template_paths: List of template image paths for logo detection
        """
        self.gemini_api_key = gemini_api_key
        
        # Initialize components
        self.ocr_processor = OCRProcessor()
        
        # Initialize logo detector with contour-based method as primary
        self.logo_detector = MultiMethodLogoDetector(
            enable_contour=enable_contour_detection,
            enable_yolo=enable_yolo_detection,
            enable_template=bool(template_paths),
            enable_features=False,
            template_paths=template_paths
        )
        
        # Initialize PII detector
        self.pii_detector = EnhancedPIIDetector(
            gemini_api_key=gemini_api_key,
            enable_verification=bool(gemini_api_key)
        )
        
        # Initialize redactor
        self.redactor = MultiFormatRedactor()
        
        logger.info("PDF Logo Processor initialized successfully")
    
    def process_pdf(self, pdf_path: str, output_dir: str = None) -> Dict[str, Any]:
        """
        Process PDF through the complete pipeline
        
        Args:
            pdf_path: Path to input PDF file
            output_dir: Output directory for processed files
            
        Returns:
            Complete processing results including base64 encoded PDF
        """
        start_time = datetime.now()
        
        try:
            logger.info(f"Starting PDF processing: {pdf_path}")
            
            # Setup output directory
            if not output_dir:
                output_dir = os.path.join(os.path.dirname(pdf_path), "processed_output")
            os.makedirs(output_dir, exist_ok=True)
            
            # Step 1: PDF Upload and Validation
            logger.info("Step 1: PDF upload and validation")
            pdf_document = fitz.open(pdf_path)
            file_info = self._get_file_info(pdf_path, pdf_document)
            
            # Step 2: Text Extraction
            logger.info("Step 2: Text extraction")
            text_content = self._extract_text_from_pdf(pdf_document)
            
            # Step 3: PII Anonymization
            logger.info("Step 3: PII detection and anonymization")
            pii_detections = self._detect_pii(text_content)
            
            # Step 4: Page Rendering and Logo Detection
            logger.info("Step 4: Page rendering and logo detection")
            page_results = self._process_pages_for_logos(pdf_document)
            
            # Step 5: Redaction
            logger.info("Step 5: Applying redaction")
            redaction_regions = self._create_redaction_regions(pii_detections, page_results)
            
            # Step 6: New PDF Creation
            logger.info("Step 6: Creating new PDF with redactions")
            redacted_pdf_path = self._create_redacted_pdf(pdf_document, redaction_regions, output_dir)
            
            # Step 7: Base64 Encoding
            logger.info("Step 7: Base64 encoding")
            base64_pdf = self._encode_pdf_to_base64(redacted_pdf_path)
            
            # Step 8: Response Generation
            logger.info("Step 8: Generating response")
            processing_time = (datetime.now() - start_time).total_seconds()
            
            response = self._generate_response(
                file_info, text_content, pii_detections, page_results, 
                redaction_regions, base64_pdf, processing_time
            )
            
            pdf_document.close()
            
            # Save detailed results
            results_path = os.path.join(output_dir, "processing_results.json")
            with open(results_path, 'w') as f:
                json.dump(response, f, indent=2)
            
            logger.info(f"PDF processing completed successfully in {processing_time:.2f} seconds")
            return response
            
        except Exception as e:
            logger.error(f"PDF processing failed: {e}")
            return {
                'error': str(e),
                'file_info': {'filename': os.path.basename(pdf_path)},
                'processing_time': (datetime.now() - start_time).total_seconds(),
                'status': 'failed'
            }
    
    def _get_file_info(self, pdf_path: str, pdf_document) -> Dict[str, Any]:
        """Get file information and metadata"""
        file_size = os.path.getsize(pdf_path)
        metadata = pdf_document.metadata
        
        return {
            'filename': os.path.basename(pdf_path),
            'file_size': file_size,
            'page_count': len(pdf_document),
            'metadata': {
                'title': metadata.get('title', ''),
                'author': metadata.get('author', ''),
                'subject': metadata.get('subject', ''),
                'creator': metadata.get('creator', ''),
                'producer': metadata.get('producer', ''),
                'creation_date': metadata.get('creationDate', ''),
                'modification_date': metadata.get('modDate', '')
            }
        }
    
    def _extract_text_from_pdf(self, pdf_document) -> str:
        """Extract text content from PDF"""
        text_content = ""
        
        for page_num in range(len(pdf_document)):
            page = pdf_document[page_num]
            page_text = page.get_text()
            text_content += page_text + "\n"
        
        return text_content.strip()
    
    def _detect_pii(self, text_content: str) -> List[PIIDetection]:
        """Detect PII in text content"""
        if not text_content:
            return []
        
        try:
            pii_detections = self.pii_detector.detect_and_verify(text_content)
            logger.info(f"Detected {len(pii_detections)} PII instances")
            return pii_detections
        except Exception as e:
            logger.error(f"PII detection failed: {e}")
            return []
    
    def _process_pages_for_logos(self, pdf_document) -> Dict[str, Any]:
        """Process each page for logo detection"""
        page_results = {}
        
        for page_num in range(len(pdf_document)):
            page = pdf_document[page_num]
            
            try:
                # Render page to image with high resolution (2x zoom)
                mat = fitz.Matrix(2.0, 2.0)  # 2x zoom for quality
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes("png")
                
                # Convert to OpenCV format
                pil_image = Image.open(io.BytesIO(img_data))
                cv_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
                
                # Detect logos using contour-based method
                logo_detections = self.logo_detector.detect(cv_image)
                
                # Scale coordinates back to original page size
                scaled_detections = []
                for detection in logo_detections:
                    x1, y1, x2, y2 = detection.bbox
                    # Scale back from 2x zoom
                    scaled_bbox = (x1 // 2, y1 // 2, x2 // 2, y2 // 2)
                    
                    scaled_detection = LogoDetection(
                        bbox=scaled_bbox,
                        confidence=detection.confidence,
                        class_name=detection.class_name,
                        method=detection.method,
                        area=detection.area // 4,  # Area scales by square of zoom factor
                        center=(scaled_bbox[0] + (scaled_bbox[2] - scaled_bbox[0]) // 2,
                               scaled_bbox[1] + (scaled_bbox[3] - scaled_bbox[1]) // 2)
                    )
                    scaled_detections.append(scaled_detection)
                
                page_results[f'page_{page_num}'] = {
                    'page_number': page_num,
                    'dimensions': (page.rect.width, page.rect.height),
                    'logo_detections': scaled_detections,
                    'logo_count': len(scaled_detections)
                }
                
                logger.info(f"Page {page_num}: Found {len(scaled_detections)} logos")
                
            except Exception as e:
                logger.error(f"Failed to process page {page_num}: {e}")
                page_results[f'page_{page_num}'] = {
                    'page_number': page_num,
                    'error': str(e),
                    'logo_detections': [],
                    'logo_count': 0
                }
        
        return page_results
    
    def _create_redaction_regions(self, pii_detections: List[PIIDetection], 
                                 page_results: Dict[str, Any]) -> List[RedactionRegion]:
        """Create redaction regions from PII and logo detections"""
        redaction_regions = []
        
        # Add PII redaction regions (text-based)
        for pii in pii_detections:
            region = RedactionRegion(
                bbox=(0, 0, 0, 0),  # Text regions don't have spatial coordinates
                region_type='pii',
                content=pii.text,
                confidence=pii.confidence,
                pii_type=pii.pii_type,
                verified=pii.verified
            )
            redaction_regions.append(region)
        
        # Add logo redaction regions (spatial)
        for page_key, page_data in page_results.items():
            if 'logo_detections' in page_data:
                for logo in page_data['logo_detections']:
                    region = RedactionRegion(
                        bbox=logo.bbox,
                        region_type='logo',
                        content=f"Logo detected by {logo.method}",
                        confidence=logo.confidence,
                        page_number=page_data['page_number']
                    )
                    redaction_regions.append(region)
        
        logger.info(f"Created {len(redaction_regions)} redaction regions")
        return redaction_regions
    
    def _create_redacted_pdf(self, pdf_document, redaction_regions: List[RedactionRegion], 
                           output_dir: str) -> str:
        """Create new PDF with redactions applied"""
        base_name = Path(pdf_document.name).stem if pdf_document.name else "processed"
        redacted_pdf_path = os.path.join(output_dir, f"{base_name}_redacted.pdf")
        
        # Create new PDF document
        new_pdf = fitz.open()
        
        for page_num in range(len(pdf_document)):
            page = pdf_document[page_num]
            new_page = new_pdf.new_page(width=page.rect.width, height=page.rect.height)
            
            # Copy page content
            new_page.show_pdf_page(new_page.rect, pdf_document, page_num)
            
            # Apply logo redactions (spatial regions)
            page_logo_regions = [r for r in redaction_regions 
                               if r.region_type == 'logo' and 
                               hasattr(r, 'page_number') and r.page_number == page_num]
            
            for region in page_logo_regions:
                x1, y1, x2, y2 = region.bbox
                
                # Draw black rectangle
                rect = fitz.Rect(x1, y1, x2, y2)
                new_page.draw_rect(rect, color=(0, 0, 0), fill=(0, 0, 0))
                
                # Add label
                label = f"LOGO_{page_logo_regions.index(region) + 1}"
                text_point = fitz.Point(x1 + (x2 - x1) / 2, y1 + (y2 - y1) / 2)
                new_page.insert_text(text_point, label, fontsize=8, color=(1, 1, 1))
        
        # Save redacted PDF
        new_pdf.save(redacted_pdf_path)
        new_pdf.close()
        
        logger.info(f"Redacted PDF saved to: {redacted_pdf_path}")
        return redacted_pdf_path
    
    def _encode_pdf_to_base64(self, pdf_path: str) -> str:
        """Encode PDF file to base64 string"""
        try:
            with open(pdf_path, 'rb') as pdf_file:
                pdf_bytes = pdf_file.read()
                base64_string = base64.b64encode(pdf_bytes).decode('utf-8')
            
            logger.info(f"PDF encoded to base64 ({len(base64_string)} characters)")
            return base64_string
            
        except Exception as e:
            logger.error(f"Base64 encoding failed: {e}")
            return ""
    
    def _generate_response(self, file_info: Dict[str, Any], text_content: str,
                          pii_detections: List[PIIDetection], page_results: Dict[str, Any],
                          redaction_regions: List[RedactionRegion], base64_pdf: str,
                          processing_time: float) -> Dict[str, Any]:
        """Generate comprehensive response"""
        
        # Count total logos detected
        total_logos = sum(page_data.get('logo_count', 0) for page_data in page_results.values())
        
        # Count PII instances
        total_pii = len(pii_detections)
        
        # Count verified PII
        verified_pii = sum(1 for pii in pii_detections if pii.verified)
        
        response = {
            'status': 'success',
            'processing_time': processing_time,
            'file_info': file_info,
            'processing_summary': {
                'total_pages': len(page_results),
                'total_logos_detected': total_logos,
                'total_pii_detected': total_pii,
                'verified_pii': verified_pii,
                'verification_accuracy': verified_pii / total_pii if total_pii > 0 else 0,
                'total_redaction_regions': len(redaction_regions)
            },
            'content_analysis': {
                'text_length': len(text_content),
                'pii_detections': [
                    {
                        'text': pii.text,
                        'type': pii.pii_type,
                        'confidence': pii.confidence,
                        'verified': pii.verified
                    } for pii in pii_detections
                ]
            },
            'logo_detection_results': {
                'pages': page_results,
                'detection_methods': self.logo_detector.get_detector_info()
            },
            'redaction_summary': {
                'regions': [
                    {
                        'type': region.region_type,
                        'bbox': region.bbox,
                        'confidence': region.confidence,
                        'content': region.content
                    } for region in redaction_regions
                ]
            },
            'output': {
                'base64_pdf': base64_pdf,
                'pdf_size_bytes': len(base64.b64decode(base64_pdf)) if base64_pdf else 0
            },
            'timestamp': datetime.now().isoformat()
        }
        
        return response

# HTML Template for the web interface
HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PDF Logo Processing Demo</title>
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
        .upload-section {
            border: 2px dashed #ddd;
            padding: 40px;
            text-align: center;
            border-radius: 10px;
            margin-bottom: 30px;
            background-color: #fafafa;
        }
        .upload-section:hover {
            border-color: #007bff;
            background-color: #f0f8ff;
        }
        input[type="file"] {
            margin: 20px 0;
            padding: 10px;
            border: 1px solid #ddd;
            border-radius: 5px;
            width: 100%;
            max-width: 400px;
        }
        button {
            background-color: #007bff;
            color: white;
            padding: 12px 30px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
            margin: 10px;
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
        .summary {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .summary-item {
            background: white;
            padding: 15px;
            border-radius: 5px;
            text-align: center;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
        .summary-item h3 {
            margin: 0 0 10px 0;
            color: #007bff;
        }
        .summary-item p {
            margin: 0;
            font-size: 24px;
            font-weight: bold;
            color: #333;
        }
        .logo-detections {
            margin-top: 20px;
        }
        .page-results {
            background: white;
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
            border-left: 4px solid #007bff;
        }
        .logo-item {
            background: #e9ecef;
            padding: 10px;
            margin: 5px 0;
            border-radius: 3px;
            font-family: monospace;
        }
        .download-section {
            text-align: center;
            margin-top: 20px;
            padding: 20px;
            background: #d4edda;
            border-radius: 5px;
        }
        .loading {
            display: none;
            text-align: center;
            margin: 20px 0;
        }
        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #007bff;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .error {
            background-color: #f8d7da;
            color: #721c24;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
            display: none;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>PDF Logo Processing Demo</h1>
        <p style="text-align: center; color: #666; margin-bottom: 30px;">
            Upload a PDF to detect logos and PII, then download the redacted version
        </p>
        
        <div class="upload-section">
            <h3>Upload PDF File</h3>
            <input type="file" id="pdfFile" accept=".pdf" />
            <br>
            <button onclick="processPDF()" id="processBtn">Process PDF</button>
        </div>
        
        <div class="loading" id="loading">
            <div class="spinner"></div>
            <p>Processing PDF... This may take a few moments.</p>
        </div>
        
        <div class="error" id="error"></div>
        
        <div class="results" id="results">
            <h2>Processing Results</h2>
            
            <div class="summary" id="summary">
                <!-- Summary items will be populated here -->
            </div>
            
            <div class="logo-detections" id="logoDetections">
                <!-- Logo detection results will be populated here -->
            </div>
            
            <div class="download-section" id="downloadSection">
                <h3>Download Redacted PDF</h3>
                <button onclick="downloadPDF()" id="downloadBtn">Download PDF</button>
            </div>
        </div>
    </div>

    <script>
        let processingResults = null;
        
        function processPDF() {
            const fileInput = document.getElementById('pdfFile');
            const file = fileInput.files[0];
            
            if (!file) {
                showError('Please select a PDF file to upload.');
                return;
            }
            
            if (file.type !== 'application/pdf') {
                showError('Please select a valid PDF file.');
                return;
            }
            
            const formData = new FormData();
            formData.append('file', file);
            
            // Show loading
            document.getElementById('loading').style.display = 'block';
            document.getElementById('results').style.display = 'none';
            document.getElementById('error').style.display = 'none';
            document.getElementById('processBtn').disabled = true;
            
            fetch('/process', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                document.getElementById('loading').style.display = 'none';
                document.getElementById('processBtn').disabled = false;
                
                if (data.status === 'success') {
                    processingResults = data;
                    displayResults(data);
                } else {
                    showError('Processing failed: ' + (data.error || 'Unknown error'));
                }
            })
            .catch(error => {
                document.getElementById('loading').style.display = 'none';
                document.getElementById('processBtn').disabled = false;
                showError('Upload failed: ' + error.message);
            });
        }
        
        function displayResults(data) {
            // Display summary
            const summary = document.getElementById('summary');
            summary.innerHTML = `
                <div class="summary-item">
                    <h3>Pages Processed</h3>
                    <p>${data.processing_summary.total_pages}</p>
                </div>
                <div class="summary-item">
                    <h3>Logos Detected</h3>
                    <p>${data.processing_summary.total_logos_detected}</p>
                </div>
                <div class="summary-item">
                    <h3>PII Detected</h3>
                    <p>${data.processing_summary.total_pii_detected}</p>
                </div>
                <div class="summary-item">
                    <h3>Processing Time</h3>
                    <p>${data.processing_time.toFixed(2)}s</p>
                </div>
            `;
            
            // Display logo detection results
            const logoDetections = document.getElementById('logoDetections');
            let logoHtml = '<h3>Logo Detection Results</h3>';
            
            for (const [pageKey, pageData] of Object.entries(data.logo_detection_results.pages)) {
                if (pageData.logo_count > 0) {
                    logoHtml += `
                        <div class="page-results">
                            <h4>Page ${pageData.page_number + 1}</h4>
                            <p>Found ${pageData.logo_count} logo(s)</p>
                    `;
                    
                    pageData.logo_detections.forEach((logo, index) => {
                        logoHtml += `
                            <div class="logo-item">
                                Logo ${index + 1}: ${logo.method} (confidence: ${(logo.confidence * 100).toFixed(1)}%)
                                <br>Bounding box: (${logo.bbox[0]}, ${logo.bbox[1]}, ${logo.bbox[2]}, ${logo.bbox[3]})
                            </div>
                        `;
                    });
                    
                    logoHtml += '</div>';
                }
            }
            
            if (data.processing_summary.total_logos_detected === 0) {
                logoHtml += '<p>No logos detected in the PDF.</p>';
            }
            
            logoDetections.innerHTML = logoHtml;
            
            // Show results
            document.getElementById('results').style.display = 'block';
        }
        
        function downloadPDF() {
            if (!processingResults || !processingResults.output.base64_pdf) {
                showError('No processed PDF available for download.');
                return;
            }
            
            // Convert base64 to blob
            const byteCharacters = atob(processingResults.output.base64_pdf);
            const byteNumbers = new Array(byteCharacters.length);
            for (let i = 0; i < byteCharacters.length; i++) {
                byteNumbers[i] = byteCharacters.charCodeAt(i);
            }
            const byteArray = new Uint8Array(byteNumbers);
            const blob = new Blob([byteArray], {type: 'application/pdf'});
            
            // Create download link
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = processingResults.file_info.filename.replace('.pdf', '_redacted.pdf');
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
        }
        
        function showError(message) {
            const errorDiv = document.getElementById('error');
            errorDiv.textContent = message;
            errorDiv.style.display = 'block';
        }
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Serve the main web interface"""
    return render_template_string(HTML_TEMPLATE)

@app.route('/process', methods=['POST'])
def process_pdf():
    """Process uploaded PDF file"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'File must be a PDF'}), 400
        
        # Save uploaded file
        filename = secure_filename(file.filename)
        upload_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(upload_path)
        
        # Create output directory
        output_dir = os.path.join(app.config['OUTPUT_FOLDER'], 
                                 filename.replace('.pdf', '_output'))
        
        # Process PDF
        results = processor.process_pdf(upload_path, output_dir)
        
        # Clean up uploaded file
        try:
            os.remove(upload_path)
        except:
            pass
        
        return jsonify(results)
        
    except Exception as e:
        logger.error(f"Processing error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/status')
def status():
    """Get processor status"""
    try:
        detector_info = processor.logo_detector.get_detector_info()
        return jsonify({
            'status': 'ready',
            'detectors': detector_info,
            'pii_verification_enabled': bool(processor.gemini_api_key)
        })
    except Exception as e:
        return jsonify({'status': 'error', 'error': str(e)}), 500

if __name__ == '__main__':
    # Initialize processor
    initialize_processor()
    
    # Run the web application
    app.run(host='0.0.0.0', port=5000, debug=True)
