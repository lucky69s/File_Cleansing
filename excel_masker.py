#!/usr/bin/env python3
"""
Simple Excel PII Masking Example
Demonstrates how to mask personal details from Excel files
"""

import os
import sys
from pathlib import Path
from comprehensive_file_processor import ComprehensiveFileProcessor

def mask_excel_file(input_file, output_dir=None):
    """
    Mask personal details from an Excel file
    
    Args:
        input_file: Path to the Excel file to process
        output_dir: Output directory (defaults to same directory as input file)
    
    Returns:
        Dictionary with processing results
    """
    
    if not os.path.exists(input_file):
        print(f"❌ Error: Input file '{input_file}' not found")
        return None
    
    if not input_file.lower().endswith(('.xlsx', '.xls')):
        print(f"❌ Error: Input file must be an Excel file (.xlsx or .xls)")
        return None
    
    # Set default output directory
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(input_file), "masked_output")
    
    print(f"🔄 Processing Excel file: {input_file}")
    print(f"📁 Output directory: {output_dir}")
    
    try:
        # Initialize processor
        processor = ComprehensiveFileProcessor()
        
        # Process the Excel file
        results = processor.process_excel_file(input_file, output_dir)
        
        if 'error' in results:
            print(f"❌ Processing failed: {results['error']}")
            return results
        
        print("✅ Processing completed successfully!")
        
        # Display results
        print(f"\n📊 Results Summary:")
        print(f"   Sheets processed: {len(results.get('sheets_processed', []))}")
        
        total_pii_items = 0
        for sheet_name, pii_data in results.get('pii_detected', {}).items():
            sheet_pii_count = sum(len(items) for items in pii_data.values())
            total_pii_items += sheet_pii_count
            print(f"   Sheet '{sheet_name}': {sheet_pii_count} PII items detected")
        
        print(f"   Total PII items masked: {total_pii_items}")
        
        # Show output files
        print(f"\n📁 Output Files:")
        for file_type, file_path in results.get('output_files', {}).items():
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                print(f"   ✅ {file_type}: {file_path} ({file_size:,} bytes)")
        
        return results
        
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return {'error': str(e)}

def main():
    """Main function for command-line usage"""
    
    if len(sys.argv) < 2:
        print("Usage: python excel_masker.py <input_excel_file> [output_directory]")
        print("\nExample:")
        print("  python excel_masker.py data.xlsx")
        print("  python excel_masker.py data.xlsx ./masked_files")
        return
    
    input_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else None
    
    print("="*60)
    print("EXCEL PII MASKING TOOL")
    print("="*60)
    
    results = mask_excel_file(input_file, output_dir)
    
    if results and 'error' not in results:
        print(f"\n🎉 Success! Your Excel file has been processed.")
        print(f"   Check the output directory for the masked file and analysis report.")
    else:
        print(f"\n❌ Processing failed. Please check the error messages above.")

if __name__ == "__main__":
    main()
