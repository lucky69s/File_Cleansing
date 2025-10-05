#!/bin/bash
# Gemini Integration Layer - Web App Launcher

echo "🚀 Starting Gemini Integration Layer Web Application..."
echo "=================================================="

# Check if GEMINI_API_KEY is set
if [ -z "$GEMINI_API_KEY" ]; then
    echo "⚠️  GEMINI_API_KEY not set!"
    echo "   Please set your API key:"
    echo "   export GEMINI_API_KEY='your_api_key_here'"
    echo ""
    echo "   Or enter it in the web interface when prompted."
    echo ""
fi

# Check if streamlit is installed
if ! command -v streamlit &> /dev/null; then
    echo "❌ Streamlit not found. Installing..."
    pip install streamlit
fi

echo "🌐 Starting web application on http://localhost:8501"
echo "📱 Open your browser and navigate to the URL above"
echo "🔒 Your Gemini Integration Layer is ready!"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the web application
streamlit run gemini_web_app.py --server.port 8501 --server.address localhost
