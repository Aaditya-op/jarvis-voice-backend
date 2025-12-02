#!/usr/bin/env python3
"""
Complete diagnostic report for Jarvis setup
Run this to get a full system report
"""

import requests
import json
import os
import subprocess
import platform
from dotenv import load_dotenv

load_dotenv()

# Colors
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
END = '\033[0m'

print(f"\n{BLUE}{'='*80}{END}")
print(f"{BLUE}🔍 JARVIS COMPLETE DIAGNOSTIC REPORT{END}")
print(f"{BLUE}{'='*80}{END}\n")

# 1. Environment Check
print(f"{YELLOW}[1] ENVIRONMENT CHECK{END}\n")

env_vars = [
    "LIVEKIT_URL",
    "LIVEKIT_API_KEY",
    "GOOGLE_API_KEY",
    "OPENWEATHER_API_KEY",
    "N8N_WEBHOOK_URL"
]

env_status = "✅"
for var in env_vars:
    value = os.getenv(var)
    if value:
        print(f"  ✅ {var}: {value[:30]}...")
    else:
        print(f"  ❌ {var}: NOT FOUND")
        env_status = "❌"

print(f"\nEnvironment Status: {env_status}\n")

# 2. System Check
print(f"{YELLOW}[2] SYSTEM CHECK{END}\n")

print(f"  OS: {platform.system()} {platform.release()}")
print(f"  Python: {platform.python_version()}")

try:
    result = subprocess.run(["n8n", "--version"], capture_output=True, text=True, timeout=5)
    n8n_version = result.stdout.strip() if result.stdout else "Unknown"
    print(f"  n8n: {n8n_version}")
except:
    print(f"  n8n: ❌ NOT INSTALLED or NOT IN PATH")

print()

# 3. n8n Connection Check
print(f"{YELLOW}[3] N8N CONNECTION CHECK{END}\n")

try:
    response = requests.get("http://localhost:5678", timeout=5)
    if response.status_code == 200:
        print(f"  ✅ n8n Dashboard: REACHABLE (http://localhost:5678)")
    else:
        print(f"  ⚠️  n8n Response: {response.status_code}")
except requests.exceptions.ConnectionError:
    print(f"  ❌ n8n: NOT RUNNING or NOT REACHABLE")
    print(f"     Start it with: n8n start")
except Exception as e:
    print(f"  ⚠️  n8n Check Error: {str(e)}")

print()

# 4. Webhook Check
print(f"{YELLOW}[4] WEBHOOK CHECK{END}\n")

N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "http://localhost:5678/webhook/jarvis-trigger-ai")
print(f"  Webhook URL: {N8N_WEBHOOK_URL}\n")

print(f"  Testing webhook connectivity...")
try:
    response = requests.post(
        N8N_WEBHOOK_URL,
        json={"task_type": "test", "task_details": "diagnostic"},
        headers={"Content-Type": "application/json"},
        timeout=10
    )
    print(f"  Status Code: {response.status_code}")
    print(f"  Response: {response.text[:100]}")
    
    if response.status_code in [200, 202, 204]:
        print(f"  ✅ Webhook: WORKING")
    elif response.status_code == 404:
        print(f"  ❌ Webhook: NOT FOUND (404)")
        print(f"     - Check webhook path in n8n")
        print(f"     - Should be: jarvis-trigger-ai")
    else:
        print(f"  ⚠️  Webhook: Unexpected response")
        
except requests.exceptions.ConnectionError:
    print(f"  ❌ Webhook: CONNECTION REFUSED")
    print(f"     - n8n is not running")
    print(f"     - Or webhook URL is wrong")
except requests.exceptions.Timeout:
    print(f"  ❌ Webhook: TIMEOUT")
    print(f"     - n8n is too slow or hung")
    print(f"     - Try restarting: pkill -f n8n && n8n start")
except Exception as e:
    print(f"  ❌ Webhook: ERROR - {str(e)}")

print()

# 5. Test Commands
print(f"{YELLOW}[5] TEST COMMANDS{END}\n")

test_cases = [
    ("Open App", {"task_type": "open_app", "task_details": "notepad"}),
    ("Run Command", {"task_type": "run_command", "task_details": "echo test"}),
    ("Open Website", {"task_type": "open_website", "task_details": "google.com"}),
]

for name, payload in test_cases:
    try:
        response = requests.post(
            N8N_WEBHOOK_URL,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        if response.status_code in [200, 202, 204]:
            print(f"  ✅ {name}: OK")
        else:
            print(f"  ❌ {name}: FAILED ({response.status_code})")
    except:
        print(f"  ❌ {name}: ERROR")

print()

# 6. File Check
print(f"{YELLOW}[6] FILE CHECK{END}\n")

files = [
    "agent.py",
    "Jarvis_prompts.py",
    "Jarvis_google_search.py",
    "jarvis_get_whether.py",
    "memory_loop.py",
    ".env"
]

for file in files:
    if os.path.exists(file):
        size = os.path.getsize(file)
        print(f"  ✅ {file}: EXISTS ({size} bytes)")
    else:
        print(f"  ❌ {file}: MISSING")

print()

# 7. API Check
print(f"{YELLOW}[7] API CONNECTIVITY CHECK{END}\n")

apis = {
    "Google API": ("https://www.googleapis.com", "POST"),
    "OpenWeather": ("https://api.openweathermap.org", "GET"),
    "LiveKit": (os.getenv("LIVEKIT_URL", "https://livekit.cloud"), "GET"),
}

for name, (url, method) in apis.items():
    try:
        if method == "GET":
            response = requests.get(url, timeout=5)
        else:
            response = requests.post(url, timeout=5)
        
        if response.status_code < 500:
            print(f"  ✅ {name}: REACHABLE")
        else:
            print(f"  ⚠️  {name}: Server error ({response.status_code})")
    except requests.exceptions.Timeout:
        print(f"  ⚠️  {name}: TIMEOUT")
    except Exception as e:
        print(f"  ❌ {name}: UNREACHABLE")

print()

# 8. Final Recommendations
print(f"{BLUE}{'='*80}{END}")
print(f"{BLUE}📋 RECOMMENDATIONS{END}")
print(f"{BLUE}{'='*80}{END}\n")

print(f"{YELLOW}If Webhook is ❌:{END}")
print(f"  1. Start n8n: n8n start")
print(f"  2. Go to http://localhost:5678")
print(f"  3. Import workflow from JSON")
print(f"  4. ACTIVATE the workflow (green toggle)")
print(f"  5. Check webhook path is 'jarvis-trigger-ai'\n")

print(f"{YELLOW}If Files are ❌:{END}")
print(f"  1. Check you're in correct directory")
print(f"  2. Copy files from artifacts\n")

print(f"{YELLOW}If APIs are ❌:{END}")
print(f"  1. Check internet connection")
print(f"  2. Check firewall settings\n")

print(f"{YELLOW}Quick Fixes:{END}")
print(f"  • Restart n8n: pkill -f n8n && n8n start")
print(f"  • Clear n8n: rm -rf ~/.n8n")
print(f"  • Run as admin: sudo n8n start (Linux/Mac)\n")

print(f"{BLUE}{'='*80}{END}")
print(f"{GREEN}Diagnostic complete!{END}\n")