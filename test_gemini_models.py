#!/usr/bin/env python3
"""
Test script to check available Gemini models
"""

import os
import google.generativeai as genai

# Set API key
api_key = 'AIzaSyA-bfeTNr1KmfiBSOGxLCIimt36Of_Q8B0'
genai.configure(api_key=api_key)

print("🔍 Checking available Gemini models...")

try:
    # List available models
    models = genai.list_models()
    
    print(f"Found {len(models)} available models:")
    for model in models:
        print(f"  - {model.name}")
        
        # Try to create a GenerativeModel with this model
        try:
            test_model = genai.GenerativeModel(model.name)
            print(f"    ✅ Can create GenerativeModel")
        except Exception as e:
            print(f"    ❌ Cannot create GenerativeModel: {e}")
            
except Exception as e:
    print(f"Error listing models: {e}")

print("\n🧪 Testing specific model names...")

# Test specific model names
test_models = [
    'gemini-1.5-flash',
    'gemini-1.5-pro', 
    'gemini-2.0-flash-exp',
    'gemini-1.0-pro',
    'models/gemini-1.5-flash',
    'models/gemini-1.5-pro',
    'gemini-pro',
    'gemini-flash'
]

for model_name in test_models:
    try:
        model = genai.GenerativeModel(model_name)
        print(f"✅ {model_name} - Success")
        
        # Try a simple generation
        response = model.generate_content("Hello")
        print(f"   Generated response: {response.text[:50]}...")
        
    except Exception as e:
        print(f"❌ {model_name} - Failed: {e}")
