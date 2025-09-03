"""
Configuration settings for Shazam Telegram Bot
"""

import os
from typing import Optional
from dotenv import load_dotenv

# Load environment variables if .env exists
if os.path.exists('.env'):
    load_dotenv()

class Config:
    """Configuration class for the bot"""
    
    # Default configuration values
    DEFAULT_TELEGRAM_TOKEN = None
    DEFAULT_BOT_USERNAME = 'ShazamBot'
    DEFAULT_BOT_DESCRIPTION = 'ربات تشخیص موسیقی با استفاده از Shazam'
    DEFAULT_MAX_FILE_SIZE = 20000000  # 20MB
    DEFAULT_SUPPORTED_FORMATS = ['mp3', 'm4a', 'wav', 'ogg', 'flac']
    DEFAULT_TEMP_DIR = './temp'
    DEFAULT_SHAZAM_TIMEOUT = 30
    DEFAULT_MAX_RETRIES = 3
    DEFAULT_RATE_LIMIT_REQUESTS = 5
    DEFAULT_RATE_LIMIT_PERIOD = 60  # seconds
    DEFAULT_PROGRESS_MESSAGE = "🔍 در حال تحلیل موسیقی..."
    DEFAULT_ERROR_MESSAGE = "❌ متأسفانه نتوانستم موسیقی را تشخیص دهم."
    DEFAULT_SUCCESS_MESSAGE = "🎵 موسیقی با موفقیت تشخیص داده شد!"
    
    def __init__(self):
        # Telegram Bot Token (required)
        self.TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN', self.DEFAULT_TELEGRAM_TOKEN)
        if not self.TELEGRAM_TOKEN:
            self._create_env_file_with_defaults()
            raise ValueError(
                "TELEGRAM_TOKEN environment variable is required!\n"
                "A .env file has been created with default values.\n"
                "Please edit the .env file and set your TELEGRAM_TOKEN."
            )
        
        # Bot Settings
        self.BOT_USERNAME = os.getenv('BOT_USERNAME', self.DEFAULT_BOT_USERNAME)
        self.BOT_DESCRIPTION = os.getenv('BOT_DESCRIPTION', self.DEFAULT_BOT_DESCRIPTION)
        
        # Audio Processing Settings
        self.MAX_FILE_SIZE = int(os.getenv('MAX_FILE_SIZE', str(self.DEFAULT_MAX_FILE_SIZE)))
        self.SUPPORTED_FORMATS = self.DEFAULT_SUPPORTED_FORMATS
        self.TEMP_DIR = os.getenv('TEMP_DIR', self.DEFAULT_TEMP_DIR)
        
        # Shazam Settings
        self.SHAZAM_TIMEOUT = int(os.getenv('SHAZAM_TIMEOUT', str(self.DEFAULT_SHAZAM_TIMEOUT)))
        self.MAX_RETRIES = int(os.getenv('MAX_RETRIES', str(self.DEFAULT_MAX_RETRIES)))
        
        # Rate Limiting
        self.RATE_LIMIT_REQUESTS = int(os.getenv('RATE_LIMIT_REQUESTS', str(self.DEFAULT_RATE_LIMIT_REQUESTS)))
        self.RATE_LIMIT_PERIOD = int(os.getenv('RATE_LIMIT_PERIOD', str(self.DEFAULT_RATE_LIMIT_PERIOD)))
        
        # Message Settings
        self.PROGRESS_MESSAGE = os.getenv('PROGRESS_MESSAGE', self.DEFAULT_PROGRESS_MESSAGE)
        self.ERROR_MESSAGE = os.getenv('ERROR_MESSAGE', self.DEFAULT_ERROR_MESSAGE)
        self.SUCCESS_MESSAGE = os.getenv('SUCCESS_MESSAGE', self.DEFAULT_SUCCESS_MESSAGE)
        
        # Create temp directory if it doesn't exist
        os.makedirs(self.TEMP_DIR, exist_ok=True)
    
    def _create_env_file_with_defaults(self):
        """Create .env file with default values if it doesn't exist"""
        if os.path.exists('.env'):
            return
        
        env_content = f"""# Telegram Bot Configuration
# Please set your TELEGRAM_TOKEN below
TELEGRAM_TOKEN={self.DEFAULT_TELEGRAM_TOKEN}

# Bot Settings
BOT_USERNAME={self.DEFAULT_BOT_USERNAME}
BOT_DESCRIPTION={self.DEFAULT_BOT_DESCRIPTION}

# Audio Processing Settings
MAX_FILE_SIZE={self.DEFAULT_MAX_FILE_SIZE}  # 20MB in bytes
TEMP_DIR={self.DEFAULT_TEMP_DIR}

# Shazam Settings
SHAZAM_TIMEOUT={self.DEFAULT_SHAZAM_TIMEOUT}  # seconds
MAX_RETRIES={self.DEFAULT_MAX_RETRIES}

# Rate Limiting
RATE_LIMIT_REQUESTS={self.DEFAULT_RATE_LIMIT_REQUESTS}  # requests per period
RATE_LIMIT_PERIOD={self.DEFAULT_RATE_LIMIT_PERIOD}  # seconds

# Message Settings
PROGRESS_MESSAGE={self.DEFAULT_PROGRESS_MESSAGE}
ERROR_MESSAGE={self.DEFAULT_ERROR_MESSAGE}
SUCCESS_MESSAGE={self.DEFAULT_SUCCESS_MESSAGE}
"""
        
        try:
            with open('.env', 'w', encoding='utf-8') as f:
                f.write(env_content)
            print("✅ فایل .env با مقادیر پیش‌فرض ایجاد شد")
            print("⚠️  لطفاً فایل .env را باز کرده و TELEGRAM_TOKEN را تنظیم کنید")
        except Exception as e:
            print(f"❌ خطا در ایجاد فایل .env: {e}")
    
    def get_bot_info(self) -> dict:
        """Get bot information"""
        return {
            'username': self.BOT_USERNAME,
            'description': self.BOT_DESCRIPTION,
            'max_file_size': self.MAX_FILE_SIZE,
            'supported_formats': self.SUPPORTED_FORMATS
        }
    
    def validate_audio_file(self, file_path: str) -> bool:
        """Validate if audio file is supported"""
        if not os.path.exists(file_path):
            return False
        
        file_size = os.path.getsize(file_path)
        if file_size > self.MAX_FILE_SIZE:
            return False
        
        file_ext = os.path.splitext(file_path)[1][1:].lower()
        return file_ext in self.SUPPORTED_FORMATS
    
    def get_config_summary(self) -> dict:
        """Get a summary of current configuration"""
        return {
            'bot_username': self.BOT_USERNAME,
            'max_file_size_mb': self.MAX_FILE_SIZE / (1024 * 1024),
            'temp_directory': self.TEMP_DIR,
            'shazam_timeout': self.SHAZAM_TIMEOUT,
            'rate_limit': f"{self.RATE_LIMIT_REQUESTS} requests per {self.RATE_LIMIT_PERIOD}s",
            'supported_formats': ', '.join(self.SUPPORTED_FORMATS)
        }
    
    def __str__(self) -> str:
        return f"Config(TELEGRAM_TOKEN={'***' if self.TELEGRAM_TOKEN else 'Not Set'})"