#!/usr/bin/env python3
"""
Gemini API Setup and Test Script
Helps configure and test the Gemini API for PII detection
"""

import os
import sys
import google.generativeai as genai

def setup_gemini_api():
    """Setup and test Gemini API"""
    
    print("🔧 Gemini API Setup and Test")
    print("=" * 40)
    
    # Check if API key is already set
    api_key = os.getenv('GEMINI_API_KEY')
    
    if not api_key:
        print("❌ GEMINI_API_KEY environment variable is not set")
        print("\n📋 To get a Gemini API key:")
        print("1. Go to: https://makersuite.google.com/app/apikey")
        print("2. Create a new API key")
        print("3. Set it as an environment variable:")
        print("   export GEMINI_API_KEY='your_api_key_here'")
        print("\nOr run this script with the API key:")
        print("   python setup_gemini.py YOUR_API_KEY")
        
        # Check if API key was provided as command line argument
        if len(sys.argv) > 1:
            api_key = sys.argv[1]
            print(f"\n🔑 Using API key from command line argument")
        else:
            return False
    else:
        print(f"✅ GEMINI_API_KEY is set")
    
    # Configure Gemini
    try:
        genai.configure(api_key=api_key)
        print("✅ Gemini API configured successfully")
    except Exception as e:
        print(f"❌ Failed to configure Gemini API: {e}")
        return False
    
    # Test different model names (updated for current API)
    model_names = [
        'gemini-2.5-flash',
        'gemini-2.5-pro',
        'gemini-2.0-flash',
        'gemini-flash-latest',
        'gemini-pro-latest'
    ]
    
    working_model = None
    
    print(f"\n🔍 Testing available models:")
    for model_name in model_names:
        try:
            model = genai.GenerativeModel(model_name)
            # Test with a simple prompt
            response = model.generate_content("Hello, are you working?")
            print(f"✅ {model_name}: Working")
            if working_model is None:
                working_model = model_name
        except Exception as e:
            print(f"❌ {model_name}: Failed - {str(e)[:50]}...")
    
    if working_model:
        print(f"\n🎉 Recommended model: {working_model}")
        
        # Test PII detection
        print(f"\n🔍 Testing PII detection with {working_model}:")
        try:
            model = genai.GenerativeModel(working_model)
            
            test_text = """
            John Smith's email is john.smith@company.com and his phone number is (555) 123-4567.
            His SSN is 123-45-6789 and he lives at 123 Main Street, Anytown, NY 12345.
            """
            
            prompt = f"""
            Analyze the following text and identify all Personally Identifiable Information (PII). 
            Return ONLY a JSON object with the following structure:
            {{
                "names": ["list of person names"],
                "emails": ["list of email addresses"],
                "phones": ["list of phone numbers"],
                "addresses": ["list of addresses"],
                "ssn": ["list of social security numbers"],
                "other_pii": ["list of other sensitive information"]
            }}
            
            Text to analyze:
            {test_text}
            
            Return only the JSON object, no additional text.
            """
            
            response = model.generate_content(prompt)
            print(f"✅ PII Detection Test: SUCCESS")
            print(f"📄 Response: {response.text[:200]}...")
            
        except Exception as e:
            print(f"❌ PII Detection Test: FAILED - {e}")
        
        return True
    else:
        print(f"\n❌ No working Gemini models found")
        return False

def main():
    """Main function"""
    success = setup_gemini_api()
    
    if success:
        print(f"\n🎉 Gemini API setup completed successfully!")
        print(f"\n📝 Next steps:")
        print(f"1. The API key is working")
        print(f"2. You can now use Gemini for enhanced PII detection")
        print(f"3. Run the PDF masking demo again to see Gemini in action")
    else:
        print(f"\n❌ Gemini API setup failed")
        print(f"\n💡 The system will continue to use regex-based PII detection")
        print(f"   which is working well as a fallback method")

if __name__ == "__main__":
    main()
