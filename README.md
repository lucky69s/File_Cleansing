Comprehensive File Processing Pipeline

A modular, extensible processing framework for handling multi-format documents with advanced PII detection, logo masking, OCR, security analysis, and end-to-end redaction capabilities. Designed for robustness, scalability, and seamless integration into enterprise workflows.

 Overview

This project provides a complete, production-quality pipeline for analyzing, redacting, and auditing files across multiple formats. It integrates OCR engines, YOLO-based logo detection, AI-powered PII verification, and automated security assessments—all orchestrated through a clean, extensible architecture.

Developers can use the system via a CLI, a Streamlit web interface, or programmatically via the provided Python APIs.

 Key Features
Multi-Format Processing

Fully supports: PDF, PNG, JPG, DOCX, PPTX, XLSX, TXT

Automatic format recognition and adaptive processing

Intelligent Detection

PII Detection

Regex + model-based extraction

Gemini-powered semantic verification

Logo Detection

YOLO (Ultralytics)

Template matching

Feature-based similarity detection

OCR Processing

Tesseract and other engines

Preprocessing for low-quality scans

Automated Redaction

Coordinate-based masking

Bounding box merging

Cross-page and cross-layer redaction support

Security & Compliance

IAM policy checks

Firewall logs and IDS/IPS pattern detection

Full audit trail with SQLite

GDPR/CCPA/HIPAA-ready architecture

Performance & Scalability

Batch processing

Parallel execution (configurable worker pool)

Optional GPU acceleration

Extensibility

Plugin system

Modular detectors and processors

Configurable pipeline components

📁 Project Structure
src/
├── core/
│   ├── file_processor.py
│   ├── ocr_processor.py
│   ├── logo_detector.py
│   ├── pii_detector.py
│   ├── redactor.py
│   ├── audit_logger.py
│   ├── reporting.py
│   └── pipeline.py
├── cli.py
├── web_ui.py
└── __init__.py

main.py
requirements.txt
ML_RECOMMENDATIONS.md
EXTENSIBILITY_GUIDE.md


Each component is designed for independence, testability, and easy substitution.

🛠 Installation
Prerequisites

Python 3.8+

Tesseract OCR

CUDA (optional, for GPU models)

System Dependencies
Ubuntu / Debian
sudo apt-get update
sudo apt-get install tesseract-ocr tesseract-ocr-eng
sudo apt-get install libgl1-mesa-glx libglib2.0-0

macOS
brew install tesseract

Windows

Download from the official Tesseract page.

Python Environment Setup
Clone the repository:
git clone <repository-url>
cd comprehensive-file-processing-pipeline

Create a virtual environment:
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

Install dependencies:
pip install -r requirements.txt

(Optional) Download YOLO model:
wget https://github.com/ultralytics/assets/releases/download/v0.0.0/yolov8n.pt

Prepare environment variables:
cp .env.example .env


Edit .env with your API keys and paths.

 Usage
Web Interface (Streamlit)
python main.py web


Navigate to: http://localhost:8501

Command Line Interface
Process a single file:
python main.py cli process --file document.pdf --output-dir ./output --verbose

Batch processing:
python main.py cli process --files file1.pdf file2.jpg file3.docx --output-dir ./batch_output

Generate a processing report:
python main.py cli report --type processing --start-date 2024-01-01 --end-date 2024-01-31

Check pipeline status:
python main.py cli status

📦 Programmatic API
Basic example:
from src.core.pipeline import FileProcessingPipeline

pipeline = FileProcessingPipeline(
    gemini_api_key="your_api_key",
    enable_verification=True,
    max_workers=4
)

result = pipeline.process_single_file("document.pdf")

Batch processing with progress callback:
def progress_callback(done, total, current):
    print(f"{done}/{total} - Processing {current}")

results = pipeline.process_batch_files(
    file_paths=["a.pdf", "b.jpg"],
    progress_callback=progress_callback
)

🧹 Configuration
Environment Variables (.env)
GEMINI_API_KEY=your_key
YOLO_MODEL_PATH=yolov8n.pt
AUDIT_DB_PATH=audit.db
MAX_WORKERS=4
ENABLE_VERIFICATION=true

YAML Configuration (config.yaml)
pii_detection:
  confidence_threshold: 0.7
  enable_regex: true
  enable_custom_model: false

logo_detection:
  confidence_threshold: 0.5
  enable_yolo: true

ocr_settings:
  engine: "tesseract"
  languages: ["eng"]

📊 Output Examples
Processing Result
{
  "file_info": {
    "filename": "document.pdf",
    "processing_time": 2.34
  },
  "pii_detections": [
    {
      "text": "john.doe@example.com",
      "pii_type": "email",
      "confidence": 0.95
    }
  ],
  "logo_detections": [
    {
      "bbox": [100, 50, 200, 100],
      "confidence": 0.87
    }
  ],
  "output_files": {
    "redacted_pdf": "document_redacted.pdf"
  }
}

🪶 Audit Logs

Processing events

Security and compliance events

Performance metrics

AI verification results

Stored in SQLite for portability and integration.

🧪 Testing
Unit Tests
pytest tests/unit/

Integration Tests
pytest tests/integration/

Coverage
pytest --cov=src tests/

⚙️ Performance Optimization
Parallel Processing
pipeline = FileProcessingPipeline(
    enable_parallel_processing=True,
    max_workers=8
)

GPU Acceleration
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118

pipeline = FileProcessingPipeline(device='cuda')

🔒 Security Considerations

On-device processing by default

Redaction before storage

Secure API key handling

Compliance-aligned audit trails

🤝 Contributing

Add a new component

Register it in the registry

Provide unit tests

Submit a PR

See EXTENSIBILITY_GUIDE.md for details.

📄 License

MIT License. See LICENSE for details.

📞 Support

Issues: GitHub Issues

Discussions: GitHub Discussions

Documentation: Project Wiki
