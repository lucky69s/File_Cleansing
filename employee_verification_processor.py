#!/usr/bin/env python3
"""
Employee Verification Data Processor
Specialized processor for handling employee verification Excel data with comprehensive PII masking
"""

import os
import sys
import json
import pandas as pd
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Tuple
import logging

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class EmployeeVerificationProcessor:
    """Specialized processor for employee verification data"""
    
    def __init__(self):
        """Initialize the processor"""
        self.pii_patterns = {
            'employee_names': r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s+(?:DDS|MD|DVM|Jr\.|Sr\.|III|IV))?\b',
            'employee_ids': r'\bEMP\d{5}\b',
            'emails': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'supervisor_names': r'\b(?:Mr\.|Mrs\.|Ms\.|Dr\.)?\s*[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s+(?:DDS|MD|DVM|Jr\.|Sr\.|III|IV))?\b',
            'ra_names': r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*(?:\s+(?:DDS|MD|DVM|Jr\.|Sr\.|III|IV))?\b',
            'ra_initials': r'\b[A-Z]{2,3}\b',
            'token_serial': r'\bHT-\d{5}-[A-Z]{2}\b',
            'dates': r'\b\d{4}-\d{2}-\d{2}\b',
            'phone_numbers': r'\b(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b'
        }
        
        self.masking_replacements = {
            'employee_names': '[REDACTED_EMPLOYEE_NAME]',
            'employee_ids': '[REDACTED_EMPLOYEE_ID]',
            'emails': '[REDACTED_EMAIL]',
            'supervisor_names': '[REDACTED_SUPERVISOR_NAME]',
            'ra_names': '[REDACTED_RA_NAME]',
            'ra_initials': '[REDACTED_INITIALS]',
            'token_serial': '[REDACTED_TOKEN_SERIAL]',
            'dates': '[REDACTED_DATE]',
            'phone_numbers': '[REDACTED_PHONE]'
        }
    
    def process_employee_data(self, data: str, output_dir: str = None) -> Dict[str, Any]:
        """
        Process employee verification data from the provided text
        
        Args:
            data: The employee data as text/CSV format
            output_dir: Output directory for processed files
            
        Returns:
            Dictionary with processing results
        """
        try:
            logger.info("Starting employee verification data processing")
            
            # Create output directory
            if output_dir is None:
                output_dir = os.path.join(os.getcwd(), "employee_verification_output")
            
            os.makedirs(output_dir, exist_ok=True)
            
            # Parse the data into DataFrame
            df = self._parse_employee_data(data)
            
            if df is None or df.empty:
                return {'error': 'Failed to parse employee data'}
            
            logger.info(f"Parsed {len(df)} employee records")
            
            # Detect PII in the data
            pii_detected = self._detect_pii_in_dataframe(df)
            
            # Create masked DataFrame
            masked_df = self._mask_dataframe(df, pii_detected)
            
            # Generate output files
            output_files = self._generate_output_files(df, masked_df, pii_detected, output_dir)
            
            # Create analysis report
            analysis_report = self._create_analysis_report(df, masked_df, pii_detected)
            
            # Save analysis report
            report_path = os.path.join(output_dir, "employee_verification_analysis.json")
            with open(report_path, 'w') as f:
                json.dump(analysis_report, f, indent=2)
            
            logger.info(f"Processing completed successfully. Output saved to: {output_dir}")
            
            return {
                'success': True,
                'total_records': len(df),
                'pii_items_detected': sum(len(items) for items in pii_detected.values()),
                'output_files': output_files,
                'analysis_report': analysis_report,
                'output_directory': output_dir
            }
            
        except Exception as e:
            logger.error(f"Error processing employee data: {e}")
            return {'error': str(e)}
    
    def _parse_employee_data(self, data: str) -> pd.DataFrame:
        """Parse the employee data from text format"""
        try:
            # Split into lines and process
            lines = data.strip().split('\n')
            
            # Find the header line
            header_line = None
            data_start_idx = 0
            
            for i, line in enumerate(lines):
                if 'Employee Full Name' in line and 'Employee ID' in line:
                    header_line = line
                    data_start_idx = i + 1
                    break
            
            if header_line is None:
                logger.error("Could not find header line in data")
                return None
            
            # Parse header - handle the complex header structure
            headers = [
                'Employee Full Name', 'Employee ID', 'Date of In-Person Verification',
                'Verified By (RA Name)', 'RA Signature / Initials', 'Authorized By (Supervisor)',
                'Supervisor Email', 'Date of Authorization', 'Token Serial Number', 'Token Issuance Date'
            ]
            
            # Parse data rows
            rows = []
            for line in lines[data_start_idx:]:
                if line.strip() and not line.startswith('---'):
                    # Remove row numbers and split by multiple spaces
                    line_clean = re.sub(r'^\d+\s+', '', line.strip())
                    
                    # Split by 2 or more spaces to handle the column structure
                    parts = re.split(r'\s{2,}', line_clean)
                    
                    # Ensure we have enough parts for all columns
                    if len(parts) >= len(headers):
                        # Take only the required number of columns
                        row_data = parts[:len(headers)]
                        rows.append(row_data)
                    elif len(parts) >= 8:  # Minimum required columns
                        # Pad with empty strings if needed
                        while len(parts) < len(headers):
                            parts.append('')
                        rows.append(parts)
            
            if not rows:
                logger.error("No valid data rows found")
                return None
            
            # Create DataFrame
            df = pd.DataFrame(rows, columns=headers)
            
            # Clean up the data
            df = df.apply(lambda x: x.str.strip() if x.dtype == "object" else x)
            
            logger.info(f"Successfully parsed {len(df)} employee records")
            return df
            
        except Exception as e:
            logger.error(f"Error parsing employee data: {e}")
            return None
    
    def _detect_pii_in_dataframe(self, df: pd.DataFrame) -> Dict[str, List[str]]:
        """Detect PII in the DataFrame"""
        pii_detected = {pattern_type: [] for pattern_type in self.pii_patterns.keys()}
        
        for column in df.columns:
            for idx, cell_value in df[column].items():
                if pd.isna(cell_value):
                    continue
                
                cell_text = str(cell_value)
                
                # Check each PII pattern
                for pattern_type, pattern in self.pii_patterns.items():
                    matches = re.findall(pattern, cell_text, re.IGNORECASE)
                    for match in matches:
                        if isinstance(match, tuple):
                            match = ' '.join(match)
                        
                        pii_item = {
                            'row': idx,
                            'column': column,
                            'value': match,
                            'context': cell_text[:100] + '...' if len(cell_text) > 100 else cell_text
                        }
                        
                        if pii_item not in pii_detected[pattern_type]:
                            pii_detected[pattern_type].append(pii_item)
        
        return pii_detected
    
    def _mask_dataframe(self, df: pd.DataFrame, pii_detected: Dict[str, List[str]]) -> pd.DataFrame:
        """Create masked version of the DataFrame"""
        masked_df = df.copy()
        
        for pattern_type, pii_items in pii_detected.items():
            replacement = self.masking_replacements[pattern_type]
            
            for pii_item in pii_items:
                row_idx = pii_item['row']
                column = pii_item['column']
                original_value = pii_item['value']
                
                if row_idx in masked_df.index and column in masked_df.columns:
                    cell_value = str(masked_df.at[row_idx, column])
                    masked_value = cell_value.replace(original_value, replacement)
                    masked_df.at[row_idx, column] = masked_value
        
        return masked_df
    
    def _generate_output_files(self, original_df: pd.DataFrame, masked_df: pd.DataFrame, 
                             pii_detected: Dict[str, List[str]], output_dir: str) -> Dict[str, str]:
        """Generate output files"""
        output_files = {}
        
        try:
            # Save original data as CSV
            original_csv_path = os.path.join(output_dir, "original_employee_data.csv")
            original_df.to_csv(original_csv_path, index=False)
            output_files['original_csv'] = original_csv_path
            
            # Save masked data as CSV
            masked_csv_path = os.path.join(output_dir, "masked_employee_data.csv")
            masked_df.to_csv(masked_csv_path, index=False)
            output_files['masked_csv'] = masked_csv_path
            
            # Save masked data as Excel
            masked_excel_path = os.path.join(output_dir, "masked_employee_data.xlsx")
            masked_df.to_excel(masked_excel_path, index=False, engine='openpyxl')
            output_files['masked_excel'] = masked_excel_path
            
            # Save masked data as text
            masked_text_path = os.path.join(output_dir, "masked_employee_data.txt")
            with open(masked_text_path, 'w') as f:
                f.write("MASKED EMPLOYEE VERIFICATION DATA\n")
                f.write("=" * 50 + "\n\n")
                f.write(masked_df.to_string(index=False))
            output_files['masked_text'] = masked_text_path
            
            logger.info(f"Generated output files: {list(output_files.keys())}")
            
        except Exception as e:
            logger.error(f"Error generating output files: {e}")
        
        return output_files
    
    def _create_analysis_report(self, original_df: pd.DataFrame, masked_df: pd.DataFrame, 
                              pii_detected: Dict[str, List[str]]) -> Dict[str, Any]:
        """Create comprehensive analysis report"""
        
        # Calculate statistics
        total_records = len(original_df)
        total_columns = len(original_df.columns)
        
        pii_stats = {}
        total_pii_items = 0
        
        for pattern_type, pii_items in pii_detected.items():
            pii_stats[pattern_type] = {
                'count': len(pii_items),
                'unique_values': len(set(item['value'] for item in pii_items)),
                'columns_affected': len(set(item['column'] for item in pii_items)),
                'rows_affected': len(set(item['row'] for item in pii_items))
            }
            total_pii_items += len(pii_items)
        
        # Data quality metrics
        data_quality = {
            'total_records': total_records,
            'total_columns': total_columns,
            'records_with_pii': len(set(item['row'] for items in pii_detected.values() for item in items)),
            'columns_with_pii': len(set(item['column'] for items in pii_detected.values() for item in items)),
            'completeness_score': (1 - original_df.isnull().sum().sum() / (total_records * total_columns)) * 100
        }
        
        # Create report
        report = {
            'processing_info': {
                'timestamp': datetime.now().isoformat(),
                'processor_version': '1.0.0',
                'total_processing_time': 'N/A'  # Could be calculated if needed
            },
            'data_overview': {
                'total_records': total_records,
                'total_columns': total_columns,
                'columns': list(original_df.columns)
            },
            'pii_detection_summary': {
                'total_pii_items_detected': total_pii_items,
                'pii_types_detected': len([pt for pt in pii_stats if pii_stats[pt]['count'] > 0]),
                'pii_statistics': pii_stats
            },
            'data_quality_metrics': data_quality,
            'masking_summary': {
                'total_items_masked': total_pii_items,
                'masking_patterns_applied': len(self.masking_replacements),
                'preservation_rate': ((total_records * total_columns) - total_pii_items) / (total_records * total_columns) * 100
            },
            'detailed_pii_breakdown': pii_detected,
            'recommendations': self._generate_recommendations(pii_detected, data_quality)
        }
        
        return report
    
    def _generate_recommendations(self, pii_detected: Dict[str, List[str]], 
                                data_quality: Dict[str, Any]) -> List[str]:
        """Generate recommendations based on analysis"""
        recommendations = []
        
        # PII density recommendations
        total_pii = sum(len(items) for items in pii_detected.values())
        if total_pii > 100:
            recommendations.append("High PII density detected. Consider implementing additional data protection measures.")
        
        # Email security recommendations
        if 'emails' in pii_detected and len(pii_detected['emails']) > 0:
            recommendations.append("Email addresses detected. Ensure proper email security protocols are in place.")
        
        # Employee ID recommendations
        if 'employee_ids' in pii_detected and len(pii_detected['employee_ids']) > 0:
            recommendations.append("Employee IDs detected. Verify access controls and audit logging for employee data.")
        
        # Data completeness recommendations
        if data_quality['completeness_score'] < 90:
            recommendations.append("Data completeness below 90%. Review data collection processes.")
        
        # General recommendations
        recommendations.extend([
            "Regular PII audits should be conducted on employee verification data.",
            "Consider implementing data retention policies for verification records.",
            "Ensure compliance with relevant privacy regulations (GDPR, CCPA, etc.).",
            "Train staff on proper handling of employee verification data."
        ])
        
        return recommendations

def main():
    """Main function for command-line usage"""
    
    if len(sys.argv) < 2:
        print("Usage: python employee_verification_processor.py <input_data_file> [output_directory]")
        print("\nExample:")
        print("  python employee_verification_processor.py employee_data.txt")
        print("  python employee_verification_processor.py employee_data.txt ./masked_output")
        return
    
    input_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not os.path.exists(input_file):
        print(f"❌ Error: Input file '{input_file}' not found")
        return
    
    print("="*70)
    print("EMPLOYEE VERIFICATION DATA PROCESSOR")
    print("="*70)
    
    try:
        # Read input data
        with open(input_file, 'r', encoding='utf-8') as f:
            data = f.read()
        
        # Initialize processor
        processor = EmployeeVerificationProcessor()
        
        # Process the data
        results = processor.process_employee_data(data, output_dir)
        
        if 'error' in results:
            print(f"❌ Processing failed: {results['error']}")
            return
        
        print("✅ Processing completed successfully!")
        print(f"\n📊 Results Summary:")
        print(f"   Total records processed: {results['total_records']}")
        print(f"   PII items detected and masked: {results['pii_items_detected']}")
        print(f"   Output directory: {results['output_directory']}")
        
        print(f"\n📁 Output Files:")
        for file_type, file_path in results['output_files'].items():
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                print(f"   ✅ {file_type}: {file_path} ({file_size:,} bytes)")
        
        print(f"\n🎉 Success! Your employee verification data has been processed.")
        print(f"   Check the output directory for masked files and analysis report.")
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()
