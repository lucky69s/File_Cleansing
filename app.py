import streamlit as st
import os
import tempfile
import json
import time
from file_processor import FileProcessor
from pii_detector import PIIDetector
from content_analyzer import ContentAnalyzer
from yolo_logo_detector import YOLOLogoDetector
from enhanced_logo_detector import EnhancedLogoDetector
from enhanced_text_detector import EnhancedTextDetector

def main():
    st.set_page_config(
        page_title="SecureData Pro",
        page_icon="🛡️",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Clean, minimalistic CSS
    st.markdown("""
    <style>
    /* Import clean fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600&display=swap');
    
    /* Global styles */
    .main {
        background: #0f0f0f;
        color: #ffffff;
        font-family: 'Inter', sans-serif;
    }
    
    /* Clean header */
    .main-header {
        background: #1a1a1a;
        padding: 3rem 2rem;
        margin-bottom: 3rem;
        border-bottom: 1px solid #2a2a2a;
    }
    
    .main-title {
        font-family: 'Inter', sans-serif;
        font-size: 2rem;
        font-weight: 500;
        color: #ffffff;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
    }
    
    .main-subtitle {
        font-family: 'Inter', sans-serif;
        font-size: 1rem;
        color: #888888;
        font-weight: 400;
        line-height: 1.5;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background: #111111;
        border-right: 1px solid #2a2a2a;
    }
    
    .sidebar-header {
        background: #1a1a1a;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        border-bottom: 1px solid #2a2a2a;
    }
    
    .sidebar-title {
        font-family: 'Inter', sans-serif;
        font-size: 1rem;
        font-weight: 500;
        color: #ffffff;
        margin-bottom: 0.5rem;
    }
    
    /* Clean card styling */
    .info-card {
        background: #1a1a1a;
        padding: 2rem;
        border: 1px solid #2a2a2a;
        margin-bottom: 1.5rem;
    }
    
    .metric-card {
        background: #1a1a1a;
        padding: 1.5rem;
        border: 1px solid #2a2a2a;
        text-align: center;
    }
    
    .metric-value {
        font-size: 1.5rem;
        font-weight: 500;
        color: #ffffff;
        margin-bottom: 0.25rem;
    }
    
    .metric-label {
        font-size: 0.8rem;
        color: #888888;
        font-weight: 400;
    }
    
    /* Clean button styling */
    .stButton > button {
        background: #ffffff;
        color: #000000;
        border: 1px solid #2a2a2a;
        border-radius: 4px;
        padding: 0.75rem 1.5rem;
        font-weight: 500;
        font-family: 'Inter', sans-serif;
        transition: all 0.2s ease;
    }
    
    .stButton > button:hover {
        background: #f5f5f5;
        border-color: #404040;
    }
    
    /* File uploader styling */
    .stFileUploader > div {
        background: #1a1a1a;
        border: 1px dashed #404040;
        border-radius: 4px;
        padding: 2rem;
        text-align: center;
        transition: all 0.2s ease;
    }
    
    .stFileUploader > div:hover {
        border-color: #666666;
        background: #1f1f1f;
    }
    
    /* Progress bar styling */
    .stProgress > div > div > div {
        background: #ffffff;
        border-radius: 2px;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background: #1a1a1a;
        border: 1px solid #2a2a2a;
        border-radius: 4px;
        font-weight: 500;
    }
    
    .streamlit-expanderContent {
        background: #111111;
        border: 1px solid #2a2a2a;
        border-top: none;
        border-radius: 0 0 4px 4px;
    }
    
    /* Clean status indicators */
    .status-success {
        background: #1a1a1a;
        color: #ffffff;
        padding: 0.5rem 1rem;
        border: 1px solid #2a2a2a;
        font-weight: 400;
        display: inline-block;
    }
    
    .status-warning {
        background: #1a1a1a;
        color: #ffffff;
        padding: 0.5rem 1rem;
        border: 1px solid #2a2a2a;
        font-weight: 400;
        display: inline-block;
    }
    
    .status-error {
        background: #1a1a1a;
        color: #ffffff;
        padding: 0.5rem 1rem;
        border: 1px solid #2a2a2a;
        font-weight: 400;
        display: inline-block;
    }
    
    /* Hide default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Clean scrollbar */
    ::-webkit-scrollbar {
        width: 6px;
    }
    
    ::-webkit-scrollbar-track {
        background: #1a1a1a;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #404040;
        border-radius: 3px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #555555;
    }
    
    /* Typography improvements */
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Inter', sans-serif;
        font-weight: 500;
        color: #ffffff;
    }
    
    p, div {
        font-family: 'Inter', sans-serif;
        color: #cccccc;
    }
    
    /* Clean spacing */
    .stMarkdown {
        margin-bottom: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Clean header
    st.markdown("""
    <div class="main-header">
        <div class="main-title">Privacy Protection</div>
        <div class="main-subtitle">Secure document processing and data cleansing</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize components in session state
    if 'file_processor' not in st.session_state:
        st.session_state.file_processor = FileProcessor()
    if 'pii_detector' not in st.session_state:
        st.session_state.pii_detector = PIIDetector()
    if 'content_analyzer' not in st.session_state:
        st.session_state.content_analyzer = ContentAnalyzer()
    if 'enhanced_logo_detector' not in st.session_state:
        st.session_state.enhanced_logo_detector = EnhancedLogoDetector(confidence_threshold=0.5)
    
    # Get components from session state
    file_processor = st.session_state.file_processor
    pii_detector = st.session_state.pii_detector
    content_analyzer = st.session_state.content_analyzer
    enhanced_logo_detector = st.session_state.enhanced_logo_detector
    
    # Clean sidebar
    with st.sidebar:
        st.markdown("### File Upload")
        uploaded_files = st.file_uploader(
        "Choose files to process",
        accept_multiple_files=True,
        type=['pdf', 'docx', 'txt', 'png', 'jpg', 'jpeg', 'xlsx', 'pptx']
    )
    
        st.markdown("### Processing Options")
        masking_method = st.selectbox(
            "Masking Method",
        options=['black_mask', 'white_mask', 'blur', 'inpaint'],
            index=0
    )
    
        confidence_threshold = st.slider(
            "Detection Sensitivity",
        min_value=0.1,
        max_value=1.0,
        value=0.5,
            step=0.1
        )
        
        # Simple status indicator
        if 'processing_status' not in st.session_state:
            st.session_state.processing_status = "ready"
        
        st.markdown(f"**Status:** {st.session_state.processing_status.title()}")
    
    # Main content area
    if uploaded_files:
        st.markdown(f"**{len(uploaded_files)} file(s) uploaded**")
        
        # Initialize Enhanced Logo Detector
        if 'yolo_detector' not in st.session_state:
            try:
                with st.spinner("Loading enhanced detection models..."):
                    st.session_state.yolo_detector = enhanced_logo_detector
                    st.success("Enhanced models loaded")
            except Exception as e:
                st.error(f"Failed to initialize detection: {str(e)}")
                st.info("Please install ultralytics: `pip install ultralytics`")
                return
        
        # Initialize text detector with Hindi support
        if 'text_detector' not in st.session_state:
            try:
                with st.spinner("Loading text recognition (English + Hindi)..."):
                    st.session_state.text_detector = EnhancedTextDetector(languages=['en', 'hi'])
                st.success("Text recognition ready (English + Hindi)")
            except Exception as e:
                st.warning(f"Text detection not available: {str(e)}")
                st.info("Install EasyOCR: `pip install easyocr`")
                st.session_state.text_detector = None
        
        # Process files button
        if st.button("Process Files", type="primary"):
            st.session_state.processing_status = "processing"
            st.rerun()
        
        # Process files when button is clicked
        if st.session_state.processing_status == "processing":
            with st.spinner("Processing files..."):
                results = []
                
                for uploaded_file in uploaded_files:
                    # Save uploaded file temporarily
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_path = tmp_file.name
                    
                    try:
                        # Get file extension first
                        file_extension = os.path.splitext(uploaded_file.name)[1].lower()
                        
                        # Extract text from file
                        extracted_text = file_processor.process_file(tmp_path)
                        
                        # Initialize result
                        result = {
                            'filename': uploaded_file.name,
                            'original_text': extracted_text,
                            'cleaned_text': extracted_text,
                            'pii_detected': {},
                            'analysis': {},
                            'logo_detections': [],
                            'processed_image_path': None
                        }
                        
                        # Process text if available
                        if extracted_text:
                            # Detect and mask PII
                            cleaned_text, pii_found = pii_detector.detect_and_mask_pii_enhanced(extracted_text)
                            result['cleaned_text'] = cleaned_text
                            result['pii_detected'] = pii_found
                            
                            # Analyze content
                            analysis = content_analyzer.analyze_content(cleaned_text)
                            result['analysis'] = analysis
                            
                            # Special handling for PDF files - create masked PDF
                            if file_extension == '.pdf' and pii_found:
                                with st.spinner("Creating masked PDF..."):
                                    pdf_result = file_processor.process_pdf_with_masking(
                                        tmp_path, 
                                        pii_detector, 
                                        masking_method=masking_method
                                    )
                                    
                                    if pdf_result.get('success') and pdf_result.get('masked_pdf_path'):
                                        result['masked_pdf_path'] = pdf_result['masked_pdf_path']
                                        result['masked_items_count'] = pdf_result.get('masked_items_count', 0)
                                        st.success(f"✅ PDF masked: {result['masked_items_count']} sensitive items protected")
                        
                        # Enhanced logo processing for PDFs - detect company logos
                        if file_extension == '.pdf':
                            with st.spinner("Detecting company logos in PDF..."):
                                # For PDFs, we'll extract images and process them
                                try:
                                    import fitz  # PyMuPDF
                                    doc = fitz.open(tmp_path)
                                    pdf_detections = []
                                    
                                    for page_num in range(len(doc)):
                                        page = doc.load_page(page_num)
                                        pix = page.get_pixmap()
                                        img_data = pix.tobytes("png")
                                        
                                        # Save temporary image
                                        temp_img_path = f"temp_pdf_page_{page_num}.png"
                                        with open(temp_img_path, "wb") as f:
                                            f.write(img_data)
                                        
                                        # Detect logos in this page
                                        page_detections = st.session_state.yolo_detector.detect_company_logos(temp_img_path)
                                        for detection in page_detections:
                                            detection['page'] = page_num + 1
                                            pdf_detections.append(detection)
                                        
                                        # Clean up temp file
                                        os.remove(temp_img_path)
                                    
                                    yolo_pdf_result = {
                                        'success': True,
                                        'total_detections': len(pdf_detections),
                                        'all_detections': pdf_detections
                                    }
                                    doc.close()
                                except Exception as e:
                                    st.warning(f"PDF logo detection failed: {str(e)}")
                                    yolo_pdf_result = {'success': False, 'total_detections': 0, 'all_detections': []}
                                
                                if yolo_pdf_result.get('success') and yolo_pdf_result.get('total_detections', 0) > 0:
                                    result['yolo_pdf_detections'] = yolo_pdf_result['all_detections']
                                    result['yolo_pdf_pages'] = yolo_pdf_result['total_pages']
                                    result['yolo_pdf_total_detections'] = yolo_pdf_result['total_detections']
                                    
                                    # Create YOLO-masked PDF
                                    yolo_masked_result = st.session_state.yolo_detector.create_masked_pdf_with_detections(
                                        tmp_path,
                                        yolo_pdf_result['all_detections'],
                                        masking_method=masking_method
                                    )
                                    
                                    if yolo_masked_result.get('success'):
                                        result['yolo_masked_pdf_path'] = yolo_masked_result['output_path']
                                        result['yolo_masked_objects'] = yolo_masked_result['masked_objects']
                                        st.success(f"✅ YOLO PDF processing: {result['yolo_masked_objects']} objects detected and masked")
                                else:
                                    st.info("ℹ️ YOLO PDF processing: No objects detected")
                        
                        # Process images for privacy-sensitive content detection
                        if file_extension in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']:
                            with st.spinner(f"Detecting faces, logos, and personal data in {uploaded_file.name}..."):
                                # Update confidence threshold
                                st.session_state.yolo_detector.confidence_threshold = confidence_threshold
                                
                                # Detect company logos using enhanced detector
                                logo_detections = st.session_state.yolo_detector.detect_company_logos(tmp_path)
                                result['logo_detections'] = logo_detections
                                
                                # Extract text from image using OCR
                                import cv2
                                import pytesseract
                                from PIL import Image
                                
                                try:
                                    # Load image for OCR
                                    image = cv2.imread(tmp_path)
                                    if image is not None:
                                        # Convert to PIL Image for OCR
                                        pil_image = Image.fromarray(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
                                        
                                        # Extract text using OCR
                                        extracted_text = pytesseract.image_to_string(pil_image)
                                        
                                        if extracted_text.strip():
                                            # Detect PII in extracted text
                                            masked_text, pii_detections = st.session_state.pii_detector.detect_and_mask_pii_enhanced(extracted_text)
                                            
                                            if pii_detections:
                                                result['image_pii_detected'] = pii_detections
                                                result['image_masked_text'] = masked_text
                                                
                                                # Create text overlay image with masked text
                                                text_overlay = st.session_state.yolo_detector.create_text_overlay(
                                                    tmp_path, 
                                                    extracted_text, 
                                                    masked_text
                                                )
                                                
                                                if text_overlay is not None:
                                                    # Save text overlay
                                                    text_overlay_path = f"text_overlay_{uploaded_file.name}"
                                                    cv2.imwrite(text_overlay_path, text_overlay)
                                                    result['text_overlay_path'] = text_overlay_path
                                    
                                except Exception as e:
                                    st.warning(f"OCR processing failed: {str(e)}")
                                
                                # Sequential Processing: YOLOv8 first, then Text Detection
                                current_image_path = tmp_path  # Start with original image
                                
                                # Step 1: Enhanced Logo Detection and Masking
                                if logo_detections:
                                    with st.spinner("Step 1: Masking company logos..."):
                                        # Apply masking to detected logos
                                        import cv2
                                        import numpy as np
                                        
                                        # Load the image
                                        image = cv2.imread(current_image_path)
                                        
                                        # Apply masking to each detected logo
                                        for detection in logo_detections:
                                            loc = detection['location']
                                            x, y, w, h = loc['x'], loc['y'], loc['width'], loc['height']
                                            
                                            # Apply masking based on method
                                            if masking_method == 'blur':
                                                # Blur the logo area
                                                roi = image[y:y+h, x:x+w]
                                                blurred_roi = cv2.GaussianBlur(roi, (15, 15), 0)
                                                image[y:y+h, x:x+w] = blurred_roi
                                            elif masking_method == 'black':
                                                # Black out the logo area
                                                image[y:y+h, x:x+w] = (0, 0, 0)
                                            elif masking_method == 'white':
                                                # White out the logo area
                                                image[y:y+h, x:x+w] = (255, 255, 255)
                                            else:  # inpaint
                                                # Use inpainting to remove the logo
                                                mask = np.zeros((image.shape[0], image.shape[1]), dtype=np.uint8)
                                                mask[y:y+h, x:x+w] = 255
                                                image = cv2.inpaint(image, mask, 3, cv2.INPAINT_TELEA)
                                        
                                        # Save processed image
                                        yolo_processed_path = f"logo_processed_{uploaded_file.name}"
                                        cv2.imwrite(yolo_processed_path, image)
                                        result['yolo_processed_image_path'] = yolo_processed_path
                                        current_image_path = yolo_processed_path
                                        st.success(f"✅ Enhanced logo processing: {len(logo_detections)} company logos masked")
                                
                                # Step 2: Text Detection on YOLOv8 output (or original if no objects detected)
                                if st.session_state.text_detector:
                                    with st.spinner("Step 2: Detecting and masking sensitive text on YOLOv8 output..."):
                                        text_masked_image, sensitive_text_regions = st.session_state.text_detector.detect_and_mask_sensitive_text(
                                            current_image_path,  # Use YOLOv8 output as input
                                            pii_detector, 
                                            method=masking_method
                                        )
                                        
                                        if text_masked_image is not None and sensitive_text_regions:
                                            # Save final processed image (YOLOv8 + Text detection)
                                            final_processed_path = f"final_processed_{uploaded_file.name}"
                                            import cv2
                                            cv2.imwrite(final_processed_path, text_masked_image)
                                            result['processed_image_path'] = final_processed_path
                                            result['sensitive_text_regions'] = sensitive_text_regions
                                            st.success(f"✅ Text detection processed: {len(sensitive_text_regions)} sensitive text regions masked")
                                        elif text_masked_image is not None:
                                            # No sensitive text found, but text detection ran
                                            result['processed_image_path'] = current_image_path
                                            st.info("ℹ️ Text detection completed - no sensitive text found")
                                else:
                                    # No text detector available, use YOLOv8 output as final result
                                    if logo_detections:
                                        result['processed_image_path'] = current_image_path
                        
                        results.append(result)
                            
                    except Exception as e:
                        st.error(f"Error processing {uploaded_file.name}: {str(e)}")
                    
                    finally:
                        # Clean up temporary file
                        os.unlink(tmp_path)
                
                # Display results
                if results:
                    st.session_state.processing_status = "ready"
                    display_results(results)
    
    # Simple instructions
    if not uploaded_files:
        st.markdown("### Instructions")
    st.markdown("""
    1. **Upload Files**: Use the sidebar to upload files (PDF, DOCX, TXT, images, XLSX, PPTX)
        2. **Configure**: Choose masking method and detection sensitivity
        3. **Process**: Click 'Process Files' to start automated cleansing
        4. **Download**: Export cleaned data and reports
        """)
        
        st.markdown("### Features")
        st.markdown("""
        - **PII Detection**: Automatically identify and mask personal information
        - **Object Detection**: Detect faces, logos, and sensitive content in images
        - **Multi-Format Support**: Process various document and image formats
        - **Privacy Protection**: Multiple masking methods available
    """)

def display_results(results):
    st.markdown("### Processing Results")
    
    # Simple summary
    total_files = len(results)
    total_pii = sum(len(result.get('pii_detected', [])) for result in results)
    total_objects = sum(len(result.get('logo_detections', [])) for result in results)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Files Processed", total_files)
    with col2:
        st.metric("PII Instances", total_pii)
    with col3:
        st.metric("Objects Detected", total_objects)
    
    # Individual file results
    for i, result in enumerate(results):
        with st.expander(f"{result['filename']}", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("**PII Detection**")
                if result['pii_detected']:
                    st.warning(f"{len(result['pii_detected'])} PII instances detected and masked")
                    # Group PII by type
                    pii_by_type = {}
                    for pii in result['pii_detected']:
                        pii_type = pii.get('type', 'unknown')
                        if pii_type not in pii_by_type:
                            pii_by_type[pii_type] = 0
                        pii_by_type[pii_type] += 1
                    
                    for pii_type, count in pii_by_type.items():
                        st.write(f"- {pii_type}: {count} instances")
                else:
                    st.success("No PII detected")
            
            with col2:
                st.markdown("**Privacy Detection**")
                if result.get('logo_detections'):
                    st.success(f"{len(result['logo_detections'])} privacy-sensitive objects detected")
                    
                    # Group by privacy type
                    faces = [d for d in result['logo_detections'] if d.get('privacy_type') == 'face']
                    company_logos = [d for d in result['logo_detections'] if d.get('privacy_type') == 'company_logo']
                    screen_logos = [d for d in result['logo_detections'] if d.get('privacy_type') == 'screen_logo']
                    license_plates = [d for d in result['logo_detections'] if d.get('privacy_type') == 'license_plate']
                    others = [d for d in result['logo_detections'] if d.get('privacy_type') == 'other']
                    
                    if faces:
                        st.write(f"Faces: {len(faces)}")
                    if company_logos:
                        st.write(f"Company Logos: {len(company_logos)}")
                    if screen_logos:
                        st.write(f"Screen Logos: {len(screen_logos)}")
                    if license_plates:
                        st.write(f"License Plates: {len(license_plates)}")
                    if others:
                        st.write(f"Other Objects: {len(others)}")
                else:
                    st.success("No privacy-sensitive content detected")
            
            # Content Analysis section
            if result['analysis']:
                st.markdown("**Content Analysis**")
                for category, items in result['analysis'].items():
                    if items:
                        if isinstance(items, list):
                            st.write(f"**{category}**: {len(items)} found")
                            for item in items[:3]:  # Show first 3 items
                                st.write(f"- {item}")
                        else:
                            st.write(f"**{category}**: {items}")
            
            # Show sequential processing results
            if result.get('yolo_processed_image_path') and os.path.exists(result['yolo_processed_image_path']):
                st.markdown("**Step 1: YOLOv8 Object Masking**")
                st.image(result['yolo_processed_image_path'], caption="Image after YOLOv8 object detection and masking", use_column_width=True)
            
            if result.get('processed_image_path') and os.path.exists(result['processed_image_path']):
                st.markdown("**Final Result: Complete Privacy Protection**")
                st.image(result['processed_image_path'], caption="Final image with objects AND text masked (YOLOv8 + Text Detection)", use_column_width=True)
            
            # Show text-masked image if available
            if result.get('text_masked_image_path') and os.path.exists(result['text_masked_image_path']):
                st.markdown("**Text-Masked Image**")
                st.image(result['text_masked_image_path'], caption="Image with sensitive text regions masked", use_column_width=True)
                
                # Show sensitive text regions info
                if result.get('sensitive_text_regions'):
                    st.markdown("**Sensitive Text Detected**")
                    for j, region in enumerate(result['sensitive_text_regions']):
                        st.markdown(f"**Text {j+1}:** {region['text'][:50]}...")
                        st.write(f"Confidence: {region['confidence']:.2f}")
                        st.write(f"Location: ({region['location']['x']}, {region['location']['y']})")
                        st.write(f"Size: {region['location']['width']} x {region['location']['height']}")
                            
                            if region.get('pii_detections'):
                                st.write("**PII Detected:**")
                                for pii in region['pii_detections']:
                                    st.write(f"- {pii['type']}: {pii['text']}")
                        st.markdown("---")
            
            # Show image PII detection results
            if result.get('image_pii_detected'):
                st.markdown("**Text in Image - PII Detection**")
                st.warning(f"{len(result['image_pii_detected'])} PII instances found in image text")
                
                # Group PII by type
                pii_by_type = {}
                for pii in result['image_pii_detected']:
                    pii_type = pii.get('type', 'unknown')
                    if pii_type not in pii_by_type:
                        pii_by_type[pii_type] = 0
                    pii_by_type[pii_type] += 1
                
                for pii_type, count in pii_by_type.items():
                    st.write(f"- {pii_type}: {count} instances")
                
                # Show masked text
                if result.get('image_masked_text'):
                    st.markdown("**Masked Text from Image**")
                    st.text_area("Extracted and masked text:", result['image_masked_text'], height=200, key=f"masked_text_{i}")
            
            # Show text overlay if available
            if result.get('text_overlay_path') and os.path.exists(result['text_overlay_path']):
                st.markdown("**Text Overlay**")
                st.image(result['text_overlay_path'], caption="Image with extracted text overlay", use_column_width=True)
            
            # Show masked PDF if available
            if result.get('masked_pdf_path') and os.path.exists(result['masked_pdf_path']):
                st.markdown("**Text-Masked PDF Document**")
                st.info(f"PDF has been masked with {result.get('masked_items_count', 0)} sensitive text items protected")
                
                # Show PDF preview (first page)
                try:
                    import fitz
                    doc = fitz.open(result['masked_pdf_path'])
                    if len(doc) > 0:
                        page = doc[0]
                        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom
                        img_data = pix.tobytes("png")
                        st.image(img_data, caption="Preview of text-masked PDF (first page)", use_column_width=True)
                    doc.close()
                except ImportError:
                    st.info("PDF preview not available. Please install PyMuPDF for visual previews.")
                except Exception as e:
                    st.warning(f"Could not preview PDF: {str(e)}")
            
            # Show YOLO-masked PDF if available
            if result.get('yolo_masked_pdf_path') and os.path.exists(result['yolo_masked_pdf_path']):
                st.markdown("**Object-Masked PDF Document**")
                st.info(f"PDF has been masked with {result.get('yolo_masked_objects', 0)} objects detected by YOLO")
                
                # Show YOLO detection summary
                if result.get('yolo_pdf_detections'):
                    st.markdown("**YOLO Detection Summary**")
                    yolo_detections = result['yolo_pdf_detections']
                    
                    # Group by object type
                    object_types = {}
                    for detection in yolo_detections:
                        obj_type = detection.get('class_name', 'unknown')
                        if obj_type not in object_types:
                            object_types[obj_type] = 0
                        object_types[obj_type] += 1
                    
                    for obj_type, count in object_types.items():
                        st.write(f"- {obj_type}: {count} detected")
                
                # Show PDF preview (first page)
                try:
                    import fitz
                    doc = fitz.open(result['yolo_masked_pdf_path'])
                    if len(doc) > 0:
                        page = doc[0]
                        pix = page.get_pixmap(matrix=fitz.Matrix(2, 2))  # 2x zoom
                        img_data = pix.tobytes("png")
                        st.image(img_data, caption="Preview of object-masked PDF (first page)", use_column_width=True)
                    doc.close()
                except ImportError:
                    st.info("PDF preview not available. Please install PyMuPDF for visual previews.")
                except Exception as e:
                    st.warning(f"Could not preview PDF: {str(e)}")
            
            # Show cleaned text
            if result['cleaned_text'] and result['cleaned_text'].strip():
                st.markdown("**Cleaned Text**")
                st.text_area("Cleaned content:", result['cleaned_text'], height=200, key=f"cleaned_{i}")
            
            # Download options
            st.markdown("**Download Options**")
            
            # Create columns for download buttons
            col1, col2, col3, col4, col5 = st.columns(5)
            
            with col1:
                st.download_button(
                    label="Download Cleaned Text",
                    data=result['cleaned_text'],
                    file_name=f"cleaned_{result['filename']}.txt",
                    mime="text/plain",
                    key=f"download_text_{i}"
                )
            
            # Add text-masked PDF download if available
            if result.get('masked_pdf_path') and os.path.exists(result['masked_pdf_path']):
                with col2:
                    with open(result['masked_pdf_path'], 'rb') as f:
                        masked_pdf_data = f.read()
                    st.download_button(
                        label="Download Text-Masked PDF",
                        data=masked_pdf_data,
                        file_name=f"text_masked_{result['filename']}",
                        mime="application/pdf",
                        key=f"download_masked_pdf_{i}"
                    )
            
            # Add YOLO-masked PDF download if available
            if result.get('yolo_masked_pdf_path') and os.path.exists(result['yolo_masked_pdf_path']):
                with col3:
                    with open(result['yolo_masked_pdf_path'], 'rb') as f:
                        yolo_masked_pdf_data = f.read()
                    st.download_button(
                        label="Download Object-Masked PDF",
                        data=yolo_masked_pdf_data,
                        file_name=f"object_masked_{result['filename']}",
                        mime="application/pdf",
                        key=f"download_yolo_masked_pdf_{i}"
                    )
            
            # Add processed image download if available
            if result.get('processed_image_path') and os.path.exists(result['processed_image_path']):
                with col4:
                    with open(result['processed_image_path'], 'rb') as f:
                        processed_image_data = f.read()
                    st.download_button(
                        label="Download Protected Image",
                        data=processed_image_data,
                        file_name=f"privacy_protected_{result['filename']}",
                        mime="image/png",
                        key=f"download_image_{i}"
                    )
            
            # Add PII report download
            if result.get('pii_detected'):
                with col5:
                    st.download_button(
                        label="Download PII Report",
                        data=json.dumps(result['pii_detected'], indent=2),
                        file_name=f"pii_report_{result['filename']}.json",
                        mime="application/json",
                        key=f"download_pii_{i}"
                    )

if __name__ == "__main__":
    main()
