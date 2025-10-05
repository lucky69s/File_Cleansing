# API Key Configuration Guide

## Overview
This project now supports automatic API key loading from environment variables for enhanced security and convenience.

## Setup

### 1. Environment File (.env)
The `.env` file has been created with your Gemini API key:
```
GEMINI_API_KEY=gen-lang-client-0900439654
```

### 2. Automatic Loading
The system automatically loads API keys from the `.env` file when:
- Starting the web application
- Running the file processor
- Using any of the analysis tools

## Usage

### Web Application
1. Start the web app: `streamlit run comprehensive_web_app.py`
2. The API key is automatically loaded from `.env`
3. You can override it in the sidebar if needed

### Command Line
```bash
# Process a single file
python comprehensive_file_processor.py input_file.pdf

# Process a zip file
python comprehensive_file_processor.py files.zip --output-dir ./output

# Test API integration
python test_api_integration.py
```

### Programmatic Usage
```python
from comprehensive_file_processor import ComprehensiveFileProcessor

# Automatically uses API key from .env
processor = ComprehensiveFileProcessor()

# Or specify explicitly
processor = ComprehensiveFileProcessor(gemini_api_key="your-key-here")
```

## Features Enabled with API Key

### Enhanced PII Detection
- Names, emails, phone numbers
- Addresses, SSNs, credit cards
- Client names and logos
- Birth dates and other sensitive data

### Security Analysis
- IAM policy identification
- Firewall rule detection
- IDS/IPS log analysis
- Network configuration parsing

### Logo Detection
- Automated logo identification
- Company branding removal
- Visual content masking

## Security Notes

1. **Never commit `.env` files** to version control
2. **Keep API keys secure** and rotate them regularly
3. **Use environment variables** in production deployments
4. **Monitor API usage** to avoid unexpected charges

## Troubleshooting

### API Key Not Working
1. Verify the key is correct in `.env`
2. Check if the key has proper permissions
3. Ensure you're using the right API service

### Fallback Behavior
If the API key fails, the system automatically falls back to:
- Regex-based PII detection
- Basic security pattern matching
- Standard logo detection (without AI enhancement)

## Testing
Run the test script to verify everything is working:
```bash
python test_api_integration.py
```

This will:
- Load the API key from `.env`
- Test Gemini AI connectivity
- Verify PII detection functionality
- Confirm the integration is working properly
