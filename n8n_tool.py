import httpx
import json
import os
import asyncio
from livekit.agents import function_tool
import logging

logger = logging.getLogger(__name__)

# Load the Webhook URL from the environment variables
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL")

logger.info(f"[N8N] Webhook URL configured: {N8N_WEBHOOK_URL}")


@function_tool()
async def n8n_automation_workflow(task_details: str) -> str:
    """
    Triggers an external n8n workflow for essential automation tasks 
    like creating notes, sending emails, or creating calendar events.
    
    Args:
        task_details: A detailed JSON string containing 'task_type', 'task_description' 
                     and other relevant parameters
    
    Returns:
        Status message in Hindi
    
    Example input:
    '{"task_type": "create_note", "task_description": "doctor appointment", "noteContent": "कल 10 AM को doctor के पास जाना है"}'
    """
    
    if not N8N_WEBHOOK_URL:
        logger.error("[N8N] Webhook URL not configured in .env file")
        return "माफ़ कीजिए सर, मेरा ऑटोमेशन सिस्टम अभी configure नहीं है। कृपया N8N_WEBHOOK_URL को .env फ़ाइल में add करें।"
        
    try:
        # Parse the task_details from the LLM
        if isinstance(task_details, str):
            payload = json.loads(task_details)
        else:
            payload = task_details
            
        logger.info(f"[N8N] Received payload: {json.dumps(payload, indent=2)}")
            
    except json.JSONDecodeError as e:
        logger.error(f"[N8N] JSON parse error: {e}")
        logger.error(f"[N8N] Received: {task_details}")
        return "माफ़ कीजिए सर, मुझे आपके कार्य को समझने में त्रुटि आई है। कृपया फिर से कहें।"

    # Validate required fields
    if not isinstance(payload, dict):
        logger.error(f"[N8N] Payload is not a dictionary: {type(payload)}")
        return "माफ़ कीजिए सर, कृपया अपना अनुरोध स्पष्ट रूप से दोहराएं।"

    if 'task_type' not in payload:
        logger.warning("[N8N] Missing task_type, attempting to infer...")
        # Try to infer task type
        if 'noteContent' in payload or 'note' in str(payload).lower():
            payload['task_type'] = 'create_note'
        elif 'recipient' in payload or 'email' in str(payload).lower():
            payload['task_type'] = 'send_email'
        elif 'title' in payload or 'calendar' in str(payload).lower():
            payload['task_type'] = 'create_calendar_event'
        else:
            return "माफ़ कीजिए सर, मैं समझ नहीं पाया कि आप क्या करना चाहते हैं। क्या आप note बनाना, email भेजना, या calendar event create करना चाहते हैं?"
    
    if 'task_description' not in payload:
        payload['task_description'] = payload.get('title', 'आपका अनुरोध')

    task_type = payload.get('task_type', 'unknown')
    task_description = payload.get('task_description', 'आपका अनुरोध')

    logger.info(f"[N8N] Processing task: {task_type} - {task_description}")

    try:
        # Use httpx for async POST request to the n8n Webhook
        async with httpx.AsyncClient(timeout=30.0, verify=False) as client:
            logger.info(f"[N8N] Sending POST request to {N8N_WEBHOOK_URL}")
            logger.info(f"[N8N] Payload: {json.dumps(payload, indent=2)}")
            
            response = await client.post(
                url=N8N_WEBHOOK_URL, 
                json=payload,
                headers={
                    "Content-Type": "application/json",
                    "User-Agent": "Jarvis-VoiceAgent/1.0"
                }
            )
            
            logger.info(f"[N8N] Response status: {response.status_code}")
            logger.info(f"[N8N] Response body: {response.text}")

            if response.status_code in [200, 202, 204]:
                logger.info(f"[N8N] ✅ Success: {task_type} - {task_description}")
                
                # Respectful success message based on task type
                if task_type == 'create_note':
                    return f"जी सर, बिल्कुल। मैंने आपका नोट '{task_description}' सफलतापूर्वक save कर दिया है। 📝"
                elif task_type == 'send_email':
                    return f"जी सर, आपकी email सफलतापूर्वक भेज दी गई है। ✉️"
                elif task_type == 'create_calendar_event':
                    return f"जी सर, आपका calendar event '{task_description}' successfully create हो गया है। 📅"
                else:
                    return f"जी सर, आपका कार्य '{task_description}' पूरा हो गया है। ✅"
            
            elif response.status_code == 400:
                logger.error(f"[N8N] Bad request: {response.text}")
                return "माफ़ कीजिए सर, मेरी request में कुछ error है। कृपया फिर से कोशिश करें।"
            
            elif response.status_code == 404:
                logger.error("[N8N] Webhook not found - check N8N_WEBHOOK_URL")
                return "माफ़ कीजिए सर, मेरा automation endpoint मिल नहीं रहा है। कृपया admin से संपर्क करें।"
            
            elif response.status_code >= 500:
                logger.error(f"[N8N] Server error: {response.text}")
                return "माफ़ कीजिए सर, n8n server में समस्या आ रही है। कृपया कुछ समय बाद कोशिश करें।"
            
            else:
                logger.error(f"[N8N] Unexpected status: {response.status_code}")
                return f"माफ़ कीजिए सर, मैं '{task_description}' पूरा नहीं कर पाया। कृपया फिर से कोशिश करें या किसी अन्य तरीके से मदद लें। 🙏"
            
    except httpx.ConnectError as e:
        logger.error(f"[N8N] Connection refused: {e}")
        return "माफ़ कीजिए सर, मेरा automation system अभी उपलब्ध नहीं है। कृपया n8n service को start करें और फिर से कोशिश करें।"
    
    except httpx.RequestError as e:
        logger.error(f"[N8N] Request error: {e}")
        return "माफ़ कीजिए सर, network में समस्या आ रही है। कृपया अपना internet connection check करें और फिर से कोशिश करें।"
    
    except asyncio.TimeoutError:
        logger.error("[N8N] Request timeout")
        return "माफ़ कीजिए सर, आपकी request का समय समाप्त हो गया। कृपया कुछ समय बाद फिर से कोशिश करें।"
    
    except Exception as e:
        logger.error(f"[N8N] Unexpected error: {type(e).__name__} - {e}", exc_info=True)
        return "माफ़ कीजिए सर, एक अप्रत्याशित त्रुटि हुई है। मैं इसे ठीक करने की कोशिश कर रहा हूँ। कृपया बाद में फिर से कोशिश करें। 🙏"