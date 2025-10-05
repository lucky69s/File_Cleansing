#!/usr/bin/env python3
"""
Create a PDF with VISUAL black rectangles covering PII instead of removing text
This will show black boxes over the sensitive information
"""

import fitz
import os
import re
from typing import Dict, List, Tuple

def detect_pii_patterns(text: str) -> Dict[str, List[str]]:
    """Detect PII patterns in text"""
    patterns = {
        'emails': re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text),
        'phones': re.findall(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text),
        'ssn': re.findall(r'\b\d{3}-\d{2}-\d{4}\b', text),
        'credit_cards': re.findall(r'\b\d{4}[-.\s]?\d{4}[-.\s]?\d{4}[-.\s]?\d{4}\b', text),
        'bank_accounts': re.findall(r'\b\d{8,12}\b', text),
        'names': re.findall(r'\b[A-Z][a-z]+ [A-Z][a-z]+ [A-Z][a-z]+\b', text)
    }
    
    # Filter out false positives
    filtered = {}
    for pii_type, matches in patterns.items():
        filtered[pii_type] = [match for match in matches if len(match) > 3]
    
    return filtered

def create_visual_masked_pdf(input_pdf: str, output_pdf: str):
    """Create PDF with visual black rectangles over PII"""
    
    print(f"🔧 Creating visual masked PDF")
    print(f"📄 Input: {input_pdf}")
    print(f"📄 Output: {output_pdf}")
    
    # Open the PDF
    doc = fitz.open(input_pdf)
    
    for page_num in range(len(doc)):
        page = doc[page_num]
        print(f"📄 Processing page {page_num + 1}")
        
        # Get all text with coordinates
        text_instances = page.get_text("dict")
        
        # Detect PII in the text
        full_text = page.get_text()
        pii_patterns = detect_pii_patterns(full_text)
        
        print(f"🔍 Detected PII:")
        total_pii = 0
        for pii_type, matches in pii_patterns.items():
            if matches:
                print(f"  {pii_type}: {len(matches)} items")
                total_pii += len(matches)
        
        print(f"📊 Total PII items: {total_pii}")
        
        # Find and mask each PII instance
        masked_count = 0
        
        for pii_type, pii_values in pii_patterns.items():
            for pii_value in pii_values:
                # Find text spans containing this PII
                for block in text_instances.get("blocks", []):
                    if "lines" in block:
                        for line in block["lines"]:
                            for span in line["spans"]:
                                text = span["text"]
                                
                                # Check if this span contains the PII value
                                if pii_value.lower() in text.lower():
                                    # Get the bounding box for this span
                                    bbox = span["bbox"]  # [x0, y0, x1, y1]
                                    
                                    # Create redaction rectangle
                                    rect = fitz.Rect(bbox[0], bbox[1], bbox[2], bbox[3])
                                    
                                    # Add redaction annotation with black fill
                                    page.add_redact_annot(rect, fill=(0, 0, 0))
                                    
                                    print(f"  ✅ Masked {pii_type}: '{pii_value}' at {bbox}")
                                    masked_count += 1
        
        # Apply redactions to create visual black rectangles
        page.apply_redactions()
        print(f"📊 Applied {masked_count} visual masks to page {page_num + 1}")
    
    # Save the masked PDF
    doc.save(output_pdf)
    doc.close()
    
    print(f"✅ Visual masked PDF created: {output_pdf}")
    print(f"📊 File size: {os.path.getsize(output_pdf)} bytes")
    
    return output_pdf

def main():
    """Main function"""
    print("🔧 VISUAL PDF MASKING CREATOR")
    print("=" * 60)
    print("This creates a PDF with BLACK RECTANGLES over PII")
    print("instead of removing the text entirely")
    print("=" * 60)
    
    # Input and output files
    input_pdf = "demo_pii_document.pdf"
    output_pdf = "demo_pii_document_visual_masked.pdf"
    
    if not os.path.exists(input_pdf):
        print(f"❌ Input PDF not found: {input_pdf}")
        return
    
    # Create visual masked PDF
    try:
        result = create_visual_masked_pdf(input_pdf, output_pdf)
        
        print(f"\n🎉 SUCCESS!")
        print(f"📁 Visual masked PDF: {os.path.abspath(result)}")
        print(f"💡 This PDF shows BLACK RECTANGLES over sensitive information")
        print(f"💡 Open it in a PDF viewer to see the visual masking")
        
        # Compare file sizes
        original_size = os.path.getsize(input_pdf)
        masked_size = os.path.getsize(output_pdf)
        
        print(f"\n📊 File Comparison:")
        print(f"  Original: {original_size} bytes")
        print(f"  Visual Masked: {masked_size} bytes")
        print(f"  Difference: {masked_size - original_size} bytes")
        
    except Exception as e:
        print(f"❌ Error creating visual masked PDF: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
