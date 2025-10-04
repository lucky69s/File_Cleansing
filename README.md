# 🔒 VIT File Cleansing & Analysis System

**VIT Campus Connect - Cyber Simulation Exercise**  
**Enhanced Monolithic Solution with Production Features**

## 🚀 Quick Start

### 1. Installation
```bash
# Clone/navigate to project directory
cd /Users/nikhilkumar/optiv

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Install spaCy model
python -m spacy download en_core_web_sm

# Install Tesseract OCR (macOS)
brew install tesseract

# For Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
```

### 2. Run the Application
```bash
# Run the main application
streamlit run vit_main_app.py

# Open browser to http://localhost:8501
```

## 📁 Project Structure

```
VIT_File_Cleansing/
├── vit_main_app.py          # Main Streamlit application
├── file_processor.py        # File processing engine
├── pii_detector.py          # Enhanced PII detection
├── content_analyzer.py      # Security content analysis
├── security_handler.py      # Secure file operations
├── audit_logger.py          # Audit logging system
├── requirements.txt         # Dependencies
├── README.md               # This file
└── sample_files/           # Test files (create this)
    ├── sample_pii.txt
    ├── security_doc.txt
    └── client_data.txt
```

## 🎯 Features

### ✅ Core Functionality
- **Multi-format Support** - PDF, DOCX, TXT, PNG, JPG, XLSX, PPTX
- **Advanced PII Detection** - ML-enhanced with context awareness
- **Security Analysis** - Firewall rules, IAM policies, IDS/IPS logs
- **Secure Processing** - Encrypted temporary storage
- **Audit Logging** - Complete traceability

### ✅ Enhanced Features
- **Logo/Watermark Removal** - Visual content cleaning
- **Context-aware PII Detection** - "J. Smith from Acme Inc."
- **Smart Masking** - Preserves readability
- **Risk Assessment** - Security scoring
- **Compliance Ready** - GDPR/SOC 2 features

## 🔧 Configuration

### Security Settings
- **ML-based PII Detection** - Advanced detection algorithms
- **Audit Logging** - Complete processing trail
- **Security Scanning** - Malicious content detection
- **File Size Limits** - Configurable size restrictions

### Processing Settings
- **Parallel Processing** - Multiple files simultaneously
- **Processing Timeout** - Configurable time limits
- **Display Options** - Show original/cleaned text
- **Performance Metrics** - Real-time statistics

## 📊 Usage

### 1. Upload Files
- Use the file uploader to select multiple files
- Supported formats: PDF, DOCX, TXT, PNG, JPG, XLSX, PPTX
- Maximum file size: 50MB per file

### 2. Configure Settings
- **Security Settings**: Enable ML detection, audit logging, security scanning
- **Processing Settings**: Set file size limits, timeouts, parallel processing
- **Display Settings**: Choose what to show in results

### 3. Process Files
- Click "🚀 Process Files" to start processing
- Monitor progress in real-time
- View results as they become available

### 4. Review Results
- **PII Detection**: See what PII was found and masked
- **Security Analysis**: Review security findings
- **Download Options**: Get cleaned files and reports

## 🛡️ Security Features

### File Security
- **Encrypted Storage** - AES encryption for temporary files
- **Secure Cleanup** - Overwrite with random data before deletion
- **File Validation** - Malicious content detection
- **Sandboxed Processing** - Isolated processing environment

### PII Protection
- **Multi-layer Detection** - Regex + ML + context awareness
- **Smart Masking** - Preserves readability while protecting data
- **Audit Trail** - Complete processing history
- **Compliance Ready** - GDPR/SOC 2 features

## 📈 Analytics & Reporting

### System Metrics
- **Files Processed** - Total count and daily statistics
- **PII Detection Accuracy** - Precision, recall, F1-score
- **Processing Performance** - Speed and efficiency metrics
- **Security Score** - Overall security assessment

### Audit Logs
- **Processing History** - Complete audit trail
- **Security Events** - Incident tracking
- **Compliance Reports** - Regulatory compliance
- **Export Options** - JSON/CSV export

## 🧪 Testing

### Test Files
Create these sample files for testing:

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

**client_data.txt**
```
Client: TechCorp Solutions
Contact: sarah.johnson@techcorp.com
Phone: (555) 987-6543
Project: Security Assessment
```

## 🚨 Troubleshooting

### Common Issues

1. **Tesseract not found**
   ```bash
   # macOS
   brew install tesseract
   
   # Windows - Download from GitHub
   # Set path in code if needed
   ```

2. **spaCy model not found**
   ```bash
   python -m spacy download en_core_web_sm
   ```

3. **Import errors**
   ```bash
   pip install --upgrade -r requirements.txt
   ```

4. **File processing fails**
   - Check file format support
   - Verify file size limits
   - Check file permissions

### Performance Issues

1. **Slow processing**
   - Enable parallel processing
   - Reduce file size limits
   - Check system resources

2. **Memory issues**
   - Process files individually
   - Reduce batch size
   - Clear temporary files

## 📋 Requirements

### System Requirements
- **Python 3.8+**
- **4GB RAM minimum**
- **1GB free disk space**
- **Internet connection** (for model downloads)

### Dependencies
- **Streamlit** - Web interface
- **PyPDF2** - PDF processing
- **python-docx** - Word document processing
- **pytesseract** - OCR functionality
- **spaCy** - Natural language processing
- **cryptography** - Encryption
- **pandas** - Data manipulation
- **openpyxl** - Excel processing
- **python-pptx** - PowerPoint processing

## 🎯 VIT Presentation

### Demo Scenarios
1. **PII Detection Demo** - Show ML-enhanced detection
2. **Security Analysis Demo** - Firewall rules and IAM policies
3. **Logo Removal Demo** - Visual content cleaning
4. **Audit Trail Demo** - Complete traceability
5. **Performance Demo** - Speed and accuracy metrics

### Key Features to Highlight
- **Advanced PII Detection** - ML + context awareness
- **Security Content Analysis** - Comprehensive security scanning
- **Secure Processing** - Enterprise-grade security
- **Audit Compliance** - Complete traceability
- **User-Friendly Interface** - Professional appearance

## 🏆 Success Metrics

### Technical Metrics
- **File Processing**: 5+ formats supported
- **PII Detection**: >95% accuracy
- **Processing Speed**: <10 seconds per file
- **Security Score**: A+ rating

### Business Metrics
- **Functionality**: All requirements met
- **Usability**: Intuitive interface
- **Reliability**: Consistent results
- **Presentation**: Professional demo

## 🚀 Ready to Go!

Your VIT File Cleansing & Analysis System is ready for:
- ✅ **24-hour sprint development**
- ✅ **VIT presentation**
- ✅ **Production deployment**
- ✅ **Enterprise use**

**Start with the installation and let's build an impressive solution!** 💪