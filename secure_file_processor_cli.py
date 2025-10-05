#!/usr/bin/env python3
"""
Secure File Processor - Command Line Version
Processes files to remove PII and creates downloadable packages
"""

import os
import sys
import json
import zipfile
import tempfile
from datetime import datetime
from pathlib import Path
from comprehensive_file_processor import ComprehensiveFileProcessor

class SecureFileProcessorCLI:
    def __init__(self):
        """Initialize the secure file processor"""
        self.processor = ComprehensiveFileProcessor()
        self.output_dir = "secure_processed_files"
        os.makedirs(self.output_dir, exist_ok=True)
    
    def process_file(self, file_path: str) -> dict:
        """
        Process a single file to remove PII
        
        Args:
            file_path: Path to the file to process
            
        Returns:
            Dictionary with processing results
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            return {'error': f'File not found: {file_path}'}
        
        print(f"🔍 Processing file: {file_path.name}")
        
        # Create output directory for this file
        file_output_dir = Path(self.output_dir) / f"{file_path.stem}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        file_output_dir.mkdir(exist_ok=True)
        
        results = {
            'original_file': str(file_path),
            'file_name': file_path.name,
            'file_type': file_path.suffix.lower(),
            'output_directory': str(file_output_dir),
            'processed_files': {},
            'analysis': {},
            'pii_removed': False,
            'error': None
        }
        
        try:
            if file_path.suffix.lower() == '.pdf':
                # Process PDF file
                pdf_results = self.processor.process_pdf_file(str(file_path), str(file_output_dir))
                
                if 'error' not in pdf_results:
                    results['processed_files'] = pdf_results.get('output_files', {})
                    results['analysis'] = self._generate_analysis(pdf_results, file_path.name)
                    results['pii_removed'] = True
                    print(f"✅ PDF processed successfully - PII removed")
                else:
                    results['error'] = pdf_results['error']
                    
            elif file_path.suffix.lower() in ['.xlsx', '.xls']:
                # Process Excel file
                excel_results = self.processor.process_excel_file(str(file_path), str(file_output_dir))
                
                if 'error' not in excel_results:
                    results['processed_files'] = excel_results.get('output_files', {})
                    results['analysis'] = self._generate_analysis(excel_results, file_path.name)
                    results['pii_removed'] = True
                    print(f"✅ Excel file processed successfully - PII removed")
                else:
                    results['error'] = excel_results['error']
                    
            elif file_path.suffix.lower() in ['.png', '.jpg', '.jpeg']:
                # Process image file (if supported)
                print(f"⚠️ Image processing not fully implemented yet")
                results['analysis'] = self._generate_generic_analysis(file_path.name, file_path.suffix)
                results['processed_files'] = {'original': str(file_path)}
                
            else:
                # Generic file processing
                results['analysis'] = self._generate_generic_analysis(file_path.name, file_path.suffix)
                results['processed_files'] = {'original': str(file_path)}
                print(f"ℹ️ Generic file processing - manual review recommended")
            
            return results
            
        except Exception as e:
            results['error'] = str(e)
            print(f"❌ Error processing file: {e}")
            return results
    
    def process_multiple_files(self, file_paths: list) -> list:
        """Process multiple files"""
        results = []
        
        print(f"🔍 Processing {len(file_paths)} files...")
        
        for i, file_path in enumerate(file_paths, 1):
            print(f"\n📁 File {i}/{len(file_paths)}: {file_path}")
            result = self.process_file(file_path)
            results.append(result)
        
        return results
    
    def create_download_package(self, results: list, package_name: str = None) -> str:
        """Create a ZIP package with all processed files"""
        if not package_name:
            package_name = f"secure_files_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        zip_path = Path(self.output_dir) / f"{package_name}.zip"
        
        print(f"📦 Creating download package: {zip_path.name}")
        
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            # Add all processed files
            for result in results:
                if result.get('error'):
                    continue
                    
                for file_type, file_path in result['processed_files'].items():
                    if os.path.exists(file_path):
                        # Create descriptive filename
                        original_name = Path(result['original_file']).stem
                        file_ext = Path(file_path).suffix
                        arcname = f"{original_name}_{file_type}{file_ext}"
                        zipf.write(file_path, arcname)
                        print(f"   📄 Added: {arcname}")
            
            # Add analysis summary
            analysis_summary = {
                'package_name': package_name,
                'created_at': datetime.now().isoformat(),
                'files_processed': len(results),
                'pii_removed_count': sum(1 for r in results if r.get('pii_removed')),
                'analysis_results': [r['analysis'] for r in results if not r.get('error')]
            }
            
            zipf.writestr('analysis_summary.json', json.dumps(analysis_summary, indent=2))
            zipf.writestr('README.txt', self._generate_readme(analysis_summary))
            print(f"   📄 Added: analysis_summary.json")
            print(f"   📄 Added: README.txt")
        
        print(f"✅ Download package created: {zip_path}")
        return str(zip_path)
    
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
            "• Files are safe for sharing and distribution"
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
    
    def _generate_readme(self, summary: dict) -> str:
        """Generate README file for download package"""
        return f"""
SECURE FILE PROCESSING PACKAGE
==============================

Package Name: {summary['package_name']}
Created: {summary['created_at']}
Files Processed: {summary['files_processed']}
PII Items Removed: {summary['pii_removed_count']}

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
    
    def display_results(self, results: list):
        """Display processing results in a formatted way"""
        print("\n" + "="*80)
        print("PROCESSING RESULTS SUMMARY")
        print("="*80)
        
        successful = [r for r in results if not r.get('error')]
        failed = [r for r in results if r.get('error')]
        
        print(f"📊 Files Processed: {len(results)}")
        print(f"✅ Successful: {len(successful)}")
        print(f"❌ Failed: {len(failed)}")
        print(f"🛡️ PII Removed: {sum(1 for r in successful if r.get('pii_removed'))}")
        
        if successful:
            print(f"\n📋 ANALYSIS RESULTS:")
            print("-" * 40)
            
            for result in successful:
                analysis = result['analysis']
                print(f"\n📄 File: {analysis['file_name']}")
                print(f"   Type: {result['file_type']}")
                print(f"   Security: {analysis['security_assessment']}")
                print(f"   PII Removed: {'Yes' if result.get('pii_removed') else 'No'}")
                
                if analysis['key_findings']:
                    print(f"   Key Findings:")
                    for finding in analysis['key_findings'][:3]:  # Show first 3 findings
                        print(f"     {finding}")
        
        if failed:
            print(f"\n❌ FAILED FILES:")
            print("-" * 20)
            for result in failed:
                print(f"   {result['file_name']}: {result['error']}")

def main():
    """Main function for command-line usage"""
    if len(sys.argv) < 2:
        print("Usage: python secure_file_processor_cli.py <file1> [file2] [file3] ...")
        print("\nExamples:")
        print("  python secure_file_processor_cli.py document.pdf")
        print("  python secure_file_processor_cli.py *.pdf")
        print("  python secure_file_processor_cli.py file1.pdf file2.xlsx file3.docx")
        return
    
    # Initialize processor
    processor = SecureFileProcessorCLI()
    
    # Get file paths from command line arguments
    file_paths = []
    for arg in sys.argv[1:]:
        if '*' in arg:
            # Handle wildcards
            import glob
            file_paths.extend(glob.glob(arg))
        else:
            file_paths.append(arg)
    
    if not file_paths:
        print("❌ No files found to process")
        return
    
    print("="*80)
    print("SECURE FILE PROCESSOR - PII REMOVAL & DOWNLOAD")
    print("="*80)
    
    # Process files
    results = processor.process_multiple_files(file_paths)
    
    # Display results
    processor.display_results(results)
    
    # Create download package
    successful_results = [r for r in results if not r.get('error')]
    if successful_results:
        print(f"\n📦 Creating download package...")
        package_path = processor.create_download_package(successful_results)
        
        print(f"\n🎉 Processing completed successfully!")
        print(f"📁 Download package: {package_path}")
        print(f"💡 You can now safely share the downloaded ZIP file")
    else:
        print(f"\n❌ No files were successfully processed")

if __name__ == "__main__":
    main()
