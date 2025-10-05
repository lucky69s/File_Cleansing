# Comprehensive File Processing Pipeline

A complete end-to-end solution for processing diverse file formats with advanced PII detection, logo masking, and security analysis using modular, extensible architecture.

## 🚀 Features

### Core Capabilities
- **Multi-Format Support**: PDF, PNG, JPG, DOCX, PPTX, XLSX, TXT
- **Advanced PII Detection**: AI-powered identification with Gemini verification
- **Logo Detection & Masking**: YOLO-based logo detection with template matching
- **OCR Processing**: Multiple OCR engines with preprocessing
- **Security Analysis**: IAM policies, firewall rules, IDS/IPS logs detection
- **Comprehensive Redaction**: Coordinate-based masking with bounding box merging
- **Audit Logging**: Complete audit trail with SQLite database
- **Performance Optimization**: Batch processing and parallel execution

### Advanced Features
- **Gemini Verification**: AI-powered verification of detected regions
- **Extensible Architecture**: Easy integration of new detection models
- **Multiple Interfaces**: CLI and modern web UI
- **Comprehensive Reporting**: Detailed analytics and compliance reports
- **Plugin System**: Support for custom detectors and processors
- **Configuration Management**: YAML/JSON configuration support

## 📁 Project Structure

```
src/
├── core/
│   ├── file_processor.py      # Multi-format file processing
│   ├── ocr_processor.py       # OCR with multiple engines
│   ├── logo_detector.py       # Logo detection (YOLO, template, features)
│   ├── pii_detector.py       # PII detection with Gemini verification
│   ├── redactor.py           # Advanced redaction with merging
│   ├── audit_logger.py       # Comprehensive audit logging
│   ├── reporting.py          # Report generation and analytics
│   └── pipeline.py           # End-to-end pipeline orchestration
├── cli.py                    # Command-line interface
├── web_ui.py                 # Streamlit web interface
└── __init__.py

main.py                       # Main entry point
requirements.txt              # Python dependencies
ML_RECOMMENDATIONS.md         # ML models and prompt strategies
EXTENSIBILITY_GUIDE.md       # How to extend the pipeline
```

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- Tesseract OCR
- CUDA (optional, for GPU acceleration)

### System Dependencies

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-eng
sudo apt-get install libgl1-mesa-glx libglib2.0-0
```

**macOS:**
```bash
brew install tesseract
```

**Windows:**
Download and install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki

### Python Installation

1. **Clone the repository:**
```bash
git clone <repository-url>
cd comprehensive-file-processing-pipeline
```

2. **Create virtual environment:**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies:**
```bash
pip install -r requirements.txt
```

4. **Download YOLO model (optional):**
```bash
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt
```

5. **Set up environment variables:**
```bash
cp .env.example .env
# Edit .env with your API keys
```

## 🚀 Quick Start

### Web Interface (Recommended)

```bash
python main.py web
```

Open your browser to `http://localhost:8501`

### Command Line Interface

```bash
# Process a single file
python main.py cli process --file document.pdf --output-dir ./output --verbose

# Process multiple files
python main.py cli process --files file1.pdf file2.jpg file3.docx --output-dir ./batch_output

# Generate processing report
python main.py cli report --type processing --start-date 2024-01-01 --end-date 2024-01-31

# Show pipeline status
python main.py cli status
```

### Programmatic Usage

```python
from src.core.pipeline import FileProcessingPipeline

# Initialize pipeline
pipeline = FileProcessingPipeline(
    gemini_api_key="your_gemini_api_key",
    enable_verification=True,
    max_workers=4
)

# Process single file
results = pipeline.process_single_file("document.pdf")

# Process multiple files
results = pipeline.process_batch_files(["file1.pdf", "file2.jpg"])

# Generate report
report = pipeline.generate_comprehensive_report()
```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file:

```bash
# Gemini API Key for verification
GEMINI_API_KEY=your_gemini_api_key

# Model paths
YOLO_MODEL_PATH=yolov8n.pt
CUSTOM_MODEL_PATH=models/custom_model.pt

# Database
AUDIT_DB_PATH=audit.db

# Processing settings
MAX_WORKERS=4
ENABLE_VERIFICATION=true
```

### Configuration File

Create `config.yaml`:

```yaml
gemini_api_key: "your_gemini_api_key"
audit_db_path: "audit.db"
max_workers: 4
enable_verification: true

# Detection settings
pii_detection:
  confidence_threshold: 0.7
  enable_regex: true
  enable_custom_model: false

logo_detection:
  confidence_threshold: 0.5
  enable_yolo: true
  enable_template: false

# OCR settings
ocr_settings:
  engine: "tesseract"
  enable_preprocessing: true
  languages: ["eng"]
```

## 🔧 Advanced Usage

### Custom Detection Models

```python
from src.core.detectors.custom_logo_detector import CustomLogoDetector

# Initialize custom detector
detector = CustomLogoDetector(
    model_path="models/custom_logo_model.pt",
    confidence_threshold=0.6
)

# Use in pipeline
pipeline = FileProcessingPipeline(
    custom_model_path="models/custom_logo_model.pt"
)
```

### Batch Processing with Progress

```python
def progress_callback(completed, total, current_file):
    print(f"Progress: {completed}/{total} - {current_file}")

results = pipeline.process_batch_files(
    file_paths=["file1.pdf", "file2.jpg", "file3.docx"],
    progress_callback=progress_callback
)
```

### Custom Verification

```python
from src.core.verifiers.custom_verifier import CustomVerifier

# Initialize custom verifier
verifier = CustomVerifier({
    'threshold': 0.8,
    'method': 'rule_based'
})

# Use in PII detector
pii_detector = EnhancedPIIDetector(
    custom_verifier_config={'threshold': 0.8}
)
```

## 📊 Output Formats

### Processing Results

```json
{
  "file_info": {
    "filename": "document.pdf",
    "file_type": ".pdf",
    "processing_time": 2.34,
    "file_size": 1024000
  },
  "pii_detections": [
    {
      "text": "john.doe@example.com",
      "pii_type": "email",
      "confidence": 0.95,
      "verified": true,
      "verification_confidence": 0.92
    }
  ],
  "logo_detections": [
    {
      "bbox": [100, 50, 200, 100],
      "confidence": 0.87,
      "class_name": "logo",
      "method": "yolo"
    }
  ],
  "output_files": {
    "redacted_pdf": "document_redacted.pdf",
    "analysis_report": "document_analysis.json"
  }
}
```

### Audit Logs

The system maintains comprehensive audit logs in SQLite format:

- **Processing Events**: File processing details
- **Security Events**: Security-related incidents
- **Performance Metrics**: Processing performance data
- **Verification Logs**: AI verification results

### Reports

Generate comprehensive reports:

- **Processing Reports**: Detailed processing analytics
- **Security Reports**: Security analysis and compliance
- **Compliance Reports**: GDPR, CCPA, HIPAA compliance metrics

## 🔍 API Reference

### FileProcessingPipeline

```python
class FileProcessingPipeline:
    def __init__(self, 
                 gemini_api_key: str = None,
                 yolo_model_path: str = 'yolov8n.pt',
                 template_paths: List[str] = None,
                 audit_db_path: str = 'audit.db',
                 enable_verification: bool = True,
                 enable_parallel_processing: bool = True,
                 max_workers: int = 4)
    
    def process_single_file(self, file_path: str, **kwargs) -> Dict[str, Any]
    def process_batch_files(self, file_paths: List[str], **kwargs) -> Dict[str, Any]
    def generate_comprehensive_report(self, **kwargs) -> Dict[str, Any]
    def get_pipeline_status(self) -> Dict[str, Any]
```

### Core Components

- **FileProcessor**: Abstract base for file processing
- **OCRProcessor**: OCR with multiple engines
- **LogoDetector**: Logo detection methods
- **PIIDetector**: PII detection with verification
- **Redactor**: Advanced redaction
- **AuditLogger**: Comprehensive logging
- **ReportGenerator**: Report generation

## 🧪 Testing

### Run Tests

```bash
# Unit tests
pytest tests/unit/

# Integration tests
pytest tests/integration/

# All tests with coverage
pytest --cov=src tests/
```

### Test Custom Components

```python
# Test custom detector
from tests.test_custom_detector import TestCustomLogoDetector
unittest.main()

# Test pipeline integration
from tests.test_pipeline_integration import TestPipelineIntegration
unittest.main()
```

## 📈 Performance Optimization

### Batch Processing

```python
# Enable parallel processing
pipeline = FileProcessingPipeline(
    enable_parallel_processing=True,
    max_workers=8
)

# Process large batches
results = pipeline.process_batch_files(
    file_paths=large_file_list,
    progress_callback=progress_callback
)
```

### Model Optimization

```python
# Use quantized models
from src.core.optimization import quantize_model
quantized_model = quantize_model(model)

# Enable caching
from src.core.caching import DetectionCache
cache = DetectionCache()
```

### GPU Acceleration

```bash
# Install CUDA dependencies
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

# Enable GPU in pipeline
pipeline = FileProcessingPipeline(
    device='cuda',
    max_workers=4
)
```

## 🔒 Security Considerations

### Data Privacy

- All processing is done locally by default
- Sensitive data is redacted before storage
- Audit logs contain only metadata
- API keys are stored securely

### Compliance

- GDPR compliance with data minimization
- CCPA compliance with data deletion
- HIPAA compliance with audit trails
- SOX compliance with comprehensive logging

## 🤝 Contributing

### Adding New Components

1. **Create component class:**
```python
from src.core.base import ComponentBase

class NewComponent(ComponentBase):
    def process(self, data):
        # Implementation
        pass
```

2. **Register component:**
```python
from src.core.registry import ComponentRegistry
registry = ComponentRegistry()
registry.register('new_component', NewComponent)
```

3. **Add tests:**
```python
# tests/test_new_component.py
class TestNewComponent(unittest.TestCase):
    def test_component_functionality(self):
        # Test implementation
        pass
```

### Plugin Development

See [EXTENSIBILITY_GUIDE.md](EXTENSIBILITY_GUIDE.md) for detailed instructions.

## 📚 Documentation

- [ML Recommendations](ML_RECOMMENDATIONS.md): Advanced ML models and prompt strategies
- [Extensibility Guide](EXTENSIBILITY_GUIDE.md): How to extend the pipeline
- [API Reference](docs/api.md): Complete API documentation
- [Configuration Guide](docs/configuration.md): Configuration options
- [Troubleshooting](docs/troubleshooting.md): Common issues and solutions

## 🐛 Troubleshooting

### Common Issues

**1. Tesseract not found:**
```bash
# Install tesseract
sudo apt-get install tesseract-ocr

# Set path in code
pytesseract.pytesseract.tesseract_cmd = '/usr/bin/tesseract'
```

**2. CUDA out of memory:**
```python
# Reduce batch size
pipeline = FileProcessingPipeline(max_workers=2)

# Use CPU instead
pipeline = FileProcessingPipeline(device='cpu')
```

**3. Gemini API errors:**
```python
# Check API key
import os
print(os.getenv('GEMINI_API_KEY'))

# Enable fallback
pipeline = FileProcessingPipeline(enable_verification=False)
```

### Debug Mode

```bash
# Enable debug logging
python main.py cli --verbose process --file document.pdf

# Check pipeline status
python main.py cli status
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **YOLO**: Ultralytics for object detection
- **Tesseract**: Google for OCR capabilities
- **Gemini**: Google for AI verification
- **Streamlit**: For the web interface
- **PyMuPDF**: For PDF processing

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)
- **Documentation**: [Wiki](https://github.com/your-repo/wiki)

## 🔄 Changelog

### v1.0.0 (2024-01-01)
- Initial release
- Core pipeline functionality
- Web UI and CLI interfaces
- Comprehensive documentation

### v1.1.0 (2024-01-15)
- Added Gemini verification
- Enhanced logo detection
- Performance optimizations
- Plugin system

### v1.2.0 (2024-02-01)
- Custom model support
- Advanced reporting
- Compliance features
- Extensibility improvements