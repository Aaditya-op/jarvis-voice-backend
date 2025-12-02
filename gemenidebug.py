#!/usr/bin/env python3
"""
Simple Google API test
"""
import os
from dotenv import load_dotenv

load_dotenv()

print("\n" + "="*60)
print("Testing Google Gemini API")
print("="*60 + "\n")

# Check 1: Key exists
api_key = os.getenv("GOOGLE_API_KEY")
print(f"[1] API Key: ", end="")
if api_key:
    print(f"✅ Found ({len(api_key)} chars)")
    print(f"    Value: {api_key[:20]}...")
else:
    print("❌ NOT FOUND")
    print("    Add to .env: GOOGLE_API_KEY=your_key_here")
    exit(1)

# Check 2: Test with requests
print(f"\n[2] Testing API connection...")
try:
    import requests
    url = f"https://generativelanguage.googleapis.com/v1/models?key={api_key}"
    response = requests.get(url, timeout=10)
    
    print(f"    Status: {response.status_code}")
    
    if response.status_code == 200:
        print("    ✅ API is working!")
    else:
        print(f"    ❌ Error: {response.status_code}")
        print(f"    Response: {response.text[:300]}")
        
except Exception as e:
    print(f"    ❌ Error: {e}")

# Check 3: Test with Google client
print(f"\n[3] Testing with Google client library...")
try:
    import google.generativeai as genai
    
    genai.configure(api_key=api_key)
    print("    ✅ Google client configured")
    
    # Try to list models
    models = genai.list_models()
    print(f"    ✅ Can list models: {len(list(models))} models available")
    
except Exception as e:
    print(f"    ❌ Error: {e}")

print("\n" + "="*60 + "\n")