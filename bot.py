#!/usr/bin/env python3
"""
Shazam Telegram Bot
A Telegram bot that can identify music using ShazamIO library
"""

import asyncio
import logging
import os
import sys
from typing import Optional

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Message
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    ContextTypes,
    filters,
)
from telegram.error import TelegramError

from shazamio import Shazam, Serialize
import aiohttp

from config import Config
from handlers import BotHandlers
from utils import BotUtils

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class ShazamTelegramBot:
    """Main Telegram bot class for music recognition"""
    
    def __init__(self):
        self.config = Config()
        self.shazam = Shazam()
        self.utils = BotUtils()
        self.handlers = BotHandlers(self.shazam, self.utils)
        
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        await self.handlers.start_command(update, context)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        await self.handlers.help_command(update, context)
    
    async def about_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /about command"""
        await self.handlers.about_command(update, context)
    
    async def handle_audio(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle audio messages"""
        await self.handlers.handle_audio(update, context)
    
    async def handle_voice(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle voice messages"""
        await self.handlers.handle_voice(update, context)
    
    async def handle_callback_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle inline keyboard callbacks"""
        await self.handlers.handle_callback_query(update, context)
    
    async def error_handler(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle errors"""
        logger.error(f"Update {update} caused error {context.error}")
        
        if update and update.effective_message:
            try:
                await update.effective_message.reply_text(
                    "❌ متأسفانه خطایی رخ داد. لطفاً دوباره تلاش کنید."
                )
            except Exception as e:
                logger.error(f"Error sending error message: {e}")
    
    def setup_handlers(self, application: Application):
        """Setup all bot handlers"""
        # Command handlers
        application.add_handler(CommandHandler("start", self.start_command))
        application.add_handler(CommandHandler("help", self.help_command))
        application.add_handler(CommandHandler("about", self.about_command))
        
        # Message handlers
        application.add_handler(MessageHandler(filters.AUDIO, self.handle_audio))
        application.add_handler(MessageHandler(filters.VOICE, self.handle_voice))
        
        # Callback query handler
        application.add_handler(CallbackQueryHandler(self.handle_callback_query))
        
        # Error handler
        application.add_error_handler(self.error_handler)
    
    async def run(self):
        """Run the bot"""
        try:
            # Create the Application
            application = Application.builder().token(self.config.TELEGRAM_TOKEN).build()
            
            # Setup handlers
            self.setup_handlers(application)
            
            logger.info("Starting Shazam Telegram Bot...")
            
            # Start the bot
            await application.run_polling(drop_pending_updates=True)
            
        except Exception as e:
            logger.error(f"Error running bot: {e}")
            sys.exit(1)

def main():
    """Main function to run the bot"""
    # Check if token is set
    if not os.getenv('TELEGRAM_TOKEN'):
        print("❌ TELEGRAM_TOKEN environment variable is not set!")
        print("Please set it before running the bot:")
        print("export TELEGRAM_TOKEN='your_bot_token_here'")
        sys.exit(1)
    
    # Create and run the bot
    bot = ShazamTelegramBot()
    
    try:
        asyncio.run(bot.run())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()