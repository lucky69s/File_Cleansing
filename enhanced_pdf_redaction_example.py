"""
Enhanced PDF Redaction Example
Demonstrates the improved PDF redaction pipeline with all requested features
"""

import os
import logging
from file_processor import FileProcessor
from pii_detector import PIIDetector

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def demonstrate_enhanced_pdf_redaction():
    """Demonstrate the enhanced PDF redaction capabilities"""
    
    print("🚀 Enhanced PDF Redaction Pipeline Demo")
    print("=" * 50)
    
    # Initialize components
    file_processor = FileProcessor()
    pii_detector = PIIDetector()
    
    # Example PDF path (replace with your actual PDF)
    pdf_path = "sample_document.pdf"  # Replace with actual PDF path
    
    if not os.path.exists(pdf_path):
        print(f"❌ PDF file not found: {pdf_path}")
        print("Please provide a valid PDF file path")
        return
    
    print(f"📄 Processing PDF: {pdf_path}")
    
    # 1. Set confidence threshold (default 0.8)
    confidence_threshold = 0.8
    file_processor.set_confidence_threshold(confidence_threshold)
    print(f"🎯 Confidence threshold set to: {confidence_threshold}")
    
    # 2. Add whitelist (words that should never be redacted)
    whitelist_words = ["Company", "Inc", "Ltd", "Corporation"]
    file_processor.add_to_whitelist(whitelist_words)
    print(f"✅ Whitelist added: {whitelist_words}")
    
    # 3. Process PDF with enhanced redaction
    print("\n🔍 Starting enhanced PDF processing...")
    
    result = file_processor.process_pdf_with_masking(
        file_path=pdf_path,
        pii_detector=pii_detector,
        masking_method='irreversible',  # Irreversible redaction
        confidence_threshold=confidence_threshold,
        whitelist=whitelist_words,
        irreversible=True
    )
    
    # 4. Display results
    print("\n📊 Processing Results:")
    print("-" * 30)
    
    if result.get('success'):
        print(f"✅ Success: {result.get('message', 'PDF processed successfully')}")
        print(f"📄 Output PDF: {result.get('masked_pdf_path', 'N/A')}")
        print(f"🔢 Items redacted: {result.get('masked_items_count', 0)}")
        print(f"📑 Pages processed: {result.get('pages_processed', 0)}")
        print(f"🎯 Confidence threshold: {result.get('confidence_threshold', 'N/A')}")
        print(f"🔒 Irreversible: {result.get('irreversible', 'N/A')}")
        
        # Show entities by type
        entities_by_type = result.get('entities_by_type', {})
        if entities_by_type:
            print(f"\n📈 Entities by type:")
            for entity_type, count in entities_by_type.items():
                print(f"  - {entity_type}: {count}")
        
        # Show method used
        method = result.get('method', 'legacy')
        print(f"\n🔧 Processing method: {method}")
        
    else:
        print(f"❌ Error: {result.get('error', 'Unknown error')}")
    
    # 5. Demonstrate individual functions
    print("\n🔧 Individual Function Demonstrations:")
    print("-" * 40)
    
    # Load PDF
    doc = file_processor.load_pdf(pdf_path)
    if doc:
        print("✅ PDF loaded successfully")
        
        # Extract text from first page
        if len(doc) > 0:
            page = doc[0]
            text_boxes = file_processor.extract_text_boxes(page)
            print(f"✅ Extracted {len(text_boxes.get('words', []))} words from page 1")
            
            # Detect entities
            entities = file_processor.detect_sensitive_entities(
                text_boxes['words'],
                model='hybrid',
                regex=True,
                whitelist=whitelist_words,
                confidence_threshold=confidence_threshold
            )
            print(f"✅ Detected {len(entities)} sensitive entities")
            
            # Show detection details
            if entities:
                print("\n🔍 Detection details:")
                for i, entity in enumerate(entities[:5]):  # Show first 5
                    print(f"  {i+1}. {entity.get('type', 'unknown')}: '{entity.get('text', '')}' "
                          f"(confidence: {entity.get('confidence', 0):.2f})")
        
        doc.close()
    
    # 6. Show current settings
    print(f"\n⚙️ Current Settings:")
    print(f"  - Confidence threshold: {file_processor.confidence_threshold}")
    print(f"  - Whitelist: {file_processor.get_whitelist()}")
    print(f"  - spaCy available: {file_processor.nlp is not None}")
    print(f"  - Transformer available: {file_processor.transformer_model is not None}")

def demonstrate_modular_functions():
    """Demonstrate the modular functions as requested"""
    
    print("\n🔧 Modular Function Demonstrations:")
    print("=" * 40)
    
    file_processor = FileProcessor()
    
    # Example PDF path
    pdf_path = "sample_document.pdf"
    
    if not os.path.exists(pdf_path):
        print(f"❌ PDF file not found: {pdf_path}")
        return
    
    try:
        # 1. load_pdf(file_path)
        print("1️⃣ Loading PDF...")
        doc = file_processor.load_pdf(pdf_path)
        if doc:
            print("✅ PDF loaded successfully")
            
            # 2. extract_text_boxes(page)
            print("\n2️⃣ Extracting text boxes...")
            page = doc[0]  # First page
            text_boxes = file_processor.extract_text_boxes(page)
            print(f"✅ Extracted {len(text_boxes.get('words', []))} words")
            
            # 3. detect_sensitive_entities(words, model, regex, whitelist, confidence_threshold)
            print("\n3️⃣ Detecting sensitive entities...")
            entities = file_processor.detect_sensitive_entities(
                words=text_boxes['words'],
                model='hybrid',
                regex=True,
                whitelist=['Company', 'Inc'],
                confidence_threshold=0.8
            )
            print(f"✅ Detected {len(entities)} entities")
            
            # 4. redact_page(page, entities)
            print("\n4️⃣ Redacting page...")
            if entities:
                redaction_result = file_processor.redact_page(
                    page=page,
                    entities=entities,
                    irreversible=True
                )
                print(f"✅ Redaction result: {redaction_result}")
            
            # 5. save_pdf(doc, output_path)
            print("\n5️⃣ Saving PDF...")
            output_path = "modular_demo_output.pdf"
            save_result = file_processor.save_pdf(doc, output_path)
            print(f"✅ Save result: {save_result}")
            
            doc.close()
        else:
            print("❌ Failed to load PDF")
            
    except Exception as e:
        print(f"❌ Error in modular demonstration: {e}")

if __name__ == "__main__":
    print("Enhanced PDF Redaction Pipeline")
    print("Implementing all requested improvements:")
    print("✅ Stronger ML models (spaCy transformer + Hugging Face)")
    print("✅ Hybrid detection (regex + ML)")
    print("✅ Confidence thresholds")
    print("✅ Whitelist functionality")
    print("✅ Irreversible redaction")
    print("✅ Modular functions with clear docstrings")
    print("✅ Comprehensive logging")
    print()
    
    # Run demonstrations
    demonstrate_enhanced_pdf_redaction()
    demonstrate_modular_functions()
    
    print("\n🎉 Enhanced PDF redaction pipeline demonstration complete!")
    print("\nKey improvements implemented:")
    print("1. ✅ Enhanced ML models (spaCy en_core_web_trf + Transformers)")
    print("2. ✅ Hybrid detection (regex + ML with confidence scoring)")
    print("3. ✅ Configurable confidence thresholds (default 0.8)")
    print("4. ✅ Whitelist functionality (never redact specified words)")
    print("5. ✅ Irreversible redaction (removes text permanently)")
    print("6. ✅ Modular functions with clear docstrings and logging")
    print("7. ✅ Better OCR with word-level coordinate mapping")
    print("8. ✅ Enhanced redaction accuracy with bounding boxes")
