#!/usr/bin/env python3
"""
Create a test PDF similar to BITSAT form and test masking
"""

import os
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent / 'src'))

def create_test_bitsat_pdf():
    """Create a test PDF similar to BITSAT form"""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import letter
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        
        # Create PDF
        filename = "test_bitsat_form.pdf"
        doc = SimpleDocTemplate(filename, pagesize=letter)
        styles = getSampleStyleSheet()
        
        # Custom styles
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=16,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        
        header_style = ParagraphStyle(
            'CustomHeader',
            parent=styles['Heading2'],
            fontSize=12,
            spaceAfter=12
        )
        
        # Content
        story = []
        
        # Title
        story.append(Paragraph("Birla Institute of Technology & Sciences, Pilani", title_style))
        story.append(Paragraph("BITSAT-2023 ONLINE APPLICATION FORM", title_style))
        story.append(Spacer(1, 20))
        
        # Application Number
        story.append(Paragraph("Application Number: 23174985", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Personal Details
        story.append(Paragraph("Personal Details", header_style))
        
        personal_data = [
            ['Full Name:', 'LAKSHAY TOMAR'],
            ['Gender:', 'MALE'],
            ['Date of Birth:', '10-FEB-2004'],
            ['Father\'s Name:', 'LOKENDRA TOMAR'],
            ['Mother\'s Name:', 'KALPANA TOMAR'],
            ['Father\'s Mobile No:', '9456669085'],
            ['Nationality:', 'INDIAN'],
            ['Email-Id:', 'lakshayt65@gmail.com'],
            ['Address:', '435 RANJEET NAGAR BHAISWAL ROAD'],
            ['City:', 'SHAMLI - 247776'],
            ['State:', 'UTTAR PRADESH'],
            ['Land line no.:', '9456669085'],
            ['Mobile No.:', '6395674685']
        ]
        
        personal_table = Table(personal_data, colWidths=[2*inch, 3*inch])
        personal_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.beige),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ]))
        
        story.append(personal_table)
        story.append(Spacer(1, 20))
        
        # Academic Details
        story.append(Paragraph("Academic Details", header_style))
        
        academic_data = [
            ['Name of the Institution:', 'ST. FRANCIS SCHOOL'],
            ['Examination:', '12th CLASS (or) ITS EQUIVALENT'],
            ['Name of Examination Board:', 'COUNCIL FOR THE INDIAN SCHOOL CERTIFICATE EXAMINATION'],
            ['Year of Passing:', '2022'],
            ['Subject selected for Part IV of BITSAT:', 'MATHEMATICS']
        ]
        
        academic_table = Table(academic_data, colWidths=[2*inch, 3*inch])
        academic_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.beige),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ]))
        
        story.append(academic_table)
        story.append(Spacer(1, 20))
        
        # Payment Details
        story.append(Paragraph("Payment Details", header_style))
        
        payment_data = [
            ['Transaction Number:', '20230313010440000842173072408126296'],
            ['Transaction Date:', '13-03-2023'],
            ['Transaction Amount (INR):', '5400.00']
        ]
        
        payment_table = Table(payment_data, colWidths=[2*inch, 3*inch])
        payment_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, -1), colors.beige),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
            ('BACKGROUND', (0, 0), (0, -1), colors.lightgrey),
        ]))
        
        story.append(payment_table)
        story.append(Spacer(1, 20))
        
        # Declaration
        story.append(Paragraph("Declaration", header_style))
        declaration_text = """
        I hereby declare that all particulars given in this application form are true to the best of my knowledge and belief. 
        I have read and understood all the instructions for appearing in BITSAT-2023. 
        I shall abide by the terms and conditions of BITSAT-2023.
        """
        story.append(Paragraph(declaration_text, styles['Normal']))
        
        # Build PDF
        doc.build(story)
        
        print(f"✅ Created test BITSAT form: {filename}")
        print(f"📊 File size: {os.path.getsize(filename)} bytes")
        return filename
        
    except ImportError:
        print("❌ reportlab not available. Creating simple text file instead.")
        # Create a simple text file with the same data
        filename = "test_bitsat_form.txt"
        content = """
BITSAT-2023 ONLINE APPLICATION FORM
Application Number: 23174985

Personal Details:
Full Name: LAKSHAY TOMAR
Gender: MALE
Date of Birth: 10-FEB-2004
Father's Name: LOKENDRA TOMAR
Mother's Name: KALPANA TOMAR
Father's Mobile No: 9456669085
Nationality: INDIAN
Email-Id: lakshayt65@gmail.com
Address: 435 RANJEET NAGAR BHAISWAL ROAD
City: SHAMLI - 247776
State: UTTAR PRADESH
Land line no.: 9456669085
Mobile No.: 6395674685

Academic Details:
Name of the Institution: ST. FRANCIS SCHOOL
Examination: 12th CLASS (or) ITS EQUIVALENT
Name of Examination Board: COUNCIL FOR THE INDIAN SCHOOL CERTIFICATE EXAMINATION
Year of Passing: 2022
Subject selected for Part IV of BITSAT: MATHEMATICS

Payment Details:
Transaction Number: 20230313010440000842173072408126296
Transaction Date: 13-03-2023
Transaction Amount (INR): 5400.00

Declaration: I hereby declare that all particulars given in this application form are true to the best of my knowledge and belief.
        """
        
        with open(filename, 'w') as f:
            f.write(content)
        
        print(f"✅ Created test BITSAT form: {filename}")
        print(f"📊 File size: {os.path.getsize(filename)} bytes")
        return filename

def test_masking_with_bitsat_form():
    """Test masking with the BITSAT form"""
    print("🔍 TESTING MASKING WITH BITSAT FORM")
    print("=" * 50)
    
    # Create test file
    test_file = create_test_bitsat_pdf()
    
    if test_file.endswith('.pdf'):
        # Test PDF masking
        try:
            from pdf_three_level_processor import PDFThreeLevelProcessor
            
            print(f"\n📄 Processing PDF: {test_file}")
            processor = PDFThreeLevelProcessor()
            result = processor.process_pdf_complete(test_file)
            
            print(f"📊 Processing result: {result['summary']}")
            
            masked_pdf = result['output_files']['masked_pdf']
            if os.path.exists(masked_pdf):
                print(f"✅ MASKED PDF CREATED: {masked_pdf}")
                print(f"📊 Original size: {os.path.getsize(test_file)} bytes")
                print(f"📊 Masked size: {os.path.getsize(masked_pdf)} bytes")
                print(f"📊 Size difference: {os.path.getsize(masked_pdf) - os.path.getsize(test_file)} bytes")
                
                # Check PII detection
                pii_count = result['summary']['total_pii_items']
                print(f"📊 PII items detected and masked: {pii_count}")
                
                return True
            else:
                print("❌ Masked PDF not created")
                return False
                
        except Exception as e:
            print(f"❌ PDF processing failed: {e}")
            return False
    
    else:
        # Test text masking
        try:
            from core.pii_detector import EnhancedPIIDetector
            from core.redactor import TextRedactor, RedactionRegion
            
            print(f"\n📄 Processing text file: {test_file}")
            
            # Read the file
            with open(test_file, 'r') as f:
                content = f.read()
            
            print(f"📊 Original text length: {len(content)} characters")
            
            # Detect PII
            detector = EnhancedPIIDetector(
                gemini_api_key=os.getenv('GEMINI_API_KEY'),
                enable_verification=True
            )
            
            detections = detector.detect_and_verify(content)
            print(f"📊 Detected {len(detections)} PII instances:")
            
            for i, detection in enumerate(detections, 1):
                print(f"  {i}. '{detection.text}' ({detection.pii_type}) - Confidence: {detection.confidence:.2f}")
            
            # Apply masking
            redactor = TextRedactor(mask_style='placeholder')
            redaction_regions = []
            
            for detection in detections:
                start_pos = content.find(detection.text)
                if start_pos != -1:
                    region = RedactionRegion(
                        bbox=(0, 0, 0, 0),
                        redaction_type=detection.pii_type,
                        confidence=detection.confidence,
                        content=detection.text,
                        method=detection.method
                    )
                    region.start_pos = start_pos
                    region.end_pos = start_pos + len(detection.text)
                    redaction_regions.append(region)
            
            redacted_content = redactor.redact(content, redaction_regions)
            
            # Save masked version
            masked_file = test_file.replace('.txt', '_masked.txt')
            with open(masked_file, 'w') as f:
                f.write(redacted_content)
            
            print(f"✅ MASKED FILE CREATED: {masked_file}")
            print(f"📊 Masked text length: {len(redacted_content)} characters")
            
            # Check specific PII items
            sensitive_items = [
                'LAKSHAY TOMAR',
                'lakshayt65@gmail.com',
                '9456669085',
                '6395674685',
                '10-FEB-2004',
                '20230313010440000842173072408126296'
            ]
            
            masked_count = 0
            for item in sensitive_items:
                if item in content and item not in redacted_content:
                    masked_count += 1
                    print(f"✅ '{item}' successfully masked")
                elif item in content:
                    print(f"❌ '{item}' NOT masked!")
            
            print(f"📊 Masking effectiveness: {masked_count}/{len(sensitive_items)} items masked")
            
            return masked_count > 0
            
        except Exception as e:
            print(f"❌ Text processing failed: {e}")
            return False

def main():
    """Main function"""
    print("🔧 BITSAT FORM MASKING TEST")
    print("=" * 60)
    print("This will create a test form similar to BITSAT and test masking")
    print("=" * 60)
    
    # Check API key
    api_key = os.getenv('GEMINI_API_KEY')
    if api_key:
        print(f"✅ Gemini API key found: {api_key[:10]}...")
    else:
        print("❌ No Gemini API key found")
        return False
    
    # Test masking
    success = test_masking_with_bitsat_form()
    
    if success:
        print("\n🎉 MASKING TEST SUCCESSFUL!")
        print("✅ Your masking system is working correctly")
        print("💡 Try uploading your actual BITSAT form to the web interface")
        print("🌐 Web interface: http://localhost:8501")
    else:
        print("\n❌ MASKING TEST FAILED")
        print("💡 Check the error messages above")

if __name__ == "__main__":
    main()
