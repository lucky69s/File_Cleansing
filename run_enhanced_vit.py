"""
Run the Enhanced VIT Campus Connect Application
"""

import subprocess
import sys
import os

def main():
    """Run the enhanced VIT app"""
    print("🚀 Starting Enhanced VIT Campus Connect Application...")
    print("=" * 60)
    
    # Check if demo files exist
    demo_files = [
        "demo_document_with_pii.txt",
        "demo_security_incident_report.txt", 
        "demo_employee_data_with_pii.xlsx",
        "demo_document_with_logos.jpg"
    ]
    
    available_demos = [f for f in demo_files if os.path.exists(f)]
    
    if available_demos:
        print("✅ Demo files available:")
        for demo in available_demos:
            print(f"  - {demo}")
    else:
        print("⚠️ No demo files found. Run 'python create_demo_files.py' to create them.")
    
    print("\n🎯 Starting Streamlit application...")
    print("📱 The app will open in your browser at http://localhost:8501")
    print("🛑 Press Ctrl+C to stop the application")
    print("=" * 60)
    
    try:
        # Run the enhanced VIT app
        subprocess.run([sys.executable, "-m", "streamlit", "run", "enhanced_vit_app.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Application stopped by user")
    except Exception as e:
        print(f"❌ Error running application: {str(e)}")

if __name__ == "__main__":
    main()
