"""
Demo script showing image download functionality
This demonstrates how the web app provides download options for processed images
"""

import os
import cv2
import numpy as np
from image_cleaner import ImageCleaner

def create_demo_with_download_options():
    """Create a demonstration of image processing with download options"""
    
    print("=== Image Processing with Download Options Demo ===")
    print()
    
    # Step 1: Create a sample image with logos
    print("1. Creating sample image with logos...")
    sample_image = create_sample_image()
    
    # Step 2: Initialize image cleaner
    print("\n2. Initializing image cleaner...")
    cleaner = ImageCleaner()
    
    # Step 3: Process image with different methods
    print("\n3. Processing image with multiple methods...")
    
    methods = [
        ('black_mask', 'Black Masking'),
        ('white_mask', 'White Masking'),
        ('blur', 'Blur Effect'),
        ('inpaint', 'Smart Inpainting')
    ]
    
    processed_files = []
    
    for method, description in methods:
        print(f"\n--- {description} ---")
        output_path = f"demo_cleaned_{method}.jpg"
        
        result = cleaner.clean_image(
            input_path=sample_image,
            output_path=output_path,
            enable_logo_removal=True,
            enable_pii_removal=False,
            logo_removal_method=method
        )
        
        if result['success']:
            print(f"✅ {result['message']}")
            print(f"   📁 Output: {output_path}")
            print(f"   📊 Logos removed: {len(result['logo_detections'])}")
            
            # Create comparison
            comparison_path = f"demo_comparison_{method}.jpg"
            cleaner.create_comparison_visualization(sample_image, output_path, comparison_path)
            print(f"   🖼️  Comparison: {comparison_path}")
            
            processed_files.append({
                'method': method,
                'description': description,
                'output_path': output_path,
                'comparison_path': comparison_path,
                'logos_removed': len(result['logo_detections'])
            })
        else:
            print(f"❌ {result['error']}")
    
    # Step 4: Show download options simulation
    print("\n4. Simulating web app download options...")
    print("=" * 50)
    
    for file_info in processed_files:
        print(f"\n📄 File: {file_info['output_path']}")
        print(f"   Method: {file_info['description']}")
        print(f"   Logos removed: {file_info['logos_removed']}")
        print(f"   File size: {os.path.getsize(file_info['output_path']):,} bytes")
        
        # Simulate download options
        print("   💾 Download Options:")
        print("      📷 Original Image - sample_with_logos.jpg")
        print(f"      🖼️  Processed Image - {file_info['output_path']}")
        print(f"      🔍 Comparison View - {file_info['comparison_path']}")
        print("      📊 Processing Report - JSON format")
        print("      📄 Cleaned Text - TXT format")
    
    # Step 5: Show web app integration
    print("\n5. Web App Integration:")
    print("=" * 30)
    print("✅ Image upload and processing")
    print("✅ Logo detection and removal")
    print("✅ Multiple removal methods")
    print("✅ Visual comparisons")
    print("✅ Download options for:")
    print("   - Original images")
    print("   - Processed images")
    print("   - Comparison images")
    print("   - Processing reports")
    print("   - Cleaned text content")
    
    print("\n=== Demo Complete ===")
    print("\nGenerated files for download:")
    for file_info in processed_files:
        print(f"- {file_info['output_path']} ({file_info['description']})")
        print(f"- {file_info['comparison_path']} (comparison)")

def create_sample_image():
    """Create a sample image with logos for demonstration"""
    
    # Create a document-like image
    img = np.ones((600, 800, 3), dtype=np.uint8) * 255
    
    # Add document content
    cv2.putText(img, "CONFIDENTIAL DOCUMENT", (50, 80), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 0, 0), 2)
    cv2.putText(img, "Company Internal Report", (50, 130), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    cv2.putText(img, "Date: 2024-01-15", (50, 180), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    cv2.putText(img, "Subject: Security Assessment", (50, 230), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    cv2.putText(img, "Status: CONFIDENTIAL", (50, 280), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 0), 2)
    
    # Add multiple logos
    logos = [
        {'pos': (600, 50), 'size': (150, 80), 'color': (0, 100, 200), 'text': 'LOGO'},
        {'pos': (600, 200), 'size': (120, 60), 'color': (200, 0, 0), 'text': 'BRAND'},
        {'pos': (600, 350), 'size': (140, 70), 'color': (0, 150, 0), 'text': 'CORP'}
    ]
    
    for logo in logos:
        x, y = logo['pos']
        w, h = logo['size']
        color = logo['color']
        text = logo['text']
        
        # Draw logo background
        cv2.rectangle(img, (x, y), (x + w, y + h), color, -1)
        
        # Add logo text
        text_size = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, 0.8, 2)[0]
        text_x = x + (w - text_size[0]) // 2
        text_y = y + (h + text_size[1]) // 2
        cv2.putText(img, text, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
    
    # Save the image
    filename = "sample_with_logos.jpg"
    cv2.imwrite(filename, img)
    print(f"✓ Created sample image: {filename}")
    
    return filename

def show_web_app_features():
    """Show the features of the enhanced web app"""
    
    print("\n=== Enhanced Web App Features ===")
    print()
    
    print("🔧 Configuration Options:")
    print("   • Enable/disable logo detection")
    print("   • Enable/disable PII detection")
    print("   • Choose logo removal method")
    print("   • Choose PII masking method")
    print("   • Set file size limits")
    print("   • Configure processing timeout")
    print()
    
    print("📁 File Processing:")
    print("   • Support for multiple file types")
    print("   • Image processing with logo removal")
    print("   • Text processing with PII detection")
    print("   • Security content analysis")
    print("   • Batch processing capabilities")
    print()
    
    print("💾 Download Options:")
    print("   • Original images")
    print("   • Processed images (logos removed)")
    print("   • Comparison images (side-by-side)")
    print("   • Processing reports (JSON)")
    print("   • Cleaned text content (TXT)")
    print("   • PII detection reports")
    print()
    
    print("📊 Visual Features:")
    print("   • Real-time processing status")
    print("   • Progress bars and indicators")
    print("   • Image previews")
    print("   • Processing statistics")
    print("   • Error handling and feedback")
    print()
    
    print("🔒 Security Features:")
    print("   • Secure file handling")
    print("   • Audit logging")
    print("   • File hash generation")
    print("   • Content analysis")
    print("   • PII detection and masking")

if __name__ == "__main__":
    # Run the demo
    create_demo_with_download_options()
    
    # Show web app features
    show_web_app_features()
