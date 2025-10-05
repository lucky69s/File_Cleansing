#!/usr/bin/env python3
"""
Enhanced Image Processing Demo
Shows how to use the new OCR and Gemini Vision features
"""

import os
import sys
import tempfile
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def demo_ocr_detection():
    """Demo OCR-based PII detection"""
    print("🔍 Demo: OCR-based PII Detection")
    print("-" * 50)
    
    from src.detectors import OCRDetector
    
    detector = OCRDetector(confidence_threshold=0.7)
    
    print(f"✅ OCR Detector initialized")
    print(f"   Tesseract available: {detector.tesseract_available}")
    print(f"   EasyOCR available: {detector.easyocr_available}")
    
    if detector.tesseract_available or detector.easyocr_available:
        print("   📝 Ready to process images with OCR")
        print("   📝 Will extract text with bounding boxes")
        print("   📝 Will apply regex patterns to find PII")
    else:
        print("   ⚠️ No OCR engines available")
        print("   💡 Install Tesseract: brew install tesseract")
        print("   💡 Or install EasyOCR: pip install easyocr")

def demo_gemini_vision():
    """Demo Gemini Vision integration"""
    print("\n🤖 Demo: Gemini Vision Integration")
    print("-" * 50)
    
    from src.detectors import GeminiDetector
    
    # Check for API key
    api_key = os.getenv('GOOGLE_API_KEY') or os.getenv('GEMINI_API_KEY')
    
    if api_key:
        detector = GeminiDetector(api_key, confidence_threshold=0.8)
        print(f"✅ Gemini Vision initialized with API key")
        print(f"   Text model: {detector.text_model is not None}")
        print(f"   Vision model: {detector.vision_model is not None}")
        print("   📝 Ready to process images with AI")
        print("   📝 Will identify PII directly from images")
        print("   📝 Will provide bounding box coordinates")
    else:
        detector = GeminiDetector("", confidence_threshold=0.8)
        print(f"⚠️ No API key provided")
        print(f"   Text model: {detector.text_model is not None}")
        print(f"   Vision model: {detector.vision_model is not None}")
        print("   💡 Set GOOGLE_API_KEY environment variable")
        print("   💡 Get API key from: https://makersuite.google.com/app/apikey")

def demo_enhanced_pipeline():
    """Demo the enhanced pipeline"""
    print("\n🔄 Demo: Enhanced Pipeline")
    print("-" * 50)
    
    from src.pipeline import create_pipeline, CleansingConfig
    
    # Create configuration
    config = CleansingConfig(
        use_regex=True,
        use_context=True,
        use_ml=False,  # Disable ML for demo
        use_ocr=True,  # Enable OCR
        use_gemini=False,  # Disable Gemini for demo
        confidence_threshold=0.7,
        enable_audit_logging=True
    )
    
    pipeline = create_pipeline(config)
    
    print("✅ Enhanced pipeline created")
    print(f"   OCR enabled: {config.use_ocr}")
    print(f"   Gemini enabled: {config.use_gemini}")
    print(f"   Audit logging: {config.enable_audit_logging}")
    
    return pipeline

def demo_image_processing_workflow():
    """Demo complete image processing workflow"""
    print("\n🖼️ Demo: Image Processing Workflow")
    print("-" * 50)
    
    pipeline = demo_enhanced_pipeline()
    
    # Create sample text (simulating OCR output)
    sample_text = """
    Employee Verification Report
    
    Employee: John Smith
    Email: john.smith@company.com
    Phone: +91-9876543210
    Aadhaar: 1234 5678 9012
    PAN: ABCDE1234F
    
    Company: Tech Solutions Pvt Ltd
    Address: 123 Main Street, Mumbai 400001
    
    This document contains sensitive information.
    """
    
    print("📝 Sample text (simulating OCR output):")
    print(sample_text[:100] + "...")
    
    # Process the text
    result = pipeline.detection_pipeline.detect(sample_text)
    masked_text, detections = result
    
    print(f"\n🔍 Detection Results:")
    print(f"   Total detections: {len(detections)}")
    print(f"   Processing time: {pipeline.detection_pipeline.stats.processing_time:.3f}s")
    
    print(f"\n📝 Masked text preview:")
    print(masked_text[:200] + "..." if len(masked_text) > 200 else masked_text)
    
    print(f"\n🔍 Detection details:")
    for detection in detections[:5]:  # Show first 5
        print(f"   • {detection.type.upper()}: {detection.text}")
        print(f"     Method: {detection.method}, Confidence: {detection.confidence:.2f}")
        if detection.coordinates:
            coords = detection.coordinates
            print(f"     Coordinates: ({coords.get('x', 0)}, {coords.get('y', 0)}, {coords.get('width', 0)}, {coords.get('height', 0)})")

def demo_usage_instructions():
    """Show usage instructions"""
    print("\n📚 Usage Instructions")
    print("-" * 50)
    
    print("1. **For Images with OCR:**")
    print("   - Upload image files (PNG, JPG, JPEG)")
    print("   - System will extract text using OCR")
    print("   - PII will be detected and masked")
    print("   - Coordinates will be used for precise redaction")
    
    print("\n2. **For Images with Gemini Vision:**")
    print("   - Set GOOGLE_API_KEY environment variable")
    print("   - Upload image files")
    print("   - AI will identify PII directly from images")
    print("   - More accurate than OCR-based detection")
    
    print("\n3. **For PDFs:**")
    print("   - Upload PDF files")
    print("   - Text will be extracted and processed")
    print("   - PII will be detected and masked")
    print("   - Masked PDF will be generated")
    
    print("\n4. **For Text Documents:**")
    print("   - Upload DOCX, TXT files")
    print("   - Text will be processed directly")
    print("   - PII will be detected and masked")
    
    print("\n5. **Configuration Options:**")
    print("   - Enable/disable different detection methods")
    print("   - Adjust confidence thresholds")
    print("   - Choose redaction methods")
    print("   - Enable audit logging")

def main():
    """Run enhanced demo"""
    print("🎯 Enhanced Image Processing System - Demo")
    print("=" * 60)
    
    demos = [
        ("OCR Detection", demo_ocr_detection),
        ("Gemini Vision", demo_gemini_vision),
        ("Enhanced Pipeline", demo_enhanced_pipeline),
        ("Image Workflow", demo_image_processing_workflow),
        ("Usage Instructions", demo_usage_instructions)
    ]
    
    for demo_name, demo_func in demos:
        try:
            demo_func()
            print(f"\n✅ {demo_name} demo completed successfully!")
        except Exception as e:
            print(f"\n❌ {demo_name} demo failed: {e}")
    
    print("\n" + "=" * 60)
    print("🎉 Enhanced system demo completed!")
    print("\n🚀 Ready to process images with:")
    print("   • OCR-based text extraction")
    print("   • Gemini Vision AI detection")
    print("   • Precise coordinate-based redaction")
    print("   • Comprehensive audit logging")

if __name__ == '__main__':
    main()
