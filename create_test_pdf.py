#!/usr/bin/env python3
"""
Create a test PDF with PII for testing masking functionality
"""

import fitz
import tempfile
import os

def create_test_pdf_with_pii():
    """Create a test PDF with sample PII for testing"""
    
    # Create a new PDF document
    doc = fitz.open()
    page = doc.new_page()
    
    # Add text with PII
    text_content = [
        "CONFIDENTIAL EMPLOYEE RECORD",
        "",
        "Personal Information:",
        "Name: John Smith",
        "Email: john.smith@company.com", 
        "Phone: (555) 123-4567",
        "SSN: 123-45-6789",
        "Address: 123 Main Street, Anytown, NY 12345",
        "",
        "Client Information:",
        "Company: Acme Corporation Inc.",
        "Contact: Jane Doe",
        "Email: jane.doe@acme.com",
        "Phone: (555) 987-6543",
        "",
        "Financial Information:",
        "Account Number: 1234567890",
        "Credit Card: 4532-1234-5678-9012",
        "Amount: $50,000.00",
        "",
        "Additional Notes:",
        "Employee ID: EMP123456",
        "Department: Engineering",
        "Manager: Robert Johnson",
        "Manager Email: robert.johnson@company.com"
    ]
    
    # Insert text into the page
    y_position = 750
    for line in text_content:
        page.insert_text((50, y_position), line, fontsize=12)
        y_position -= 20
    
    # Save to temporary file
    temp_pdf = tempfile.NamedTemporaryFile(suffix='.pdf', delete=False)
    temp_pdf.close()
    
    doc.save(temp_pdf.name)
    doc.close()
    
    print(f"✅ Created test PDF with PII: {temp_pdf.name}")
    return temp_pdf.name

if __name__ == "__main__":
    pdf_path = create_test_pdf_with_pii()
    print(f"Test PDF created at: {pdf_path}")
    print("You can now use this PDF to test the masking functionality.")
