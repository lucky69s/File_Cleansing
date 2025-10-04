"""
YOLOv8 Logo Detection Demo
Demonstrates the new YOLOv8-based logo detection and removal with download options
"""

import streamlit as st
import os
import tempfile
import json
from yolo_logo_detector import YOLOLogoDetector
from file_processor import FileProcessor

def main():
    st.set_page_config(
        page_title="YOLOv8 Logo Detection Demo",
        page_icon="🤖",
        layout="wide"
    )
    
    st.title("🤖 YOLOv8 Logo Detection & Removal Demo")
    st.markdown("---")
    
    # Initialize components
    if 'yolo_detector' not in st.session_state:
        try:
            st.session_state.yolo_detector = YOLOLogoDetector()
            st.success("✅ YOLOv8 detector initialized successfully!")
        except Exception as e:
            st.error(f"❌ Failed to initialize YOLOv8 detector: {str(e)}")
            st.info("💡 Make sure to install ultralytics: `pip install ultralytics`")
            return
    
    if 'file_processor' not in st.session_state:
        st.session_state.file_processor = FileProcessor()
    
    # Sidebar controls
    st.sidebar.header("🎛️ Detection Settings")
    
    confidence_threshold = st.sidebar.slider(
        "Confidence Threshold", 
        min_value=0.1, 
        max_value=1.0, 
        value=0.5, 
        step=0.1,
        help="Minimum confidence for object detection"
    )
    
    removal_method = st.sidebar.selectbox(
        "Logo Removal Method",
        options=['black_mask', 'white_mask', 'blur', 'inpaint'],
        index=0,
        help="Method to use for removing detected logos"
    )
    
    # Main content
    st.header("📁 Upload Image")
    
    uploaded_file = st.file_uploader(
        "Choose an image file",
        type=['png', 'jpg', 'jpeg', 'bmp', 'tiff'],
        help="Upload an image to detect and remove logos"
    )
    
    if uploaded_file is not None:
        # Save uploaded file temporarily
        with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
            tmp_file.write(uploaded_file.getvalue())
            tmp_path = tmp_file.name
        
        # Display original image
        st.subheader("🖼️ Original Image")
        st.image(uploaded_file, caption="Original Image", use_column_width=True)
        
        # Process the image
        with st.spinner("🔍 Detecting objects with YOLOv8..."):
            try:
                # Update confidence threshold
                st.session_state.yolo_detector.confidence_threshold = confidence_threshold
                
                # Detect objects
                detections = st.session_state.yolo_detector.detect_logos(tmp_path)
                
                if detections:
                    st.success(f"✅ Detected {len(detections)} objects!")
                    
                    # Display detection results
                    st.subheader("📊 Detection Results")
                    
                    for i, detection in enumerate(detections):
                        with st.expander(f"Object {i+1}: {detection['class_name']} (Confidence: {detection['confidence']:.2f})"):
                            st.write(f"**Class:** {detection['class_name']}")
                            st.write(f"**Confidence:** {detection['confidence']:.2f}")
                            st.write(f"**Location:** ({detection['location']['x']}, {detection['location']['y']})")
                            st.write(f"**Size:** {detection['location']['width']} x {detection['location']['height']}")
                            st.write(f"**Method:** {detection['method']}")
                    
                    # Remove logos
                    with st.spinner("🗑️ Removing logos..."):
                        processed_image = st.session_state.yolo_detector.remove_logos(
                            tmp_path, 
                            detections, 
                            method=removal_method
                        )
                    
                    if processed_image is not None:
                        st.success("✅ Logo removal completed!")
                        
                        # Display processed image
                        st.subheader("🖼️ Processed Image")
                        st.image(processed_image, caption=f"Processed Image (Method: {removal_method})", use_column_width=True)
                        
                        # Save processed image
                        processed_path = f"processed_{uploaded_file.name}"
                        import cv2
                        cv2.imwrite(processed_path, processed_image)
                        
                        # Download options
                        st.subheader("💾 Download Options")
                        
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            # Download processed image
                            with open(processed_path, 'rb') as f:
                                processed_data = f.read()
                            st.download_button(
                                label="🖼️ Download Processed Image",
                                data=processed_data,
                                file_name=processed_path,
                                mime="image/png",
                                key="download_processed"
                            )
                        
                        with col2:
                            # Download detection report
                            detection_report = {
                                'filename': uploaded_file.name,
                                'detections': detections,
                                'removal_method': removal_method,
                                'confidence_threshold': confidence_threshold,
                                'total_objects': len(detections)
                            }
                            st.download_button(
                                label="📊 Download Detection Report",
                                data=json.dumps(detection_report, indent=2),
                                file_name=f"detection_report_{uploaded_file.name}.json",
                                mime="application/json",
                                key="download_report"
                            )
                        
                        with col3:
                            # Download visualization
                            vis_image = st.session_state.yolo_detector.visualize_detections(tmp_path, detections)
                            if vis_image is not None:
                                vis_path = f"visualization_{uploaded_file.name}"
                                cv2.imwrite(vis_path, vis_image)
                                with open(vis_path, 'rb') as f:
                                    vis_data = f.read()
                                st.download_button(
                                    label="👁️ Download Visualization",
                                    data=vis_data,
                                    file_name=vis_path,
                                    mime="image/png",
                                    key="download_visualization"
                                )
                        
                        # Clean up temporary files
                        try:
                            os.unlink(tmp_path)
                            os.unlink(processed_path)
                            if 'vis_path' in locals():
                                os.unlink(vis_path)
                        except:
                            pass
                    
                    else:
                        st.error("❌ Failed to process the image")
                
                else:
                    st.info("ℹ️ No objects detected in the image")
                    
                    # Still provide download options
                    st.subheader("💾 Download Options")
                    st.download_button(
                        label="📊 Download Detection Report",
                        data=json.dumps({'filename': uploaded_file.name, 'detections': [], 'message': 'No objects detected'}, indent=2),
                        file_name=f"detection_report_{uploaded_file.name}.json",
                        mime="application/json",
                        key="download_empty_report"
                    )
            
            except Exception as e:
                st.error(f"❌ Processing failed: {str(e)}")
                st.info("💡 Make sure ultralytics is installed: `pip install ultralytics`")
        
        # Clean up
        try:
            os.unlink(tmp_path)
        except:
            pass
    
    # Information section
    st.markdown("---")
    st.subheader("ℹ️ About YOLOv8 Logo Detection")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        **🤖 YOLOv8 Features:**
        - State-of-the-art object detection
        - 80 COCO classes supported
        - Real-time processing
        - High accuracy
        - Multiple removal methods
        """)
    
    with col2:
        st.markdown("""
        **🔧 Removal Methods:**
        - **Black Mask:** Simple black overlay
        - **White Mask:** White overlay
        - **Blur:** Gaussian blur effect
        - **Inpaint:** AI-based inpainting
        """)
    
    # Footer
    st.markdown("---")
    st.markdown("**VIT Campus Connect** - Enhanced with YOLOv8 Logo Detection")

if __name__ == "__main__":
    main()
