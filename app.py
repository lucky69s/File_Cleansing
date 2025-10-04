import streamlit as st
import os
import tempfile
from file_processor import FileProcessor
from pii_detector import PIIDetector
from content_analyzer import ContentAnalyzer

def main():
    st.set_page_config(
        page_title="File Cleansing & Analysis System",
        page_icon="🔒",
        layout="wide"
    )
    
    st.title("🔒 File Cleansing & Analysis System")
    st.markdown("**Automated PII Removal and Security Data Analysis**")
    
    # Initialize components
    file_processor = FileProcessor()
    pii_detector = PIIDetector()
    content_analyzer = ContentAnalyzer()
    
    # Sidebar for file upload
    st.sidebar.header("📁 File Upload")
    uploaded_files = st.sidebar.file_uploader(
        "Choose files to process",
        accept_multiple_files=True,
        type=['pdf', 'docx', 'txt', 'png', 'jpg', 'jpeg', 'xlsx', 'pptx']
    )
    
    if uploaded_files:
        st.sidebar.success(f"Uploaded {len(uploaded_files)} file(s)")
        
        # Process files
        if st.sidebar.button("🚀 Process Files", type="primary"):
            with st.spinner("Processing files..."):
                results = []
                
                for uploaded_file in uploaded_files:
                    # Save uploaded file temporarily
                    with tempfile.NamedTemporaryFile(delete=False, suffix=f".{uploaded_file.name.split('.')[-1]}") as tmp_file:
                        tmp_file.write(uploaded_file.getvalue())
                        tmp_path = tmp_file.name
                    
                    try:
                        # Extract text from file
                        extracted_text = file_processor.process_file(tmp_path)
                        
                        if extracted_text:
                            # Detect and mask PII
                            cleaned_text, pii_found = pii_detector.detect_and_mask_pii(extracted_text)
                            
                            # Analyze content
                            analysis = content_analyzer.analyze_content(cleaned_text)
                            
                            results.append({
                                'filename': uploaded_file.name,
                                'original_text': extracted_text,
                                'cleaned_text': cleaned_text,
                                'pii_detected': pii_found,
                                'analysis': analysis
                            })
                        else:
                            st.warning(f"Could not extract text from {uploaded_file.name}")
                            
                    except Exception as e:
                        st.error(f"Error processing {uploaded_file.name}: {str(e)}")
                    
                    finally:
                        # Clean up temporary file
                        os.unlink(tmp_path)
                
                # Display results
                if results:
                    display_results(results)
    
    # Instructions
    st.markdown("---")
    st.markdown("### 📋 Instructions")
    st.markdown("""
    1. **Upload Files**: Use the sidebar to upload files (PDF, DOCX, TXT, images, XLSX, PPTX)
    2. **Process**: Click 'Process Files' to start automated cleansing and analysis
    3. **Review**: Check the results for PII detection and content analysis
    4. **Download**: Export cleaned data for further use
    """)

def display_results(results):
    st.header("📊 Processing Results")
    
    for i, result in enumerate(results):
        with st.expander(f"📄 {result['filename']}", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("🔍 PII Detection")
                if result['pii_detected']:
                    st.warning("⚠️ PII detected and masked")
                    for pii_type, count in result['pii_detected'].items():
                        st.write(f"- {pii_type}: {count} instances")
                else:
                    st.success("✅ No PII detected")
            
            with col2:
                st.subheader("📈 Content Analysis")
                if result['analysis']:
                    for category, items in result['analysis'].items():
                        if items:
                            st.write(f"**{category}**: {len(items)} found")
                            for item in items[:3]:  # Show first 3 items
                                st.write(f"- {item}")
                else:
                    st.info("No specific security content identified")
            
            # Show cleaned text
            st.subheader("📝 Cleaned Text")
            st.text_area("Cleaned content:", result['cleaned_text'], height=200, key=f"cleaned_{i}")
            
            # Download button
            st.download_button(
                label="💾 Download Cleaned Text",
                data=result['cleaned_text'],
                file_name=f"cleaned_{result['filename']}.txt",
                mime="text/plain",
                key=f"download_{i}"
            )

if __name__ == "__main__":
    main()
