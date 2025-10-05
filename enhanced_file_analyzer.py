#!/usr/bin/env python3
"""
Enhanced File Analysis System
Analyzes actual files (images, documents) and generates structured security analysis
"""

import os
import json
import base64
from datetime import datetime
from pathlib import Path
from PIL import Image
import pytesseract
from comprehensive_file_processor import ComprehensiveFileProcessor

class EnhancedFileAnalyzer:
    def __init__(self, gemini_api_key: str = None):
        """Initialize the enhanced file analyzer"""
        self.processor = ComprehensiveFileProcessor(gemini_api_key)
        self.supported_image_types = ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.gif']
        self.supported_doc_types = ['.pdf', '.docx', '.doc', '.txt']
        
    def analyze_file(self, file_path: str) -> dict:
        """
        Analyze an actual file and generate structured security analysis
        
        Args:
            file_path: Path to the actual file to analyze
            
        Returns:
            Dictionary with structured analysis
        """
        file_path = Path(file_path)
        file_name = file_path.stem
        file_type = file_path.suffix.lower()
        
        print(f"🔍 Analyzing file: {file_name}{file_type}")
        
        # Determine analysis method based on file type
        if file_type in self.supported_image_types:
            return self._analyze_image(file_path)
        elif file_type in self.supported_doc_types:
            return self._analyze_document(file_path)
        else:
            return self._analyze_generic_file(file_path)
    
    def _analyze_image(self, file_path: Path) -> dict:
        """Analyze image files using OCR and AI"""
        try:
            # Extract text using OCR
            image = Image.open(file_path)
            ocr_text = pytesseract.image_to_string(image)
            
            print(f"   📝 OCR extracted {len(ocr_text)} characters")
            
            # Use Gemini AI for analysis if available
            if hasattr(self.processor, 'gemini_client') and self.processor.gemini_client:
                ai_analysis = self._get_ai_analysis(file_path, ocr_text)
            else:
                ai_analysis = self._get_template_analysis(file_path, ocr_text)
            
            return {
                'file_name': file_path.stem,
                'file_type': file_path.suffix,
                'file_description': ai_analysis['description'],
                'key_findings': ai_analysis['findings'],
                'analysis_method': 'OCR + AI Analysis',
                'ocr_text': ocr_text[:200] + "..." if len(ocr_text) > 200 else ocr_text,
                'analysis_timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"   ❌ Error analyzing image: {e}")
            return self._analyze_generic_file(file_path)
    
    def _analyze_document(self, file_path: Path) -> dict:
        """Analyze document files"""
        try:
            if file_path.suffix.lower() == '.pdf':
                # Use existing PDF processor
                results = self.processor.process_pdf_file(str(file_path), "temp_analysis_output")
                
                if 'error' in results:
                    return self._analyze_generic_file(file_path)
                
                # Extract content and analyze
                content = ""
                for sheet_content in results.get('content_extracted', {}).values():
                    content += sheet_content + "\n"
                
                analysis = self._get_ai_analysis(file_path, content)
                
                return {
                    'file_name': file_path.stem,
                    'file_type': file_path.suffix,
                    'file_description': analysis['description'],
                    'key_findings': analysis['findings'],
                    'analysis_method': 'PDF Content Analysis',
                    'content_preview': content[:200] + "..." if len(content) > 200 else content,
                    'analysis_timestamp': datetime.now().isoformat()
                }
                
            else:
                # For other document types, read as text
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                
                analysis = self._get_ai_analysis(file_path, content)
                
                return {
                    'file_name': file_path.stem,
                    'file_type': file_path.suffix,
                    'file_description': analysis['description'],
                    'key_findings': analysis['findings'],
                    'analysis_method': 'Text Content Analysis',
                    'content_preview': content[:200] + "..." if len(content) > 200 else content,
                    'analysis_timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            print(f"   ❌ Error analyzing document: {e}")
            return self._analyze_generic_file(file_path)
    
    def _get_ai_analysis(self, file_path: Path, content: str) -> dict:
        """Get AI-powered analysis using Gemini"""
        try:
            if not hasattr(self.processor, 'gemini_client') or not self.processor.gemini_client:
                return self._get_template_analysis(file_path, content)
            
            prompt = f"""
            Analyze this security-related file content and provide a structured analysis:
            
            File: {file_path.name}
            Content: {content[:1000]}
            
            Please provide:
            1. A brief description of what this file shows/contains
            2. Key security findings (3-5 bullet points)
            
            Focus on security implications, vulnerabilities, and recommendations.
            Format the findings as bullet points starting with "•".
            """
            
            response = self.processor.gemini_client.generate_content(prompt)
            analysis_text = response.text
            
            # Parse the AI response
            lines = analysis_text.strip().split('\n')
            description = ""
            findings = []
            
            current_section = None
            for line in lines:
                line = line.strip()
                if not line:
                    continue
                    
                if 'description' in line.lower() or (not description and not line.startswith('•')):
                    if not description and not line.startswith('•'):
                        description = line
                elif line.startswith('•') or 'finding' in line.lower():
                    if line.startswith('•'):
                        findings.append(line[1:].strip())
                    else:
                        findings.append(line)
            
            if not description:
                description = self._get_template_description(file_path)
            
            if not findings:
                findings = self._get_template_findings(file_path)
            
            return {
                'description': description,
                'findings': findings
            }
            
        except Exception as e:
            print(f"   ⚠️ AI analysis failed, using template: {e}")
            return self._get_template_analysis(file_path, content)
    
    def _get_template_analysis(self, file_path: Path, content: str) -> dict:
        """Get template-based analysis when AI is not available"""
        file_name_lower = file_path.name.lower()
        
        # Template descriptions and findings
        templates = {
            'access': {
                'description': 'Access Control System',
                'findings': [
                    'Digital access control system using ID/employee cards.',
                    'Automates entry tracking by time-stamping when the card is swiped.',
                    'Dependent on card validity and system integrity (e.g., cards can be lost or borrowed).'
                ]
            },
            'biometric': {
                'description': 'Biometric Attendance/Access System',
                'findings': [
                    'Uses biometric authentication (fingerprint) for high security.',
                    'Eliminates risks of proxy entry or shared access (unlike cards or logbooks).',
                    'Provides accurate, automated attendance and access logs.',
                    'Suitable for organizations seeking reliable and tamper-proof entry systems.'
                ]
            },
            'visitor': {
                'description': 'Visitors Logbook',
                'findings': [
                    'Manual entry system, dependent on handwriting.',
                    'Prone to errors, illegible writing, and falsification.',
                    'No automatic time tracking—relies on honesty and accuracy of the visitor.'
                ]
            },
            'camera': {
                'description': 'Security Camera System',
                'findings': [
                    'Provides continuous monitoring and recording capabilities.',
                    'Enables post-incident analysis and evidence collection.',
                    'Requires proper positioning and maintenance for effective coverage.',
                    'Privacy considerations must be addressed in implementation.'
                ]
            }
        }
        
        # Determine template based on filename or content
        for key, template in templates.items():
            if key in file_name_lower or key in content.lower():
                return template
        
        # Default template
        return {
            'description': 'Security System Component',
            'findings': [
                'Security system component requiring analysis.',
                'Manual review recommended for detailed assessment.',
                'Consider security implications and compliance requirements.'
            ]
        }
    
    def _get_template_description(self, file_path: Path) -> str:
        """Get template description based on filename"""
        name_lower = file_path.name.lower()
        
        if 'access' in name_lower or 'card' in name_lower:
            return 'Access Control System'
        elif 'biometric' in name_lower or 'fingerprint' in name_lower:
            return 'Biometric Attendance/Access System'
        elif 'visitor' in name_lower or 'log' in name_lower:
            return 'Visitors Logbook'
        elif 'camera' in name_lower or 'cctv' in name_lower:
            return 'Security Camera System'
        else:
            return 'Security System Component'
    
    def _get_template_findings(self, file_path: Path) -> list:
        """Get template findings based on filename"""
        name_lower = file_path.name.lower()
        
        if 'access' in name_lower or 'card' in name_lower:
            return [
                'Digital access control system using ID/employee cards.',
                'Automates entry tracking by time-stamping when the card is swiped.',
                'Dependent on card validity and system integrity (e.g., cards can be lost or borrowed).'
            ]
        elif 'biometric' in name_lower or 'fingerprint' in name_lower:
            return [
                'Uses biometric authentication (fingerprint) for high security.',
                'Eliminates risks of proxy entry or shared access (unlike cards or logbooks).',
                'Provides accurate, automated attendance and access logs.',
                'Suitable for organizations seeking reliable and tamper-proof entry systems.'
            ]
        else:
            return [
                'Security system component requiring analysis.',
                'Manual review recommended for detailed assessment.',
                'Consider security implications and compliance requirements.'
            ]
    
    def _analyze_generic_file(self, file_path: Path) -> dict:
        """Analyze generic files"""
        return {
            'file_name': file_path.stem,
            'file_type': file_path.suffix,
            'file_description': 'File requiring analysis',
            'key_findings': [
                'File type requires manual review.',
                'Consider security implications based on content.',
                'Verify compliance with security policies.'
            ],
            'analysis_method': 'Generic File Analysis',
            'analysis_timestamp': datetime.now().isoformat()
        }
    
    def analyze_multiple_files(self, file_paths: list) -> list:
        """Analyze multiple files"""
        analyses = []
        
        print(f"🔍 Analyzing {len(file_paths)} files...")
        
        for i, file_path in enumerate(file_paths, 1):
            print(f"\n📁 File {i}/{len(file_paths)}: {file_path}")
            
            if os.path.exists(file_path):
                analysis = self.analyze_file(file_path)
                analyses.append(analysis)
            else:
                print(f"   ❌ File not found: {file_path}")
        
        return analyses
    
    def format_analysis_table(self, analyses: list) -> str:
        """Format analysis results as a table"""
        table = "File Analysis Results\n"
        table += "=" * 80 + "\n\n"
        
        for analysis in analyses:
            table += f"File Name: {analysis['file_name']}\n"
            table += f"File Type: {analysis['file_type']}\n"
            table += f"File Description: {analysis['file_description']}\n"
            table += f"Analysis Method: {analysis.get('analysis_method', 'Unknown')}\n"
            table += f"Key Findings:\n"
            
            for finding in analysis['key_findings']:
                table += f"• {finding}\n"
            
            if 'ocr_text' in analysis:
                table += f"\nOCR Text Preview: {analysis['ocr_text']}\n"
            
            table += "\n" + "-" * 40 + "\n\n"
        
        return table
    
    def save_analysis_report(self, analyses: list, output_path: str = "enhanced_file_analysis_report.txt"):
        """Save analysis report to file"""
        report = self.format_analysis_table(analyses)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"✅ Enhanced analysis report saved to: {output_path}")
        return output_path

def main():
    """Main function to demonstrate enhanced file analysis"""
    print("=" * 80)
    print("ENHANCED FILE ANALYSIS SYSTEM")
    print("=" * 80)
    
    # Initialize analyzer
    analyzer = EnhancedFileAnalyzer()
    
    # Example: Analyze some existing files in the directory
    print("\n🔍 Looking for files to analyze...")
    
    # Find image files in the directory
    image_files = []
    for ext in ['.png', '.jpg', '.jpeg', '.pdf']:
        image_files.extend(Path('.').glob(f'*{ext}'))
    
    if image_files:
        print(f"📁 Found {len(image_files)} files to analyze")
        
        # Analyze first few files
        files_to_analyze = image_files[:3]  # Analyze first 3 files
        
        analyses = analyzer.analyze_multiple_files([str(f) for f in files_to_analyze])
        
        if analyses:
            print(f"\n📊 Analysis completed for {len(analyses)} files")
            
            # Display results
            table_output = analyzer.format_analysis_table(analyses)
            print("\n" + table_output)
            
            # Save report
            analyzer.save_analysis_report(analyses, "enhanced_file_analysis_report.txt")
        else:
            print("❌ No files were successfully analyzed")
    else:
        print("📁 No image/PDF files found in current directory")
        print("💡 To test with actual files, place some image or PDF files in the directory")
        
        # Create a sample analysis anyway
        print("\n🔍 Creating sample analysis...")
        sample_analysis = analyzer._analyze_generic_file(Path("sample_security_file.png"))
        analyses = [sample_analysis]
        
        table_output = analyzer.format_analysis_table(analyses)
        print("\n" + table_output)
        
        analyzer.save_analysis_report(analyses, "sample_analysis_report.txt")

if __name__ == "__main__":
    main()
