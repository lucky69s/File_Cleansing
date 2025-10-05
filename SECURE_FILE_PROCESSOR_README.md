# 🔒 Secure File Processor - PII Removal & Download System

A comprehensive system for automatically removing personal identifiable information (PII) from files and providing secure download packages.

## ✨ Features

- **🛡️ Automatic PII Detection**: Detects names, emails, phone numbers, addresses, SSNs, and more
- **📄 Multi-Format Support**: PDF, Excel (XLSX/XLS), Images (PNG/JPG), Documents (DOCX/TXT)
- **🔍 Security Analysis**: Provides detailed security assessment and recommendations
- **📦 Secure Downloads**: Creates ZIP packages with cleansed files and analysis reports
- **🌐 Web Interface**: User-friendly web application for easy file processing
- **💻 Command Line**: CLI tool for batch processing and automation
- **🤖 AI-Powered**: Uses Gemini AI for intelligent PII detection and analysis

## 🚀 Quick Start

### Web Interface (Recommended)

1. **Start the web application**:
   ```bash
   ./start_secure_processor.sh
   ```

2. **Open your browser** and go to: `http://localhost:5000`

3. **Upload files** by dragging and dropping or clicking to browse

4. **Download secure files** after processing is complete

### Command Line Interface

1. **Process a single file**:
   ```bash
   python3 secure_file_processor_cli.py document.pdf
   ```

2. **Process multiple files**:
   ```bash
   python3 secure_file_processor_cli.py *.pdf *.xlsx
   ```

3. **Process specific files**:
   ```bash
   python3 secure_file_processor_cli.py file1.pdf file2.xlsx file3.docx
   ```

## 📊 What Gets Processed

### PII Types Detected & Removed:
- ✅ **Names**: Personal names, titles, suffixes
- ✅ **Email Addresses**: All email formats
- ✅ **Phone Numbers**: US, Indian, International formats
- ✅ **Addresses**: Street addresses, ZIP codes
- ✅ **Social Security Numbers**: SSN formats
- ✅ **Credit Card Numbers**: Credit card patterns
- ✅ **IP Addresses**: IPv4 and IPv6
- ✅ **MAC Addresses**: Network hardware addresses
- ✅ **Financial Amounts**: Currency values
- ✅ **Employee IDs**: Various ID formats
- ✅ **Account Numbers**: Bank account numbers
- ✅ **Tax IDs**: Tax identification numbers
- ✅ **Driver Licenses**: License numbers
- ✅ **Medical Records**: Patient IDs and record numbers

### File Types Supported:
- 📄 **PDF Documents**: Text-based and image-based PDFs
- 📊 **Excel Files**: XLSX and XLS formats
- 🖼️ **Images**: PNG, JPG, JPEG (OCR processing)
- 📝 **Documents**: DOCX, DOC, TXT files

## 📁 Output Files

Each processed file generates:

1. **Cleansed File**: Original file with PII replaced by `[REDACTED_*]` placeholders
2. **Text Version**: Clean text content (for PDFs)
3. **Analysis Report**: JSON file with detailed security analysis
4. **Download Package**: ZIP file containing all processed files

### Download Package Contents:
```
secure_files_YYYYMMDD_HHMMSS.zip
├── original_file_cleansed.pdf
├── original_file_cleansed.txt
├── original_file_analysis_report.json
├── analysis_summary.json
└── README.txt
```

## 🔧 Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package manager)

### Required Packages
```bash
pip install flask openpyxl pytesseract pillow
```

### Optional Dependencies
- **Tesseract OCR**: For image text extraction
  ```bash
  # macOS
  brew install tesseract
  
  # Ubuntu/Debian
  sudo apt-get install tesseract-ocr
  
  # Windows
  # Download from: https://github.com/UB-Mannheim/tesseract/wiki
  ```

## 🌐 Web Interface Features

### Upload Section
- Drag and drop file upload
- Support for multiple file formats
- Real-time progress indication
- File validation and error handling

### Analysis Results
- Security risk assessment (Low/Medium/High)
- Detailed PII detection summary
- Key findings and recommendations
- File processing status

### Download Section
- One-click download of secure files
- ZIP package with all processed files
- Analysis reports and documentation
- Secure file sharing ready

## 💻 Command Line Usage

### Basic Usage
```bash
# Process a single file
python3 secure_file_processor_cli.py document.pdf

# Process multiple files
python3 secure_file_processor_cli.py *.pdf *.xlsx

# Process specific files
python3 secure_file_processor_cli.py file1.pdf file2.xlsx file3.docx
```

### Output
The CLI provides:
- Real-time processing status
- Detailed analysis results
- Security assessment
- Download package creation
- Error handling and reporting

## 🔒 Security Features

### PII Masking
- All personal information replaced with `[REDACTED_*]` placeholders
- Preserves document structure and formatting
- Maintains readability while ensuring privacy

### Secure Processing
- Files processed in isolated directories
- Original files not included in downloads
- Temporary files automatically cleaned up
- Session-based processing for web interface

### Analysis Reports
- Comprehensive security assessment
- PII detection statistics
- Risk level evaluation
- Compliance recommendations

## 📈 Example Output

### Processing Results
```
📊 Files Processed: 3
✅ Successful: 3
❌ Failed: 0
🛡️ PII Removed: 3

📋 ANALYSIS RESULTS:
----------------------------------------

📄 File: employee_data
   Type: .xlsx
   Security: Medium Risk
   PII Removed: Yes
   Key Findings:
     Detected 15 PII items across 4 categories
     • Found 8 personal names requiring masking
     • Identified 5 email addresses
     • Located 2 phone numbers
```

### Download Package
```
📦 Creating download package...
   📄 Added: employee_data_cleansed_excel.xlsx
   📄 Added: employee_data_cleansed_text.txt
   📄 Added: employee_data_analysis_report.json
   📄 Added: analysis_summary.json
   📄 Added: README.txt
✅ Download package created: secure_files_20241005_194220.zip
```

## 🛠️ Advanced Configuration

### Environment Variables
```bash
# Gemini AI API Key (optional, for enhanced analysis)
export GEMINI_API_KEY="your-api-key-here"

# Custom output directory
export OUTPUT_DIR="/path/to/output"
```

### Custom Processing
The system can be extended to support additional file types and PII patterns by modifying the `comprehensive_file_processor.py` file.

## 🔍 Troubleshooting

### Common Issues

1. **File Upload Fails**
   - Check file format is supported
   - Ensure file is not corrupted
   - Verify file permissions

2. **PII Not Detected**
   - Some formats may require manual review
   - Check if file contains readable text
   - Verify OCR is working for images

3. **Download Issues**
   - Check available disk space
   - Verify output directory permissions
   - Ensure ZIP creation completed successfully

### Log Files
Processing logs are available in the console output and can be redirected to files for debugging.

## 📞 Support

For issues, questions, or feature requests:
1. Check the troubleshooting section above
2. Review the error messages in the console output
3. Verify all dependencies are properly installed
4. Check file permissions and disk space

## 🔄 Updates & Maintenance

The system automatically:
- Cleans up temporary files
- Manages session data
- Handles file processing errors gracefully
- Provides detailed error reporting

## 📋 License

This tool is designed for secure file processing and PII removal. Ensure compliance with your organization's data handling policies and applicable regulations.

---

**🔒 Secure File Processing - Protecting Privacy Through Technology**
