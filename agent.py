from dotenv import load_dotenv
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions, function_tool
from livekit.plugins import google, noise_cancellation
import logging
import os
import json
import httpx

# Import both prompt files
from Jarvis_prompts import instructions_prompt, Reply_prompts
# Import the n8n automation tool
from n8n_tool import n8n_automation_workflow # Assuming n8n_tool.py is in the same directory

load_dotenv()
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
# NOTE: The n8n_automation_workflow uses N8N_WEBHOOK_URL, 
# but we define a separate one here for the PC commands if needed, 
# though they often point to the same endpoint in your setup. 
# We'll use the one defined in n8n_tool.py environment for consistency, 
# but keep a fallback here for the PC commands.
N8N_PC_COMMAND_URL = os.getenv("N8N_PC_COMMAND_URL", os.getenv("N8N_WEBHOOK_URL", "http://localhost:5678/webhook/jarvis-trigger-ai"))


if not GOOGLE_API_KEY:
    logger.error("❌ GOOGLE_API_KEY not found in .env")
    exit(1)
if not N8N_PC_COMMAND_URL:
    logger.error("❌ N8N_WEBHOOK_URL not found in .env")
    exit(1)

logger.info("✅ Jarvis initialized with all keys")


@function_tool()
async def execute_pc_command(task_type: str, task_details: str) -> str:
    """
    Executes a direct Windows/PC automation command via n8n.
    Use this for direct PC actions like opening apps/websites, shutdown, listing files, etc.
    Do not use this for external tasks like creating notes or sending emails.
    
    Task Types (30+):
    open_app, open_website, run_command, open_folder, take_screenshot,
    get_system_info, list_files, send_notification, schedule_task,
    shutdown, restart, cancel_shutdown, lock_screen, sleep,
    copy_text, play_sound, adjust_volume, open_settings, battery_status,
    get_weather, send_email, create_reminder, get_clipboard,
    network_test, open_control_panel, open_task_manager, disk_cleanup,
    logoff, create_folder, delete_file, delete_folder, kill_process 
    """
    try:
        # Check for specific tasks that require task_details to be passed to n8n_automation_workflow
        # Example: if the n8n workflow uses the same endpoint for both types of tasks
        
        payload = {
            "task_type": task_type,
            "task_details": task_details
        }
        
        logger.info(f"[PC_EXECUTE] {task_type}: {task_details[:50]}")
        
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                N8N_PC_COMMAND_URL,
                json=payload,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code in [200, 202, 204]:
                logger.info(f"[SUCCESS] PC Command: {task_type}")
                return f"जी सर, काम पूरा हो गया।"
            else:
                logger.error(f"[ERROR] PC Command failed with status: {response.status_code}")
                # Attempt to return the error message from n8n if available
                try:
                    error_data = response.json()
                    error_msg = error_data.get('message', 'Unspecified error')
                    return f"माफ़ कीजिए सर, यह complete नहीं हो सका। त्रुटि: {error_msg}"
                except json.JSONDecodeError:
                    return f"माफ़ कीजिए सर, यह complete नहीं हो सका। Status Code: {response.status_code}"
                
    except Exception as e:
        logger.error(f"[ERROR] PC Command connection issue: {e}")
        return f"माफ़ कीजिए सर, automation system से connection issue है।"


class Assistant(Agent):
    def __init__(self, chat_ctx) -> None:
        logger.info("🤖 Jarvis Assistant Initializing")
        super().__init__(
            chat_ctx=chat_ctx,
            instructions=instructions_prompt,
            llm=google.beta.realtime.RealtimeModel(voice="Charon"),
            tools=[execute_pc_command, n8n_automation_workflow] # ADDED new tool here
        )


async def entrypoint(ctx: agents.JobContext):
    """Main entry point"""
    logger.info("=" * 70)
    logger.info("🚀 JARVIS VOICE AUTOMATION SYSTEM")
    logger.info("=" * 70)
    
    try:
        logger.info(f"📍 Room: {ctx.room.name}")
        
        session = AgentSession(preemptive_generation=True)
        current_ctx = session.history.items
        
        logger.info("🎤 Starting voice agent...")
        await session.start(
            room=ctx.room,
            agent=Assistant(chat_ctx=current_ctx),
            room_input_options=RoomInputOptions(
                noise_cancellation=noise_cancellation.BVC()
            ),
        )
        
        logger.info("=" * 70)
        logger.info("✅ JARVIS READY - LISTENING FOR COMMANDS")
        logger.info("=" * 70)
        # Updated available commands list
        logger.info("\n📱 Available Commands:")
        logger.info("  PC: Apps, Websites, Shutdown, Volume, Task Manager, File Ops (Create/Delete)")
        logger.info("  Automation: Notes, Email, Calendar Events, Weather (via separate tool)")
        logger.info("\n" + "=" * 70)
        
    except Exception as e:
        logger.error(f"❌ Error: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    logger.info("Starting Jarvis Voice Automation System...")
    try:
        agents.cli.run_app(agents.WorkerOptions(entrypoint_fnc=entrypoint))
    except KeyboardInterrupt:
        logger.info("Jarvis shutting down...")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        exit(1)