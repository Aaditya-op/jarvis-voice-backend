import os
import logging
from dotenv import load_dotenv
from typing import Dict, List

logger = logging.getLogger(__name__)

class ConfigValidator:
    """Validates and loads all environment variables with fallbacks"""
    
    REQUIRED_VARS = {
            "LIVEKIT_URL=wss://jarvis-8edk98q5.livekit.cloud",
            "LIVEKIT_API_KEY=APIw5nkXnnXbnfS",
            "LIVEKIT_API_SECRET=dCFlwR1xYCyARzuPHKfadoGWyQ3km2tf48jNPz65358",
            "GOOGLE_API_KEY=AIzaSyDweJ913OzGh1suODpQ4H_Jl-t_fPWeZkg",
            "GOOGLE_SEARCH_API_KEY=AIzaSyAUJFpU7MIIgkve0I2LDYEth0rV2Rab3HQ",
            "SEARCH_ENGINE_ID=57e712fd712194be3",
            "OPENWEATHER_API_KEY=26114ae2c9bfac044269edda10b69d0d",
            "N8N_WEBHOOK_URL=http://localhost:5678/webhook/jarvis-trigger-ai",
    }
    
    OPTIONAL_VARS = {
        'N8N_PC_COMMAND_URL': 'http://localhost:5678/webhook/jarvis-pc-commands',
        'LOG_LEVEL': 'INFO',
        'REQUEST_TIMEOUT': '30',
        'MAX_RETRIES': '3',
        'RETRY_DELAY': '1'
    }
    
    @staticmethod
    def load():
        """Load and validate all environment variables"""
        load_dotenv()
        
        config = {}
        missing_required = []
        
        # Validate required variables
        for var_name, description in ConfigValidator.REQUIRED_VARS.items():
            value = os.getenv(var_name)
            if not value or value.strip() == '':
                missing_required.append(f"{var_name} ({description})")
                logger.warning(f"⚠️  Missing required: {var_name}")
            else:
                config[var_name] = value
                logger.info(f"✅ Loaded: {var_name}")
        
        # Load optional variables with defaults
        for var_name, default_value in ConfigValidator.OPTIONAL_VARS.items():
            value = os.getenv(var_name, default_value)
            config[var_name] = value
            logger.info(f"✅ Loaded optional: {var_name} = {value}")
        
        if missing_required:
            error_msg = f"❌ Missing required environment variables:\n" + \
                       "\n".join([f"  • {var}" for var in missing_required])
            logger.error(error_msg)
            raise RuntimeError(error_msg)
        
        # Validate format of critical variables
        ConfigValidator._validate_urls(config)
        ConfigValidator._validate_api_keys(config)
        
        logger.info("=" * 70)
        logger.info("✅ All environment variables validated successfully")
        logger.info("=" * 70)
        
        return config
    
    @staticmethod
    def _validate_urls(config: Dict):
        """Validate URL formats"""
        url_vars = ['LIVEKIT_URL', 'N8N_WEBHOOK_URL', 'N8N_PC_COMMAND_URL']
        
        for var_name in url_vars:
            if var_name in config:
                url = config[var_name]
                if not url.startswith(('http://', 'https://', 'wss://', 'ws://')):
                    logger.warning(f"⚠️  Invalid URL format for {var_name}: {url}")
    
    @staticmethod
    def _validate_api_keys(config: Dict):
        """Validate API key formats"""
        api_key_vars = [
            'GOOGLE_API_KEY',
            'GOOGLE_SEARCH_API_KEY',
            'LIVEKIT_API_KEY',
            'OPENWEATHER_API_KEY'
        ]
        
        for var_name in api_key_vars:
            if var_name in config:
                key = config[var_name]
                if len(key) < 10:
                    logger.warning(f"⚠️  Suspiciously short API key: {var_name}")


# Load config at module level
try:
    CONFIG = ConfigValidator.load()
except RuntimeError as e:
    logger.critical(str(e))
    raise