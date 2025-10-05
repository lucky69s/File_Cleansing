# Enterprise File Cleansing System

A production-ready, modular system for automatically detecting and redacting Personally Identifiable Information (PII) from documents, images, and other file formats.

## 🚀 Features

### Core Capabilities
- **Multi-format Support**: PDF, DOCX, TXT, PNG, JPG, XLSX, PPTX
- **Advanced PII Detection**: Regex, ML, and context-aware detection
- **Intelligent Redaction**: Coordinate-based masking with multiple methods
- **Logo Detection**: YOLOv8-based company logo detection and removal
- **OCR Integration**: Tesseract OCR for text extraction from images
- **Audit Trail**: Comprehensive logging for compliance

### AI-Powered Detection
- **Google Gemini AI**: Intelligent PII detection with confirmation
- **spaCy NER**: Named Entity Recognition for person/organization detection
- **Transformer Models**: BERT-based entity classification
- **Context Awareness**: Smart filtering to reduce false positives

### Production Features
- **Modular Architecture**: Clean separation of concerns
- **CLI Interface**: Command-line tool for batch processing
- **Web UI**: Flask-based web interface
- **Audit Logging**: SQLite-based audit trail
- **Compliance Reports**: GDPR, SOX compliance reporting
- **Performance Optimization**: Multiprocessing and batch processing

## 📦 Installation

### Quick Setup
```bash
# Clone the repository
git clone <repository-url>
cd file-cleansing-system

# Run setup script
python setup.py
```

### Manual Installation
```bash
# Install system dependencies (Ubuntu/Debian)
sudo apt-get install tesseract-ocr poppler-utils libgl1-mesa-glx

# Install Python dependencies
pip install -r requirements.txt

# Download spaCy models
python -m spacy download en_core_web_sm
python -m spacy download en_core_web_md
```

## 🛠️ Usage

### Command Line Interface

```bash
# Process a single file
python cli.py process document.pdf --output cleaned_document.pdf

# Process multiple files
python cli.py process *.pdf --output-dir ./cleaned --confidence 0.8

# Use Gemini AI for detection
python cli.py process file.pdf --gemini --api-key YOUR_API_KEY

# Generate compliance report
python cli.py report --type gdpr --start-date 2024-01-01 --end-date 2024-12-31

# View processing statistics
python cli.py stats --days 30
```

### Web Interface

```bash
# Start the web server
python web_ui.py

# Access at http://localhost:5000
```

### Python API

```python
from src.pipeline import create_pipeline, CleansingConfig

# Create pipeline with custom configuration
config = CleansingConfig(
    use_gemini=True,
    gemini_api_key="your_api_key",
    confidence_threshold=0.8,
    redaction_method="black_mask"
)

pipeline = create_pipeline(config)

# Process a file
result = pipeline.process_file("document.pdf", "cleaned_document.pdf")

print(f"Success: {result.success}")
print(f"PII Detections: {len(result.pii_detections)}")
print(f"Redactions: {result.redaction_count}")
```

## 🏗️ Architecture

### Modular Design

```
src/
├── detectors.py          # PII detection engines
├── file_processor.py     # File format handlers
├── redactor.py          # Redaction and masking
├── audit_logger.py      # Audit and compliance
└── pipeline.py          # Main orchestration

cli.py                   # Command-line interface
web_ui.py               # Web interface
setup.py                # Installation script
```

### Detection Pipeline

1. **Regex Detector**: Structured PII (emails, phones, SSNs)
2. **Context Detector**: Context-aware name detection
3. **ML Detector**: spaCy and transformer-based NER
4. **Gemini Detector**: Google AI intelligent detection
5. **False Positive Filter**: Business context filtering
6. **Coordinate Mapping**: Text to image/PDF coordinates
7. **Redaction**: Apply masking with chosen method

## 🔧 Configuration

### Environment Variables
```bash
export GOOGLE_API_KEY="your_gemini_api_key"
export OPENAI_API_KEY="your_openai_api_key"
```

### Configuration File (config.env)
```ini
DETECTION_CONFIDENCE_THRESHOLD = 0.7
USE_REGEX_DETECTION = true
USE_CONTEXT_DETECTION = true
USE_ML_DETECTION = true
USE_GEMINI_AI = false
REDACTION_METHOD = "black_mask"
ENABLE_AUDIT_LOGGING = true
```

## 📊 Detection Methods

### Regex Detection (High Accuracy)
- Email addresses
- Phone numbers (Indian & International)
- Social Security Numbers
- Credit card numbers
- Aadhaar numbers
- PAN numbers
- IP addresses
- Dates of birth
- Passport numbers

### Context-Aware Detection
- Names with titles (Mr., Dr., etc.)
- Reported by patterns
- Contact person patterns
- Employee name patterns
- Client name patterns

### ML-Based Detection
- **spaCy NER**: Person, Organization, Location entities
- **Transformer Models**: BERT-based entity classification
- **Context Filtering**: Business vs. personal context

### Gemini AI Detection
- Intelligent PII identification
- Natural language understanding
- Context-aware confirmation
- Multi-language support

## 🎯 Redaction Methods

### Visual Redaction
- **Black Mask**: Solid black rectangles
- **White Mask**: Solid white rectangles
- **Blur**: Gaussian blur effect
- **Inpaint**: AI-based content removal
- **Pixelate**: Pixelation effect

### PDF Redaction
- **Reversible**: Visual masking only
- **Irreversible**: Permanent redaction (recommended)

## 📋 Audit and Compliance

### Audit Logging
- File processing logs
- PII detection records
- Redaction operations
- User activity tracking
- Security events

### Compliance Reports
- **GDPR**: Data protection compliance
- **SOX**: Financial data integrity
- **General**: Custom compliance reports

### Database Schema
```sql
-- Processing logs
CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY,
    file_hash TEXT NOT NULL,
    filename TEXT NOT NULL,
    processing_time REAL,
    pii_detected TEXT,
    redaction_count INTEGER,
    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- Security events
CREATE TABLE security_events (
    id INTEGER PRIMARY KEY,
    event_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    description TEXT,
    resolved BOOLEAN DEFAULT FALSE
);
```

## 🔍 Performance Optimization

### Batch Processing
```python
# Process multiple files efficiently
results = pipeline.process_files(file_paths, output_dir)
```

### Multiprocessing
```python
config = CleansingConfig(enable_multiprocessing=True, max_workers=4)
pipeline = create_pipeline(config)
```

### Memory Management
- Streaming file processing
- Temporary file cleanup
- Efficient coordinate mapping

## 🧪 Testing

### Run Tests
```bash
# Basic functionality test
python cli.py process sample_document.txt --verbose

# Test with different file types
python cli.py process *.pdf *.docx *.txt --output-dir ./test_output

# Generate test report
python cli.py report --type general
```

### Sample Files
- `sample_document.txt`: Contains various PII types
- Test with your own documents

## 🔒 Security Considerations

### Data Protection
- Files are processed locally
- No data sent to external services (unless using Gemini)
- Temporary files are automatically cleaned up
- Audit trail for all operations

### API Key Security
- Store API keys in environment variables
- Never commit API keys to version control
- Use separate keys for development/production

### Access Control
- Implement user authentication for web UI
- Restrict file upload sizes
- Validate file types and content

## 🚀 Deployment

### Docker Deployment
```dockerfile
FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    tesseract-ocr \
    poppler-utils \
    libgl1-mesa-glx

# Copy application
COPY . /app
WORKDIR /app

# Install Python dependencies
RUN pip install -r requirements.txt

# Download spaCy models
RUN python -m spacy download en_core_web_sm

# Expose port
EXPOSE 5000

# Start application
CMD ["python", "web_ui.py"]
```

### Production Considerations
- Use a reverse proxy (nginx)
- Enable HTTPS
- Set up monitoring and alerting
- Regular backup of audit database
- Log rotation and cleanup

## 📈 Monitoring and Analytics

### Processing Statistics
- Files processed per day
- Detection accuracy metrics
- Processing time trends
- Error rates and types

### Compliance Metrics
- PII detection rates
- Redaction effectiveness
- Audit trail completeness
- Security event trends

## 🤝 Contributing

### Development Setup
```bash
# Clone repository
git clone <repository-url>
cd file-cleansing-system

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install development dependencies
pip install -r requirements-dev.txt

# Run tests
python -m pytest tests/
```

### Code Structure
- Follow PEP 8 style guidelines
- Add type hints for all functions
- Include docstrings for all classes and methods
- Write tests for new functionality

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

### Documentation
- API Documentation: `API_DOCS.md`
- Compliance Guide: `COMPLIANCE.md`
- Troubleshooting: `TROUBLESHOOTING.md`

### Common Issues
1. **Tesseract not found**: Install tesseract-ocr package
2. **spaCy model missing**: Run `python -m spacy download en_core_web_sm`
3. **CUDA errors**: Install CPU-only PyTorch version
4. **Memory issues**: Reduce batch size or enable multiprocessing

### Getting Help
- Check the troubleshooting guide
- Review audit logs for error details
- Enable verbose logging for debugging
- Submit issues with detailed error messages

## 🔄 Version History

### v2.0.0 (Current)
- Modular architecture
- Gemini AI integration
- Enhanced redaction accuracy
- Comprehensive audit logging
- Web UI and CLI interfaces

### v1.0.0 (Legacy)
- Basic PII detection
- Simple redaction
- Limited file format support

---

**Built with ❤️ for enterprise data protection and compliance.**