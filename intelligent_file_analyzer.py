#!/usr/bin/env python3
"""
Intelligent File Content Analyzer
Actually reads and analyzes file content instead of using templates
"""

import os
import json
import pandas as pd
import PyPDF2
import docx
from datetime import datetime
from pathlib import Path
import logging
from typing import Dict, List, Any, Optional
from PIL import Image
import pytesseract

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class IntelligentFileAnalyzer:
    def __init__(self, gemini_api_key: str = None):
        """Initialize the intelligent file analyzer with optional Gemini AI integration"""
        self.supported_types = {
            '.xlsx': self._analyze_excel,
            '.xls': self._analyze_excel,
            '.csv': self._analyze_csv,
            '.pdf': self._analyze_pdf,
            '.docx': self._analyze_docx,
            '.doc': self._analyze_docx,
            '.txt': self._analyze_text,
            '.json': self._analyze_json,
            '.xml': self._analyze_xml,
            '.jpg': self._analyze_image,
            '.jpeg': self._analyze_image,
            '.png': self._analyze_image,
            '.bmp': self._analyze_image,
            '.tiff': self._analyze_image,
            '.gif': self._analyze_image
        }
        
        # Initialize Gemini AI if API key provided
        self.gemini_model = None
        self.gemini_available = False
        if gemini_api_key:
            self._setup_gemini(gemini_api_key)
    
    def _setup_gemini(self, api_key: str):
        """Setup Gemini AI for enhanced analysis"""
        try:
            import google.generativeai as genai
            genai.configure(api_key=api_key)
            
            # Try different model names in order of preference
            model_names = ['gemini-2.0-flash-exp', 'gemini-1.5-flash', 'gemini-1.5-pro']
            
            for model_name in model_names:
                try:
                    self.gemini_model = genai.GenerativeModel(model_name)
                    self.gemini_available = True
                    logger.info(f"Gemini AI configured successfully with model: {model_name}")
                    break
                except Exception as model_error:
                    logger.debug(f"Failed to load model {model_name}: {model_error}")
                    continue
            
            if not self.gemini_available:
                logger.warning("Failed to configure any Gemini model")
                
        except ImportError:
            logger.warning("google-generativeai not installed - Gemini features disabled")
        except Exception as e:
            logger.warning(f"Failed to setup Gemini: {e}")
            self.gemini_available = False
    
    def analyze_file(self, file_path: str) -> Dict[str, Any]:
        """
        Analyze a file by actually reading its content
        
        Args:
            file_path: Path to the file to analyze
            
        Returns:
            Dictionary with detailed analysis
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            return {
                'file_name': file_path.stem,
                'file_type': file_path.suffix,
                'file_description': 'File not found',
                'key_findings': ['File does not exist at the specified path'],
                'error': 'File not found'
            }
        
        file_ext = file_path.suffix.lower()
        
        # Get basic file info
        file_size = file_path.stat().st_size
        file_name = file_path.stem
        
        logger.info(f"Analyzing file: {file_name}{file_ext} ({file_size} bytes)")
        
        # Analyze based on file type
        if file_ext in self.supported_types:
            try:
                analysis = self.supported_types[file_ext](file_path)
                analysis.update({
                    'file_name': file_name,
                    'file_type': file_ext,
                    'file_size': file_size,
                    'analysis_timestamp': datetime.now().isoformat()
                })
                return analysis
            except Exception as e:
                logger.error(f"Error analyzing {file_name}: {str(e)}")
                return self._create_error_analysis(file_name, file_ext, str(e))
        else:
            return self._create_unsupported_analysis(file_name, file_ext)
    
    def _analyze_excel(self, file_path: Path) -> Dict[str, Any]:
        """Analyze Excel files by reading actual content"""
        try:
            # Read Excel file
            excel_file = pd.ExcelFile(file_path)
            sheet_names = excel_file.sheet_names
            
            content_summary = []
            total_rows = 0
            total_columns = 0
            
            for sheet_name in sheet_names:
                df = pd.read_excel(file_path, sheet_name=sheet_name)
                rows, cols = df.shape
                total_rows += rows
                total_columns = max(total_columns, cols)
                
                # Get column names
                columns = df.columns.tolist()
                
                # Get sample data (first few rows)
                sample_data = df.head(3).to_dict('records')
                
                content_summary.append({
                    'sheet_name': sheet_name,
                    'rows': rows,
                    'columns': cols,
                    'column_names': columns,
                    'sample_data': sample_data
                })
            
            # Generate intelligent description
            description = self._generate_excel_description(content_summary, total_rows, total_columns)
            
            # Generate key findings
            findings = self._generate_excel_findings(content_summary)
            
            return {
                'file_description': description,
                'key_findings': findings,
                'analysis_method': 'Excel Content Analysis',
                'content_details': {
                    'total_sheets': len(sheet_names),
                    'sheet_names': sheet_names,
                    'total_rows': total_rows,
                    'max_columns': total_columns,
                    'sheets_summary': content_summary
                }
            }
            
        except Exception as e:
            logger.error(f"Error reading Excel file: {str(e)}")
            raise e
    
    def _analyze_csv(self, file_path: Path) -> Dict[str, Any]:
        """Analyze CSV files"""
        try:
            df = pd.read_csv(file_path)
            rows, cols = df.shape
            
            # Get column names and sample data
            columns = df.columns.tolist()
            sample_data = df.head(5).to_dict('records')
            
            description = f"CSV data file containing {rows} rows and {cols} columns"
            findings = [
                f"Contains {rows} data records",
                f"Has {cols} data fields: {', '.join(columns[:5])}{'...' if len(columns) > 5 else ''}",
                "Data appears to be structured in tabular format"
            ]
            
            return {
                'file_description': description,
                'key_findings': findings,
                'analysis_method': 'CSV Content Analysis',
                'content_details': {
                    'rows': rows,
                    'columns': cols,
                    'column_names': columns,
                    'sample_data': sample_data
                }
            }
            
        except Exception as e:
            logger.error(f"Error reading CSV file: {str(e)}")
            raise e
    
    def _analyze_pdf(self, file_path: Path) -> Dict[str, Any]:
        """Analyze PDF files"""
        try:
            text_content = ""
            num_pages = 0
            
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                num_pages = len(pdf_reader.pages)
                
                for page_num in range(min(num_pages, 5)):  # Read first 5 pages
                    page = pdf_reader.pages[page_num]
                    text_content += page.extract_text() + "\n"
            
            # Clean and analyze text
            text_content = text_content.strip()
            word_count = len(text_content.split()) if text_content else 0
            
            description = f"PDF document with {num_pages} pages containing {word_count} words"
            
            findings = [
                f"Document has {num_pages} pages",
                f"Contains approximately {word_count} words",
                "Text content extracted for analysis"
            ]
            
            # Add content-specific findings
            if text_content:
                content_analysis = self._analyze_text_content(text_content)
                findings.extend(content_analysis)
            
            return {
                'file_description': description,
                'key_findings': findings,
                'analysis_method': 'PDF Content Analysis',
                'content_details': {
                    'pages': num_pages,
                    'word_count': word_count,
                    'text_preview': text_content[:500] + "..." if len(text_content) > 500 else text_content
                }
            }
            
        except Exception as e:
            logger.error(f"Error reading PDF file: {str(e)}")
            raise e
    
    def _analyze_docx(self, file_path: Path) -> Dict[str, Any]:
        """Analyze Word documents"""
        try:
            doc = docx.Document(file_path)
            
            # Extract text from all paragraphs
            text_content = ""
            for paragraph in doc.paragraphs:
                text_content += paragraph.text + "\n"
            
            # Extract text from tables
            table_content = ""
            for table in doc.tables:
                for row in table.rows:
                    for cell in row.cells:
                        table_content += cell.text + " "
                    table_content += "\n"
            
            full_content = text_content + table_content
            word_count = len(full_content.split()) if full_content else 0
            
            description = f"Word document containing {word_count} words"
            
            findings = [
                f"Document contains {word_count} words",
                f"Has {len(doc.paragraphs)} paragraphs",
                f"Contains {len(doc.tables)} tables"
            ]
            
            if full_content:
                content_analysis = self._analyze_text_content(full_content)
                findings.extend(content_analysis)
            
            return {
                'file_description': description,
                'key_findings': findings,
                'analysis_method': 'Word Document Analysis',
                'content_details': {
                    'word_count': word_count,
                    'paragraphs': len(doc.paragraphs),
                    'tables': len(doc.tables),
                    'text_preview': full_content[:500] + "..." if len(full_content) > 500 else full_content
                }
            }
            
        except Exception as e:
            logger.error(f"Error reading Word document: {str(e)}")
            raise e
    
    def _analyze_text(self, file_path: Path) -> Dict[str, Any]:
        """Analyze text files"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                content = file.read()
            
            lines = content.split('\n')
            word_count = len(content.split())
            
            description = f"Text file with {len(lines)} lines and {word_count} words"
            
            findings = [
                f"Contains {len(lines)} lines",
                f"Has {word_count} words",
                "Plain text content"
            ]
            
            if content:
                content_analysis = self._analyze_text_content(content)
                findings.extend(content_analysis)
            
            return {
                'file_description': description,
                'key_findings': findings,
                'analysis_method': 'Text File Analysis',
                'content_details': {
                    'lines': len(lines),
                    'word_count': word_count,
                    'text_preview': content[:500] + "..." if len(content) > 500 else content
                }
            }
            
        except Exception as e:
            logger.error(f"Error reading text file: {str(e)}")
            raise e
    
    def _analyze_json(self, file_path: Path) -> Dict[str, Any]:
        """Analyze JSON files"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                data = json.load(file)
            
            # Analyze JSON structure
            if isinstance(data, dict):
                keys = list(data.keys())
                description = f"JSON object with {len(keys)} properties"
                findings = [
                    f"Contains {len(keys)} properties",
                    f"Keys: {', '.join(keys[:5])}{'...' if len(keys) > 5 else ''}"
                ]
            elif isinstance(data, list):
                description = f"JSON array with {len(data)} items"
                findings = [
                    f"Contains {len(data)} array items",
                    f"Array of {type(data[0]).__name__ if data else 'unknown'} objects"
                ]
            else:
                description = f"JSON file containing {type(data).__name__} data"
                findings = [f"Contains {type(data).__name__} data"]
            
            return {
                'file_description': description,
                'key_findings': findings,
                'analysis_method': 'JSON Structure Analysis',
                'content_details': {
                    'data_type': type(data).__name__,
                    'structure': str(data)[:200] + "..." if len(str(data)) > 200 else str(data)
                }
            }
            
        except Exception as e:
            logger.error(f"Error reading JSON file: {str(e)}")
            raise e
    
    def _analyze_xml(self, file_path: Path) -> Dict[str, Any]:
        """Analyze XML files"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as file:
                content = file.read()
            
            # Basic XML analysis
            lines = content.split('\n')
            word_count = len(content.split())
            
            description = f"XML document with {len(lines)} lines and {word_count} words"
            
            findings = [
                f"Contains {len(lines)} lines",
                f"Has {word_count} words",
                "Structured XML markup"
            ]
            
            return {
                'file_description': description,
                'key_findings': findings,
                'analysis_method': 'XML Structure Analysis',
                'content_details': {
                    'lines': len(lines),
                    'word_count': word_count,
                    'xml_preview': content[:500] + "..." if len(content) > 500 else content
                }
            }
            
        except Exception as e:
            logger.error(f"Error reading XML file: {str(e)}")
            raise e
    
    def _analyze_image(self, file_path: Path) -> Dict[str, Any]:
        """Analyze image files using OCR to extract text"""
        try:
            # Open image and extract text using OCR
            image = Image.open(file_path)
            
            # Get image dimensions
            width, height = image.size
            
            # Extract text using OCR
            ocr_text = pytesseract.image_to_string(image)
            
            # Clean and analyze text
            ocr_text = ocr_text.strip()
            word_count = len(ocr_text.split()) if ocr_text else 0
            line_count = len(ocr_text.split('\n')) if ocr_text else 0
            
            # Generate description based on content
            if word_count > 0:
                description = f"Image file ({width}x{height} pixels) containing {word_count} words extracted via OCR"
            else:
                description = f"Image file ({width}x{height} pixels) with no readable text content"
            
            findings = [
                f"Image dimensions: {width}x{height} pixels",
                f"OCR extracted {word_count} words from {line_count} lines"
            ]
            
            # Add content-specific findings
            if ocr_text:
                content_analysis = self._analyze_text_content(ocr_text)
                findings.extend(content_analysis)
                findings.append("Text content extracted using Optical Character Recognition (OCR)")
                
                # Use Gemini AI for enhanced content analysis if available
                if self.gemini_available and self.gemini_model:
                    try:
                        gemini_analysis = self._analyze_with_gemini(ocr_text, file_path)
                        if gemini_analysis:
                            findings.extend(gemini_analysis)
                            findings.append("AI-powered content analysis completed")
                    except Exception as e:
                        logger.warning(f"Gemini analysis failed: {e}")
                        # Fallback to rule-based analysis
                        self._add_rule_based_findings(findings, ocr_text)
                else:
                    # Fallback to rule-based analysis
                    self._add_rule_based_findings(findings, ocr_text)
                    
            else:
                findings.append("No readable text content detected in image")
                findings.append("Image may contain only visual elements or graphics")
                
                # Try Gemini analysis even without OCR text for visual analysis
                if self.gemini_available and self.gemini_model:
                    try:
                        visual_analysis = self._analyze_image_with_gemini(file_path)
                        if visual_analysis:
                            findings.extend(visual_analysis)
                    except Exception as e:
                        logger.warning(f"Gemini visual analysis failed: {e}")
            
            return {
                'file_description': description,
                'key_findings': findings,
                'analysis_method': 'OCR Image Analysis',
                'content_details': {
                    'image_dimensions': f"{width}x{height}",
                    'word_count': word_count,
                    'line_count': line_count,
                    'ocr_text': ocr_text[:500] + "..." if len(ocr_text) > 500 else ocr_text,
                    'has_text': word_count > 0
                }
            }
            
        except Exception as e:
            logger.error(f"Error analyzing image file: {str(e)}")
            # Fallback to basic image analysis
            try:
                image = Image.open(file_path)
                width, height = image.size
                
                return {
                    'file_description': f"Image file ({width}x{height} pixels) - OCR analysis failed",
                    'key_findings': [
                        f"Image dimensions: {width}x{height} pixels",
                        "OCR analysis failed - unable to extract text",
                        "Manual review recommended for text content"
                    ],
                    'analysis_method': 'Basic Image Analysis',
                    'content_details': {
                        'image_dimensions': f"{width}x{height}",
                        'ocr_error': str(e)
                    }
                }
            except Exception as e2:
                logger.error(f"Error in fallback image analysis: {str(e2)}")
                raise e
    
    def _generate_excel_description(self, content_summary: List[Dict], total_rows: int, total_columns: int) -> str:
        """Generate intelligent description for Excel files"""
        if len(content_summary) == 1:
            sheet = content_summary[0]
            return f"Excel spreadsheet with {total_rows} rows and {total_columns} columns containing data about {', '.join(sheet['column_names'][:3])}"
        else:
            return f"Excel workbook with {len(content_summary)} sheets containing {total_rows} total rows of data"
    
    def _generate_excel_findings(self, content_summary: List[Dict]) -> List[str]:
        """Generate intelligent findings for Excel files"""
        findings = []
        
        for sheet in content_summary:
            findings.append(f"Sheet '{sheet['sheet_name']}': {sheet['rows']} rows × {sheet['columns']} columns")
            
            # Analyze column names for content type
            columns = sheet['column_names']
            if any('name' in col.lower() for col in columns):
                findings.append("Contains personal/name information")
            if any('email' in col.lower() for col in columns):
                findings.append("Contains email addresses")
            if any('phone' in col.lower() for col in columns):
                findings.append("Contains phone numbers")
            if any('date' in col.lower() for col in columns):
                findings.append("Contains date information")
            if any('amount' in col.lower() or 'price' in col.lower() or 'cost' in col.lower() for col in columns):
                findings.append("Contains financial/amount data")
        
        return findings[:8]  # Limit to 8 findings
    
    def _analyze_text_content(self, content: str) -> List[str]:
        """Analyze text content for specific patterns"""
        findings = []
        content_lower = content.lower()
        
        # Check for common data types
        if '@' in content and any(domain in content_lower for domain in ['.com', '.org', '.net', '.edu']):
            findings.append("Contains email addresses")
        
        if any(phone_pattern in content for phone_pattern in ['(', ')', '-', '+1']):
            findings.append("Contains phone numbers")
        
        if any(date_pattern in content_lower for date_pattern in ['january', 'february', 'march', 'april', 'may', 'june', 'july', 'august', 'september', 'october', 'november', 'december']):
            findings.append("Contains date information")
        
        if any(ssn_pattern in content for ssn_pattern in ['###-##-####', '### ## ####']):
            findings.append("Contains SSN patterns")
        
        if any(amount_pattern in content for amount_pattern in ['$', 'USD', 'dollar', 'amount', 'price', 'cost']):
            findings.append("Contains financial information")
        
        return findings
    
    def _analyze_with_gemini(self, ocr_text: str, file_path: Path) -> List[str]:
        """Use Gemini AI to analyze OCR text content"""
        try:
            prompt = f"""
            Analyze this OCR-extracted text from an image file and provide security-focused insights:
            
            File: {file_path.name}
            OCR Text: {ocr_text[:1000]}
            
            Please provide 3-5 specific findings about:
            1. Document type and purpose
            2. Security implications
            3. Sensitive information present
            4. Compliance considerations
            
            Format each finding as a bullet point starting with "•".
            Focus on security and privacy aspects.
            """
            
            response = self.gemini_model.generate_content(prompt)
            analysis_text = response.text.strip()
            
            # Parse Gemini response into findings
            findings = []
            for line in analysis_text.split('\n'):
                line = line.strip()
                if line.startswith('•'):
                    findings.append(line[1:].strip())
                elif line and not line.startswith('#'):
                    findings.append(line)
            
            return findings[:5]  # Limit to 5 findings
            
        except Exception as e:
            logger.warning(f"Gemini text analysis failed: {e}")
            return []
    
    def _analyze_image_with_gemini(self, file_path: Path) -> List[str]:
        """Use Gemini AI to analyze image content visually"""
        try:
            # For now, return basic visual analysis
            # In the future, this could use Gemini's vision capabilities
            findings = [
                "Visual content analysis recommended",
                "Manual review suggested for non-text elements"
            ]
            return findings
            
        except Exception as e:
            logger.warning(f"Gemini visual analysis failed: {e}")
            return []
    
    def _add_rule_based_findings(self, findings: List[str], ocr_text: str):
        """Add rule-based findings as fallback when Gemini is not available"""
        # Add more specific findings based on OCR content
        if any(word in ocr_text.lower() for word in ['logo', 'brand', 'company']):
            findings.append("Contains branding or company information")
        if any(word in ocr_text.lower() for word in ['certificate', 'cert', 'diploma']):
            findings.append("Appears to be a certificate or diploma")
        if any(word in ocr_text.lower() for word in ['invoice', 'bill', 'receipt']):
            findings.append("Appears to be a financial document")
        if any(word in ocr_text.lower() for word in ['id', 'passport', 'license']):
            findings.append("Appears to be an identity document")
        if any(word in ocr_text.lower() for word in ['report', 'analysis', 'summary']):
            findings.append("Appears to be a report or analysis document")
    
    def _create_error_analysis(self, file_name: str, file_ext: str, error_msg: str) -> Dict[str, Any]:
        """Create analysis for files that couldn't be processed"""
        return {
            'file_name': file_name,
            'file_type': file_ext,
            'file_description': f'Error processing {file_ext} file',
            'key_findings': [
                f'Unable to process file: {error_msg}',
                'Manual review recommended',
                'Check file format and accessibility'
            ],
            'error': error_msg,
            'analysis_method': 'Error Analysis'
        }
    
    def _create_unsupported_analysis(self, file_name: str, file_ext: str) -> Dict[str, Any]:
        """Create analysis for unsupported file types"""
        return {
            'file_name': file_name,
            'file_type': file_ext,
            'file_description': f'Unsupported file type: {file_ext}',
            'key_findings': [
                f'File type {file_ext} is not currently supported',
                'Manual review required',
                'Consider converting to supported format'
            ],
            'analysis_method': 'Unsupported File Type'
        }
    
    def analyze_multiple_files(self, file_paths: List[str]) -> List[Dict[str, Any]]:
        """Analyze multiple files"""
        analyses = []
        
        logger.info(f"Analyzing {len(file_paths)} files...")
        
        for i, file_path in enumerate(file_paths, 1):
            logger.info(f"Processing file {i}/{len(file_paths)}: {file_path}")
            
            if os.path.exists(file_path):
                analysis = self.analyze_file(file_path)
                analyses.append(analysis)
            else:
                logger.warning(f"File not found: {file_path}")
                analyses.append({
                    'file_name': Path(file_path).stem,
                    'file_type': Path(file_path).suffix,
                    'file_description': 'File not found',
                    'key_findings': ['File does not exist at the specified path'],
                    'error': 'File not found'
                })
        
        return analyses
    
    def format_analysis_table(self, analyses: List[Dict[str, Any]]) -> str:
        """Format analysis results as a table"""
        table = "Intelligent File Analysis Results\n"
        table += "=" * 80 + "\n\n"
        
        for analysis in analyses:
            table += f"File Name: {analysis['file_name']}\n"
            table += f"File Type: {analysis['file_type']}\n"
            table += f"File Description: {analysis['file_description']}\n"
            table += f"Analysis Method: {analysis.get('analysis_method', 'Unknown')}\n"
            
            if 'file_size' in analysis:
                table += f"File Size: {analysis['file_size']} bytes\n"
            
            table += f"Key Findings:\n"
            
            for finding in analysis['key_findings']:
                table += f"• {finding}\n"
            
            if 'error' in analysis:
                table += f"⚠️ Error: {analysis['error']}\n"
            
            table += "\n" + "-" * 40 + "\n\n"
        
        return table
    
    def save_analysis_report(self, analyses: List[Dict[str, Any]], output_path: str = "intelligent_file_analysis_report.txt"):
        """Save analysis report to file"""
        report = self.format_analysis_table(analyses)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        logger.info(f"Analysis report saved to: {output_path}")
        return output_path
    
    def save_json_report(self, analyses: List[Dict[str, Any]], output_path: str = "intelligent_file_analysis_report.json"):
        """Save analysis report as JSON"""
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(analyses, f, indent=2, ensure_ascii=False)
        
        logger.info(f"JSON analysis report saved to: {output_path}")
        return output_path

def main():
    """Main function to demonstrate intelligent file analysis"""
    print("=" * 80)
    print("INTELLIGENT FILE CONTENT ANALYZER")
    print("=" * 80)
    
    # Initialize analyzer
    analyzer = IntelligentFileAnalyzer()
    
    # Look for files to analyze
    print("\n🔍 Looking for files to analyze...")
    
    # Find files in the directory
    files_to_analyze = []
    for ext in ['.xlsx', '.xls', '.csv', '.pdf', '.docx', '.txt', '.json', '.jpg', '.jpeg', '.png']:
        files_to_analyze.extend(Path('.').glob(f'*{ext}'))
    
    if files_to_analyze:
        print(f"📁 Found {len(files_to_analyze)} files to analyze")
        
        # Analyze files
        analyses = analyzer.analyze_multiple_files([str(f) for f in files_to_analyze])
        
        if analyses:
            print(f"\n📊 Analysis completed for {len(analyses)} files")
            
            # Display results
            table_output = analyzer.format_analysis_table(analyses)
            print("\n" + table_output)
            
            # Save reports
            analyzer.save_analysis_report(analyses, "intelligent_file_analysis_report.txt")
            analyzer.save_json_report(analyses, "intelligent_file_analysis_report.json")
        else:
            print("❌ No files were successfully analyzed")
    else:
        print("📁 No supported files found in current directory")
        print("💡 Supported formats: .xlsx, .xls, .csv, .pdf, .docx, .txt, .json, .jpg, .jpeg, .png")

if __name__ == "__main__":
    main()
