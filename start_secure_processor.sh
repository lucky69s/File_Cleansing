#!/bin/bash
# Secure File Processor - Startup Script
# Starts the web interface for PII removal and secure downloads

echo "🔒 Secure File Processor - PII Removal & Download System"
echo "========================================================"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed."
    echo "Please install Python 3 and try again."
    exit 1
fi

# Check if required packages are installed
echo "🔍 Checking dependencies..."

# Check for Flask
if ! python3 -c "import flask" 2>/dev/null; then
    echo "⚠️ Flask not found. Installing Flask..."
    pip3 install flask
fi

# Check for other dependencies
if ! python3 -c "import openpyxl" 2>/dev/null; then
    echo "⚠️ openpyxl not found. Installing openpyxl..."
    pip3 install openpyxl
fi

if ! python3 -c "import pytesseract" 2>/dev/null; then
    echo "⚠️ pytesseract not found. Installing pytesseract..."
    pip3 install pytesseract
fi

echo "✅ Dependencies checked"
echo ""

# Start the web application
echo "🚀 Starting Secure File Processor Web Interface..."
echo "📁 Upload files to remove PII and download secure versions"
echo "🌐 Web interface will be available at: http://localhost:5000"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

python3 secure_file_processor_web.py
