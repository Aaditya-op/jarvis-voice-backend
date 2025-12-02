#!/usr/bin/env python3
"""
Comprehensive webhook testing script
Run this to test all n8n functionality
"""

import requests
import json
import time
import os
from dotenv import load_dotenv

load_dotenv()

# Colors for terminal output
GREEN = '\033[92m'
RED = '\033[91m'
YELLOW = '\033[93m'
BLUE = '\033[94m'
END = '\033[0m'

N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "http://localhost:5678/webhook/jarvis-trigger-ai")

print(f"\n{BLUE}{'='*80}{END}")
print(f"{BLUE}🧪 JARVIS WEBHOOK COMPREHENSIVE TEST{END}")
print(f"{BLUE}{'='*80}{END}\n")

# Check if n8n is running
print(f"{YELLOW}1. Checking n8n connection...{END}")
try:
    response = requests.get("http://localhost:5678", timeout=5)
    print(f"{GREEN}✅ n8n is running{END}\n")
except:
    print(f"{RED}❌ n8n is NOT running!{END}")
    print(f"{YELLOW}Start it with: n8n start{END}\n")
    exit(1)

# Check webhook URL
print(f"{YELLOW}2. Webhook URL: {BLUE}{N8N_WEBHOOK_URL}{END}\n")

# Test cases
test_cases = [
    {
        "name": "Open Notepad",
        "payload": {
            "task_type": "open_app",
            "task_details": "notepad"
        }
    },
    {
        "name": "Open Calculator",
        "payload": {
            "task_type": "open_app",
            "task_details": "calculator"
        }
    },
    {
        "name": "Run System Command (Get Time)",
        "payload": {
            "task_type": "run_command",
            "task_details": "echo Current time"
        }
    },
    {
        "name": "Open Website (Google)",
        "payload": {
            "task_type": "open_website",
            "task_details": "google.com"
        }
    },
    {
        "name": "Create File",
        "payload": {
            "task_type": "create_file",
            "task_details": "jarvis_test.txt:This is a test file created by webhook"
        }
    },
]

print(f"{YELLOW}3. Running test cases...{END}\n")

passed = 0
failed = 0

for i, test in enumerate(test_cases, 1):
    print(f"{BLUE}Test {i}: {test['name']}{END}")
    print(f"  Payload: {json.dumps(test['payload'], indent=2)}")
    
    try:
        response = requests.post(
            N8N_WEBHOOK_URL,
            json=test['payload'],
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        print(f"  Status Code: {response.status_code}")
        print(f"  Response: {response.text[:200]}")
        
        if response.status_code in [200, 202, 204]:
            print(f"  {GREEN}✅ PASSED{END}\n")
            passed += 1
        else:
            print(f"  {RED}❌ FAILED (unexpected status code){END}\n")
            failed += 1
            
    except requests.exceptions.ConnectionError:
        print(f"  {RED}❌ FAILED - Connection error (is n8n webhook active?){END}\n")
        failed += 1
    except requests.exceptions.Timeout:
        print(f"  {RED}❌ FAILED - Timeout{END}\n")
        failed += 1
    except Exception as e:
        print(f"  {RED}❌ FAILED - {str(e)}{END}\n")
        failed += 1
    
    time.sleep(1)  # Wait between tests

# Summary
print(f"{BLUE}{'='*80}{END}")
print(f"{BLUE}📊 TEST SUMMARY{END}")
print(f"{BLUE}{'='*80}{END}\n")
print(f"✅ Passed: {GREEN}{passed}{END}")
print(f"❌ Failed: {RED}{failed}{END}")
print(f"📈 Total: {len(test_cases)}\n")

if failed == 0:
    print(f"{GREEN}🎉 ALL TESTS PASSED!{END}\n")
else:
    print(f"{RED}⚠️  Some tests failed. Check n8n workflow and logs.{END}\n")

# Debugging info
print(f"{BLUE}{'='*80}{END}")
print(f"{BLUE}🔧 DEBUGGING CHECKLIST{END}")
print(f"{BLUE}{'='*80}{END}\n")

print(f"{YELLOW}Check these if tests fail:{END}\n")
print("1. n8n is running:")
print("   $ n8n start\n")
print("2. Workflow is ACTIVATED:")
print("   → Go to http://localhost:5678")
print("   → Check workflow is toggled ON\n")
print("3. Webhook path is correct:")
print(f"   → Should be: {BLUE}jarvis-trigger-ai{END}\n")
print("4. n8n logs show activity:")
print("   → Check n8n terminal for incoming requests\n")
print("5. Firewall/network:")
print("   → Make sure localhost:5678 is accessible\n")
print(f"6. Agent is sending requests:")
print("   → Run: python agent.py")
print("   → Speak a command\n")

# Test direct curl command
print(f"{BLUE}{'='*80}{END}")
print(f"{BLUE}📋 MANUAL TEST (Copy & Paste){END}")
print(f"{BLUE}{'='*80}{END}\n")

print(f"{YELLOW}Run this in terminal to test webhook:{END}\n")
print(f"{BLUE}curl -X POST {N8N_WEBHOOK_URL} \\")
print(f"  -H 'Content-Type: application/json' \\")
print(f"  -d '{{{END}")
print(f"{BLUE}    \"task_type\": \"open_app\",")
print(f"    \"task_details\": \"notepad\"")
print(f"  }}'{END}\n")

print(f"{GREEN}Test complete!{END}\n")