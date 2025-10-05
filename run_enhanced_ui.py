#!/usr/bin/env python3
"""
Enhanced UI Demo Runner
Launches the improved VIT Campus Connect application with modern UI
"""

import subprocess
import sys
import os
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'streamlit',
        'plotly',
        'pandas',
        'numpy'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\n📦 Install missing packages with:")
        print(f"   pip install {' '.join(missing_packages)}")
        return False
    
    return True

def main():
    """Main function to run the enhanced UI"""
    print("🎓 VIT Campus Connect - Enhanced UI Demo")
    print("=" * 50)
    
    # Check if we're in the right directory
    if not os.path.exists("enhanced_ui_app.py"):
        print("❌ Error: enhanced_ui_app.py not found in current directory")
        print("   Please run this script from the project root directory")
        return
    
    # Check dependencies
    print("🔍 Checking dependencies...")
    if not check_dependencies():
        return
    
    print("✅ All dependencies satisfied")
    print("\n🚀 Starting Enhanced UI Application...")
    print("   The application will open in your default browser")
    print("   Press Ctrl+C to stop the application")
    print("\n" + "=" * 50)
    
    try:
        # Run the enhanced UI app
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "enhanced_ui_app.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n\n👋 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Error running application: {e}")
        print("   Please check that all dependencies are installed correctly")

if __name__ == "__main__":
    main()
