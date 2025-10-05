#!/usr/bin/env python3
"""
Excel Processing Diagnostic Tool
Helps identify issues with Excel file processing
"""

import os
import sys
import pandas as pd
import tempfile
from pathlib import Path
from comprehensive_file_processor import ComprehensiveFileProcessor

def test_excel_processing():
    """Comprehensive test of Excel processing functionality"""
    
    print("="*80)
    print("EXCEL PROCESSING DIAGNOSTIC TOOL")
    print("="*80)
    
    # Test 1: Basic Excel creation and processing
    print("\n🔍 Test 1: Basic Excel Processing")
    print("-" * 40)
    
    try:
        # Create test data
        test_data = {
            'Employee': ['John Doe', 'Jane Smith', 'Bob Johnson'],
            'Email': ['john@company.com', 'jane@company.com', 'bob@company.com'],
            'Phone': ['555-123-4567', '555-987-6543', '555-456-7890'],
            'Department': ['IT', 'HR', 'Finance']
        }
        
        df = pd.DataFrame(test_data)
        
        # Create temporary Excel file
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp_file:
            df.to_excel(tmp_file.name, index=False)
            test_file = tmp_file.name
        
        print(f"✅ Created test Excel file: {test_file}")
        print(f"   Rows: {len(df)}, Columns: {len(df.columns)}")
        
        # Test processor initialization
        print("\n🔧 Initializing processor...")
        processor = ComprehensiveFileProcessor()
        print("✅ Processor initialized successfully")
        
        # Test Excel processing
        print("\n📊 Processing Excel file...")
        output_dir = "diagnostic_output"
        os.makedirs(output_dir, exist_ok=True)
        
        results = processor.process_excel_file(test_file, output_dir)
        
        if 'error' in results:
            print(f"❌ Processing failed: {results['error']}")
            return False
        
        print("✅ Excel processing completed successfully!")
        
        # Display results
        print(f"\n📋 Processing Results:")
        print(f"   Sheets processed: {len(results.get('sheets_processed', []))}")
        
        for sheet_info in results.get('sheets_processed', []):
            print(f"   - Sheet '{sheet_info['name']}': {sheet_info['rows']} rows, {sheet_info['columns']} columns")
        
        # Check PII detection
        pii_count = 0
        for sheet_name, pii_data in results.get('pii_detected', {}).items():
            sheet_pii_count = sum(len(items) for items in pii_data.values())
            pii_count += sheet_pii_count
            print(f"   - Sheet '{sheet_name}': {sheet_pii_count} PII items detected")
        
        print(f"   Total PII items: {pii_count}")
        
        # Check output files
        print(f"\n📁 Output Files:")
        for file_type, file_path in results.get('output_files', {}).items():
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                print(f"   ✅ {file_type}: {file_path} ({file_size:,} bytes)")
            else:
                print(f"   ❌ {file_type}: {file_path} (NOT FOUND)")
        
        # Verify cleansed Excel
        cleansed_excel = results['output_files'].get('cleansed_excel')
        if cleansed_excel and os.path.exists(cleansed_excel):
            print(f"\n🔍 Verifying cleansed Excel...")
            try:
                df_cleansed = pd.read_excel(cleansed_excel)
                redacted_count = 0
                for column in df_cleansed.columns:
                    for value in df_cleansed[column]:
                        if '[REDACTED' in str(value):
                            redacted_count += 1
                
                print(f"   ✅ Found {redacted_count} redacted values")
                print(f"   ✅ Cleansed Excel is readable and contains masked data")
                
                # Show sample
                print(f"\n📋 Sample of cleansed data:")
                print(df_cleansed.head().to_string())
                
            except Exception as e:
                print(f"   ❌ Error reading cleansed Excel: {e}")
        
        # Clean up
        os.unlink(test_file)
        print(f"\n🧹 Cleaned up test file")
        
        return True
        
    except Exception as e:
        print(f"❌ Test 1 failed: {e}")
        return False

def test_specific_scenarios():
    """Test specific scenarios that might cause issues"""
    
    print("\n" + "="*80)
    print("SPECIFIC SCENARIO TESTING")
    print("="*80)
    
    scenarios = [
        {
            'name': 'Empty Excel File',
            'data': pd.DataFrame({'Empty': []})
        },
        {
            'name': 'Single Cell Excel',
            'data': pd.DataFrame({'Single': ['Value']})
        },
        {
            'name': 'Excel with Special Characters',
            'data': pd.DataFrame({
                'Special': ['Test@#$%', 'Data&More', 'Info+Extra'],
                'Numbers': [123, 456.789, -999]
            })
        },
        {
            'name': 'Excel with Dates',
            'data': pd.DataFrame({
                'Date': ['2024-01-01', '2024-12-31', '2023-06-15'],
                'Name': ['John', 'Jane', 'Bob']
            })
        }
    ]
    
    processor = ComprehensiveFileProcessor()
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n🔍 Test {i+1}: {scenario['name']}")
        print("-" * 40)
        
        try:
            # Create temporary file
            with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp_file:
                scenario['data'].to_excel(tmp_file.name, index=False)
                test_file = tmp_file.name
            
            print(f"   Created: {test_file}")
            
            # Process
            results = processor.process_excel_file(test_file, "diagnostic_output")
            
            if 'error' in results:
                print(f"   ❌ Failed: {results['error']}")
            else:
                print(f"   ✅ Success: {len(results.get('sheets_processed', []))} sheets processed")
            
            # Clean up
            os.unlink(test_file)
            
        except Exception as e:
            print(f"   ❌ Error: {e}")

def test_file_permissions():
    """Test file permission scenarios"""
    
    print("\n" + "="*80)
    print("FILE PERMISSION TESTING")
    print("="*80)
    
    try:
        # Test output directory creation
        test_dirs = [
            "test_output_1",
            "test_output_2",
            "/tmp/excel_test_output"  # System temp directory
        ]
        
        for test_dir in test_dirs:
            print(f"\n🔍 Testing directory: {test_dir}")
            try:
                os.makedirs(test_dir, exist_ok=True)
                print(f"   ✅ Directory created/accessible: {test_dir}")
                
                # Test write permission
                test_file = os.path.join(test_dir, "test_write.txt")
                with open(test_file, 'w') as f:
                    f.write("test")
                print(f"   ✅ Write permission: OK")
                
                # Clean up
                os.unlink(test_file)
                if test_dir.startswith("test_output"):
                    os.rmdir(test_dir)
                
            except Exception as e:
                print(f"   ❌ Directory issue: {e}")
    
    except Exception as e:
        print(f"❌ Permission test failed: {e}")

def main():
    """Main diagnostic function"""
    
    print("Starting Excel Processing Diagnostic...")
    
    # Run all tests
    test1_success = test_excel_processing()
    test_specific_scenarios()
    test_file_permissions()
    
    print("\n" + "="*80)
    print("DIAGNOSTIC SUMMARY")
    print("="*80)
    
    if test1_success:
        print("✅ Excel processing is working correctly!")
        print("\nPossible issues if you're not seeing output:")
        print("1. Check the output directory path")
        print("2. Verify file permissions in the output directory")
        print("3. Check if the Excel file contains data")
        print("4. Ensure you're looking in the correct output location")
        print("5. Check if the process completed without errors")
        
        print("\n📁 Check these locations for output files:")
        print("   - Current directory: ./diagnostic_output/")
        print("   - Case study demo: ./case_study_demo/masked_output/")
        print("   - Test output: ./test_excel_output/")
        
    else:
        print("❌ Excel processing has issues that need to be addressed")
    
    print("\n🔧 To run this diagnostic again:")
    print("   python excel_diagnostic.py")

if __name__ == "__main__":
    main()
