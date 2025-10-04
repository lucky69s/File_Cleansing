# 24-Hour Sprint Setup Guide

## Immediate Setup (30 minutes)

### 1. Environment Setup
```bash
# Clone/navigate to project directory
cd /Users/nikhilkumar/optiv

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install Tesseract OCR (macOS)
brew install tesseract

# Verify installation
python -c "import streamlit, PyPDF2, pytesseract; print('All packages installed successfully')"
```

### 2. Test the Application
```bash
# Run the Streamlit app
streamlit run app.py

# Open browser to http://localhost:8501
```

## Team Workflow (24 hours)

### Hour 1-6: Core Development
**Person 1 - File Processing**
- Test file reading with sample files
- Debug OCR issues
- Add error handling

**Person 2 - PII Detection**
- Test regex patterns
- Add more PII types
- Improve masking accuracy

**Person 3 - UI Development**
- Customize Streamlit interface
- Add progress bars
- Improve result display

**Person 4 - Content Analysis**
- Test security pattern detection
- Add more security keywords
- Improve analysis accuracy

**Person 5 - Integration**
- Test all components together
- Fix integration issues
- Prepare test data

### Hour 7-12: Testing & Refinement
- Test with provided sample files
- Fix bugs and edge cases
- Improve user experience
- Add error handling

### Hour 13-18: Enhancement
- Add more file type support
- Improve PII detection accuracy
- Enhance security analysis
- Add export features

### Hour 19-24: Final Preparation
- Final testing
- Prepare presentation
- Create demo scenarios
- Document results

## Quick Testing

### Test Files to Create
1. **PDF with PII**: Create a PDF with sample emails, phone numbers
2. **Image with text**: Screenshot of a document
3. **Excel with data**: Sample spreadsheet with contact info
4. **Word document**: Document with company names and addresses

### Sample Test Data
```
Sample text with PII:
John Doe
Email: john.doe@company.com
Phone: (555) 123-4567
SSN: 123-45-6789
Address: 123 Main Street, Anytown, NY 12345
```

## Troubleshooting

### Common Issues
1. **Tesseract not found**: Install with `brew install tesseract`
2. **Import errors**: Check virtual environment activation
3. **File processing fails**: Check file permissions and formats
4. **OCR not working**: Verify Tesseract installation

### Quick Fixes
```bash
# If Tesseract path issues
export TESSERACT_CMD='/opt/homebrew/bin/tesseract'

# If package import issues
pip install --upgrade -r requirements.txt

# If Streamlit issues
streamlit run app.py --server.port 8502
```

## Demo Preparation

### Key Demo Points
1. **File Upload**: Show multiple file types
2. **PII Detection**: Demonstrate masking
3. **Security Analysis**: Show pattern recognition
4. **Results Export**: Download cleaned files

### Sample Demo Script
1. Upload a PDF with PII
2. Show original vs cleaned text
3. Highlight detected security content
4. Export results
5. Explain the workflow

## Success Metrics
- ✅ All file types process without errors
- ✅ PII detection accuracy > 80%
- ✅ Security content identified correctly
- ✅ Clean UI with good user experience
- ✅ Ready for presentation
