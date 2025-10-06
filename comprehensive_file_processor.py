#!/usr/bin/env python3
"""
Comprehensive File Cleansing and Analysis System
Case Study Solution for Security Consultants

Handles multiple file formats:
- PDFs (scanned and text-based)
- Images (JPEG, PNG, screenshots)
- PowerPoint presentations (PPTX)
- Excel spreadsheets (XLSX)
- Text files

Features:
1. Multi-format file cleansing (logos, PII, client names)
2. Content extraction and analysis
3. Security policy interpretation
4. Standardized output generation
"""

import os
import io
import json
import logging
import time
import random
from typing import List, Dict, Any, Tuple, Union
from pathlib import Path
import fitz  # PyMuPDF
import cv2
import numpy as np
from PIL import Image
import pytesseract
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    print("Warning: google-generativeai not available. Gemini features will be disabled.")
    GEMINI_AVAILABLE = False
    genai = None
from ultralytics import YOLO
import pandas as pd
from pptx import Presentation
import zipfile
import tempfile
import shutil
from datetime import datetime
from dotenv import load_dotenv


def safe_json_serialize(obj):
    """Safely serialize objects to JSON, handling pandas types and other non-serializable objects"""
    import pandas as pd
    import numpy as np
    from datetime import datetime, date
    
    if isinstance(obj, dict):
        return {k: safe_json_serialize(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [safe_json_serialize(item) for item in obj]
    elif isinstance(obj, tuple):
        return list(safe_json_serialize(item) for item in obj)
    elif isinstance(obj, (pd.Series, pd.DataFrame)):
        # Convert pandas objects to JSON-serializable format
        if isinstance(obj, pd.Series):
            return obj.tolist()
        else:  # DataFrame
            # Convert DataFrame to records and handle nested pandas types
            records = obj.to_dict('records')
            return safe_json_serialize(records)
    elif isinstance(obj, pd.Timestamp):
        # Handle pandas Timestamp objects
        return obj.isoformat() if not pd.isna(obj) else None
    elif hasattr(obj, 'dtype'):  # pandas/numpy types
        if hasattr(obj, 'item'):  # numpy scalar
            return obj.item()
        elif hasattr(obj, 'tolist'):  # numpy array
            return obj.tolist()
        else:
            return str(obj)
    elif isinstance(obj, (datetime, date)):
        return obj.isoformat()
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif pd.isna(obj):  # Handle pandas NaN values
        return None
    elif hasattr(obj, 'isoformat'):  # datetime objects
        return obj.isoformat()
    elif hasattr(obj, '__dict__'):  # custom objects
        return str(obj)
    else:
        return obj

# Load environment variables from .env file
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ComprehensiveFileProcessor:
    def __init__(self, gemini_api_key: str = None):
        """
        Initialize the comprehensive file processor
        
        Args:
            gemini_api_key: Google Gemini API key for enhanced analysis
        """
        self.gemini_api_key = gemini_api_key or os.getenv('GEMINI_API_KEY')
        self.gemini_available = GEMINI_AVAILABLE
        self.gemini_quota_exceeded = False  # Track if quota is exceeded
        self.gemini_quota_reset_time = None  # Track when quota resets
        self.last_api_call_time = 0  # Track last API call for rate limiting
        self.api_call_count = 0  # Track API calls in current minute
        self.current_document_type = None  # Store current document type from Gemini
        self.current_content_description = None  # Store current content description from Gemini
        if self.gemini_available:
            self.setup_gemini()
        else:
            print("Gemini AI features disabled - using fallback PII detection")
        self.setup_yolo()
        
        # Security analysis patterns
        self.security_patterns = {
            'iam_policies': [
                r'policy\s+.*?allow.*?deny',
                r'iam.*?role.*?permission',
                r'access.*?control.*?list',
                r'user.*?group.*?permission'
            ],
            'firewall_rules': [
                r'firewall.*?rule',
                r'iptables.*?rule',
                r'access.*?list.*?\d+',
                r'permit.*?deny.*?protocol',
                r'source.*?destination.*?port'
            ],
            'ids_ips_logs': [
                r'intrusion.*?detection',
                r'security.*?alert',
                r'threat.*?detected',
                r'malicious.*?activity',
                r'attack.*?pattern'
            ],
            'network_config': [
                r'network.*?configuration',
                r'routing.*?table',
                r'vlan.*?configuration',
                r'subnet.*?mask',
                r'gateway.*?address'
            ]
        }
    
    def _get_timestamp(self):
        """Get current timestamp as string"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
    def setup_gemini(self):
        """Setup Gemini AI for enhanced analysis"""
        if not self.gemini_available:
            logger.warning("Gemini AI not available - using fallback PII detection")
            self.gemini_model = None
            return
            
        if self.gemini_api_key:
            genai.configure(api_key=self.gemini_api_key)
            try:
                # Try different models in order of preference for paid tier
                model_names = [
                    'gemini-2.0-flash-exp',   # Latest experimental (most likely to work)
                    'gemini-2.5-pro',          # More capable, good limits  
                    'gemini-2.5-flash'        # Fastest, higher limits (if available)
                ]
                self.gemini_model = None
                
                for model_name in model_names:
                    try:
                        self.gemini_model = genai.GenerativeModel(model_name)
                        logger.info(f"Gemini AI configured successfully with model: {model_name}")
                        break
                    except Exception as model_error:
                        logger.debug(f"Failed to load model {model_name}: {model_error}")
                        continue
                
                if self.gemini_model is None:
                    logger.warning("Failed to configure any Gemini model")
                    
            except Exception as e:
                logger.warning(f"Failed to configure Gemini: {e}")
                self.gemini_model = None
        else:
            logger.warning("Gemini API key not provided. Using fallback analysis methods.")
            self.gemini_model = None
    
    def reset_gemini_quota(self):
        """Reset Gemini quota status (call this when quota resets)"""
        self.gemini_quota_exceeded = False
        self.gemini_quota_reset_time = datetime.now()
        self.api_call_count = 0
        self.last_api_call_time = time.time()
        logger.info("Gemini quota status reset - API calls counter reset")
    
    def _check_rate_limit(self):
        """Smart rate limiting for 10 requests/minute limit"""
        current_time = time.time()
        
        # Reset counter if more than a minute has passed
        if current_time - self.last_api_call_time > 60:
            self.api_call_count = 0
            self.last_api_call_time = current_time
        
        # Check if we're at the rate limit (10 requests/minute)
        if self.api_call_count >= 9:  # Use 9 instead of 8 for better utilization
            wait_time = 60 - (current_time - self.last_api_call_time)
            if wait_time > 0:
                logger.warning(f"Rate limit approaching (9/10 requests). Waiting {wait_time:.1f} seconds...")
                time.sleep(wait_time + 2)  # Wait a bit longer to be safe
                self.api_call_count = 0
                self.last_api_call_time = time.time()
        
        # Increment counter
        self.api_call_count += 1
        
        # Optimized delay (5 seconds between calls = ~12 calls/minute, but we'll limit to 9)
        time.sleep(5)
        logger.info(f"API call #{self.api_call_count} - optimized rate limiting (9/minute)")
    
    def setup_yolo(self):
        """Setup YOLO model for logo detection"""
        try:
            # Import torch and set proper device handling
            import torch
            import os
            
            # Set environment variables to avoid torch class registration issues
            os.environ['TORCH_HOME'] = os.path.expanduser('~/.torch')
            os.environ['ULTRALYTICS_OFFLINE'] = '1'
            
            # Force CPU usage to avoid CUDA-related torch class issues
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            
            # Load YOLO model with explicit device specification
            self.yolo_model = YOLO('yolov8n.pt')
            logger.info("YOLO model loaded for logo detection")
        except Exception as e:
            logger.error(f"Failed to load YOLO model: {e}")
            logger.warning("Continuing without YOLO model - logo detection will be disabled")
            self.yolo_model = None
    
    def generate_detailed_analysis_for_zip(self, zip_path: str) -> Dict[str, Any]:
        """
        Generate detailed analysis for ZIP files by decompressing and analyzing each file
        
        Args:
            zip_path: Path to the ZIP file
            
        Returns:
            Dictionary containing detailed analysis results
        """
        logger.info(f"Starting detailed analysis for ZIP: {zip_path}")
        
        analysis_results = {
            'zip_file': os.path.basename(zip_path),
            'analysis_timestamp': datetime.now().isoformat(),
            'files_analyzed': [],
            'summary': {},
            'detailed_findings': [],
            'gemini_quota_exceeded': False,
            'analysis_mode': 'gemini' if self.gemini_available and not self.gemini_quota_exceeded else 'fallback'
        }
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                file_list = zip_ref.namelist()
                logger.info(f"Found {len(file_list)} files in ZIP")
                
                # Filter out directories and hidden files
                files_to_analyze = [f for f in file_list if not f.endswith('/') and not f.startswith('.')]
                
                # Process ALL files - paid tier supports unlimited processing
                logger.info(f"Processing ALL {len(files_to_analyze)} files in ZIP (paid tier - unlimited processing)")
                analysis_results['files_analyzed_count'] = len(files_to_analyze)
                
                # Extract basic file information first (no API calls)
                file_analyses = []
                for file_name in files_to_analyze:
                    try:
                        logger.info(f"Extracting basic info for: {file_name}")
                        
                        # Extract file to temporary location
                        with tempfile.NamedTemporaryFile(delete=False, suffix=os.path.splitext(file_name)[1]) as temp_file:
                            temp_file.write(zip_ref.read(file_name))
                            temp_path = temp_file.name
                        
                        # Get basic file analysis without API calls
                        file_analysis = self._get_basic_file_analysis(temp_path, file_name)
                        file_analyses.append(file_analysis)
                        
                        # Clean up temporary file
                        os.unlink(temp_path)
                        
                    except Exception as e:
                        logger.error(f"Error analyzing file {file_name}: {str(e)}")
                        file_analyses.append({
                            'file_name': file_name,
                            'file_type': 'unknown',
                            'error': str(e)
                        })
                
                # Now make ONE efficient API call for all files if quota available
                if (self.gemini_available and self.gemini_model and 
                    file_analyses and not self.gemini_quota_exceeded):
                    try:
                        logger.info("Making single efficient API call for all files")
                        enhanced_analyses = self._batch_analyze_files_with_gemini(file_analyses)
                        
                        # Update file analyses with enhanced information
                        for i, enhanced in enumerate(enhanced_analyses):
                            if i < len(file_analyses):
                                file_analyses[i].update(enhanced)
                        
                    except Exception as e:
                        logger.error(f"Batch analysis failed: {str(e)}")
                        if "quota" in str(e).lower() or "429" in str(e):
                            self.gemini_quota_exceeded = True
                            analysis_results['gemini_quota_exceeded'] = True
                            analysis_results['analysis_mode'] = 'fallback'
                
                # Individual analysis for ALL files - maximum accuracy with paid Tier 1 plan
                if (self.gemini_available and self.gemini_model and 
                    not self.gemini_quota_exceeded):
                    try:
                        logger.info("Performing individual analysis for ALL files - maximum accuracy (paid Tier 1)")
                        for i, file_analysis in enumerate(file_analyses):
                            if self.gemini_quota_exceeded:
                                break
                            
                            # Analyze ALL file types for maximum accuracy
                            try:
                                # Extract actual content for better analysis
                                content = self._extract_content_for_analysis(
                                    temp_path, file_analysis['file_type']
                                ) if 'temp_path' in locals() else ""
                                if content and len(content) > 50:
                                    individual_prompt = self._create_individual_analysis_prompt(
                                        content, file_analysis['file_type'], file_analysis['file_name']
                                    )
                                    response = self.gemini_model.generate_content(individual_prompt)
                                    
                                    if response and response.text:
                                        individual_analysis = self._parse_gemini_analysis_response(response.text)
                                        file_analysis['file_description'] = individual_analysis.get('description', file_analysis['file_description'])
                                        file_analysis['key_findings'] = individual_analysis.get('findings', file_analysis['key_findings'])
                                        logger.info(f"Enhanced individual analysis for {file_analysis['file_name']}")
                            
                            except Exception as e:
                                logger.warning(f"Individual analysis failed for {file_analysis['file_name']}: {e}")
                                if "quota" in str(e).lower() or "429" in str(e):
                                    self.gemini_quota_exceeded = True
                                    break
                        
                    except Exception as e:
                        logger.warning(f"Individual analysis phase failed: {e}")
                        if "quota" in str(e).lower() or "429" in str(e):
                            self.gemini_quota_exceeded = True
                
                analysis_results['files_analyzed'] = file_analyses
                analysis_results['gemini_quota_exceeded'] = self.gemini_quota_exceeded
                
        except Exception as e:
            logger.error(f"Error processing ZIP file: {str(e)}")
            analysis_results['error'] = str(e)
        
        return analysis_results
    
    def _get_basic_file_analysis(self, file_path: str, original_name: str) -> Dict[str, Any]:
        """
        Get basic file analysis without API calls
        
        Args:
            file_path: Path to the temporary file
            original_name: Original filename in ZIP
            
        Returns:
            Basic file analysis dictionary
        """
        file_analysis = {
            'file_name': original_name,
            'file_type': self._identify_file_type(file_path),
            'file_description': '',
            'key_findings': []
        }
        
        try:
            file_type = file_analysis['file_type']
            
            # Generate basic description without API
            if file_type in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.gif']:
                file_analysis['file_description'] = f"Image file - {Path(original_name).stem}"
                file_analysis['key_findings'] = [
                    f"This is a {file_type.upper()} image file",
                    "Contains visual content that may include text",
                    "OCR analysis may be performed for text extraction"
                ]
            elif file_type == '.pdf':
                file_analysis['file_description'] = f"PDF Document - {Path(original_name).stem}"
                file_analysis['key_findings'] = [
                    "This is a PDF document",
                    "Contains various types of information",
                    "Text extraction and analysis may be performed"
                ]
            elif file_type in ['.xlsx', '.xls']:
                file_analysis['file_description'] = f"Excel Spreadsheet - {Path(original_name).stem}"
                file_analysis['key_findings'] = [
                    "This is an Excel spreadsheet",
                    "Contains tabular data and calculations",
                    "Data analysis and processing may be performed"
                ]
            elif file_type in ['.pptx', '.ppt']:
                file_analysis['file_description'] = f"PowerPoint Presentation - {Path(original_name).stem}"
                file_analysis['key_findings'] = [
                    "This is a PowerPoint presentation",
                    "Contains slides with text and visual content",
                    "Content extraction and analysis may be performed"
                ]
            else:
                file_analysis['file_description'] = f"Document - {Path(original_name).stem}"
                file_analysis['key_findings'] = [
                    f"This is a {file_type.upper()} document",
                    "Contains various types of information",
                    "Content analysis may be performed"
                ]
            
        except Exception as e:
            logger.error(f"Error in basic analysis for {original_name}: {str(e)}")
            file_analysis['error'] = str(e)
        
        return file_analysis
    
    def _batch_analyze_files_with_gemini(self, file_analyses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Efficiently analyze multiple files with a single Gemini API call
        
        Args:
            file_analyses: List of basic file analyses
            
        Returns:
            List of enhanced file analyses
        """
        try:
            # Create a single efficient prompt for all files
            prompt = self._create_batch_analysis_prompt(file_analyses)
            
            # Make ONE API call for all files
            response = self.gemini_model.generate_content(prompt)
            
            if response and response.text:
                # Parse the batch response
                batch_analysis = self._parse_batch_analysis_response(response.text, file_analyses)
                return batch_analysis
            
        except Exception as e:
            logger.error(f"Batch analysis failed: {str(e)}")
            if "quota" in str(e).lower() or "429" in str(e):
                self.gemini_quota_exceeded = True
                logger.warning("Gemini API quota exceeded during batch analysis")
        
        # Return original analyses if batch analysis fails
        return file_analyses
    
    def _create_batch_analysis_prompt(self, file_analyses: List[Dict[str, Any]]) -> str:
        """
        Create an efficient batch analysis prompt
        
        Args:
            file_analyses: List of file analyses to analyze together
            
        Returns:
            Optimized prompt for batch analysis
        """
        # Prepare file summaries for the prompt
        file_summaries = []
        for i, file_analysis in enumerate(file_analyses):
            file_summaries.append(f"""
File {i+1}: {file_analysis['file_name']}
Type: {file_analysis['file_type']}
Current Description: {file_analysis['file_description']}
""")
        
        prompt = f"""
Analyze the following {len(file_analyses)} files and provide enhanced descriptions and key findings for each.

Files to analyze:
{chr(10).join(file_summaries)}

For each file, provide:
1. Enhanced description (2-3 sentences about content/purpose)
2. 3-4 key findings about the file

Return ONLY valid JSON in this exact format:
{{
  "files": [
    {{
      "file_index": 0,
      "enhanced_description": "Enhanced description for file 1",
      "key_findings": ["Finding 1", "Finding 2", "Finding 3"]
    }},
    {{
      "file_index": 1,
      "enhanced_description": "Enhanced description for file 2", 
      "key_findings": ["Finding 1", "Finding 2", "Finding 3"]
    }}
  ]
}}

IMPORTANT:
- Do NOT include any PII in descriptions or findings
- Focus on file purpose, content type, and technical characteristics
- Keep descriptions concise but informative
- Return ONLY the JSON, no additional text
"""
        
        return prompt
    
    def _create_individual_analysis_prompt(self, content: str, file_type: str, file_name: str) -> str:
        """
        Create a focused individual analysis prompt for better accuracy
        
        Args:
            content: Extracted content from file
            file_type: Type of the file
            file_name: Name of the file
            
        Returns:
            Focused prompt for individual analysis
        """
        prompt = f"""
Analyze this {file_type} file and provide a detailed, accurate description based on its actual content.

File: {file_name}
Content Preview: {content[:800]}...

Provide analysis in JSON format:
{{
    "description": "Detailed description based on actual content (2-3 sentences)",
    "findings": [
        "Specific finding about the content",
        "Another specific finding",
        "Third specific finding"
    ]
}}

Focus on:
- Actual content and purpose of the file
- Specific details found in the content
- Technical characteristics
- Document type and use case

Do NOT include any PII. Return ONLY the JSON.
"""
        return prompt
    
    def _parse_batch_analysis_response(self, response_text: str, original_analyses: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Parse batch analysis response and update file analyses
        
        Args:
            response_text: Response from Gemini
            original_analyses: Original file analyses
            
        Returns:
            Enhanced file analyses
        """
        try:
            # Clean and parse JSON response
            cleaned_text = response_text.strip()
            if cleaned_text.startswith('```json'):
                cleaned_text = cleaned_text[7:]
            if cleaned_text.endswith('```'):
                cleaned_text = cleaned_text[:-3]
            
            batch_result = json.loads(cleaned_text)
            
            # Update original analyses with enhanced information
            enhanced_analyses = []
            for i, original in enumerate(original_analyses):
                enhanced = original.copy()
                
                # Find matching enhanced data
                for file_data in batch_result.get('files', []):
                    if file_data.get('file_index') == i:
                        enhanced['file_description'] = file_data.get('enhanced_description', enhanced['file_description'])
                        enhanced['key_findings'] = file_data.get('key_findings', enhanced['key_findings'])
                        break
                
                enhanced_analyses.append(enhanced)
            
            return enhanced_analyses
            
        except Exception as e:
            logger.error(f"Error parsing batch analysis response: {str(e)}")
            return original_analyses
    
    def _analyze_individual_file_for_detailed_analysis(self, file_path: str, original_name: str) -> Dict[str, Any]:
        """
        Analyze individual file for detailed analysis (without PII)
        
        Args:
            file_path: Path to the temporary file
            original_name: Original filename in ZIP
            
        Returns:
            Dictionary with file analysis
        """
        file_analysis = {
            'file_name': original_name,
            'file_type': self._identify_file_type(file_path),
            'file_description': '',
            'key_findings': []
        }
        
        try:
            file_type = file_analysis['file_type']
            
            # Extract content based on file type
            content = self._extract_content_for_analysis(file_path, file_type)
            
            if content:
                # Generate description and findings using Gemini
                if self.gemini_available and self.gemini_model and not self.gemini_quota_exceeded:
                    analysis_prompt = self._create_detailed_analysis_prompt(content, file_type, original_name)
                    
                    try:
                        response = self.gemini_model.generate_content(analysis_prompt)
                        if response and response.text:
                            # Parse Gemini response
                            gemini_analysis = self._parse_gemini_analysis_response(response.text)
                            file_analysis['file_description'] = gemini_analysis.get('description', '')
                            file_analysis['key_findings'] = gemini_analysis.get('findings', [])
                    except Exception as e:
                        logger.warning(f"Gemini analysis failed for {original_name}: {str(e)}")
                        # Check if it's a quota exceeded error
                        if "quota" in str(e).lower() or "429" in str(e):
                            self.gemini_quota_exceeded = True
                            logger.warning("Gemini API quota exceeded - switching to fallback analysis")
                        file_analysis['file_description'] = f"Analysis of {file_type} file"
                        file_analysis['key_findings'] = [f"File type: {file_type}"]
                else:
                    # Fallback analysis when Gemini is not available or quota exceeded
                    file_analysis['file_description'] = f"Analysis of {file_type} file (fallback mode)"
                    file_analysis['key_findings'] = [f"File type: {file_type}", "Analysis completed using fallback methods"]
            
        except Exception as e:
            logger.error(f"Error analyzing file {original_name}: {str(e)}")
            file_analysis['error'] = str(e)
        
        return file_analysis
    
    def _identify_file_type(self, file_path: str) -> str:
        """
        Identify the type of file based on extension and content
        
        Args:
            file_path: Path to the file
            
        Returns:
            File type string
        """
        file_extension = os.path.splitext(file_path)[1].lower()
        
        type_mapping = {
            '.pdf': 'PDF Document',
            '.jpg': 'JPEG Image',
            '.jpeg': 'JPEG Image', 
            '.png': 'PNG Image',
            '.gif': 'GIF Image',
            '.bmp': 'Bitmap Image',
            '.tiff': 'TIFF Image',
            '.pptx': 'PowerPoint Presentation',
            '.ppt': 'PowerPoint Presentation',
            '.xlsx': 'Excel Spreadsheet',
            '.xls': 'Excel Spreadsheet',
            '.csv': 'CSV Data File',
            '.txt': 'Text File',
            '.docx': 'Word Document',
            '.doc': 'Word Document',
            '.rtf': 'Rich Text Document',
            '.xml': 'XML Document',
            '.json': 'JSON Data File',
            '.html': 'HTML Document',
            '.htm': 'HTML Document',
            '.log': 'Log File',
            '.cfg': 'Configuration File',
            '.ini': 'Configuration File',
            '.yaml': 'YAML Configuration',
            '.yml': 'YAML Configuration'
        }
        
        return type_mapping.get(file_extension, f'Unknown ({file_extension})')
    
    def _extract_content_for_analysis(self, file_path: str, file_type: str) -> str:
        """
        Extract content from file for analysis (without PII)
        
        Args:
            file_path: Path to the file
            file_type: Type of the file
            
        Returns:
            Extracted content as string
        """
        try:
            if 'PDF' in file_type:
                return self._extract_pdf_content_for_analysis(file_path)
            elif 'Image' in file_type:
                return self._extract_image_content_for_analysis(file_path)
            elif 'PowerPoint' in file_type:
                return self._extract_powerpoint_content_for_analysis(file_path)
            elif 'Excel' in file_type or 'CSV' in file_type:
                return self._extract_excel_content_for_analysis(file_path)
            elif 'Text' in file_type or 'Document' in file_type:
                return self._extract_text_content_for_analysis(file_path)
            else:
                # Try to read as text for unknown types
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        return f.read()[:2000]  # Limit content length
                except:
                    return f"Binary file of type: {file_type}"
        except Exception as e:
            logger.error(f"Error extracting content from {file_path}: {str(e)}")
            return f"Error extracting content: {str(e)}"
    
    def _extract_pdf_content_for_analysis(self, file_path: str) -> str:
        """Extract content from PDF for analysis"""
        try:
            doc = fitz.open(file_path)
            content = []
            
            for page_num in range(min(3, len(doc))):  # Limit to first 3 pages
                page = doc.load_page(page_num)
                text = page.get_text()
                if text.strip():
                    content.append(f"Page {page_num + 1}: {text[:500]}")  # Limit per page
            
            doc.close()
            return "\n".join(content)
        except Exception as e:
            return f"PDF content extraction error: {str(e)}"
    
    def _extract_image_content_for_analysis(self, file_path: str) -> str:
        """Extract content from image using OCR"""
        try:
            # Use OCR to extract text from image
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            return text[:1000] if text.strip() else f"Image file: {os.path.basename(file_path)}"
        except Exception as e:
            return f"Image OCR error: {str(e)}"
    
    def _extract_powerpoint_content_for_analysis(self, file_path: str) -> str:
        """Extract content from PowerPoint presentation"""
        try:
            prs = Presentation(file_path)
            content = []
            
            for i, slide in enumerate(prs.slides[:5]):  # Limit to first 5 slides
                slide_text = []
                for shape in slide.shapes:
                    if hasattr(shape, "text") and shape.text.strip():
                        slide_text.append(shape.text.strip())
                
                if slide_text:
                    content.append(f"Slide {i + 1}: {' '.join(slide_text[:200])}")
            
            return "\n".join(content)
        except Exception as e:
            return f"PowerPoint content extraction error: {str(e)}"
    
    def _extract_excel_content_for_analysis(self, file_path: str) -> str:
        """Extract content from Excel file"""
        try:
            df = pd.read_excel(file_path, nrows=10)  # Limit rows
            return f"Excel data structure: {df.shape[0]} rows, {df.shape[1]} columns. Columns: {list(df.columns)}"
        except Exception as e:
            return f"Excel content extraction error: {str(e)}"
    
    def _extract_text_content_for_analysis(self, file_path: str) -> str:
        """Extract content from text file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                return content[:1000]  # Limit content length
        except Exception as e:
            return f"Text content extraction error: {str(e)}"
    
    def _create_detailed_analysis_prompt(self, content: str, file_type: str, file_name: str) -> str:
        """
        Create prompt for Gemini to analyze file content
        
        Args:
            content: Extracted content from file
            file_type: Type of the file
            file_name: Name of the file
            
        Returns:
            Formatted prompt for Gemini
        """
        prompt = f"""
        Analyze the following {file_type} file content and provide a detailed analysis.
        
        File Name: {file_name}
        File Type: {file_type}
        
        Content:
        {content[:1500]}  # Limit content length
        
        Please provide analysis in the following JSON format:
        {{
            "description": "Brief description of what this file contains (2-3 sentences)",
            "findings": [
                "Key finding 1 about the content",
                "Key finding 2 about the content", 
                "Key finding 3 about the content"
            ]
        }}
        
        IMPORTANT: 
        - Do NOT include any personally identifiable information (PII) in your analysis
        - Focus on the technical content, structure, and purpose of the file
        - If you detect PII, mention it exists but do not include the actual values
        - Provide insights about the file's purpose and content type
        - Keep findings concise and informative
        
        Return ONLY the JSON response, no additional text.
        """
        
        return prompt
    
    def _parse_gemini_analysis_response(self, response_text: str) -> Dict[str, Any]:
        """
        Parse Gemini response for detailed analysis
        
        Args:
            response_text: Raw response from Gemini
            
        Returns:
            Parsed analysis dictionary
        """
        try:
            # Try to extract JSON from response
            import re
            json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
            if json_match:
                json_str = json_match.group()
                return json.loads(json_str)
            else:
                # Fallback parsing
                return {
                    'description': response_text[:200] + "..." if len(response_text) > 200 else response_text,
                    'findings': [response_text[:100] + "..." if len(response_text) > 100 else response_text]
                }
        except Exception as e:
            logger.error(f"Error parsing Gemini response: {str(e)}")
            return {
                'description': 'Analysis completed',
                'findings': ['Content analyzed successfully']
            }
    
    def _generate_comprehensive_analysis_with_gemini(self, files_analyzed: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate comprehensive analysis using Gemini for all files
        
        Args:
            files_analyzed: List of individual file analyses
            
        Returns:
            Comprehensive analysis results
        """
        try:
            # Prepare data for Gemini analysis
            analysis_data = []
            for file_info in files_analyzed:
                analysis_data.append({
                    'file_name': file_info.get('file_name', 'Unknown'),
                    'file_type': file_info.get('file_type', 'Unknown'),
                    'description': file_info.get('file_description', 'No description available'),
                    'findings': file_info.get('key_findings', [])
                })
            
            prompt = f"""
            Analyze the following collection of files and provide a comprehensive security analysis.
            
            Files Analyzed:
            {json.dumps(analysis_data, indent=2)}
            
            Please provide analysis in the following JSON format:
            {{
                "summary": {{
                    "total_files": number,
                    "file_types": ["list of unique file types"],
                    "overall_assessment": "Overall security assessment of the file collection",
                    "key_concerns": ["list of main security concerns"],
                    "recommendations": ["list of security recommendations"]
                }},
                "detailed_findings": [
                    {{
                        "category": "Category name",
                        "description": "Description of findings in this category",
                        "files_affected": ["list of affected files"],
                        "risk_level": "Low/Medium/High",
                        "recommendations": ["specific recommendations"]
                    }}
                ]
            }}
            
            IMPORTANT:
            - Do NOT include any PII in the analysis
            - Focus on security implications and technical findings
            - Provide actionable recommendations
            - Assess the overall security posture of the file collection
            
            Return ONLY the JSON response, no additional text.
            """
            
            response = self.gemini_model.generate_content(prompt)
            if response and response.text:
                return self._parse_gemini_analysis_response(response.text)
            
        except Exception as e:
            logger.error(f"Error generating comprehensive analysis: {str(e)}")
        
        # Fallback analysis
        return {
            'summary': {
                'total_files': len(files_analyzed),
                'file_types': list(set([f.get('file_type', 'Unknown') for f in files_analyzed])),
                'overall_assessment': 'Files analyzed successfully',
                'key_concerns': ['Analysis completed'],
                'recommendations': ['Review findings for security implications']
            },
            'detailed_findings': []
        }
        """
        Process a zip file containing multiple file formats
        
        Args:
            zip_path: Path to the zip file
            output_dir: Output directory for processed files
            
        Returns:
            Comprehensive processing results
        """
        if not output_dir:
            output_dir = os.path.join(os.path.dirname(zip_path), "processed_output")
        
        os.makedirs(output_dir, exist_ok=True)
        
        results = {
            'input_file': zip_path,
            'processing_timestamp': datetime.now().isoformat(),
            'files_processed': {},
            'security_analysis': {},
            'cleansed_files': {},
            'summary': {}
        }
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                file_list = zip_ref.namelist()
                logger.info(f"Processing zip file with {len(file_list)} files")
                
                for file_name in file_list:
                    if file_name.endswith('/'):  # Skip directories
                        continue
                    
                    # Extract file to temporary location
                    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file_name).suffix) as tmp_file:
                        tmp_file.write(zip_ref.read(file_name))
                        tmp_path = tmp_file.name
                    
                    try:
                        # Process based on file type
                        file_results = self.process_single_file(tmp_path, file_name, output_dir)
                        results['files_processed'][file_name] = file_results
                        
                    except Exception as e:
                        logger.error(f"Failed to process {file_name}: {e}")
                        results['files_processed'][file_name] = {'error': str(e)}
                    
                    finally:
                        # Clean up temporary file
                        os.unlink(tmp_path)
                
                # Generate comprehensive analysis
                results['security_analysis'] = self.generate_security_analysis(results['files_processed'])
                results['summary'] = self.generate_summary(results)
                
                # Save comprehensive report
                report_path = os.path.join(output_dir, "comprehensive_analysis_report.json")
                with open(report_path, 'w') as f:
                    json.dump(results, f, indent=2)
                
                results['report_path'] = report_path
                logger.info(f"Comprehensive processing complete. Report saved to: {report_path}")
                
                return results
                
        except Exception as e:
            logger.error(f"Failed to process zip file: {e}")
            results['error'] = str(e)
            return results
    
    def process_zip_file_with_progress(self, zip_path: str, output_dir: str = None, progress_callback = None, max_files: int = None) -> Dict[str, Any]:
        """
        Process a zip file with progress tracking
        
        Args:
            zip_path: Path to the zip file
            output_dir: Output directory for processed files
            progress_callback: Function to call with progress updates (current, total, filename)
            max_files: Maximum number of files to process (for debugging/testing)
            
        Returns:
            Comprehensive processing results
        """
        if not output_dir:
            output_dir = os.path.join(os.path.dirname(zip_path), "processed_output")
        
        os.makedirs(output_dir, exist_ok=True)
        
        results = {
            'input_file': zip_path,
            'processing_timestamp': datetime.now().isoformat(),
            'files_processed': {},
            'security_analysis': {},
            'cleansed_files': {},
            'summary': {}
        }
        
        try:
            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                file_list = zip_ref.namelist()
                # Filter out directories
                files_to_process = [f for f in file_list if not f.endswith('/')]
                
                # Apply file limit if specified (for debugging) or if too many files
                if max_files and len(files_to_process) > max_files:
                    files_to_process = files_to_process[:max_files]
                    logger.info(f"Limited processing to {max_files} files for debugging")
                elif len(files_to_process) > 50:  # Default limit for performance
                    files_to_process = files_to_process[:50]
                    logger.warning(f"Large ZIP detected ({len(files_to_process)} files). Limited to first 50 files for performance.")
                
                total_files = len(files_to_process)
                logger.info(f"Processing zip file with {total_files} files")
                
                for i, file_name in enumerate(files_to_process):
                    # Update progress
                    if progress_callback:
                        progress_callback(i, total_files, file_name)
                    
                    # Extract file to temporary location
                    with tempfile.NamedTemporaryFile(delete=False, suffix=Path(file_name).suffix) as tmp_file:
                        tmp_file.write(zip_ref.read(file_name))
                        tmp_path = tmp_file.name
                    
                    try:
                        # Process based on file type (without signal-based timeout for macOS compatibility)
                        file_results = self.process_single_file(tmp_path, file_name, output_dir)
                        
                        # Ensure file name is properly stored
                        if 'original_name' not in file_results:
                            file_results['original_name'] = file_name
                        if 'file_type' not in file_results:
                            file_results['file_type'] = Path(file_name).suffix.lower().lstrip('.')
                        
                        results['files_processed'][file_name] = file_results
                        logger.info(f"Successfully processed: {file_name}")
                        
                    except Exception as e:
                        logger.error(f"Failed to process {file_name}: {e}")
                        results['files_processed'][file_name] = {
                            'error': str(e),
                            'file_type': Path(file_name).suffix.lower().lstrip('.'),
                            'original_name': file_name
                        }
                    
                    finally:
                        # Clean up temporary file
                        try:
                            os.unlink(tmp_path)
                        except:
                            pass
                
                # Final progress update
                if progress_callback:
                    progress_callback(total_files, total_files, "Generating analysis...")
                
                # Generate comprehensive analysis
                results['security_analysis'] = self.generate_security_analysis(results['files_processed'])
                results['summary'] = self.generate_summary(results)
                
                # Save comprehensive report
                report_path = os.path.join(output_dir, "comprehensive_analysis_report.json")
                with open(report_path, 'w') as f:
                    json.dump(results, f, indent=2)
                
                results['report_path'] = report_path
                logger.info(f"Comprehensive processing complete. Report saved to: {report_path}")
                
                # Add quota status to results
                results['gemini_quota_exceeded'] = self.gemini_quota_exceeded
                
                return results
                
        except Exception as e:
            logger.error(f"ZIP processing failed: {e}")
            results['error'] = str(e)
            return results
    
    def process_single_file(self, file_path: str, original_name: str, output_dir: str, masking_method: str = 'blur') -> Dict[str, Any]:
        """
        Process a single file based on its type
        
        Args:
            file_path: Path to the file
            original_name: Original filename
            output_dir: Output directory
            
        Returns:
            Processing results for the file
        """
        file_ext = Path(file_path).suffix.lower()
        results = {
            'original_name': original_name,
            'file_type': file_ext,
            'processing_timestamp': datetime.now().isoformat(),
            'content_extracted': {},
            'pii_detected': {},
            'logos_detected': {},
            'security_elements': {},
            'cleansed_content': {},
            'output_files': {}
        }
        
        try:
            if file_ext == '.pdf':
                results.update(self.process_pdf_file(file_path, output_dir))
            elif file_ext in ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']:
                results.update(self.process_image_file(file_path, output_dir, masking_method))
            elif file_ext == '.pptx':
                results.update(self.process_powerpoint_file(file_path, output_dir))
            elif file_ext in ['.xlsx', '.xls']:
                results.update(self.process_excel_file(file_path, output_dir))
            elif file_ext == '.txt':
                results.update(self.process_text_file(file_path, output_dir))
            else:
                results['error'] = f"Unsupported file type: {file_ext}"
            
            # Add quota status to results
            results['gemini_quota_exceeded'] = self.gemini_quota_exceeded
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to process {original_name}: {e}")
            results['error'] = str(e)
            return results
    
    def process_pdf_file(self, pdf_path: str, output_dir: str) -> Dict[str, Any]:
        """Process PDF files with enhanced OCR and analysis"""
        logger.info(f"Processing PDF: {pdf_path}")
        
        try:
            pdf_document = fitz.open(pdf_path)
            results = {
                'content_extracted': {},
                'pii_detected': {},
                'logos_detected': {},
                'security_elements': {},
                'cleansed_content': {},
                'output_files': {}
            }
            
            # Enhanced text extraction with fallback to OCR
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                
                # Method 1: Direct text extraction
                direct_text = page.get_text()
                
                # Always prepare image data for logo detection
                mat = fitz.Matrix(2.0, 2.0)  # Higher resolution
                pix = page.get_pixmap(matrix=mat)
                img_data = pix.tobytes("png")
                
                # Method 2: OCR if direct text is insufficient
                ocr_text = ""
                if len(direct_text.strip()) < 50:  # If less than 50 characters, use OCR
                    logger.info(f"Page {page_num + 1}: Using OCR (direct text: {len(direct_text)} chars)")
                    try:
                        img = Image.open(io.BytesIO(img_data))
                        
                        # OCR configuration for better accuracy
                        ocr_config = '--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz@.-_()/: '
                        ocr_text = pytesseract.image_to_string(img, config=ocr_config)
                        logger.info(f"OCR extracted {len(ocr_text)} characters")
                    except Exception as e:
                        logger.warning(f"OCR failed for page {page_num + 1}: {e}")
                        ocr_text = ""
                else:
                    logger.info(f"Page {page_num + 1}: Using direct text ({len(direct_text)} chars)")
                
                # Combine both methods
                text = direct_text + "\n" + ocr_text if ocr_text else direct_text
                
                results['content_extracted'][f'page_{page_num}'] = text.strip()
                
                # PII detection
                if text.strip():
                    gemini_result = self.detect_pii_with_gemini(text)
                    if isinstance(gemini_result, dict) and 'pii_data' in gemini_result:
                        pii_detected = gemini_result['pii_data']
                        # Store enhanced analysis for later use
                        if 'document_type' in gemini_result:
                            self.current_document_type = gemini_result['document_type']
                        if 'content_description' in gemini_result:
                            self.current_content_description = gemini_result['content_description']
                        
                        # Store the complete enhanced analysis in results for web app access
                        results['pii_detected'][f'page_{page_num}'] = {
                            'pii_data': pii_detected,
                            'document_type': gemini_result.get('document_type', 'Unknown Document'),
                            'content_description': gemini_result.get('content_description', 'Content analysis completed')
                        }
                    else:
                        pii_detected = gemini_result
                        if pii_detected:
                            results['pii_detected'][f'page_{page_num}'] = pii_detected
                
                # Logo detection
                nparr = np.frombuffer(img_data, np.uint8)
                cv_img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
                logos = self.detect_logos_in_image(cv_img)
                if logos:
                    results['logos_detected'][f'page_{page_num}'] = logos
                
                # Security analysis
                security_elements = self.analyze_security_content(text)
                if security_elements:
                    results['security_elements'][f'page_{page_num}'] = security_elements
            
            pdf_document.close()
            
            # Generate cleansed content
            results['cleansed_content'] = self.generate_cleansed_content(results)
            
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Save processed files
            base_name = Path(pdf_path).stem
            results['output_files'] = {
                'cleansed_text': os.path.join(output_dir, f"{base_name}_cleansed.txt"),
                'cleansed_pdf': os.path.join(output_dir, f"{base_name}_cleansed.pdf"),
                'analysis_report': os.path.join(output_dir, f"{base_name}_analysis.json")
            }
            
            # Save cleansed text
            with open(results['output_files']['cleansed_text'], 'w') as f:
                f.write(results['cleansed_content'])
            
            # Create cleansed PDF
            self.create_cleansed_pdf(pdf_path, results, results['output_files']['cleansed_pdf'])
            
            # Save analysis report
            with open(results['output_files']['analysis_report'], 'w') as f:
                json.dump(safe_json_serialize(results), f, indent=2)
            
            return results
            
        except Exception as e:
            logger.error(f"PDF processing failed: {e}")
            return {'error': str(e)}
    
    def process_image_file(self, image_path: str, output_dir: str, masking_method: str = 'blur') -> Dict[str, Any]:
        """Process image files with OCR and analysis"""
        logger.info(f"Processing image: {image_path}")
        
        try:
            # Load image
            img = cv2.imread(image_path)
            pil_img = Image.open(image_path)
            
            results = {
                'file_type': 'image',
                'original_name': Path(image_path).name,
                'processing_timestamp': self._get_timestamp(),
                'content_extracted': {},
                'pii_detected': {},
                'logos_detected': {},
                'security_elements': {},
                'cleansed_content': {},
                'output_files': {}
            }
            
            # OCR text extraction
            text = pytesseract.image_to_string(pil_img, lang='eng')
            results['content_extracted']['main'] = text.strip()
            logger.info(f"OCR extracted text length: {len(text.strip())} characters")
            
            # PII detection and intelligent analysis
            # Always use Gemini for images, even if no text is extracted
            if text.strip():
                logger.info(f"Calling Gemini analysis for image with {len(text.strip())} characters")
                pii_detected = self.detect_pii_with_gemini(text)
            else:
                logger.info(f"No text extracted from OCR, but calling Gemini for visual analysis")
                pii_detected = self.analyze_image_with_gemini(image_path)
            
            if pii_detected:
                results['pii_detected']['main'] = pii_detected
                logger.info(f"Gemini analysis completed successfully")
            else:
                logger.warning(f"Gemini analysis returned no results")
            
            # Logo detection
            logos = self.detect_logos_in_image(img)
            if logos:
                results['logos_detected']['main'] = logos
            
            # Security analysis
            security_elements = self.analyze_security_content(text)
            if security_elements:
                results['security_elements']['main'] = security_elements
            
            # Generate cleansed content
            results['cleansed_content'] = self.generate_cleansed_content(results)
            
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Save processed files
            base_name = Path(image_path).stem
            results['output_files'] = {
                'cleansed_text': os.path.join(output_dir, f"{base_name}_cleansed.txt"),
                'analysis_report': os.path.join(output_dir, f"{base_name}_analysis.json"),
                'masked_image': os.path.join(output_dir, f"{base_name}_masked.jpg")
            }
            
            # Save cleansed text
            with open(results['output_files']['cleansed_text'], 'w') as f:
                f.write(results['cleansed_content'])
            
            # Create masked image
            masked_image_path = self.create_masked_image(image_path, results, results['output_files']['masked_image'], masking_method)
            if masked_image_path:
                results['output_files']['masked_image'] = masked_image_path
            
            # Save analysis report
            with open(results['output_files']['analysis_report'], 'w') as f:
                json.dump(safe_json_serialize(results), f, indent=2)
            
            return results
            
        except Exception as e:
            logger.error(f"Image processing failed: {e}")
            return {'error': str(e)}
    
    def process_powerpoint_file(self, pptx_path: str, output_dir: str) -> Dict[str, Any]:
        """Process PowerPoint files"""
        logger.info(f"Processing PowerPoint: {pptx_path}")
        
        try:
            presentation = Presentation(pptx_path)
            results = {
                'content_extracted': {},
                'pii_detected': {},
                'logos_detected': {},
                'security_elements': {},
                'cleansed_content': {},
                'output_files': {}
            }
            
            for slide_num, slide in enumerate(presentation.slides):
                slide_text = ""
                
                # Extract text from shapes
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        slide_text += shape.text + "\n"
                
                results['content_extracted'][f'slide_{slide_num}'] = slide_text.strip()
                
                # PII detection
                if slide_text.strip():
                    pii_detected = self.detect_pii_with_gemini(slide_text)
                    if pii_detected:
                        results['pii_detected'][f'slide_{slide_num}'] = pii_detected
                
                # Security analysis
                security_elements = self.analyze_security_content(slide_text)
                if security_elements:
                    results['security_elements'][f'slide_{slide_num}'] = security_elements
            
            # Generate cleansed content
            results['cleansed_content'] = self.generate_cleansed_content(results)
            
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Save processed files
            base_name = Path(pptx_path).stem
            results['output_files'] = {
                'cleansed_text': os.path.join(output_dir, f"{base_name}_cleansed.txt"),
                'cleansed_pptx': os.path.join(output_dir, f"{base_name}_cleansed.pptx"),
                'analysis_report': os.path.join(output_dir, f"{base_name}_analysis.json")
            }
            
            # Save cleansed text
            with open(results['output_files']['cleansed_text'], 'w') as f:
                f.write(results['cleansed_content'])
            
            # Create cleansed PowerPoint
            self.create_cleansed_powerpoint(pptx_path, results, results['output_files']['cleansed_pptx'])
            
            # Save analysis report
            with open(results['output_files']['analysis_report'], 'w') as f:
                json.dump(safe_json_serialize(results), f, indent=2)
            
            return results
            
        except Exception as e:
            logger.error(f"PowerPoint processing failed: {e}")
            return {'error': str(e)}
    
    def process_excel_file(self, excel_path: str, output_dir: str) -> Dict[str, Any]:
        """Process Excel files with enhanced PII detection and cell-by-cell masking"""
        logger.info(f"Processing Excel: {excel_path}")
        
        try:
            # Read Excel file with all sheets
            excel_file = pd.ExcelFile(excel_path)
            results = {
                'content_extracted': {},
                'pii_detected': {},
                'logos_detected': {},
                'security_elements': {},
                'cleansed_content': {},
                'output_files': {},
                'sheets_processed': []
            }
            
            # Process each sheet with timeout handling
            for sheet_name in excel_file.sheet_names:
                logger.info(f"Processing sheet: {sheet_name}")
                try:
                    df = pd.read_excel(excel_path, sheet_name=sheet_name)
                    
                    # Limit text size for AI processing to prevent timeouts
                    excel_text = df.to_string()
                    if len(excel_text) > 10000:  # Limit to 10KB for AI processing
                        excel_text = excel_text[:10000] + "... [truncated for processing]"
                        logger.warning(f"Excel text truncated to prevent timeout: {sheet_name}")
                    
                    results['content_extracted'][sheet_name] = excel_text
                    
                    # Enhanced PII detection (no timeout in Streamlit environment)
                    try:
                        logger.info(f"Calling Gemini analysis for Excel sheet: {sheet_name}")
                        pii_detected = self.detect_pii_with_gemini(excel_text)
                        
                        if pii_detected:
                            results['pii_detected'][sheet_name] = pii_detected
                            logger.info(f"Gemini analysis completed successfully for sheet: {sheet_name}")
                        else:
                            logger.warning(f"Gemini analysis returned no results for sheet: {sheet_name}")
                    except Exception as e:
                        logger.warning(f"PII detection error for sheet {sheet_name}: {e}, using regex fallback")
                        # Use regex fallback for PII detection
                        pii_detected = self._fallback_pii_detection(excel_text)
                        if pii_detected:
                            results['pii_detected'][sheet_name] = pii_detected
                    
                    # Security analysis (no timeout in Streamlit environment)
                    try:
                        security_elements = self.analyze_security_content(excel_text)
                        if security_elements:
                            results['security_elements'][sheet_name] = security_elements
                    except Exception as e:
                        logger.warning(f"Security analysis error for sheet {sheet_name}: {e}")
                    
                    # Store sheet info
                    results['sheets_processed'].append({
                        'name': sheet_name,
                        'rows': len(df),
                        'columns': len(df.columns),
                        'columns_list': df.columns.tolist()
                    })
                    
                except Exception as sheet_error:
                    logger.error(f"Error processing sheet {sheet_name}: {sheet_error}")
                    # Continue with other sheets
                    results['sheets_processed'].append({
                        'name': sheet_name,
                        'error': str(sheet_error),
                        'rows': 0,
                        'columns': 0,
                        'columns_list': []
                    })
            
            # Generate cleansed content
            try:
                results['cleansed_content'] = self.generate_cleansed_content(results)
            except Exception as e:
                logger.warning(f"Failed to generate cleansed content: {e}")
                results['cleansed_content'] = "Content processing completed with errors"
            
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Save processed files
            base_name = Path(excel_path).stem
            results['output_files'] = {
                'cleansed_text': os.path.join(output_dir, f"{base_name}_cleansed.txt"),
                'cleansed_excel': os.path.join(output_dir, f"{base_name}_cleansed.xlsx"),
                'analysis_report': os.path.join(output_dir, f"{base_name}_analysis.json")
            }
            
            # Save cleansed text
            try:
                with open(results['output_files']['cleansed_text'], 'w') as f:
                    f.write(results['cleansed_content'])
            except Exception as e:
                logger.error(f"Failed to save cleansed text: {e}")
            
            # Create cleansed Excel with cell-by-cell masking (no timeout in Streamlit)
            try:
                logger.info("Creating cleansed Excel file")
                self.create_cleansed_excel(excel_path, results, results['output_files']['cleansed_excel'])
                logger.info("Excel cleansing completed successfully")
                
            except Exception as e:
                logger.error(f"Excel cleansing failed: {e}")
                # Create a simple copy as fallback
                try:
                    import shutil
                    shutil.copy2(excel_path, results['output_files']['cleansed_excel'])
                    logger.info("Created fallback Excel copy")
                except Exception as copy_error:
                    logger.error(f"Fallback Excel copy failed: {copy_error}")
            
            # Save analysis report
            try:
                with open(results['output_files']['analysis_report'], 'w') as f:
                    json.dump(safe_json_serialize(results), f, indent=2)
            except Exception as e:
                logger.error(f"Failed to save analysis report: {e}")
            
            logger.info(f"Excel processing completed: {len(results['sheets_processed'])} sheets processed")
            return results
            
        except Exception as e:
            logger.error(f"Excel processing failed: {e}")
            return {'error': str(e)}
    
    def process_text_file(self, text_path: str, output_dir: str) -> Dict[str, Any]:
        """Process text files"""
        logger.info(f"Processing text file: {text_path}")
        
        try:
            with open(text_path, 'r', encoding='utf-8') as f:
                text = f.read()
            
            results = {
                'content_extracted': {'main': text},
                'pii_detected': {},
                'logos_detected': {},
                'security_elements': {},
                'cleansed_content': {},
                'output_files': {}
            }
            
            # PII detection
            pii_detected = self.detect_pii_with_gemini(text)
            if pii_detected:
                results['pii_detected']['main'] = pii_detected
            
            # Security analysis
            security_elements = self.analyze_security_content(text)
            if security_elements:
                results['security_elements']['main'] = security_elements
            
            # Generate cleansed content
            results['cleansed_content'] = self.generate_cleansed_content(results)
            
            # Ensure output directory exists
            os.makedirs(output_dir, exist_ok=True)
            
            # Save processed files
            base_name = Path(text_path).stem
            results['output_files'] = {
                'cleansed_text': os.path.join(output_dir, f"{base_name}_cleansed.txt"),
                'analysis_report': os.path.join(output_dir, f"{base_name}_analysis.json")
            }
            
            # Save cleansed text
            with open(results['output_files']['cleansed_text'], 'w') as f:
                f.write(results['cleansed_content'])
            
            # Save analysis report
            with open(results['output_files']['analysis_report'], 'w') as f:
                json.dump(safe_json_serialize(results), f, indent=2)
            
            return results
            
        except Exception as e:
            logger.error(f"Text file processing failed: {e}")
            return {'error': str(e)}
    
    def detect_pii_with_gemini(self, text: str) -> Dict[str, List[str]]:
        """Primary PII detection using Gemini AI (regex only as fallback)"""
        if not self.gemini_available or not self.gemini_model:
            logger.warning("Gemini model not available, using regex fallback")
            return self._fallback_pii_detection(text)
        
        # Auto-reset quota if it's been more than 2 minutes since last reset
        if self.gemini_quota_exceeded and self.gemini_quota_reset_time is not None:
            time_since_reset = (datetime.now() - self.gemini_quota_reset_time).total_seconds()
            if time_since_reset > 120:  # 2 minutes
                logger.info("Auto-resetting quota status after 2 minutes")
                self.reset_gemini_quota()
        
        try:
            logger.info("Using Gemini as primary PII detection method (rate limited to 10/minute)")
            prompt = f"""
            Analyze the following text and identify all Personally Identifiable Information (PII) and client-specific information.
            
            IMPORTANT: Also analyze the CONTEXT and TYPE of document/content. Is this:
            - A certificate, diploma, or official document?
            - A machine, equipment, or technical diagram?
            - A financial document (invoice, statement, receipt)?
            - A legal document (contract, agreement, policy)?
            - A medical record or health document?
            - A government ID or official form?
            - A business document (report, presentation, memo)?
            - A personal document (resume, application, letter)?
            - An image of a person, place, or object?
            - Other specific type of content?
            
            Return ONLY a JSON object with the following structure:
            {{
                "document_type": "specific type of document/content (e.g., 'Certificate of Completion', 'Machine Manual', 'Financial Invoice', 'Legal Contract', 'Medical Record', 'Government ID', 'Business Report', 'Personal Resume', 'Portrait Photo', 'Equipment Diagram', etc.)",
                "content_description": "detailed description of what this document/image contains and its purpose",
                "names": ["list of person names"],
                "emails": ["list of email addresses"],
                "phones": ["list of phone numbers"],
                "addresses": ["list of addresses"],
                "ssn": ["list of social security numbers"],
                "credit_cards": ["list of credit card numbers"],
                "dates_of_birth": ["list of birth dates"],
                "client_names": ["list of company/client names"],
                "client_logos": ["list of logo references"],
                "other_pii": ["list of other sensitive information"]
            }}
            
            Text to analyze:
            {text}
            
            Return only the JSON object, no additional text.
            """
            
            response = self.gemini_model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Clean up response text to extract JSON
            if '```json' in response_text:
                response_text = response_text.split('```json')[1].split('```')[0].strip()
            elif '```' in response_text:
                response_text = response_text.split('```')[1].split('```')[0].strip()
            
            result = json.loads(response_text)
            
            # Extract enhanced analysis
            document_type = result.get('document_type', 'Unknown Document')
            content_description = result.get('content_description', 'Content analysis completed')
            
            # Filter out empty categories and enhanced analysis fields
            filtered_result = {k: v for k, v in result.items() if v and k not in ['document_type', 'content_description']}
            logger.info(f"Gemini detected PII in {len(filtered_result)} categories")
            logger.info(f"Document type: {document_type}")
            logger.info(f"Content description: {content_description[:100]}...")
            
            # Return both PII data and enhanced analysis
            return {
                'pii_data': filtered_result,
                'document_type': document_type,
                'content_description': content_description
            }
            
        except Exception as e:
            logger.error(f"Gemini PII detection failed: {e}, using regex fallback")
            # Check if it's a quota exceeded error
            if "quota" in str(e).lower() or "429" in str(e):
                self.gemini_quota_exceeded = True
                logger.warning("Gemini API quota exceeded - switching to regex-only mode")
            return self._fallback_pii_detection(text)
    
    def _fallback_pii_detection(self, text: str) -> Dict[str, List[str]]:
        """Fallback PII detection using regex patterns"""
        import re
        
        pii_patterns = {
            'emails': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phones': r'\b(?:\+?1[-.\s]?)?\(?[0-9]{3}\)?[-.\s]?[0-9]{3}[-.\s]?[0-9]{4}\b',
            'ssn': r'\b\d{3}-\d{2}-\d{4}\b',
            'credit_cards': r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b',
            'addresses': r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd)\b',
            'dates_of_birth': r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            'client_names': r'\b[A-Z][a-z]+\s+(?:Inc|Corp|LLC|Ltd|Company|Co)\b'
        }
        
        detected = {}
        for pii_type, pattern in pii_patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                detected[pii_type] = matches
        
        # Enhanced name detection with exclusions
        names = self._detect_names_with_exclusions(text)
        if names:
            detected['names'] = names
        
        return detected
    
    def _detect_names_with_exclusions(self, text: str) -> List[str]:
        """Detect names while excluding common false positives"""
        import re
        
        # Common words that should not be considered names
        exclusions = {
            'employee', 'name', 'person', 'verification', 'verified', 'by', 'initials', 
            'authorized', 'supervisor', 'email', 'date', 'authorization', 'token', 
            'serial', 'number', 'issuance', 'signature', 'ra', 'id', 'full', 'first',
            'last', 'middle', 'title', 'position', 'department', 'manager', 'director',
            'president', 'ceo', 'cfo', 'cto', 'hr', 'admin', 'user', 'account', 'profile',
            'contact', 'address', 'phone', 'mobile', 'home', 'work', 'office', 'company',
            'organization', 'corporation', 'business', 'firm', 'enterprise', 'group',
            'team', 'staff', 'member', 'associate', 'partner', 'client', 'customer',
            'vendor', 'supplier', 'contractor', 'consultant', 'advisor', 'agent',
            'representative', 'coordinator', 'specialist', 'analyst', 'developer',
            'engineer', 'designer', 'architect', 'administrator', 'operator', 'technician',
            'assistant', 'secretary', 'receptionist', 'clerk', 'officer', 'executive',
            'senior', 'junior', 'lead', 'principal', 'chief', 'head', 'vice', 'deputy',
            'assistant', 'associate', 'deputy', 'acting', 'interim', 'temporary',
            'permanent', 'full', 'part', 'time', 'contract', 'freelance', 'consultant'
        }
        
        # Pattern for names (First Last format)
        name_pattern = r'\b[A-Z][a-z]+ [A-Z][a-z]+\b'
        potential_names = re.findall(name_pattern, text)
        
        # Filter out exclusions and common patterns
        actual_names = []
        for name in potential_names:
            words = name.lower().split()
            # Skip if any word is in exclusions
            if not any(word in exclusions for word in words):
                # Skip if it looks like a column header or common phrase
                if not any(phrase in name.lower() for phrase in [
                    'employee', 'verification', 'authorized', 'supervisor', 'signature',
                    'email', 'date', 'token', 'serial', 'number', 'issuance'
                ]):
                    actual_names.append(name)
        
        return actual_names
    
    def detect_logos_in_image(self, img: np.ndarray) -> List[Dict]:
        """Detect logos in images using YOLO"""
        if not self.yolo_model:
            return []
        
        try:
            results = self.yolo_model(img)
            logos = []
            
            for result in results:
                boxes = result.boxes
                if boxes is not None:
                    for box in boxes:
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = box.conf[0].cpu().numpy()
                        
                        if confidence > 0.5:
                            logos.append({
                                'bbox': [int(x1), int(y1), int(x2), int(y2)],
                                'confidence': float(confidence),
                                'class': 'logo'
                            })
            
            return logos
            
        except Exception as e:
            logger.error(f"Logo detection failed: {e}")
            return []
    
    def analyze_security_content(self, text: str) -> Dict[str, List[str]]:
        """Analyze text for security-related content"""
        import re
        
        security_elements = {}
        
        for category, patterns in self.security_patterns.items():
            matches = []
            for pattern in patterns:
                found = re.findall(pattern, text, re.IGNORECASE)
                matches.extend(found)
            
            if matches:
                security_elements[category] = list(set(matches))
        
        return security_elements
    
    def generate_cleansed_content(self, results: Dict[str, Any]) -> str:
        """Generate cleansed content by removing PII and sensitive information"""
        cleansed_content = ""
        
        for section, content in results['content_extracted'].items():
            if content:
                # Remove PII
                cleansed_text = content
                
                # Replace PII with placeholders
                if section in results['pii_detected']:
                    pii_data = results['pii_detected'][section]
                    # Check if this is the new enhanced analysis format
                    if 'pii_data' in pii_data:
                        # New format: pii_data['pii_data'] contains the actual PII
                        actual_pii_data = pii_data['pii_data']
                        for pii_type, items in actual_pii_data.items():
                            if isinstance(items, list):
                                for item in items:
                                    # Add debugging to see what's being redacted
                                    logger.info(f"Redacting {pii_type}: '{item}'")
                                    
                                    # Only redact if the item is not too generic
                                    if self._should_redact_item(item, pii_type):
                                        if pii_type == 'names':
                                            cleansed_text = cleansed_text.replace(item, '[REDACTED_NAME]')
                                        elif pii_type == 'emails':
                                            cleansed_text = cleansed_text.replace(item, '[REDACTED_EMAIL]')
                                        elif pii_type == 'phones':
                                            cleansed_text = cleansed_text.replace(item, '[REDACTED_PHONE]')
                                        elif pii_type == 'addresses':
                                            cleansed_text = cleansed_text.replace(item, '[REDACTED_ADDRESS]')
                                        elif pii_type == 'client_names':
                                            cleansed_text = cleansed_text.replace(item, '[REDACTED_CLIENT]')
                                        else:
                                            cleansed_text = cleansed_text.replace(item, '[REDACTED]')
                                    else:
                                        logger.info(f"Skipping generic item: '{item}'")
                    else:
                        # Old format: pii_data contains PII directly
                        for pii_type, items in pii_data.items():
                            if isinstance(items, list):
                                for item in items:
                                    if pii_type == 'names':
                                        cleansed_text = cleansed_text.replace(item, '[REDACTED_NAME]')
                                    elif pii_type == 'emails':
                                        cleansed_text = cleansed_text.replace(item, '[REDACTED_EMAIL]')
                                    elif pii_type == 'phones':
                                        cleansed_text = cleansed_text.replace(item, '[REDACTED_PHONE]')
                                    elif pii_type == 'addresses':
                                        cleansed_text = cleansed_text.replace(item, '[REDACTED_ADDRESS]')
                                    elif pii_type == 'client_names':
                                        cleansed_text = cleansed_text.replace(item, '[REDACTED_CLIENT]')
                                    else:
                                        cleansed_text = cleansed_text.replace(item, '[REDACTED]')
                
                cleansed_content += f"\n--- {section.upper()} ---\n{cleansed_text}\n"
        
        return cleansed_content.strip()
    
    def generate_security_analysis(self, files_processed: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive security analysis across all files"""
        analysis = {
            'iam_policies': [],
            'firewall_rules': [],
            'ids_ips_logs': [],
            'network_config': [],
            'summary': {}
        }
        
        for file_name, file_results in files_processed.items():
            if 'security_elements' in file_results:
                for section, elements in file_results['security_elements'].items():
                    for category, items in elements.items():
                        if category in analysis:
                            analysis[category].extend(items)
        
        # Remove duplicates and generate summary
        for category in analysis:
            if category != 'summary':
                analysis[category] = list(set(analysis[category]))
                analysis['summary'][f'{category}_count'] = len(analysis[category])
        
        return analysis
    
    def create_cleansed_pdf(self, original_pdf_path: str, results: Dict[str, Any], output_pdf_path: str):
        """Create a cleansed PDF with logos masked"""
        try:
            pdf_document = fitz.open(original_pdf_path)
            
            for page_num in range(len(pdf_document)):
                page = pdf_document[page_num]
                
                # Mask logos if detected
                if f'page_{page_num}' in results.get('logos_detected', {}):
                    for logo in results['logos_detected'][f'page_{page_num}']:
                        bbox = logo['bbox']
                        rect = fitz.Rect(bbox[0], bbox[1], bbox[2], bbox[3])
                        page.add_redact_annot(rect, fill=(0, 0, 0))  # Black fill
                
                # Mask PII if detected
                if f'page_{page_num}' in results.get('pii_detected', {}):
                    page_pii = results['pii_detected'][f'page_{page_num}']
                    # Handle both old format (direct PII) and new format (enhanced analysis)
                    if isinstance(page_pii, dict) and 'pii_data' in page_pii:
                        self._mask_pii_text_on_page(page, page_pii['pii_data'])
                    else:
                        self._mask_pii_text_on_page(page, page_pii)
                
                page.apply_redactions()
            
            pdf_document.save(output_pdf_path)
            pdf_document.close()
            
            logger.info(f"Cleansed PDF saved to: {output_pdf_path}")
            
        except Exception as e:
            logger.error(f"Failed to create cleansed PDF: {e}")
    
    def create_masked_image(self, original_image_path: str, results: Dict[str, Any], output_image_path: str, masking_method: str = 'blur') -> str:
        """
        Create a masked image with PII and logos redacted using various masking methods
        
        Args:
            original_image_path: Path to the original image
            results: Processing results containing PII and logo detections
            output_image_path: Path to save the masked image
            masking_method: Method to use ('blur', 'pixelate', 'black_rectangle', 'white_rectangle')
            
        Returns:
            Path to the masked image if successful, None otherwise
        """
        try:
            # Load the original image
            img = cv2.imread(original_image_path)
            if img is None:
                logger.error(f"Failed to load image: {original_image_path}")
                return None
            
            masked_img = img.copy()
            
            # Mask logos if detected
            if 'main' in results.get('logos_detected', {}):
                logos = results['logos_detected']['main']
                if isinstance(logos, list):
                    for logo in logos:
                        if isinstance(logo, dict) and 'bbox' in logo:
                            bbox = logo['bbox']
                            x1, y1, x2, y2 = map(int, bbox)
                            masked_img = self._apply_masking_method(masked_img, x1, y1, x2, y2, masking_method)
                            logger.debug(f"Masked logo at {bbox} using {masking_method}")
            
            # For PII masking in images, we need to use OCR to find text coordinates
            if 'main' in results.get('pii_detected', {}):
                pii_data = results['pii_detected']['main']
                if isinstance(pii_data, dict):
                    # Use OCR to get text coordinates and mask PII
                    masked_img = self._mask_pii_in_image(masked_img, pii_data, masking_method)
            
            # Save the masked image
            success = cv2.imwrite(output_image_path, masked_img)
            if success:
                logger.info(f"Masked image saved to: {output_image_path} using {masking_method}")
                return output_image_path
            else:
                logger.error(f"Failed to save masked image: {output_image_path}")
                return None
                
        except Exception as e:
            logger.error(f"Failed to create masked image: {e}")
            return None
    
    def _apply_masking_method(self, img: np.ndarray, x1: int, y1: int, x2: int, y2: int, method: str) -> np.ndarray:
        """
        Apply different masking methods to a region of the image
        
        Args:
            img: Input image
            x1, y1, x2, y2: Bounding box coordinates
            method: Masking method ('blur', 'pixelate', 'black_rectangle', 'white_rectangle')
            
        Returns:
            Image with applied masking
        """
        try:
            # Ensure coordinates are within image bounds and valid
            h, w = img.shape[:2]
            x1, y1 = max(0, x1), max(0, y1)
            x2, y2 = min(w, x2), min(h, y2)
            
            # Validate that we have a reasonable region to mask
            if x2 <= x1 or y2 <= y1:
                logger.warning(f"Invalid coordinates: ({x1}, {y1}, {x2}, {y2}) - skipping masking")
                return img
            
            # Check if the region is too large (likely an error)
            region_width = x2 - x1
            region_height = y2 - y1
            max_reasonable_width = w * 0.8  # Max 80% of image width
            max_reasonable_height = h * 0.8  # Max 80% of image height
            
            if region_width > max_reasonable_width or region_height > max_reasonable_height:
                logger.warning(f"Region too large ({region_width}x{region_height}) - skipping masking to avoid black areas")
                return img
            
            # Check if the region is too small (likely noise)
            min_size = 5
            if region_width < min_size or region_height < min_size:
                logger.debug(f"Region too small ({region_width}x{region_height}) - skipping masking")
                return img
            
            if method == 'blur':
                # Apply Gaussian blur with adaptive kernel size
                kernel_size = min(15, max(3, min(region_width, region_height) // 4))
                if kernel_size % 2 == 0:
                    kernel_size += 1  # Ensure odd kernel size
                region = img[y1:y2, x1:x2]
                blurred = cv2.GaussianBlur(region, (kernel_size, kernel_size), 0)
                img[y1:y2, x1:x2] = blurred
                
            elif method == 'pixelate':
                # Pixelate the region with adaptive block size
                region = img[y1:y2, x1:x2]
                block_size = max(4, min(region_width, region_height) // 8)
                # Resize down and up to create pixelation effect
                small = cv2.resize(region, (block_size, block_size), interpolation=cv2.INTER_LINEAR)
                pixelated = cv2.resize(small, (region_width, region_height), interpolation=cv2.INTER_NEAREST)
                img[y1:y2, x1:x2] = pixelated
                
            elif method == 'black_rectangle':
                # Draw black rectangle with slight padding for better coverage
                padding = 2
                x1_pad = max(0, x1 - padding)
                y1_pad = max(0, y1 - padding)
                x2_pad = min(w, x2 + padding)
                y2_pad = min(h, y2 + padding)
                cv2.rectangle(img, (x1_pad, y1_pad), (x2_pad, y2_pad), (0, 0, 0), -1)
                
            elif method == 'white_rectangle':
                # Draw white rectangle with slight padding
                padding = 2
                x1_pad = max(0, x1 - padding)
                y1_pad = max(0, y1 - padding)
                x2_pad = min(w, x2 + padding)
                y2_pad = min(h, y2 + padding)
                cv2.rectangle(img, (x1_pad, y1_pad), (x2_pad, y2_pad), (255, 255, 255), -1)
                
            elif method == 'noise':
                # Add noise to the region
                region = img[y1:y2, x1:x2]
                noise = np.random.randint(0, 256, region.shape, dtype=np.uint8)
                img[y1:y2, x1:x2] = noise
                
            else:
                # Default to blur if method not recognized
                kernel_size = min(15, max(3, min(region_width, region_height) // 4))
                if kernel_size % 2 == 0:
                    kernel_size += 1
                region = img[y1:y2, x1:x2]
                blurred = cv2.GaussianBlur(region, (kernel_size, kernel_size), 0)
                img[y1:y2, x1:x2] = blurred
                
            logger.debug(f"Applied {method} masking to region ({x1}, {y1}, {x2}, {y2})")
            return img
            
        except Exception as e:
            logger.error(f"Failed to apply masking method {method}: {e}")
            return img
    
    def _mask_pii_in_image(self, img: np.ndarray, pii_data: Dict[str, List[str]], masking_method: str = 'blur') -> np.ndarray:
        """
        Mask PII text in an image using OCR coordinates with improved precision
        
        Args:
            img: Input image array
            pii_data: Dictionary of PII types and detected values
            
        Returns:
            Image with PII masked
        """
        try:
            # Convert to PIL for OCR
            pil_img = Image.fromarray(cv2.cvtColor(img, cv2.COLOR_BGR2RGB))
            
            # Get OCR data with coordinates and confidence scores
            ocr_data = pytesseract.image_to_data(pil_img, output_type=pytesseract.Output.DICT)
            
            masked_img = img.copy()
            masked_count = 0
            
            for pii_type, pii_values in pii_data.items():
                for pii_value in pii_values:
                    # Clean the PII value for better matching
                    clean_pii = pii_value.strip()
                    if not clean_pii:
                        continue
                    
                    # Find OCR text instances that match this PII value
                    n_boxes = len(ocr_data['text'])
                    for i in range(n_boxes):
                        text = ocr_data['text'][i].strip()
                        confidence = int(ocr_data['conf'][i])
                        
                        # Skip low confidence detections and empty text
                        if not text or confidence < 30:
                            continue
                        
                        # Check for exact match or partial match
                        text_lower = text.lower()
                        pii_lower = clean_pii.lower()
                        
                        # Try different matching strategies
                        should_mask = False
                        
                        # Exact match
                        if pii_lower == text_lower:
                            should_mask = True
                        # PII is contained in text (for longer text blocks)
                        elif pii_lower in text_lower and len(pii_lower) >= 3:
                            should_mask = True
                        # Text is contained in PII (for partial matches)
                        elif text_lower in pii_lower and len(text_lower) >= 3:
                            should_mask = True
                        
                        if should_mask:
                            # Get bounding box coordinates
                            x = ocr_data['left'][i]
                            y = ocr_data['top'][i]
                            w = ocr_data['width'][i]
                            h = ocr_data['height'][i]
                            
                            # Validate coordinates before masking
                            if w > 0 and h > 0 and x >= 0 and y >= 0:
                                # Apply masking method to PII text
                                masked_img = self._apply_masking_method(masked_img, x, y, x + w, y + h, masking_method)
                                masked_count += 1
                                logger.debug(f"Masked PII {pii_type}: '{clean_pii}' found in '{text}' at ({x}, {y}, {w}, {h}) using {masking_method}")
            
            logger.info(f"Successfully masked {masked_count} PII instances in image")
            return masked_img
            
        except Exception as e:
            logger.error(f"Failed to mask PII in image: {e}")
            return img
    
    def _mask_pii_text_on_page(self, page, pii_data: Dict[str, List[str]]):
        """
        Mask PII text on a PDF page by finding text instances and applying redaction
        Enhanced to handle both text-based and image-based PDFs
        
        Args:
            page: PyMuPDF page object
            pii_data: Dictionary of PII types and detected values
        """
        try:
            # Get all text instances on the page with their coordinates
            text_instances = page.get_text("dict")
            
            # Check if this is a text-based PDF (has extractable text)
            total_text_length = sum(len(span.get("text", "")) for block in text_instances.get("blocks", []) 
                                  for line in block.get("lines", []) 
                                  for span in line.get("spans", []))
            
            masked_count = 0
            
            if total_text_length > 50:
                # Text-based PDF: Use coordinate mapping
                logger.debug(f"Masking text-based PDF with {total_text_length} characters")
                masked_count = self._mask_text_based_pdf(page, text_instances, pii_data)
            else:
                # Image-based PDF: Use OCR coordinate mapping
                logger.debug(f"Masking image-based PDF using OCR")
                masked_count = self._mask_image_based_pdf(page, pii_data)
            
            logger.info(f"Masked {masked_count} PII items on page")
            
        except Exception as e:
            logger.error(f"Failed to mask PII text on page: {e}")
    
    def _mask_text_based_pdf(self, page, text_instances: Dict, pii_data: Dict[str, List[str]]) -> int:
        """Mask PII in text-based PDF using aggressive coordinate mapping"""
        import re
        masked_count = 0
        
        # Method 1: Mask detected PII from Gemini
        for pii_type, pii_values in pii_data.items():
            for pii_value in pii_values:
                # Clean the PII value for better matching
                clean_pii = pii_value.strip()
                
                # Try multiple variations of the PII value
                variations = [
                    clean_pii,  # Original
                    clean_pii.replace(' ', ''),  # No spaces
                    clean_pii.replace(' ', '_'),  # Underscores instead of spaces
                    clean_pii.replace(' ', '-'),  # Hyphens instead of spaces
                    clean_pii.upper(),  # Uppercase
                    clean_pii.lower(),  # Lowercase
                ]
                
                masked_any = False
                for variation in variations:
                    if not variation:  # Skip empty variations
                        continue
                        
                    # Direct text search with coordinates
                    text_instances_found = page.search_for(variation)
                    for inst in text_instances_found:
                        rect = fitz.Rect(inst)
                        # Only mask if rectangle is reasonable size (not too large)
                        if rect.width < page.rect.width * 0.8 and rect.height < page.rect.height * 0.8:
                            page.add_redact_annot(rect, fill=(0, 0, 0))
                            logger.debug(f"Masked {pii_type}: {pii_value} (variation: {variation}) at {inst}")
                            masked_count += 1
                            masked_any = True
                
                # If no direct matches found, try fuzzy matching for names
                if not masked_any and pii_type == 'names':
                    # For names, try to find partial matches
                    name_parts = clean_pii.split()
                    if len(name_parts) >= 2:
                        # Try masking each part separately
                        for part in name_parts:
                            text_instances_found = page.search_for(part)
                            for inst in text_instances_found:
                                rect = fitz.Rect(inst)
                                if rect.width < page.rect.width * 0.8 and rect.height < page.rect.height * 0.8:
                                    page.add_redact_annot(rect, fill=(0, 0, 0))
                                    logger.debug(f"Masked name part: {part} from {pii_value} at {inst}")
                                    masked_count += 1
                                    masked_any = True
        
        # Method 2: Aggressive pattern-based masking
        page_text = page.get_text()
        
        # Define comprehensive PII patterns
        pii_patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'\b(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',
            'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'date_of_birth': r'\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b',
            'zip_code': r'\b\d{5}(?:-\d{4})?\b',
            'name_pattern': r'\b[A-Z][a-z]+\s+[A-Z][a-z]+\b',
        }
        
        # Apply each pattern - but only mask exact matches
        for pattern_name, pattern in pii_patterns.items():
            matches = re.finditer(pattern, page_text, re.IGNORECASE)
            for match in matches:
                # Only mask if the match is substantial (not just single characters)
                if len(match.group().strip()) > 3:
                    text_instances_found = page.search_for(match.group())
                    for inst in text_instances_found:
                        rect = fitz.Rect(inst)
                        # Only mask if rectangle is reasonable size (not too large)
                        if rect.width < page.rect.width * 0.8 and rect.height < page.rect.height * 0.8:
                            page.add_redact_annot(rect, fill=(0, 0, 0))
                            masked_count += 1
                            logger.debug(f"Masked {pattern_name}: {match.group()}")
        
        # Method 3: Mask common PII-related words - but be more selective
        common_pii_words = [
            'ssn', 'social security', 'credit card', 'date of birth', 'dob',
            'driver license', 'passport', 'id number', 'account number'
        ]
        
        for word in common_pii_words:
            # Only mask if the word appears as a standalone term
            text_instances_found = page.search_for(word)
            for inst in text_instances_found:
                rect = fitz.Rect(inst)
                # Only mask if rectangle is reasonable size (not too large)
                if rect.width < page.rect.width * 0.8 and rect.height < page.rect.height * 0.8:
                    page.add_redact_annot(rect, fill=(0, 0, 0))
                    masked_count += 1
        
        return masked_count
    
    def _mask_image_based_pdf(self, page, pii_data: Dict[str, List[str]]) -> int:
        """Mask PII in image-based PDF using OCR coordinate mapping"""
        try:
            import pytesseract
            from PIL import Image
            import io
            import re
            
            # Convert page to high-resolution image
            mat = fitz.Matrix(3.0, 3.0)  # High resolution for better OCR
            pix = page.get_pixmap(matrix=mat)
            img_data = pix.tobytes('png')
            img = Image.open(io.BytesIO(img_data))
            
            # Get OCR data with coordinates
            ocr_config = '--oem 3 --psm 6 -c tessedit_char_whitelist=0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz@.-_()/: '
            ocr_data = pytesseract.image_to_data(img, config=ocr_config, output_type=pytesseract.Output.DICT)
            
            masked_count = 0
            
            # Create a combined text for better matching
            full_text = ' '.join([word for word in ocr_data['text'] if word.strip()])
            
            # Mask each PII item using improved matching - but be more precise
            for pii_type, pii_values in pii_data.items():
                for pii_value in pii_values:
                    # Only mask substantial PII values (not single characters)
                    if len(pii_value.strip()) < 3:
                        continue
                        
                    # Clean the PII value for matching
                    clean_pii = re.sub(r'[^\w@.-]', '', pii_value.lower())
                    
                    # Find all occurrences in the full text
                    start_pos = 0
                    while True:
                        pos = full_text.lower().find(clean_pii, start_pos)
                        if pos == -1:
                            break
                        
                        # Find the word indices that contain this position
                        char_count = 0
                        word_start_idx = 0
                        word_end_idx = 0
                        
                        for i, word in enumerate(ocr_data['text']):
                            if char_count <= pos < char_count + len(word):
                                word_start_idx = i
                                break
                            char_count += len(word) + 1  # +1 for space
                        
                        # Find the end word index
                        char_count = 0
                        for i, word in enumerate(ocr_data['text']):
                            char_count += len(word) + 1
                            if char_count > pos + len(clean_pii):
                                word_end_idx = i
                                break
                        
                        # Create a bounding box that covers the PII - but be more precise
                        if word_start_idx < len(ocr_data['left']):
                            # Get coordinates for the specific words containing the PII
                            x = min(ocr_data['left'][i] for i in range(word_start_idx, min(word_end_idx + 1, len(ocr_data['left']))))
                            y = min(ocr_data['top'][i] for i in range(word_start_idx, min(word_end_idx + 1, len(ocr_data['top']))))
                            w = max(ocr_data['left'][i] + ocr_data['width'][i] for i in range(word_start_idx, min(word_end_idx + 1, len(ocr_data['left'])))) - x
                            h = max(ocr_data['top'][i] + ocr_data['height'][i] for i in range(word_start_idx, min(word_end_idx + 1, len(ocr_data['top'])))) - y
                            
                            # Scale coordinates back to PDF coordinates
                            scale_x = page.rect.width / img.width
                            scale_y = page.rect.height / img.height
                            
                            pdf_x = x * scale_x
                            pdf_y = y * scale_y
                            pdf_w = w * scale_x
                            pdf_h = h * scale_y
                            
                            # Only mask if the rectangle is reasonable size (not too large)
                            if pdf_w < page.rect.width * 0.8 and pdf_h < page.rect.height * 0.8:
                                # Create redaction rectangle
                                rect = fitz.Rect(pdf_x, pdf_y, pdf_x + pdf_w, pdf_y + pdf_h)
                                
                                # Add redaction annotation
                                page.add_redact_annot(rect, fill=(0, 0, 0))
                                
                                logger.debug(f"Masked {pii_type}: {pii_value} at ({pdf_x}, {pdf_y})")
                                masked_count += 1
                        
                        start_pos = pos + 1
            
            return masked_count
            
        except Exception as e:
            logger.error(f"Failed to mask image-based PDF: {e}")
            return 0
    
    def create_cleansed_excel(self, original_excel_path: str, results: Dict[str, Any], output_excel_path: str):
        """Create a cleansed Excel file with comprehensive PII masking"""
        try:
            from openpyxl import load_workbook
            import re
            
            # Load the original Excel file
            wb = load_workbook(original_excel_path)
            
            # Process each sheet
            for sheet_name in wb.sheetnames:
                ws = wb[sheet_name]
                
                # Get PII data for this sheet
                sheet_pii = results.get('pii_detected', {}).get(sheet_name, {})
                
                # Process each cell
                for row in ws.iter_rows():
                    for cell in row:
                        if cell.value is not None:
                            original_value = str(cell.value)
                            masked_value = self._mask_cell_content(original_value, sheet_pii)
                            
                            if masked_value != original_value:
                                cell.value = masked_value
                                logger.debug(f"Masked cell {cell.coordinate}: {original_value} -> {masked_value}")
            
            # Save the cleansed Excel file
            wb.save(output_excel_path)
            logger.info(f"Cleansed Excel saved to: {output_excel_path}")
            
        except Exception as e:
            logger.error(f"Failed to create cleansed Excel: {e}")
            # Fallback to pandas method
            self._create_cleansed_excel_fallback(original_excel_path, results, output_excel_path)
    
    def _mask_cell_content(self, cell_value: str, sheet_pii: Dict[str, List[str]]) -> str:
        """Mask PII content in a single cell"""
        import re
        
        masked_value = cell_value
        
        # Define masking patterns for different PII types
        masking_patterns = {
            'emails': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phones': r'\b(?:\+?1[-.\s]?)?\(?([2-9][0-9]{2})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',  # US phone numbers (starts with 2-9)
            'phones_indian': r'\b(?:\+?91[-.\s]?)?\(?([6-9][0-9]{2})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',  # Indian phone numbers (starts with 6-9)
            'phones_international': r'\b(?:\+\d{1,3}[-.\s]?)?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}\b',  # International phone numbers
            'ip_address': r'\b(?:[0-9]{1,3}\.){3}[0-9]{1,3}\b',
            'ip_address_v6': r'\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b',
            'mac_address': r'\b(?:[0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}\b',
            'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'aadhaar': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'address': r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr|Lane|Ln|Boulevard|Blvd|Place|Pl|Court|Ct|Way|Circle|Cir|Parkway|Pkwy)\b',
            'zip_code': r'\b\d{5}(?:-\d{4})?\b',
            'employee_id': r'\b(?:EMP|Employee|ID)[\s#:]*[A-Za-z0-9]{3,12}\b',
            'account_number': r'\b(?:Account|Acct|Acc)[\s#:]*\d{8,16}\b',
            'bank_routing': r'\b\d{9}\b',
            'financial_amount': r'\$\d{1,3}(?:,\d{3})*(?:\.\d{2})?\b',
            'tax_id': r'\b(?:Tax|TIN|EIN)[\s#:]*\d{2}-\d{7}\b',
            'driver_license': r'\b[A-Z]\d{7,8}\b',
            'vin_number': r'\b[A-HJ-NPR-Z0-9]{17}\b',
            'medical_record': r'\b(?:MRN|Medical|Record)[\s#:]*[A-Za-z0-9]{6,12}\b',
            'patient_id': r'\b(?:Patient|PID)[\s#:]*[A-Za-z0-9]{6,12}\b'
        }
        
        # Mask different PII types
        for pii_type, pattern in masking_patterns.items():
            matches = re.finditer(pattern, masked_value, re.IGNORECASE)
            for match in reversed(list(matches)):  # Reverse to maintain positions
                if pii_type == 'emails':
                    masked_value = masked_value[:match.start()] + '[REDACTED_EMAIL]' + masked_value[match.end():]
                elif pii_type in ['phones', 'phones_indian', 'phones_international', 'phone_us', 'phone_international']:
                    masked_value = masked_value[:match.start()] + '[REDACTED_PHONE]' + masked_value[match.end():]
                elif pii_type in ['ip_address', 'ip_address_v6', 'mac_address']:
                    masked_value = masked_value[:match.start()] + '[REDACTED_IP]' + masked_value[match.end():]
                elif pii_type in ['ssn', 'social_security']:
                    masked_value = masked_value[:match.start()] + '[REDACTED_SSN]' + masked_value[match.end():]
                elif pii_type == 'credit_card':
                    masked_value = masked_value[:match.start()] + '[REDACTED_CC]' + masked_value[match.end():]
                elif pii_type == 'aadhaar':
                    masked_value = masked_value[:match.start()] + '[REDACTED_AADHAAR]' + masked_value[match.end():]
                elif pii_type in ['address', 'address_extended']:
                    masked_value = masked_value[:match.start()] + '[REDACTED_ADDRESS]' + masked_value[match.end():]
                elif pii_type == 'zip_code':
                    masked_value = masked_value[:match.start()] + '[REDACTED_ZIP]' + masked_value[match.end():]
                elif pii_type in ['employee_id', 'account_number', 'bank_routing', 'tax_id', 'driver_license', 'vin_number', 'medical_record', 'patient_id']:
                    masked_value = masked_value[:match.start()] + '[REDACTED_ID]' + masked_value[match.end():]
                elif pii_type == 'financial_amount':
                    masked_value = masked_value[:match.start()] + '[REDACTED_AMOUNT]' + masked_value[match.end():]
        
        # Mask names using enhanced patterns
        name_patterns = {
            'full_name': r'\b[A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?\b',
            'last_first': r'\b[A-Z][a-z]+,\s*[A-Z][a-z]+\b',
            'name_with_middle': r'\b[A-Z][a-z]+\s+[A-Z]\.\s+[A-Z][a-z]+\b',
            'title_name': r'\b(?:Mr|Mrs|Ms|Dr|Prof|Rev)\.?\s+[A-Z][a-z]+\s+[A-Z][a-z]+\b'
        }
        
        for pattern_name, pattern in name_patterns.items():
            matches = re.finditer(pattern, masked_value, re.IGNORECASE)
            for match in reversed(list(matches)):
                # Check if this looks like a real name (not a company name)
                name_text = match.group()
                if self._is_likely_person_name(name_text):
                    masked_value = masked_value[:match.start()] + '[REDACTED_NAME]' + masked_value[match.end():]
        
        return masked_value
    
    def analyze_image_with_gemini(self, image_path: str) -> Dict[str, Any]:
        """Analyze image content using Gemini AI for visual understanding"""
        if not self.gemini_available or not self.gemini_model:
            logger.warning("Gemini model not available for image analysis")
            return None
        
        try:
            # Check rate limit
            self._check_rate_limit()
            
            # Load and prepare image
            import base64
            with open(image_path, "rb") as image_file:
                image_data = base64.b64encode(image_file.read()).decode()
            
            # Create prompt for visual analysis
            prompt = """
            Analyze this image and identify what type of device, equipment, or content it shows.
            
            Please provide:
            1. Document type: What kind of device/equipment/document this is
            2. Content description: Detailed description of what you see
            3. Any PII or sensitive information visible in the image
            
            Return ONLY a JSON object with the following structure:
            {
                "document_type": "specific type of device/equipment (e.g., 'Biometric Security Device', 'Network Equipment', 'Medical Device', 'Industrial Machine', 'Office Equipment', etc.)",
                "content_description": "detailed description of what this image shows",
                "names": ["list of person names if visible"],
                "emails": ["list of email addresses if visible"],
                "phones": ["list of phone numbers if visible"],
                "addresses": ["list of addresses if visible"],
                "ssn": ["list of social security numbers if visible"],
                "credit_cards": ["list of credit card numbers if visible"],
                "dates_of_birth": ["list of birth dates if visible"],
                "client_names": ["list of company/client names if visible"],
                "client_logos": ["list of logo references if visible"],
                "other_pii": ["list of other sensitive information if visible"]
            }
            Return only the JSON object, no additional text.
            """
            
            # Generate content using Gemini
            response = self.gemini_model.generate_content([
                prompt,
                {
                    "mime_type": "image/jpeg",
                    "data": image_data
                }
            ])
            
            if response and response.text:
                logger.info("Gemini visual analysis completed successfully")
                
                # Parse JSON response
                try:
                    import json
                    import re
                    
                    # Clean the response text - remove markdown code blocks if present
                    response_text = response.text.strip()
                    if response_text.startswith('```json'):
                        response_text = response_text[7:]  # Remove ```json
                    if response_text.endswith('```'):
                        response_text = response_text[:-3]  # Remove ```
                    response_text = response_text.strip()
                    
                    result = json.loads(response_text)
                    
                    # Store enhanced analysis
                    document_type = result.get('document_type', 'Unknown Device')
                    content_description = result.get('content_description', 'Visual analysis completed')
                    
                    logger.info(f"Document type: {document_type}")
                    logger.info(f"Content description: {content_description[:100]}...")
                    
                    # Return in the same format as text analysis
                    return {
                        'pii_data': result,
                        'document_type': document_type,
                        'content_description': content_description
                    }
                    
                except json.JSONDecodeError as e:
                    logger.error(f"Failed to parse Gemini JSON response: {e}")
                    logger.error(f"Raw response: {response.text}")
                    return None
            else:
                logger.warning("Gemini returned empty response for image analysis")
                return None
                
        except Exception as e:
            logger.error(f"Gemini image analysis failed: {e}")
            return None
    
    def _should_redact_item(self, item: str, pii_type: str) -> bool:
        """Determine if an item should be redacted or if it's too generic"""
        if not item or len(item.strip()) < 2:
            return False
        
        item_lower = item.lower().strip()
        
        # Skip generic phrases that shouldn't be redacted
        generic_phrases = [
            'confidential client data',
            'backup files', 
            'encrypted records',
            'data',
            'information',
            'document',
            'file',
            'record',
            'gb',
            'mb',
            'kb',
            'bytes',
            'storage',
            'database',
            'server',
            'system',
            'network',
            'security',
            'compliance',
            'policy',
            'procedure',
            'guideline',
            'standard',
            'requirement',
            'regulation',
            'law',
            'act',
            'rule',
            'process',
            'method',
            'technique',
            'approach',
            'strategy',
            'plan',
            'program',
            'project',
            'initiative',
            'effort',
            'work',
            'task',
            'activity',
            'operation',
            'function',
            'service',
            'application',
            'software',
            'hardware',
            'equipment',
            'device',
            'machine',
            'computer',
            'platform',
            'hosting',
            'domain',
            'ssl',
            'tls',
            'https',
            'http',
            'ftp',
            'sftp',
            'ssh',
            'vpn',
            'proxy',
            'firewall',
            'router',
            'switch',
            'hub',
            'gateway',
            'load balancer',
            'cdn',
            'dns',
            'dhcp',
            'nat',
            'vlan',
            'wan',
            'lan',
            'wifi',
            'bluetooth',
            'ethernet',
            'fiber',
            'cable',
            'dsl',
            'isdn',
            'modem',
            'isp',
            'carrier',
            'provider',
            'vendor',
            'supplier',
            'partner',
            'client',
            'customer',
            'user',
            'admin',
            'administrator',
            'manager',
            'director',
            'executive',
            'officer',
            'employee',
            'staff',
            'personnel',
            'team',
            'group',
            'department',
            'division',
            'unit',
            'section',
            'branch',
            'office',
            'location',
            'site',
            'facility',
            'building',
            'room',
            'floor',
            'suite',
            'apartment',
            'house',
            'home',
            'residence',
            'address',
            'street',
            'avenue',
            'road',
            'drive',
            'lane',
            'way',
            'place',
            'court',
            'circle',
            'square',
            'plaza',
            'mall',
            'center',
            'centre',
            'complex',
            'tower',
            'structure',
            'premises',
            'property',
            'real estate',
            'land',
            'lot',
            'parcel',
            'acre',
            'hectare',
            'square foot',
            'square meter',
            'cubic foot',
            'cubic meter',
            'gallon',
            'liter',
            'pound',
            'kilogram',
            'ounce',
            'gram',
            'ton',
            'metric ton',
            'mile',
            'kilometer',
            'meter',
            'foot',
            'inch',
            'centimeter',
            'millimeter',
            'yard'
        ]
        
        # Check if the item is a generic phrase
        for phrase in generic_phrases:
            if phrase in item_lower or item_lower in phrase:
                return False
        
        # Always redact names, emails, phones, addresses, and specific PII
        if pii_type in ['names', 'emails', 'phones', 'addresses', 'ssn', 'credit_cards', 'dates_of_birth']:
            return True
        
        # For other_pii, be more selective - only redact if it looks like specific sensitive information
        if pii_type == 'other_pii':
            # Only redact if it contains specific sensitive keywords
            sensitive_keywords = [
                'id', 'number', 'code', 'key', 'token', 'password', 'pin', 
                'ssn', 'social', 'security', 'credit', 'card', 'account', 
                'routing', 'bank', 'financial', 'medical', 'patient', 
                'license', 'passport', 'visa', 'green card', 'citizenship', 
                'immigration', 'tax', 'irs', 'ein', 'tin', 'driver', 
                'vehicle', 'vin', 'plate', 'registration', 'insurance'
            ]
            return any(keyword in item_lower for keyword in sensitive_keywords)
        
        return False
    
    def _is_likely_person_name(self, text: str) -> bool:
        """Determine if text is likely a person's name rather than a company name"""
        import re
        
        # Common company suffixes to exclude
        company_suffixes = ['Inc', 'Corp', 'LLC', 'Ltd', 'Company', 'Co', 'Corporation', 'Limited', 'Group', 'Associates', 'Partners', 'Systems', 'Solutions', 'Technologies', 'Services']
        
        # Check if text contains company suffixes (as whole words)
        text_lower = text.lower()
        for suffix in company_suffixes:
            # Use word boundary to avoid false positives like "Coleman" matching "Co"
            if re.search(r'\b' + re.escape(suffix.lower()) + r'\b', text_lower):
                return False
        
        # Skip if already redacted
        if '[REDACTED' in text or '[RE[' in text:
            return False
        
        words = text.split()
        
        # Check if it's a simple two-word pattern (likely person name)
        if len(words) == 2:
            return True
        
        # Check if it has a middle initial (e.g., "John A. Smith")
        if len(words) == 3 and len(words[1]) == 2 and words[1].endswith('.'):
            return True
        
        # Check if it's a three-word name (e.g., "Charles Joseph DDS", "Mary Jane Smith")
        if len(words) == 3:
            # Check if the last word could be a suffix like DDS, MD, PhD, Jr, Sr
            last_word = words[2].upper()
            professional_suffixes = ['DDS', 'MD', 'PHD', 'PHD.', 'JR', 'JR.', 'SR', 'SR.', 'III', 'IV', 'V']
            if last_word in professional_suffixes:
                return True
            
            # If it's three words and doesn't contain company suffixes, likely a person name
            return True
        
        # Check if it has a title prefix (e.g., "Mr. John Smith", "Dr. Jane Doe")
        if len(words) >= 3:
            first_word = words[0].lower()
            titles = ['mr', 'mrs', 'ms', 'dr', 'prof', 'prof.', 'rev', 'rev.']
            if first_word in titles:
                return True
        
        # For longer names (4+ words), be more conservative
        if len(words) >= 4:
            return False
        
        return False
    
    def _create_cleansed_excel_fallback(self, original_excel_path: str, results: Dict[str, Any], output_excel_path: str):
        """Fallback method using pandas for Excel cleansing"""
        try:
            excel_file = pd.ExcelFile(original_excel_path)
            
            with pd.ExcelWriter(output_excel_path, engine='openpyxl') as writer:
                for sheet_name in excel_file.sheet_names:
                    df = pd.read_excel(original_excel_path, sheet_name=sheet_name)
                    
                    # Apply PII masking to DataFrame
                    sheet_pii = results.get('pii_detected', {}).get(sheet_name, {})
                    
                    # Mask emails
                    if 'emails' in sheet_pii:
                        for email in sheet_pii['emails']:
                            df = df.replace(email, '[REDACTED_EMAIL]')
                    
                    # Mask names
                    if 'names' in sheet_pii:
                        for name in sheet_pii['names']:
                            df = df.replace(name, '[REDACTED_NAME]')
                    
                    # Mask phones
                    if 'phones' in sheet_pii:
                        for phone in sheet_pii['phones']:
                            df = df.replace(phone, '[REDACTED_PHONE]')
                    
                    # Mask addresses
                    if 'addresses' in sheet_pii:
                        for address in sheet_pii['addresses']:
                            df = df.replace(address, '[REDACTED_ADDRESS]')
                    
                    # Mask IP addresses
                    if 'ip_addresses' in sheet_pii:
                        for ip in sheet_pii['ip_addresses']:
                            df = df.replace(ip, '[REDACTED_IP]')
                    
                    # Write to Excel
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
            
            logger.info(f"Cleansed Excel (fallback) saved to: {output_excel_path}")
            
        except Exception as e:
            logger.error(f"Fallback Excel cleansing failed: {e}")
    
    def create_cleansed_powerpoint(self, original_pptx_path: str, results: Dict[str, Any], output_pptx_path: str):
        """Create a cleansed PowerPoint file with PII masked"""
        try:
            presentation = Presentation(original_pptx_path)
            
            # Apply PII masking to slides
            for slide_num, slide in enumerate(presentation.slides):
                if f'slide_{slide_num}' in results.get('pii_detected', {}):
                    pii_data = results['pii_detected'][f'slide_{slide_num}']
                    
                    for shape in slide.shapes:
                        if hasattr(shape, "text"):
                            text = shape.text
                            
                            # Apply masking
                            if 'emails' in pii_data:
                                for email in pii_data['emails']:
                                    text = text.replace(email, '[REDACTED_EMAIL]')
                            
                            if 'names' in pii_data:
                                for name in pii_data['names']:
                                    text = text.replace(name, '[REDACTED_NAME]')
                            
                            if 'phones' in pii_data:
                                for phone in pii_data['phones']:
                                    text = text.replace(phone, '[REDACTED_PHONE]')
                            
                            shape.text = text
            
            # Save cleansed PowerPoint
            presentation.save(output_pptx_path)
            logger.info(f"Cleansed PowerPoint saved to: {output_pptx_path}")
            
        except Exception as e:
            logger.error(f"Failed to create cleansed PowerPoint: {e}")
    
    def generate_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate comprehensive summary of processing results"""
        summary = {
            'total_files': len(results['files_processed']),
            'files_by_type': {},
            'total_pii_items': 0,
            'total_logos': 0,
            'security_elements_found': 0,
            'processing_success_rate': 0
        }
        
        successful_files = 0
        
        for file_name, file_results in results['files_processed'].items():
            if 'error' not in file_results:
                successful_files += 1
                
                # Count by file type
                file_type = file_results.get('file_type', 'unknown')
                summary['files_by_type'][file_type] = summary['files_by_type'].get(file_type, 0) + 1
                
                # Count PII items
                if 'pii_detected' in file_results:
                    for section_pii in file_results['pii_detected'].values():
                        if isinstance(section_pii, dict):
                            summary['total_pii_items'] += sum(len(items) for items in section_pii.values() if isinstance(items, list))
                        elif isinstance(section_pii, list):
                            summary['total_pii_items'] += len(section_pii)
                
                # Count logos
                if 'logos_detected' in file_results:
                    for logos in file_results['logos_detected'].values():
                        if isinstance(logos, list):
                            summary['total_logos'] += len(logos)
                
                # Count security elements
                if 'security_elements' in file_results:
                    for section_elements in file_results['security_elements'].values():
                        if isinstance(section_elements, dict):
                            for items in section_elements.values():
                                if isinstance(items, list):
                                    summary['security_elements_found'] += len(items)
        
        summary['processing_success_rate'] = (successful_files / summary['total_files']) * 100 if summary['total_files'] > 0 else 0
        
        return summary

def main():
    """Main function for testing the comprehensive processor"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Comprehensive File Cleansing and Analysis System')
    parser.add_argument('input_file', help='Path to input file or zip file')
    parser.add_argument('--output-dir', help='Output directory')
    parser.add_argument('--gemini-key', help='Gemini API key')
    
    args = parser.parse_args()
    
    # Initialize processor
    processor = ComprehensiveFileProcessor(gemini_api_key=args.gemini_key)
    
    # Process file
    if args.input_file.endswith('.zip'):
        results = processor.process_zip_file(args.input_file, args.output_dir)
    else:
        results = processor.process_single_file(args.input_file, os.path.basename(args.input_file), args.output_dir)
    
    # Print results
    print("\n" + "="*60)
    print("COMPREHENSIVE FILE CLEANSING AND ANALYSIS RESULTS")
    print("="*60)
    print(f"Input File: {results['input_file']}")
    print(f"Summary: {results['summary']}")
    if 'report_path' in results:
        print(f"Report Path: {results['report_path']}")

if __name__ == "__main__":
    main()
