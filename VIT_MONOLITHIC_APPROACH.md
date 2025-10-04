# 🎯 VIT CAMPUS CONNECT - MONOLITHIC APPROACH
## Simple File Cleansing & Analysis System

**Project:** VIT Campus Connect Cyber Simulation Exercise  
**Architecture:** Simple Monolithic Design  
**Timeline:** 24 hours  
**Team:** 5 people  
**Goal:** Working prototype for presentation

---

## 📋 PROJECT OVERVIEW

### **Problem Statement**
Security Consultants receive client data in various formats (PDFs, images, spreadsheets, presentations) containing sensitive information that must be cleansed before analysis.

### **Solution Requirements**
- ✅ **File Cleansing** - Remove/mask client logos, names, and PII
- ✅ **File Analysis** - Extract and analyze security content
- ✅ **Text Extraction** - OCR for images, scanned PDFs
- ✅ **Content Interpretation** - Identify IAM policies, firewall rules, IDS/IPS logs
- ✅ **Standardized Output** - Clean, readable format for consultants

### **Expected Deliverables**
1. **Solution Design Walkthrough** - PowerPoint presentation
2. **Working Prototype** - Simple UI for file upload and processing
3. **Demo** - Live demonstration of the system

---

## 🏗️ MONOLITHIC ARCHITECTURE

### **Simple Single-Application Design**
```
┌─────────────────────────────────────────────────────────────────┐
│                    MONOLITHIC APPLICATION                      │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                STREAMLIT UI LAYER                          ││
│  │  • File Upload Interface                                  ││
│  │  • Processing Status Display                              ││
│  │  • Results Visualization                                  ││
│  │  • Download Cleaned Files                                  ││
│  └─────────────────────────────────────────────────────────────┘│
│                                │                               │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                PROCESSING ENGINE                           ││
│  │  • File Processing (PDF, DOCX, images, Excel, PowerPoint) ││
│  │  • OCR Text Extraction                                    ││
│  │  • PII Detection & Masking                                ││
│  │  • Security Content Analysis                               ││
│  │  • Output Generation                                       ││
│  └─────────────────────────────────────────────────────────────┘│
│                                │                               │
│  ┌─────────────────────────────────────────────────────────────┐│
│  │                DATA LAYER                                  ││
│  │  • Local File Storage                                      ││
│  │  • Temporary Processing Files                             ││
│  │  • Results Cache                                           ││
│  └─────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────┘
```

### **Technology Stack**
- **Frontend:** Streamlit (single-page application)
- **Backend:** Python (integrated processing)
- **File Processing:** PyPDF2, python-docx, pytesseract, openpyxl
- **AI/ML:** spaCy, regex patterns for PII detection
- **Storage:** Local file system
- **Deployment:** Single Python application

---

## 📁 PROJECT STRUCTURE

```
VIT_File_Cleansing/
├── main_app.py                 # Main Streamlit application
├── file_processor.py          # File processing engine
├── pii_detector.py            # PII detection and masking
├── content_analyzer.py        # Security content analysis
├── utils.py                   # Utility functions
├── requirements.txt           # Dependencies
├── README.md                  # Setup instructions
├── sample_files/             # Test files
│   ├── sample_pii.pdf
│   ├── security_doc.docx
│   └── client_data.xlsx
└── output/                   # Processed files output
    ├── cleaned_files/
    └── reports/
```

---

## 🚀 IMPLEMENTATION APPROACH

### **Phase 1: Core Setup (Hours 1-2)**
**All Team Members Together**

#### **Hour 1: Environment Setup**
```bash
# 1. Create project directory
mkdir VIT_File_Cleansing
cd VIT_File_Cleansing

# 2. Set up virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install streamlit PyPDF2 python-docx pytesseract pillow pandas openpyxl python-pptx spacy

# 4. Download spaCy model
python -m spacy download en_core_web_sm

# 5. Test basic setup
streamlit --version
```

#### **Hour 2: Create Test Files**
Create sample files for testing:

**sample_pii.txt**
```
John Smith
Email: john.smith@acmecorp.com
Phone: (555) 123-4567
SSN: 123-45-6789
Address: 123 Business Ave, New York, NY 10001
Company: ACME Corporation
```

**security_doc.txt**
```
Firewall Rules:
allow tcp 192.168.1.0/24 any
deny tcp any 10.0.0.0/8

IAM Policy:
policy admin-role allow read-write
user john.doe group administrators

Security Alert:
alert 192.168.1.100 attempted intrusion
```

### **Phase 2: Parallel Development (Hours 3-8)**
**Divide and Conquer**

#### **Person A: File Processing (6 hours)**
**File:** `file_processor.py`
**Tasks:**
- Implement PDF text extraction
- Add DOCX processing
- Set up OCR for images
- Handle Excel and PowerPoint files
- Add error handling

**Key Functions:**
```python
def process_pdf(file_path):
    """Extract text from PDF files"""
    
def process_docx(file_path):
    """Extract text from Word documents"""
    
def process_image(file_path):
    """OCR text extraction from images"""
    
def process_excel(file_path):
    """Extract data from Excel files"""
```

#### **Person B: PII Detection (6 hours)**
**File:** `pii_detector.py`
**Tasks:**
- Implement regex patterns for PII
- Add email, phone, SSN detection
- Create masking functions
- Handle client name detection
- Add confidence scoring

**Key Functions:**
```python
def detect_pii(text):
    """Detect PII in text using regex patterns"""
    
def mask_pii(text, pii_locations):
    """Mask detected PII with placeholders"""
    
def detect_client_names(text):
    """Identify potential client company names"""
```

#### **Person C: Security Analysis (6 hours)**
**File:** `content_analyzer.py`
**Tasks:**
- Identify firewall rules
- Detect IAM policies
- Find IDS/IPS logs
- Analyze security content
- Generate insights

**Key Functions:**
```python
def analyze_firewall_rules(text):
    """Extract firewall rule statements"""
    
def analyze_iam_policies(text):
    """Identify IAM policy statements"""
    
def analyze_security_logs(text):
    """Find IDS/IPS log entries"""
```

#### **Person D: UI Development (6 hours)**
**File:** `main_app.py`
**Tasks:**
- Create Streamlit interface
- Add file upload functionality
- Design results display
- Implement download features
- Add progress indicators

**Key Components:**
```python
def main():
    """Main Streamlit application"""
    
def upload_files():
    """File upload interface"""
    
def display_results():
    """Results visualization"""
    
def download_cleaned_files():
    """Download processed files"""
```

#### **Person E: Integration & Testing (6 hours)**
**Tasks:**
- Integrate all components
- Test with sample files
- Fix integration issues
- Prepare demo scenarios
- Create documentation

### **Phase 3: Integration (Hours 9-12)**
**All Team Members Together**

#### **Hours 9-10: Component Integration**
- Merge all components into main application
- Fix integration issues
- Test end-to-end workflow
- Resolve conflicts

#### **Hours 11-12: Testing & Debugging**
- Test with all file types
- Fix bugs and edge cases
- Improve user experience
- Add error handling

### **Phase 4: Enhancement (Hours 13-16)**
**Focused Development**

#### **Hours 13-14: Feature Enhancement**
- Improve PII detection accuracy
- Enhance security analysis
- Add more file format support
- Optimize performance

#### **Hours 15-16: UI Polish**
- Improve user interface
- Add better visualizations
- Enhance results display
- Add export functionality

### **Phase 5: Presentation Prep (Hours 17-24)**
**Final Preparation**

#### **Hours 17-20: Final Testing**
- Comprehensive testing
- Performance optimization
- Bug fixes
- User experience improvements

#### **Hours 21-24: Presentation Preparation**
- Create PowerPoint slides
- Prepare demo scenarios
- Practice presentation
- Final validation

---

## 💻 CORE IMPLEMENTATION

### **Main Application Structure**
```python
# main_app.py
import streamlit as st
from file_processor import FileProcessor
from pii_detector import PIIDetector
from content_analyzer import ContentAnalyzer

def main():
    st.set_page_config(
        page_title="VIT File Cleansing System",
        page_icon="🔒",
        layout="wide"
    )
    
    st.title("🔒 File Cleansing & Analysis System")
    st.markdown("**VIT Campus Connect - Cyber Simulation Exercise**")
    
    # Initialize components
    file_processor = FileProcessor()
    pii_detector = PIIDetector()
    content_analyzer = ContentAnalyzer()
    
    # File upload
    uploaded_files = st.file_uploader(
        "Upload files for processing",
        accept_multiple_files=True,
        type=['pdf', 'docx', 'txt', 'png', 'jpg', 'xlsx', 'pptx']
    )
    
    if uploaded_files:
        if st.button("🚀 Process Files"):
            process_files(uploaded_files, file_processor, pii_detector, content_analyzer)

def process_files(uploaded_files, file_processor, pii_detector, content_analyzer):
    """Process uploaded files"""
    for uploaded_file in uploaded_files:
        # Extract text
        text = file_processor.process_file(uploaded_file)
        
        # Detect and mask PII
        cleaned_text, pii_found = pii_detector.detect_and_mask_pii(text)
        
        # Analyze security content
        analysis = content_analyzer.analyze_content(cleaned_text)
        
        # Display results
        display_results(uploaded_file.name, cleaned_text, pii_found, analysis)
```

### **File Processing Engine**
```python
# file_processor.py
import PyPDF2
import pytesseract
from PIL import Image
import pandas as pd
from docx import Document
from pptx import Presentation

class FileProcessor:
    def __init__(self):
        pass
    
    def process_file(self, file_path):
        """Process different file types"""
        file_extension = os.path.splitext(file_path)[1].lower()
        
        if file_extension == '.pdf':
            return self.process_pdf(file_path)
        elif file_extension == '.docx':
            return self.process_docx(file_path)
        elif file_extension in ['.png', '.jpg', '.jpeg']:
            return self.process_image(file_path)
        elif file_extension in ['.xlsx', '.xls']:
            return self.process_excel(file_path)
        elif file_extension == '.pptx':
            return self.process_powerpoint(file_path)
        else:
            return self.process_text(file_path)
    
    def process_pdf(self, file_path):
        """Extract text from PDF"""
        text = ""
        with open(file_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            for page in pdf_reader.pages:
                text += page.extract_text() + "\n"
        return text.strip()
    
    def process_image(self, file_path):
        """OCR text extraction from images"""
        image = Image.open(file_path)
        text = pytesseract.image_to_string(image)
        return text.strip()
```

### **PII Detection System**
```python
# pii_detector.py
import re
from typing import Dict, List, Tuple

class PIIDetector:
    def __init__(self):
        self.patterns = {
            'email': r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            'phone': r'(\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})',
            'ssn': r'\b\d{3}-?\d{2}-?\d{4}\b',
            'credit_card': r'\b\d{4}[-\s]?\d{4}[-\s]?\d{4}[-\s]?\d{4}\b',
            'address': r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Drive|Dr)\b'
        }
    
    def detect_and_mask_pii(self, text: str) -> Tuple[str, Dict[str, int]]:
        """Detect and mask PII in text"""
        masked_text = text
        pii_found = {}
        
        for pii_type, pattern in self.patterns.items():
            matches = re.findall(pattern, masked_text, re.IGNORECASE)
            if matches:
                pii_found[pii_type] = len(matches)
                masked_text = re.sub(pattern, f'[{pii_type.upper()}_MASKED]', masked_text, flags=re.IGNORECASE)
        
        return masked_text, pii_found
```

### **Security Content Analyzer**
```python
# content_analyzer.py
import re
from typing import Dict, List

class ContentAnalyzer:
    def __init__(self):
        self.security_patterns = {
            'firewall_rules': [
                r'allow\s+\w+.*\d+\.\d+\.\d+\.\d+',
                r'deny\s+\w+.*\d+\.\d+\.\d+\.\d+',
                r'iptables.*-A.*-j'
            ],
            'iam_policies': [
                r'policy\s+\w+.*allow',
                r'policy\s+\w+.*deny',
                r'role\s+\w+.*permission'
            ],
            'ids_ips_logs': [
                r'alert.*\d+\.\d+\.\d+\.\d+',
                r'warning.*\d+\.\d+\.\d+\.\d+',
                r'intrusion.*detected'
            ]
        }
    
    def analyze_content(self, text: str) -> Dict[str, List[str]]:
        """Analyze text for security content"""
        analysis_results = {}
        
        for category, patterns in self.security_patterns.items():
            matches = []
            for pattern in patterns:
                found = re.findall(pattern, text, re.IGNORECASE)
                matches.extend(found)
            if matches:
                analysis_results[category] = list(set(matches))
        
        return analysis_results
```

---

## 🎯 DEMO SCENARIOS

### **Demo 1: PII Detection and Masking**
1. Upload a PDF with sample PII data
2. Show original text with highlighted PII
3. Display masked version
4. Explain detection accuracy

### **Demo 2: Security Content Analysis**
1. Upload a document with firewall rules
2. Show detected security patterns
3. Display categorized findings
4. Generate security insights

### **Demo 3: Multi-Format Processing**
1. Upload different file types (PDF, DOCX, image)
2. Show text extraction process
3. Display unified results
4. Export cleaned files

---

## 📊 SUCCESS METRICS

### **Technical Metrics**
- **File Processing:** Support 5+ file formats
- **PII Detection:** >90% accuracy
- **Processing Speed:** <10 seconds per file
- **User Experience:** Intuitive interface

### **Business Metrics**
- **Functionality:** All requirements met
- **Usability:** Easy to use interface
- **Reliability:** Consistent results
- **Presentation:** Professional demo

---

## 🚀 DEPLOYMENT INSTRUCTIONS

### **Quick Start**
```bash
# 1. Clone/setup project
cd VIT_File_Cleansing

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run application
streamlit run main_app.py

# 4. Open browser to http://localhost:8501
```

### **Requirements**
```txt
streamlit==1.28.1
PyPDF2==3.0.1
python-docx==0.8.11
pytesseract==0.3.10
Pillow==10.0.1
pandas==2.1.1
openpyxl==3.1.2
python-pptx==0.6.21
spacy==3.7.2
```

---

## 📋 PRESENTATION CHECKLIST

### **Solution Design Walkthrough**
- ✅ File cleansing workflow explanation
- ✅ File analysis workflow demonstration
- ✅ Text extraction capabilities
- ✅ Content interpretation features
- ✅ Standardized output format

### **Working Prototype**
- ✅ Simple UI for file upload
- ✅ Live processing demonstration
- ✅ Results visualization
- ✅ Download functionality
- ✅ Error handling

### **Demo Preparation**
- ✅ Sample files ready
- ✅ Demo scenarios practiced
- ✅ Backup plans prepared
- ✅ Technical issues resolved
- ✅ Presentation materials ready

---

## 🎉 EXPECTED OUTCOMES

### **Deliverables**
1. **Working Prototype** - Functional file cleansing system
2. **Solution Design** - PowerPoint presentation
3. **Live Demo** - Real-time processing demonstration
4. **Technical Documentation** - Implementation details

### **Success Criteria**
- ✅ All file formats supported
- ✅ PII detection working
- ✅ Security analysis functional
- ✅ Clean, professional interface
- ✅ Ready for presentation

---

## 🏆 **MONOLITHIC APPROACH BENEFITS**

### **Simplicity**
- Single application to manage
- Easy to understand and modify
- Quick development and testing
- Simple deployment

### **Team Efficiency**
- Clear division of responsibilities
- Easy integration
- Minimal complexity
- Focus on core functionality

### **Presentation Ready**
- Single demo application
- Easy to explain architecture
- Quick setup and testing
- Professional appearance

---

**🚀 Ready to build a simple, effective file cleansing system for VIT Campus Connect!**

**This monolithic approach is perfect for your 24-hour sprint and presentation requirements!** 💪
