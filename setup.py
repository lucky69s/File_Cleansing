#!/usr/bin/env python3
"""
Setup Script for File Cleansing System
Installs dependencies and sets up the environment
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro} detected")
    return True

def install_system_dependencies():
    """Install system-level dependencies"""
    system = platform.system().lower()
    
    if system == "darwin":  # macOS
        print("🍎 Detected macOS")
        commands = [
            ("brew install tesseract", "Installing Tesseract OCR"),
            ("brew install poppler", "Installing Poppler for PDF processing")
        ]
    elif system == "linux":
        print("🐧 Detected Linux")
        commands = [
            ("sudo apt-get update", "Updating package list"),
            ("sudo apt-get install -y tesseract-ocr", "Installing Tesseract OCR"),
            ("sudo apt-get install -y poppler-utils", "Installing Poppler"),
            ("sudo apt-get install -y libgl1-mesa-glx", "Installing OpenGL libraries")
        ]
    elif system == "windows":
        print("🪟 Detected Windows")
        print("⚠️ Please install Tesseract OCR manually from: https://github.com/UB-Mannheim/tesseract/wiki")
        return True
    else:
        print(f"⚠️ Unsupported system: {system}")
        return True
    
    for command, description in commands:
        if not run_command(command, description):
            print(f"⚠️ {description} failed, but continuing...")
    
    return True

def install_python_dependencies():
    """Install Python dependencies"""
    requirements = [
        "streamlit>=1.28.0",
        "flask>=2.3.0",
        "PyPDF2>=3.0.0",
        "PyMuPDF>=1.23.0",
        "python-docx>=0.8.11",
        "pytesseract>=0.3.10",
        "Pillow>=10.0.0",
        "pandas>=2.1.0",
        "opencv-python>=4.8.0",
        "regex>=2023.8.0",
        "openpyxl>=3.1.0",
        "python-pptx>=0.6.21",
        "spacy>=3.7.0",
        "cryptography>=41.0.0",
        "plotly>=5.17.0",
        "torch>=2.0.0",
        "transformers>=4.30.0",
        "scikit-learn>=1.3.0",
        "numpy>=1.24.0",
        "nltk>=3.8.0",
        "sentence-transformers>=2.2.0",
        "datasets>=2.14.0",
        "accelerate>=0.20.0",
        "ultralytics>=8.0.0",
        "easyocr>=1.7.0",
        "openai>=1.0.0",
        "anthropic>=0.3.0",
        "langchain>=0.1.0",
        "langchain-openai>=0.0.5",
        "python-dotenv>=1.0.0",
        "tiktoken>=0.5.0"
    ]
    
    # Install basic requirements first
    basic_requirements = [
        "streamlit", "flask", "PyPDF2", "PyMuPDF", "python-docx", 
        "pytesseract", "Pillow", "pandas", "opencv-python", 
        "regex", "openpyxl", "python-pptx", "cryptography"
    ]
    
    print("📦 Installing basic Python dependencies...")
    for req in basic_requirements:
        if not run_command(f"pip install {req}", f"Installing {req}"):
            print(f"⚠️ Failed to install {req}, but continuing...")
    
    # Install ML dependencies
    ml_requirements = [
        "torch", "transformers", "scikit-learn", "numpy", 
        "spacy", "sentence-transformers", "ultralytics", "easyocr"
    ]
    
    print("🤖 Installing ML dependencies...")
    for req in ml_requirements:
        if not run_command(f"pip install {req}", f"Installing {req}"):
            print(f"⚠️ Failed to install {req}, but continuing...")
    
    return True

def download_spacy_models():
    """Download spaCy models"""
    print("📥 Downloading spaCy models...")
    
    models = [
        "en_core_web_sm",
        "en_core_web_md"
    ]
    
    for model in models:
        if not run_command(f"python -m spacy download {model}", f"Downloading {model}"):
            print(f"⚠️ Failed to download {model}, but continuing...")
    
    return True

def create_directories():
    """Create necessary directories"""
    directories = [
        "uploads",
        "outputs", 
        "logs",
        "templates",
        "static"
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Created directory: {directory}")
    
    return True

def create_config_file():
    """Create default configuration file"""
    config_content = '''# File Cleansing System Configuration

# Detection Settings
DETECTION_CONFIDENCE_THRESHOLD = 0.7
USE_REGEX_DETECTION = true
USE_CONTEXT_DETECTION = true
USE_ML_DETECTION = true
USE_GEMINI_AI = false

# Redaction Settings
REDACTION_METHOD = "black_mask"  # black_mask, white_mask, blur, inpaint
IRREVERSIBLE_REDACTION = true
MERGE_OVERLAPPING_BOXES = true

# Processing Settings
ENABLE_OCR = true
OCR_DPI = 150
ENABLE_LOGO_DETECTION = true

# Audit Settings
ENABLE_AUDIT_LOGGING = true
AUDIT_DB_PATH = "audit.db"
LOG_RETENTION_DAYS = 90

# Performance Settings
ENABLE_MULTIPROCESSING = false
MAX_WORKERS = 4

# API Keys (set these in environment variables)
# GOOGLE_API_KEY = "your_gemini_api_key_here"
# OPENAI_API_KEY = "your_openai_api_key_here"

# Web UI Settings
WEB_HOST = "0.0.0.0"
WEB_PORT = 5000
WEB_DEBUG = false
MAX_FILE_SIZE = 100  # MB
'''
    
    with open('config.env', 'w') as f:
        f.write(config_content)
    
    print("✅ Created configuration file: config.env")
    return True

def create_sample_files():
    """Create sample files for testing"""
    # Sample text file with PII
    sample_text = '''Employee Verification Report

Employee: John Smith
Aadhaar: 1234 5678 9012
PAN: ABCDE1234F
Phone: +91-9876543210
Email: john.smith@company.com

Company: Tech Solutions Pvt Ltd
Address: 123 Main Street, Mumbai 400001

Reported by: Michael Johnson
Contact: Sarah Wilson

This document contains sensitive personal information that should be protected.
'''
    
    with open('sample_document.txt', 'w') as f:
        f.write(sample_text)
    
    print("✅ Created sample document: sample_document.txt")
    return True

def run_tests():
    """Run basic tests to verify installation"""
    print("🧪 Running basic tests...")
    
    try:
        # Test imports
        import sys
        sys.path.insert(0, 'src')
        
        from src.detectors import RegexDetector
        from src.file_processor import FileProcessorFactory
        from src.audit_logger import AuditLogger
        
        # Test regex detector
        detector = RegexDetector()
        test_text = "Email: test@example.com Phone: +91-9876543210"
        detections = detector.detect(test_text)
        
        if len(detections) > 0:
            print("✅ Regex detector test passed")
        else:
            print("⚠️ Regex detector test failed")
        
        # Test file processor
        factory = FileProcessorFactory()
        formats = factory.get_supported_formats()
        
        if len(formats) > 0:
            print("✅ File processor test passed")
        else:
            print("⚠️ File processor test failed")
        
        # Test audit logger
        logger = AuditLogger('test_audit.db')
        print("✅ Audit logger test passed")
        
        # Clean up test database
        if os.path.exists('test_audit.db'):
            os.remove('test_audit.db')
        
        return True
        
    except Exception as e:
        print(f"❌ Tests failed: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Setting up File Cleansing System...")
    print("=" * 50)
    
    # Check Python version
    if not check_python_version():
        return 1
    
    # Install system dependencies
    if not install_system_dependencies():
        print("⚠️ System dependency installation had issues, but continuing...")
    
    # Install Python dependencies
    if not install_python_dependencies():
        print("❌ Python dependency installation failed")
        return 1
    
    # Download spaCy models
    if not download_spacy_models():
        print("⚠️ spaCy model download had issues, but continuing...")
    
    # Create directories
    if not create_directories():
        print("❌ Directory creation failed")
        return 1
    
    # Create configuration file
    if not create_config_file():
        print("❌ Configuration file creation failed")
        return 1
    
    # Create sample files
    if not create_sample_files():
        print("❌ Sample file creation failed")
        return 1
    
    # Run tests
    if not run_tests():
        print("⚠️ Some tests failed, but setup completed")
    
    print("\n" + "=" * 50)
    print("🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Set your API keys in config.env or environment variables")
    print("2. Run the CLI: python cli.py --help")
    print("3. Start the web UI: python web_ui.py")
    print("4. Test with sample file: python cli.py process sample_document.txt")
    print("\n📚 Documentation:")
    print("- README.md - Complete setup and usage guide")
    print("- API_DOCS.md - API documentation")
    print("- COMPLIANCE.md - Compliance and audit information")
    
    return 0

if __name__ == '__main__':
    sys.exit(main())
