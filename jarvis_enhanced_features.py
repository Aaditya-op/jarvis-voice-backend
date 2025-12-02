import httpx
import json
import asyncio
import logging
from typing import Dict, Optional
from livekit.agents import function_tool
from pydantic import BaseModel, Field
from enum import Enum

logger = logging.getLogger(__name__)

# Load from config
try:
    from config import CONFIG
    N8N_WEBHOOK_URL = CONFIG.get('N8N_WEBHOOK_URL')
    REQUEST_TIMEOUT = float(CONFIG.get('REQUEST_TIMEOUT', 30))
except Exception as e:
    logger.warning(f"Config load error: {e}")
    N8N_WEBHOOK_URL = "http://localhost:5678/webhook/jarvis-trigger-ai"
    REQUEST_TIMEOUT = 30


class FeatureType(str, Enum):
    """All available Jarvis features"""
    # Core Automation
    CREATE_NOTE = "create_note"
    SEND_EMAIL = "send_email"
    CREATE_CALENDAR_EVENT = "create_calendar_event"
    CREATE_REMINDER = "create_reminder"
    
    # Data Management
    CREATE_SPREADSHEET_ROW = "create_spreadsheet_row"
    UPDATE_SPREADSHEET = "update_spreadsheet"
    DATABASE_QUERY = "database_query"
    DATABASE_INSERT = "database_insert"
    
    # Communication
    SEND_SMS = "send_sms"
    SEND_WHATSAPP = "send_whatsapp"
    SLACK_MESSAGE = "slack_message"
    DISCORD_MESSAGE = "discord_message"
    
    # Document Generation
    GENERATE_PDF = "generate_pdf"
    GENERATE_REPORT = "generate_report"
    CREATE_DOCUMENT = "create_document"
    
    # File Management
    UPLOAD_FILE = "upload_file"
    DOWNLOAD_FILE = "download_file"
    COMPRESS_FILES = "compress_files"
    ORGANIZE_FILES = "organize_files"
    
    # Media Processing
    RESIZE_IMAGE = "resize_image"
    CONVERT_IMAGE = "convert_image"
    TRIM_VIDEO = "trim_video"
    EXTRACT_AUDIO = "extract_audio"
    
    # Web & API
    API_REQUEST = "api_request"
    WEB_SCRAPER = "web_scraper"
    WEBHOOK_TRIGGER = "webhook_trigger"
    BACKUP_DATA = "backup_data"
    
    # AI & Analysis
    TEXT_ANALYSIS = "text_analysis"
    SENTIMENT_ANALYSIS = "sentiment_analysis"
    LANGUAGE_TRANSLATION = "language_translation"
    TEXT_SUMMARIZATION = "text_summarization"
    
    # Scheduling & Automation
    SCHEDULE_TASK = "schedule_task"
    RECURRING_TASK = "recurring_task"
    CONDITIONAL_WORKFLOW = "conditional_workflow"
    BATCH_PROCESSING = "batch_processing"
    
    # Notifications & Alerts
    SEND_NOTIFICATION = "send_notification"
    CREATE_ALERT = "create_alert"
    MONITOR_SYSTEM = "monitor_system"
    HEALTH_CHECK = "health_check"


class TaskPayload(BaseModel):
    """Enhanced task payload with all features"""
    task_type: FeatureType = Field(..., description="Type of task to execute")
    task_description: str = Field(..., description="Human-readable description")
    
    # Common fields
    title: Optional[str] = None
    content: Optional[str] = None
    
    # Communication
    recipient: Optional[str] = None
    recipients: Optional[list] = None
    subject: Optional[str] = None
    body: Optional[str] = None
    message: Optional[str] = None
    phone_number: Optional[str] = None
    
    # Location-based
    city: Optional[str] = None
    location: Optional[str] = None
    
    # Data fields
    data: Optional[Dict] = None
    spreadsheet_id: Optional[str] = None
    spreadsheet_name: Optional[str] = None
    sheet_name: Optional[str] = None
    row_data: Optional[Dict] = None
    
    # File operations
    file_path: Optional[str] = None
    file_name: Optional[str] = None
    file_url: Optional[str] = None
    destination: Optional[str] = None
    
    # Media processing
    image_path: Optional[str] = None
    video_path: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None
    format: Optional[str] = None
    duration: Optional[int] = None
    
    # API & Web
    url: Optional[str] = None
    method: Optional[str] = "GET"
    headers: Optional[Dict] = None
    query_params: Optional[Dict] = None
    
    # Analysis
    text: Optional[str] = None
    language: Optional[str] = None
    target_language: Optional[str] = None
    
    # Scheduling
    schedule_time: Optional[str] = None
    schedule_date: Optional[str] = None
    frequency: Optional[str] = None  # daily, weekly, monthly
    duration: Optional[int] = None
    
    # Conditional
    condition: Optional[str] = None
    action_on_true: Optional[str] = None
    action_on_false: Optional[str] = None
    
    # Database
    query: Optional[str] = None
    table_name: Optional[str] = None
    columns: Optional[Dict] = None
    
    # Webhooks
    webhook_url: Optional[str] = None
    webhook_data: Optional[Dict] = None
    
    # Batch processing
    items: Optional[list] = None
    batch_size: Optional[int] = None
    
    # Backup
    source_path: Optional[str] = None
    backup_destination: Optional[str] = None
    backup_type: Optional[str] = None  # full, incremental, differential
    
    # Additional
    priority: Optional[str] = "normal"  # low, normal, high, urgent
    tags: Optional[list] = None
    timestamp: Optional[str] = None


class JarvisEnhancedTools:
    """Enhanced Jarvis tools with 30+ features"""
    
    FEATURE_DESCRIPTIONS = {
        FeatureType.CREATE_NOTE: "Create a note in note app",
        FeatureType.SEND_EMAIL: "Send email to recipient",
        FeatureType.CREATE_CALENDAR_EVENT: "Create calendar event",
        FeatureType.CREATE_REMINDER: "Set a reminder",
        FeatureType.CREATE_SPREADSHEET_ROW: "Add row to spreadsheet",
        FeatureType.UPDATE_SPREADSHEET: "Update spreadsheet data",
        FeatureType.SEND_SMS: "Send SMS message",
        FeatureType.SEND_WHATSAPP: "Send WhatsApp message",
        FeatureType.SLACK_MESSAGE: "Send Slack message",
        FeatureType.DISCORD_MESSAGE: "Send Discord message",
        FeatureType.GENERATE_PDF: "Generate PDF document",
        FeatureType.GENERATE_REPORT: "Generate business report",
        FeatureType.CREATE_DOCUMENT: "Create Word/Docs document",
        FeatureType.UPLOAD_FILE: "Upload file to cloud",
        FeatureType.DOWNLOAD_FILE: "Download file",
        FeatureType.RESIZE_IMAGE: "Resize image",
        FeatureType.CONVERT_IMAGE: "Convert image format",
        FeatureType.TRIM_VIDEO: "Trim video clip",
        FeatureType.API_REQUEST: "Make API request",
        FeatureType.WEB_SCRAPER: "Scrape web content",
        FeatureType.TEXT_ANALYSIS: "Analyze text",
        FeatureType.SENTIMENT_ANALYSIS: "Analyze sentiment",
        FeatureType.LANGUAGE_TRANSLATION: "Translate text",
        FeatureType.SCHEDULE_TASK: "Schedule a task",
        FeatureType.SEND_NOTIFICATION: "Send notification",
    }
    
    SUCCESS_MESSAGES = {
        FeatureType.CREATE_NOTE: "आपका नोट '{title}' सफलतापूर्वक save हो गया है। 📝",
        FeatureType.SEND_EMAIL: "Email '{recipient}' को सफलतापूर्वक भेज दी गई है। ✉️",
        FeatureType.CREATE_CALENDAR_EVENT: "कैलेंडर event '{title}' create हो गया है। 📅",
        FeatureType.CREATE_REMINDER: "Reminder '{title}' set हो गया है। ⏰",
        FeatureType.CREATE_SPREADSHEET_ROW: "Spreadsheet में row successfully add हो गई है। 📊",
        FeatureType.SEND_SMS: "SMS successfully भेज दिया गया है। 📱",
        FeatureType.SEND_WHATSAPP: "WhatsApp message भेज दिया गया है। 💬",
        FeatureType.SLACK_MESSAGE: "Slack पर message भेज दिया गया है। 💼",
        FeatureType.DISCORD_MESSAGE: "Discord पर message भेज दिया गया है। 🎮",
        FeatureType.GENERATE_PDF: "PDF document successfully generate हो गया है। 📄",
        FeatureType.GENERATE_REPORT: "Report successfully generate हो गई है। 📈",
        FeatureType.CREATE_DOCUMENT: "Document successfully create हो गया है। 📖",
        FeatureType.UPLOAD_FILE: "File successfully upload हो गई है। ☁️",
        FeatureType.DOWNLOAD_FILE: "File successfully download हो गई है। ⬇️",
        FeatureType.RESIZE_IMAGE: "Image successfully resize हो गई है। 🖼️",
        FeatureType.CONVERT_IMAGE: "Image successfully convert हो गई है। 🎨",
        FeatureType.TRIM_VIDEO: "Video successfully trim हो गई है। 🎬",
        FeatureType.API_REQUEST: "API request successfully complete हुई है। 🔌",
        FeatureType.WEB_SCRAPER: "Web content successfully scrape हुआ है। 🕷️",
        FeatureType.TEXT_ANALYSIS: "Text analysis successfully complete हुई है। 📊",
        FeatureType.SENTIMENT_ANALYSIS: "Sentiment analysis successfully complete हुई है। 😊",
        FeatureType.LANGUAGE_TRANSLATION: "Text successfully translate हो गया है। 🌍",
        FeatureType.SCHEDULE_TASK: "Task successfully schedule हो गया है। ⏱️",
        FeatureType.SEND_NOTIFICATION: "Notification successfully भेज दिया गया है। 🔔",
    }
    
    @staticmethod
    async def execute_feature(payload: Dict) -> Dict:
        """Execute any Jarvis feature"""
        try:
            # Validate payload
            task_payload = TaskPayload(**payload)
            
            logger.info(f"[FEATURE] Executing: {task_payload.task_type.value}")
            logger.info(f"[FEATURE] Description: {task_payload.task_description}")
            
            # Send to n8n
            async with httpx.AsyncClient(
                timeout=REQUEST_TIMEOUT,
                verify=True,
                limits=httpx.Limits(max_connections=10)
            ) as client:
                response = await client.post(
                    url=N8N_WEBHOOK_URL,
                    json=task_payload.model_dump(exclude_none=True),
                    headers={"Content-Type": "application/json"}
                )
                
                if response.status_code in [200, 202, 204]:
                    message = JarvisEnhancedTools.SUCCESS_MESSAGES.get(
                        task_payload.task_type,
                        f"'{task_payload.task_description}' successfully complete हो गया है। ✅"
                    )
                    return {
                        'success': True,
                        'message': message,
                        'status_code': response.status_code
                    }
                else:
                    return {
                        'success': False,
                        'message': f"माफ़ कीजिए सर, task complete नहीं हो सका। Status: {response.status_code}",
                        'status_code': response.status_code
                    }
        
        except Exception as e:
            logger.error(f"[FEATURE] Error: {e}")
            return {
                'success': False,
                'message': f"माफ़ कीजिए सर, एक error हुई है। {str(e)[:50]}",
                'error': str(e)
            }


# Individual feature tools

@function_tool()
async def create_note(title: str, content: str) -> str:
    """Create a note in your note app"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.CREATE_NOTE.value,
        'task_description': f"Note: {title}",
        'title': title,
        'content': content
    })
    return result['message']


@function_tool()
async def send_email(recipient: str, subject: str, body: str) -> str:
    """Send an email to specified recipient"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.SEND_EMAIL.value,
        'task_description': f"Email to {recipient}: {subject}",
        'recipient': recipient,
        'subject': subject,
        'body': body
    })
    return result['message']


@function_tool()
async def create_calendar_event(title: str, date: str, time: str, description: str = "") -> str:
    """Create a calendar event"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.CREATE_CALENDAR_EVENT.value,
        'task_description': f"Event: {title} on {date}",
        'title': title,
        'schedule_date': date,
        'schedule_time': time,
        'content': description
    })
    return result['message']


@function_tool()
async def create_reminder(title: str, time: str) -> str:
    """Set a reminder for a specific time"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.CREATE_REMINDER.value,
        'task_description': f"Reminder: {title}",
        'title': title,
        'schedule_time': time
    })
    return result['message']


@function_tool()
async def add_spreadsheet_row(spreadsheet_name: str, sheet_name: str, row_data: dict) -> str:
    """Add a row to a spreadsheet"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.CREATE_SPREADSHEET_ROW.value,
        'task_description': f"Add row to {spreadsheet_name}",
        'spreadsheet_name': spreadsheet_name,
        'sheet_name': sheet_name,
        'row_data': row_data
    })
    return result['message']


@function_tool()
async def send_sms(phone_number: str, message: str) -> str:
    """Send an SMS message"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.SEND_SMS.value,
        'task_description': f"SMS to {phone_number}",
        'phone_number': phone_number,
        'message': message
    })
    return result['message']


@function_tool()
async def send_whatsapp(phone_number: str, message: str) -> str:
    """Send a WhatsApp message"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.SEND_WHATSAPP.value,
        'task_description': f"WhatsApp to {phone_number}",
        'phone_number': phone_number,
        'message': message
    })
    return result['message']


@function_tool()
async def send_slack_message(channel: str, message: str) -> str:
    """Send a message to Slack channel"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.SLACK_MESSAGE.value,
        'task_description': f"Slack message to {channel}",
        'recipient': channel,
        'message': message
    })
    return result['message']


@function_tool()
async def send_discord_message(channel_id: str, message: str) -> str:
    """Send a message to Discord channel"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.DISCORD_MESSAGE.value,
        'task_description': f"Discord message",
        'recipient': channel_id,
        'message': message
    })
    return result['message']


@function_tool()
async def generate_pdf(title: str, content: str, template: str = "standard") -> str:
    """Generate a PDF document"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.GENERATE_PDF.value,
        'task_description': f"Generate PDF: {title}",
        'title': title,
        'content': content,
        'format': template
    })
    return result['message']


@function_tool()
async def generate_report(report_type: str, data: dict) -> str:
    """Generate a business report"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.GENERATE_REPORT.value,
        'task_description': f"Generate {report_type} report",
        'title': report_type,
        'data': data
    })
    return result['message']


@function_tool()
async def upload_file(file_path: str, destination: str) -> str:
    """Upload a file to cloud storage"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.UPLOAD_FILE.value,
        'task_description': f"Upload file to {destination}",
        'file_path': file_path,
        'destination': destination
    })
    return result['message']


@function_tool()
async def download_file(file_url: str, destination: str) -> str:
    """Download a file"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.DOWNLOAD_FILE.value,
        'task_description': f"Download file",
        'file_url': file_url,
        'destination': destination
    })
    return result['message']


@function_tool()
async def resize_image(image_path: str, width: int, height: int) -> str:
    """Resize an image"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.RESIZE_IMAGE.value,
        'task_description': f"Resize image to {width}x{height}",
        'image_path': image_path,
        'width': width,
        'height': height
    })
    return result['message']


@function_tool()
async def convert_image(image_path: str, target_format: str) -> str:
    """Convert image to different format"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.CONVERT_IMAGE.value,
        'task_description': f"Convert image to {target_format}",
        'image_path': image_path,
        'format': target_format
    })
    return result['message']


@function_tool()
async def trim_video(video_path: str, start_time: int, end_time: int) -> str:
    """Trim a video clip"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.TRIM_VIDEO.value,
        'task_description': f"Trim video from {start_time}s to {end_time}s",
        'video_path': video_path,
        'schedule_time': str(start_time),
        'duration': end_time - start_time
    })
    return result['message']


@function_tool()
async def make_api_request(url: str, method: str = "GET", headers: dict = None, data: dict = None) -> str:
    """Make an API request"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.API_REQUEST.value,
        'task_description': f"{method} request to API",
        'url': url,
        'method': method,
        'headers': headers,
        'data': data
    })
    return result['message']


@function_tool()
async def translate_text(text: str, target_language: str) -> str:
    """Translate text to another language"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.LANGUAGE_TRANSLATION.value,
        'task_description': f"Translate to {target_language}",
        'text': text,
        'target_language': target_language
    })
    return result['message']


@function_tool()
async def analyze_sentiment(text: str) -> str:
    """Analyze sentiment of text"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.SENTIMENT_ANALYSIS.value,
        'task_description': "Analyze sentiment",
        'text': text
    })
    return result['message']


@function_tool()
async def schedule_task(task_name: str, schedule_date: str, schedule_time: str) -> str:
    """Schedule a task for specific date and time"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.SCHEDULE_TASK.value,
        'task_description': f"Schedule: {task_name}",
        'title': task_name,
        'schedule_date': schedule_date,
        'schedule_time': schedule_time
    })
    return result['message']


@function_tool()
async def send_notification(title: str, message: str, channel: str = "default") -> str:
    """Send a notification"""
    result = await JarvisEnhancedTools.execute_feature({
        'task_type': FeatureType.SEND_NOTIFICATION.value,
        'task_description': f"Notification: {title}",
        'title': title,
        'message': message,
        'recipient': channel
    })
    return result['message']


# Get all feature tools
def get_all_feature_tools():
    """Return list of all available feature tools"""
    return [
        create_note,
        send_email,
        create_calendar_event,
        create_reminder,
        add_spreadsheet_row,
        send_sms,
        send_whatsapp,
        send_slack_message,
        send_discord_message,
        generate_pdf,
        generate_report,
        upload_file,
        download_file,
        resize_image,
        convert_image,
        trim_video,
        make_api_request,
        translate_text,
        analyze_sentiment,
        schedule_task,
        send_notification,
    ]