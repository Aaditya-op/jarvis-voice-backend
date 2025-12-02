#!/usr/bin/env python3
"""
🚀 Jarvis Complete Test Suite
Tests all 25+ features with dummy data to n8n webhook
Run: python jarvis_tester.py
"""

import requests
import json
import time
from datetime import datetime, timedelta
from typing import Dict, Any
import sys

# ==================== CONFIGURATION ====================

WEBHOOK_URL = "http://localhost:5678/webhook/jarvis-master"
TIMEOUT = 30

# Color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


class JarvisTestSuite:
    """Complete test suite for all Jarvis features"""
    
    def __init__(self, webhook_url: str = WEBHOOK_URL):
        self.webhook_url = webhook_url
        self.passed = 0
        self.failed = 0
        self.skipped = 0
        self.total = 0
        self.results = []
    
    def print_header(self, text: str):
        """Print formatted header"""
        print(f"\n{Colors.HEADER}{Colors.BOLD}")
        print("=" * 80)
        print(f"  {text}")
        print("=" * 80)
        print(f"{Colors.ENDC}")
    
    def print_test(self, number: int, name: str, emoji: str):
        """Print test starting"""
        print(f"\n{Colors.OKCYAN}TEST {number}: {emoji} {name}{Colors.ENDC}")
    
    def send_request(self, payload: Dict[str, Any]) -> bool:
        """Send request to n8n webhook"""
        try:
            response = requests.post(
                self.webhook_url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=TIMEOUT
            )
            
            success = response.status_code in [200, 202, 204]
            
            if success:
                print(f"{Colors.OKGREEN}✅ Success (Status: {response.status_code}){Colors.ENDC}")
                try:
                    print(f"   Response: {response.json()}")
                except:
                    print(f"   Response: {response.text}")
            else:
                print(f"{Colors.FAIL}❌ Failed (Status: {response.status_code}){Colors.ENDC}")
                print(f"   Error: {response.text}")
            
            return success
        
        except requests.exceptions.ConnectionError:
            print(f"{Colors.FAIL}❌ Connection Error - Is n8n running?{Colors.ENDC}")
            return False
        except requests.exceptions.Timeout:
            print(f"{Colors.FAIL}❌ Timeout Error{Colors.ENDC}")
            return False
        except Exception as e:
            print(f"{Colors.FAIL}❌ Error: {str(e)}{Colors.ENDC}")
            return False
    
    def test_connection(self) -> bool:
        """Test if webhook is accessible"""
        print(f"\n{Colors.WARNING}Testing n8n connection...{Colors.ENDC}")
        try:
            response = requests.get(
                self.webhook_url.replace("/jarvis-master", ""),
                timeout=5
            )
            print(f"{Colors.OKGREEN}✅ n8n is accessible{Colors.ENDC}")
            return True
        except:
            print(f"{Colors.FAIL}❌ Cannot connect to n8n at {self.webhook_url}{Colors.ENDC}")
            return False
    
    # ==================== COMMUNICATION FEATURES ====================
    
    def test_send_email(self):
        """Test 1: Send Email"""
        self.print_test(1, "Send Email", "📧")
        payload = {
            "task_type": "send_email",
            "task_description": "Test email to John",
            "recipient": "john.doe@example.com",
            "subject": "Hello from Jarvis",
            "body": "This is a test email sent from Jarvis v3.0. Everything is working perfectly!"
        }
        return self.send_request(payload)
    
    def test_send_sms(self):
        """Test 2: Send SMS"""
        self.print_test(2, "Send SMS", "📱")
        payload = {
            "task_type": "send_sms",
            "task_description": "Test SMS to John",
            "phone_number": "+919876543210",
            "message": "Hello John! This is a test SMS from Jarvis. Your code is 123456"
        }
        return self.send_request(payload)
    
    def test_send_whatsapp(self):
        """Test 3: Send WhatsApp"""
        self.print_test(3, "Send WhatsApp", "💬")
        payload = {
            "task_type": "send_whatsapp",
            "task_description": "Test WhatsApp to John",
            "phone_number": "+919876543210",
            "message": "Hey John! 👋 This is a test WhatsApp message from Jarvis. How are you?"
        }
        return self.send_request(payload)
    
    def test_send_slack(self):
        """Test 4: Send Slack"""
        self.print_test(4, "Send Slack Message", "💼")
        payload = {
            "task_type": "slack_message",
            "task_description": "Send Slack notification to team",
            "recipient": "#announcements",
            "message": "🚀 Jarvis v3.0 is now live! All features are working perfectly. Great job team!"
        }
        return self.send_request(payload)
    
    def test_send_discord(self):
        """Test 5: Send Discord"""
        self.print_test(5, "Send Discord Message", "🎮")
        payload = {
            "task_type": "discord_message",
            "task_description": "Send Discord message",
            "recipient": "123456789",
            "message": "🎮 Jarvis automation system is online and ready for commands! Test successful."
        }
        return self.send_request(payload)
    
    # ==================== CALENDAR & TASKS ====================
    
    def test_create_calendar_event(self):
        """Test 6: Create Calendar Event"""
        self.print_test(6, "Create Calendar Event", "📅")
        payload = {
            "task_type": "create_calendar_event",
            "task_description": "Team meeting scheduled",
            "title": "Jarvis v3.0 Launch Meeting",
            "schedule_date": "2024-12-20",
            "schedule_time": "14:00",
            "content": "Discussing new features and automation capabilities. All team members welcome!"
        }
        return self.send_request(payload)
    
    def test_create_reminder(self):
        """Test 7: Create Reminder"""
        self.print_test(7, "Create Reminder", "⏰")
        payload = {
            "task_type": "create_reminder",
            "task_description": "Reminder to call client",
            "title": "Call important client",
            "schedule_time": "18:00"
        }
        return self.send_request(payload)
    
    def test_schedule_task(self):
        """Test 8: Schedule Task"""
        self.print_test(8, "Schedule Task", "⏱️")
        payload = {
            "task_type": "schedule_task",
            "task_description": "Schedule daily report generation",
            "title": "Daily Sales Report",
            "schedule_date": "2024-12-21",
            "schedule_time": "09:00",
            "frequency": "daily"
        }
        return self.send_request(payload)
    
    # ==================== DOCUMENTS ====================
    
    def test_create_note(self):
        """Test 9: Create Note"""
        self.print_test(9, "Create Note", "📝")
        payload = {
            "task_type": "create_note",
            "task_description": "Create project notes",
            "title": "Jarvis Project - Q1 Roadmap",
            "content": "• Version 3.0 complete with 25 features\n• Frontend in React with animations\n• Database on Supabase\n• Voice integration with LiveKit\n• Next: Mobile app development"
        }
        return self.send_request(payload)
    
    def test_generate_pdf(self):
        """Test 10: Generate PDF"""
        self.print_test(10, "Generate PDF", "📄")
        payload = {
            "task_type": "generate_pdf",
            "task_description": "Generate invoice PDF",
            "title": "Invoice #2024-001",
            "content": "Invoice Details:\nClient: ABC Corporation\nAmount: $5000.00\nDate: 2024-12-15\nStatus: Pending Payment",
            "format": "invoice"
        }
        return self.send_request(payload)
    
    def test_generate_report(self):
        """Test 11: Generate Report"""
        self.print_test(11, "Generate Report", "📈")
        payload = {
            "task_type": "generate_report",
            "task_description": "Generate monthly sales report",
            "title": "Monthly Sales Report - December 2024",
            "data": {
                "month": "December",
                "year": 2024,
                "total_sales": "500000",
                "total_customers": 156,
                "average_order_value": 3205,
                "growth_percent": 15.5
            }
        }
        return self.send_request(payload)
    
    def test_create_document(self):
        """Test 12: Create Document"""
        self.print_test(12, "Create Document", "📖")
        payload = {
            "task_type": "create_document",
            "task_description": "Create proposal document",
            "title": "Jarvis Integration Proposal",
            "content": "This document outlines the benefits and implementation of Jarvis AI Assistant integration.",
            "format": "docx"
        }
        return self.send_request(payload)
    
    # ==================== DATA & SPREADSHEETS ====================
    
    def test_add_spreadsheet_row(self):
        """Test 13: Add Spreadsheet Row"""
        self.print_test(13, "Add Spreadsheet Row", "📊")
        payload = {
            "task_type": "create_spreadsheet_row",
            "task_description": "Add sales data to spreadsheet",
            "spreadsheet_name": "Sales Data 2024",
            "sheet_name": "December",
            "row_data": {
                "Date": "2024-12-15",
                "Product": "Jarvis License",
                "Quantity": 5,
                "Amount": "50000",
                "Customer": "ABC Corp",
                "Status": "Completed"
            }
        }
        return self.send_request(payload)
    
    def test_update_spreadsheet(self):
        """Test 14: Update Spreadsheet"""
        self.print_test(14, "Update Spreadsheet", "🔄")
        payload = {
            "task_type": "update_spreadsheet",
            "task_description": "Update sales status",
            "spreadsheet_name": "Sales Data 2024",
            "sheet_name": "December",
            "query": "row_id = 1",
            "updates": {
                "Status": "Invoiced",
                "UpdatedAt": "2024-12-15T15:30:00Z"
            }
        }
        return self.send_request(payload)
    
    def test_database_query(self):
        """Test 15: Database Query"""
        self.print_test(15, "Database Query", "💾")
        payload = {
            "task_type": "database_query",
            "task_description": "Query customer data",
            "table_name": "customers",
            "query": "SELECT * FROM customers WHERE country = 'India' LIMIT 10"
        }
        return self.send_request(payload)
    
    # ==================== FILE OPERATIONS ====================
    
    def test_upload_file(self):
        """Test 16: Upload File"""
        self.print_test(16, "Upload File", "☁️")
        payload = {
            "task_type": "upload_file",
            "task_description": "Upload project document",
            "file_path": "/documents/project_proposal.pdf",
            "destination": "Google Drive",
            "file_name": "Jarvis_Project_Proposal.pdf"
        }
        return self.send_request(payload)
    
    def test_download_file(self):
        """Test 17: Download File"""
        self.print_test(17, "Download File", "⬇️")
        payload = {
            "task_type": "download_file",
            "task_description": "Download backup file",
            "file_url": "https://example.com/backups/data_2024_12_15.zip",
            "destination": "/local/backups/data_backup.zip"
        }
        return self.send_request(payload)
    
    def test_organize_files(self):
        """Test 18: Organize Files"""
        self.print_test(18, "Organize Files", "📁")
        payload = {
            "task_type": "organize_files",
            "task_description": "Organize files by date",
            "file_path": "/downloads",
            "organization_type": "by_date"
        }
        return self.send_request(payload)
    
    # ==================== MEDIA PROCESSING ====================
    
    def test_resize_image(self):
        """Test 19: Resize Image"""
        self.print_test(19, "Resize Image", "🖼️")
        payload = {
            "task_type": "resize_image",
            "task_description": "Resize product image for web",
            "image_path": "https://example.com/images/product_original.jpg",
            "width": 1024,
            "height": 768
        }
        return self.send_request(payload)
    
    def test_convert_image(self):
        """Test 20: Convert Image"""
        self.print_test(20, "Convert Image", "🎨")
        payload = {
            "task_type": "convert_image",
            "task_description": "Convert image to PNG format",
            "image_path": "/images/photo.jpg",
            "format": "png"
        }
        return self.send_request(payload)
    
    def test_trim_video(self):
        """Test 21: Trim Video"""
        self.print_test(21, "Trim Video", "🎬")
        payload = {
            "task_type": "trim_video",
            "task_description": "Trim intro from video",
            "video_path": "https://example.com/videos/full_video.mp4",
            "schedule_time": "5",
            "duration": "120"
        }
        return self.send_request(payload)
    
    def test_extract_audio(self):
        """Test 22: Extract Audio"""
        self.print_test(22, "Extract Audio", "🎵")
        payload = {
            "task_type": "extract_audio",
            "task_description": "Extract audio from video",
            "video_path": "/videos/presentation.mp4",
            "format": "mp3"
        }
        return self.send_request(payload)
    
    # ==================== AI & ANALYSIS ====================
    
    def test_sentiment_analysis(self):
        """Test 23: Sentiment Analysis"""
        self.print_test(23, "Sentiment Analysis", "😊")
        payload = {
            "task_type": "sentiment_analysis",
            "task_description": "Analyze customer review",
            "text": "I absolutely love the Jarvis AI assistant! It has transformed how I work. The voice interface is so intuitive and all the features are incredibly useful. Highly recommend it to everyone!"
        }
        return self.send_request(payload)
    
    def test_language_translation(self):
        """Test 24: Language Translation"""
        self.print_test(24, "Language Translation", "🌍")
        payload = {
            "task_type": "language_translation",
            "task_description": "Translate greeting to Spanish",
            "text": "Hello, welcome to Jarvis AI Assistant. How can I help you today?",
            "target_language": "es"
        }
        return self.send_request(payload)
    
    def test_text_analysis(self):
        """Test 25: Text Analysis"""
        self.print_test(25, "Text Analysis", "📊")
        payload = {
            "task_type": "text_analysis",
            "task_description": "Analyze key topics in feedback",
            "text": "The platform is fast and reliable. UI is beautiful. Customer support is responsive. Would like more integrations."
        }
        return self.send_request(payload)
    
    # ==================== WEB & API ====================
    
    def test_api_request(self):
        """Test 26: API Request"""
        self.print_test(26, "API Request", "🔌")
        payload = {
            "task_type": "api_request",
            "task_description": "Fetch data from API",
            "url": "https://jsonplaceholder.typicode.com/posts/1",
            "method": "GET"
        }
        return self.send_request(payload)
    
    def test_web_scraper(self):
        """Test 27: Web Scraper"""
        self.print_test(27, "Web Scraper", "🕷️")
        payload = {
            "task_type": "web_scraper",
            "task_description": "Scrape product prices",
            "url": "https://example-ecommerce.com/products",
            "selector": ".product-title"
        }
        return self.send_request(payload)
    
    # ==================== SYSTEM & NOTIFICATIONS ====================
    
    def test_send_notification(self):
        """Test 28: Send Notification"""
        self.print_test(28, "Send Notification", "🔔")
        payload = {
            "task_type": "send_notification",
            "task_description": "Send urgent alert",
            "title": "System Alert",
            "message": "Jarvis automation task completed successfully. Check dashboard for details.",
            "recipient": "user_channel_001"
        }
        return self.send_request(payload)
    
    def test_monitor_system(self):
        """Test 29: Monitor System"""
        self.print_test(29, "Monitor System", "📈")
        payload = {
            "task_type": "monitor_system",
            "task_description": "Check system health",
            "check_items": ["cpu", "memory", "disk", "network"],
            "alert_threshold": 80
        }
        return self.send_request(payload)
    
    def test_health_check(self):
        """Test 30: Health Check"""
        self.print_test(30, "Health Check", "⚕️")
        payload = {
            "task_type": "health_check",
            "task_description": "Verify all services are running",
            "check_services": ["database", "cache", "api", "queue"]
        }
        return self.send_request(payload)
    
    # ==================== RUN ALL TESTS ====================
    
    def run_all_tests(self):
        """Run all 30 tests"""
        self.print_header("🚀 JARVIS v3.0 - COMPLETE TEST SUITE (30 Features)")
        
        # Check connection first
        if not self.test_connection():
            print(f"\n{Colors.FAIL}Cannot proceed without n8n connection{Colors.ENDC}")
            return
        
        print(f"\n{Colors.WARNING}Running 30 feature tests...{Colors.ENDC}\n")
        
        # List of all tests
        tests = [
            self.test_send_email,
            self.test_send_sms,
            self.test_send_whatsapp,
            self.test_send_slack,
            self.test_send_discord,
            self.test_create_calendar_event,
            self.test_create_reminder,
            self.test_schedule_task,
            self.test_create_note,
            self.test_generate_pdf,
            self.test_generate_report,
            self.test_create_document,
            self.test_add_spreadsheet_row,
            self.test_update_spreadsheet,
            self.test_database_query,
            self.test_upload_file,
            self.test_download_file,
            self.test_organize_files,
            self.test_resize_image,
            self.test_convert_image,
            self.test_trim_video,
            self.test_extract_audio,
            self.test_sentiment_analysis,
            self.test_language_translation,
            self.test_text_analysis,
            self.test_api_request,
            self.test_web_scraper,
            self.test_send_notification,
            self.test_monitor_system,
            self.test_health_check,
        ]
        
        # Run all tests
        for test_func in tests:
            self.total += 1
            try:
                if test_func():
                    self.passed += 1
                else:
                    self.failed += 1
            except Exception as e:
                print(f"{Colors.FAIL}❌ Exception: {str(e)}{Colors.ENDC}")
                self.failed += 1
            
            # Small delay between requests
            time.sleep(0.5)
        
        # Print summary
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        self.print_header("📊 TEST SUMMARY")
        
        print(f"{Colors.OKGREEN}✅ PASSED: {self.passed}{Colors.ENDC}")
        print(f"{Colors.FAIL}❌ FAILED: {self.failed}{Colors.ENDC}")
        print(f"{Colors.WARNING}⚠️  SKIPPED: {self.skipped}{Colors.ENDC}")
        print(f"{Colors.BOLD}TOTAL: {self.total}{Colors.ENDC}\n")
        
        # Success rate
        if self.total > 0:
            success_rate = (self.passed / self.total) * 100
            print(f"Success Rate: {Colors.OKGREEN}{success_rate:.1f}%{Colors.ENDC}\n")
        
        if self.failed == 0:
            print(f"{Colors.OKGREEN}{Colors.BOLD}🎉 All tests passed!{Colors.ENDC}\n")
        else:
            print(f"{Colors.WARNING}⚠️  Some tests failed. Check logs above.{Colors.ENDC}\n")
        
        print("=" * 80)


def main():
    """Main entry point"""
    print(f"\n{Colors.BOLD}Jarvis Complete Test Suite{Colors.ENDC}")
    print(f"Testing n8n webhook: {WEBHOOK_URL}\n")
    
    # Create test suite
    tester = JarvisTestSuite(WEBHOOK_URL)
    
    # Run all tests
    tester.run_all_tests()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{Colors.WARNING}Tests interrupted by user{Colors.ENDC}")
        sys.exit(0)
    except Exception as e:
        print(f"{Colors.FAIL}Fatal error: {str(e)}{Colors.ENDC}")
        sys.exit(1)