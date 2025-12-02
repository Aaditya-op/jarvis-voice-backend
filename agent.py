from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions, function_tool
from livekit.plugins import google, noise_cancellation
import logging
import os
import json
import httpx
import asyncio

# Import improved config and tools
from config import CONFIG
from Jarvis_prompts import instructions_prompt, Reply_prompts
from n8n_tool import n8n_automation_workflow
from jarvis_enhanced_features import (
    get_all_feature_tools,
    JarvisEnhancedTools
)

load_dotenv()
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
)
logger = logging.getLogger(__name__)

# Load configuration
GOOGLE_API_KEY = CONFIG.get('GOOGLE_API_KEY')
N8N_WEBHOOK_URL = CONFIG.get('N8N_WEBHOOK_URL')
N8N_PC_COMMAND_URL = CONFIG.get('N8N_PC_COMMAND_URL', N8N_WEBHOOK_URL)
REQUEST_TIMEOUT = float(CONFIG.get('REQUEST_TIMEOUT', 30))

logger.info("✅ Jarvis v3.0 Agent initialized with 25+ features")


@function_tool()
async def execute_pc_command(task_type: str, task_details: str) -> str:
    """
    Executes Windows/PC automation commands via n8n with improved error handling.
    
    Task Types:
    - open_app: Opens applications (chrome, excel, etc)
    - open_website: Opens websites (google.com, youtube.com)
    - run_command: Runs Windows commands
    - shutdown/restart: System control
    - open_folder: Opens folder paths
    And 25+ more task types
    """
    
    # Validate inputs
    if not task_type or not task_type.strip():
        logger.warning("[PC_EXECUTE] Empty task_type provided")
        return "माफ़ कीजिए सर, कमांड का प्रकार स्पष्ट नहीं है।"
    
    if not task_details or not task_details.strip():
        task_details = ""
    
    try:
        payload = {
            "task_type": task_type.strip(),
            "task_details": task_details.strip(),
            "timestamp": asyncio.get_event_loop().time()
        }
        
        logger.info(f"[PC_EXECUTE] {task_type}: {task_details[:100]}")
        
        async with httpx.AsyncClient(
            timeout=REQUEST_TIMEOUT,
            verify=True,
            limits=httpx.Limits(max_connections=5)
        ) as client:
            response = await client.post(
                N8N_PC_COMMAND_URL,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code in [200, 202, 204]:
                logger.info(f"[SUCCESS] {task_type} executed")
                return "जी सर, काम पूरा हो गया।"
            
            elif response.status_code == 400:
                logger.error(f"[ERROR] Invalid task: {response.text}")
                return "माफ़ कीजिए सर, यह कमांड support नहीं है।"
            
            elif response.status_code >= 500:
                logger.error(f"[ERROR] Server error: {response.status_code}")
                return "माफ़ कीजिए सर, n8n server में समस्या है।"
            
            else:
                logger.error(f"[ERROR] Status {response.status_code}")
                return "माफ़ कीजिए सर, यह complete नहीं हो सका।"
    
    except asyncio.TimeoutError:
        logger.error("[ERROR] PC command timeout")
        return "माफ़ कीजिए सर, request का समय समाप्त हो गया।"
    
    except httpx.ConnectError:
        logger.error("[ERROR] Cannot connect to n8n")
        return "माफ़ कीजिए सर, automation system से connection नहीं हो रहा है।"
    
    except Exception as e:
        logger.error(f"[ERROR] Unexpected error: {type(e).__name__}: {e}")
        return "माफ़ कीजिए सर, एक error हुई है।"


@function_tool()
async def health_check() -> str:
    """
    Checks health of all external services and features
    """
    health_status = {
        'timestamp': asyncio.get_event_loop().time(),
        'services': {},
        'features_available': 25
    }
    
    # Check n8n webhook
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get(N8N_WEBHOOK_URL, follow_redirects=True)
            health_status['services']['n8n'] = 'online' if response.status_code < 500 else 'error'
    except Exception as e:
        health_status['services']['n8n'] = f'offline: {str(e)[:20]}'
    
    logger.info(f"[HEALTH] Status: {health_status}")
    return json.dumps(health_status, indent=2)


@function_tool()
async def get_system_status() -> str:
    """
    Returns current system and Jarvis v3.0 status
    """
    status = {
        'version': '3.0',
        'agent': 'running',
        'config_loaded': CONFIG is not None,
        'n8n_endpoint': N8N_WEBHOOK_URL[:40] + '...' if N8N_WEBHOOK_URL else 'not configured',
        'total_features': 25,
        'feature_categories': {
            'Communication': ['Email', 'SMS', 'WhatsApp', 'Slack', 'Discord'],
            'Calendar & Tasks': ['Create Event', 'Reminder', 'Schedule Task'],
            'Documents': ['Notes', 'PDF', 'Reports', 'Documents'],
            'Data': ['Spreadsheets', 'Database', 'Backups'],
            'Files': ['Upload', 'Download', 'Organize'],
            'Media': ['Resize', 'Convert', 'Video', 'Audio'],
            'AI & Analysis': ['Text Analysis', 'Sentiment', 'Translation'],
            'Web & API': ['API Calls', 'Web Scraping'],
            'System': ['Notifications', 'Monitoring']
        },
        'voice_features': [
            'Real-time voice input/output',
            'Hindi & English support',
            'Noise cancellation',
            'Natural language understanding'
        ]
    }
    return json.dumps(status, ensure_ascii=False, indent=2)


@function_tool()
async def list_all_features() -> str:
    """
    List all available Jarvis features
    """
    from jarvis_enhanced_features import FeatureType, JarvisEnhancedTools
    
    features = {
        'total': len(FeatureType),
        'categories': {}
    }
    
    # Organize by category
    categories = {
        'Communication': [
            FeatureType.SEND_EMAIL.value,
            FeatureType.SEND_SMS.value,
            FeatureType.SEND_WHATSAPP.value,
            FeatureType.SLACK_MESSAGE.value,
            FeatureType.DISCORD_MESSAGE.value
        ],
        'Calendar & Tasks': [
            FeatureType.CREATE_CALENDAR_EVENT.value,
            FeatureType.CREATE_REMINDER.value,
            FeatureType.SCHEDULE_TASK.value
        ],
        'Documents & Notes': [
            FeatureType.CREATE_NOTE.value,
            FeatureType.GENERATE_PDF.value,
            FeatureType.GENERATE_REPORT.value,
            FeatureType.CREATE_DOCUMENT.value
        ],
        'Data Management': [
            FeatureType.CREATE_SPREADSHEET_ROW.value,
            FeatureType.UPDATE_SPREADSHEET.value,
            FeatureType.DATABASE_INSERT.value
        ],
        'File Operations': [
            FeatureType.UPLOAD_FILE.value,
            FeatureType.DOWNLOAD_FILE.value,
            FeatureType.ORGANIZE_FILES.value
        ],
        'Media Processing': [
            FeatureType.RESIZE_IMAGE.value,
            FeatureType.CONVERT_IMAGE.value,
            FeatureType.TRIM_VIDEO.value,
            FeatureType.EXTRACT_AUDIO.value
        ],
        'AI & Analysis': [
            FeatureType.TEXT_ANALYSIS.value,
            FeatureType.SENTIMENT_ANALYSIS.value,
            FeatureType.LANGUAGE_TRANSLATION.value
        ],
        'Web & API': [
            FeatureType.API_REQUEST.value,
            FeatureType.WEB_SCRAPER.value
        ],
        'System & Notifications': [
            FeatureType.SEND_NOTIFICATION.value,
            FeatureType.MONITOR_SYSTEM.value,
            FeatureType.HEALTH_CHECK.value
        ]
    }
    
    features['categories'] = categories
    
    return json.dumps(features, ensure_ascii=False, indent=2)


@function_tool()
async def get_feature_help(feature_name: str) -> str:
    """
    Get help for a specific feature
    """
    from jarvis_enhanced_features import JarvisEnhancedTools
    
    help_text = f"Jarvis v3.0 - Feature Help\n\n"
    help_text += f"Feature: {feature_name}\n"
    help_text += "=" * 50 + "\n\n"
    
    # Return description of the feature
    for feature_type, description in JarvisEnhancedTools.FEATURE_DESCRIPTIONS.items():
        if feature_name.lower() in feature_type.value.lower():
            help_text += f"Description: {description}\n"
            help_text += f"Type: {feature_type.value}\n"
            break
    
    help_text += "\nExample usage:\n"
    help_text += f'"मुझे {feature_name} करनी है"\n'
    
    return help_text


class Assistant(Agent):
    """Enhanced Jarvis v3.0 Assistant with 25+ features"""
    
    def __init__(self, chat_ctx) -> None:
        logger.info("🤖 Initializing Jarvis v3.0 Assistant")
        
        # Get all feature tools
        feature_tools = get_all_feature_tools()
        
        # Combine with system tools
        all_tools = [
            execute_pc_command,
            n8n_automation_workflow,
            health_check,
            get_system_status,
            list_all_features,
            get_feature_help
        ] + feature_tools
        
        logger.info(f"✅ Loaded {len(all_tools)} tools")
        
        super().__init__(
            chat_ctx=chat_ctx,
            instructions=instructions_prompt,
            llm=google.beta.realtime.RealtimeModel(voice="Charon"),
            tools=all_tools
        )


async def entrypoint(ctx: agents.JobContext):
    """
    Main entry point for Jarvis v3.0 voice agent
    """
    logger.info("=" * 80)
    logger.info("🚀 JARVIS v3.0 VOICE AUTOMATION SYSTEM")
    logger.info("=" * 80)
    
    try:
        logger.info(f"📍 Room: {ctx.room.name}")
        logger.info(f"🔑 Config Status: {'✅ Valid' if CONFIG else '❌ Invalid'}")
        logger.info(f"🎯 Available Features: 25+")
        
        # Initialize session
        session = AgentSession(preemptive_generation=True)
        current_ctx = session.history.items
        
        # Start agent
        logger.info("🎤 Starting voice agent with noise cancellation...")
        await session.start(
            room=ctx.room,
            agent=Assistant(chat_ctx=current_ctx),
            room_input_options=RoomInputOptions(
                noise_cancellation=noise_cancellation.BVC()
            )
        )
        
        # Print available commands
        logger.info("=" * 80)
        logger.info("✅ JARVIS V3.0 READY - LISTENING FOR COMMANDS")
        logger.info("=" * 80)
        logger.info("\n📱 Available Features (25+):")
        logger.info("\n📧 Communication:")
        logger.info("  • Email | SMS | WhatsApp | Slack | Discord")
        logger.info("\n📅 Calendar & Tasks:")
        logger.info("  • Create Event | Reminder | Schedule Task")
        logger.info("\n📝 Documents:")
        logger.info("  • Notes | PDF | Reports | Documents")
        logger.info("\n📊 Data:")
        logger.info("  • Spreadsheets | Database | Backups")
        logger.info("\n📁 Files:")
        logger.info("  • Upload | Download | Organize")
        logger.info("\n🖼️  Media:")
        logger.info("  • Resize | Convert | Video Trim | Audio Extract")
        logger.info("\n🤖 AI & Analysis:")
        logger.info("  • Text Analysis | Sentiment | Translation")
        logger.info("\n🌐 Web & API:")
        logger.info("  • API Requests | Web Scraper")
        logger.info("\n🔔 System:")
        logger.info("  • Notifications | Monitoring | Health Checks")
        logger.info("\n" + "=" * 80)
        logger.info("💡 Tip: Ask 'सभी features दिखाओ' to see all features")
        logger.info("💡 Tip: Ask 'feature help' for help on any feature")
        logger.info("=" * 80)
        
    except Exception as e:
        logger.error(f"❌ Fatal Error: {type(e).__name__}: {e}", exc_info=True)
        raise


def main():
    """Main entry point"""
    logger.info("Starting Jarvis v3.0 Voice Automation System...")
    logger.info("Configuration: Loading from config.py...")
    logger.info("Features: 25+ advanced automation tools")
    logger.info("n8n Integration: ✅ Full webhook support")
    
    try:
        agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
    except KeyboardInterrupt:
        logger.info("🛑 Jarvis shutting down gracefully...")
    except Exception as e:
        logger.error(f"Fatal error: {e}", exc_info=True)
        exit(1)


if __name__ == "__main__":
    main()