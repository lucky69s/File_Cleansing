#!/usr/bin/env python3
"""
Test script for enhanced Excel PII masking functionality
"""

import os
import pandas as pd
import tempfile
from pathlib import Path
from comprehensive_file_processor import ComprehensiveFileProcessor

def create_test_excel():
    """Create a test Excel file with various PII data"""
    
    # Sample data with PII
    test_data = {
        'Employee Name': [
            'John Smith',
            'Jane Doe',
            'Dr. Michael Johnson',
            'Sarah Williams',
            'Robert Brown'
        ],
        'Email': [
            'john.smith@company.com',
            'jane.doe@email.org',
            'michael.j@hospital.net',
            'sarah.w@business.co',
            'robert.brown@corp.com'
        ],
        'Phone': [
            '(555) 123-4567',
            '+1-555-987-6543',
            '555.123.4567',
            '555-123-4567',
            '5551234567'
        ],
        'Address': [
            '123 Main Street, New York, NY 10001',
            '456 Oak Avenue, Los Angeles, CA 90210',
            '789 Pine Road, Chicago, IL 60601',
            '321 Elm Drive, Houston, TX 77001',
            '654 Maple Lane, Phoenix, AZ 85001'
        ],
        'IP Address': [
            '192.168.1.100',
            '10.0.0.1',
            '172.16.0.1',
            '203.0.113.1',
            '198.51.100.1'
        ],
        'SSN': [
            '123-45-6789',
            '987-65-4321',
            '456-78-9012',
            '321-54-9876',
            '789-12-3456'
        ],
        'Employee ID': [
            'EMP001',
            'Employee-002',
            'ID:003',
            'EMP#004',
            'Employee 005'
        ],
        'Account Number': [
            'Account: 1234567890123456',
            'Acct 9876543210987654',
            'Acc# 4567890123456789',
            'Account 3210987654321098',
            'Acct: 7890123456789012'
        ],
        'Salary': [
            '$75,000.00',
            '$85,500.50',
            '$95,000.00',
            '$65,250.75',
            '$110,000.00'
        ],
        'MAC Address': [
            '00:1B:44:11:3A:B7',
            'AA-BB-CC-DD-EE-FF',
            '12:34:56:78:90:AB',
            'CD-EF-12-34-56-78',
            '90:AB:CD:EF:12:34'
        ]
    }
    
    # Create DataFrame
    df = pd.DataFrame(test_data)
    
    # Create temporary Excel file
    temp_file = tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False)
    df.to_excel(temp_file.name, index=False)
    temp_file.close()
    
    return temp_file.name

def test_excel_pii_masking():
    """Test the enhanced Excel PII masking functionality"""
    
    print("="*60)
    print("TESTING ENHANCED EXCEL PII MASKING")
    print("="*60)
    
    # Create test Excel file
    test_excel_path = create_test_excel()
    print(f"Created test Excel file: {test_excel_path}")
    
    # Create output directory
    output_dir = "test_excel_output"
    os.makedirs(output_dir, exist_ok=True)
    
    try:
        # Initialize processor
        processor = ComprehensiveFileProcessor()
        
        # Process Excel file
        print("\nProcessing Excel file...")
        results = processor.process_excel_file(test_excel_path, output_dir)
        
        if 'error' in results:
            print(f"❌ Processing failed: {results['error']}")
            return False
        
        print("✅ Excel processing completed successfully!")
        
        # Display results summary
        print(f"\n📊 Processing Summary:")
        print(f"   Sheets processed: {len(results.get('sheets_processed', []))}")
        
        for sheet_info in results.get('sheets_processed', []):
            print(f"   - Sheet '{sheet_info['name']}': {sheet_info['rows']} rows, {sheet_info['columns']} columns")
        
        # Display PII detection results
        print(f"\n🔍 PII Detection Results:")
        for sheet_name, pii_data in results.get('pii_detected', {}).items():
            print(f"   Sheet '{sheet_name}':")
            for pii_type, items in pii_data.items():
                print(f"     - {pii_type}: {len(items)} items")
                for item in items[:3]:  # Show first 3 items
                    print(f"       * {item}")
                if len(items) > 3:
                    print(f"       * ... and {len(items) - 3} more")
        
        # Check output files
        print(f"\n📁 Output Files:")
        for file_type, file_path in results.get('output_files', {}).items():
            if os.path.exists(file_path):
                file_size = os.path.getsize(file_path)
                print(f"   ✅ {file_type}: {file_path} ({file_size} bytes)")
            else:
                print(f"   ❌ {file_type}: {file_path} (not found)")
        
        # Verify cleansed Excel file
        cleansed_excel = results['output_files'].get('cleansed_excel')
        if cleansed_excel and os.path.exists(cleansed_excel):
            print(f"\n🔍 Verifying cleansed Excel file...")
            
            # Read the cleansed Excel
            df_cleansed = pd.read_excel(cleansed_excel)
            
            # Check for redacted content
            redacted_count = 0
            for column in df_cleansed.columns:
                for value in df_cleansed[column]:
                    if '[REDACTED' in str(value):
                        redacted_count += 1
            
            print(f"   ✅ Found {redacted_count} redacted values in cleansed Excel")
            
            # Display sample of cleansed data
            print(f"\n📋 Sample of cleansed data:")
            print(df_cleansed.head().to_string())
        
        return True
        
    except Exception as e:
        print(f"❌ Test failed with error: {e}")
        return False
    
    finally:
        # Clean up test file
        if os.path.exists(test_excel_path):
            os.unlink(test_excel_path)
            print(f"\n🧹 Cleaned up test file: {test_excel_path}")

def test_specific_pii_patterns():
    """Test specific PII patterns"""
    
    print("\n" + "="*60)
    print("TESTING SPECIFIC PII PATTERNS")
    print("="*60)
    
    # Test data with specific patterns
    test_patterns = {
        'Names': ['John Smith', 'Dr. Jane Doe', 'Michael J. Johnson', 'Smith, John'],
        'Emails': ['test@example.com', 'user.name@domain.org', 'admin@company.co'],
        'Phones': ['(555) 123-4567', '+1-555-987-6543', '555.123.4567'],
        'IPs': ['192.168.1.1', '10.0.0.1', '203.0.113.1'],
        'Addresses': ['123 Main St', '456 Oak Ave, City, State 12345'],
        'SSNs': ['123-45-6789', '987654321'],
        'MACs': ['00:1B:44:11:3A:B7', 'AA-BB-CC-DD-EE-FF']
    }
    
    processor = ComprehensiveFileProcessor()
    
    for pattern_type, test_values in test_patterns.items():
        print(f"\n🔍 Testing {pattern_type}:")
        for value in test_values:
            # Test the masking function directly
            masked = processor._mask_cell_content(value, {})
            if masked != value:
                print(f"   ✅ '{value}' -> '{masked}'")
            else:
                print(f"   ⚠️  '{value}' -> (no change)")

if __name__ == "__main__":
    # Run tests
    success = test_excel_pii_masking()
    test_specific_pii_patterns()
    
    if success:
        print("\n🎉 All tests completed successfully!")
    else:
        print("\n❌ Some tests failed!")
