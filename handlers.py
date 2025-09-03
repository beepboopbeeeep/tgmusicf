"""
Bot handlers for Shazam Telegram Bot
"""

import asyncio
import logging
import os
import tempfile
from typing import Optional, Dict, Any

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, Message
from telegram.ext import ContextTypes
from telegram.error import TelegramError

from shazamio import Shazam, Serialize

logger = logging.getLogger(__name__)

class BotHandlers:
    """Handle all bot commands and messages"""
    
    def __init__(self, shazam: Shazam, utils):
        self.shazam = shazam
        self.utils = utils
        self.user_states = {}  # Track user processing states
    
    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /start command"""
        welcome_text = """
🎵 **به ربات تشخیص موسیقی خوش آمدید!**

من می‌توانم موسیقی را برای شما تشخیص دهم. کافیست یک فایل صوتی یا پیام صوتی برای من ارسال کنید.

**دستورات موجود:**
• `/start` - شروع ربات
• `/help` - راهنما
• `/about` - درباره ربات

**نحوه استفاده:**
1. یک فایل موسیقی (MP3, M4A, WAV, OGG, FLAC) ارسال کنید
2. یا یک پیام صوتی ضبط کنید
3. منتظر بمانید تا موسیقی تشخیص داده شود

🔹 حداکثر حجم فایل: 20MB
🔹 فرمت‌های پشتیبانی شده: MP3, M4A, WAV, OGG, FLAC
        """
        
        keyboard = [
            [InlineKeyboardButton("📖 راهنما", callback_data="help"),
             InlineKeyboardButton("ℹ️ درباره", callback_data="about")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            welcome_text,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /help command"""
        help_text = """
📖 **راهنمای استفاده از ربات**

**🎵 تشخیص موسیقی:**
• یک فایل موسیقی با فرمت‌های زیر ارسال کنید:
  - MP3, M4A, WAV, OGG, FLAC
• یا از دکمه میکروفون برای ضبط صدا استفاده کنید

**📋 محدودیت‌ها:**
• حداکثر حجم فایل: 20MB
• حداقل طول صدا: 5 ثانیه
• حداکثر طول صدا: 5 دقیقه

**🔧 دستورات:**
• `/start` - شروع مجدد ربات
• `/help` - نمایش این راهنما
• `/about` - اطلاعات درباره ربات

**💡 نکات:**
• برای نتیجه بهتر، از فایل‌های با کیفیت استفاده کنید
• صداهای شلوغ ممکن است تشخیص را دشوار کنند
• اگر موسیقی تشخیص داده نشد، فایل دیگری امتحان کنید

**⚠️ خطاهای رایج:**
• اگر فایل خیلی بزرگ است، آن را فشرده کنید
• اگر فرمت پشتیبانی نمی‌شود، آن را به MP3 تبدیل کنید
• اگر اتصال اینترنت ضعیف است، دوباره تلاش کنید
        """
        
        keyboard = [
            [InlineKeyboardButton("🏠 خانه", callback_data="start"),
             InlineKeyboardButton("ℹ️ درباره", callback_data="about")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            help_text,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    async def about_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle /about command"""
        about_text = """
ℹ️ **درباره ربات تشخیص موسیقی**

این ربات با استفاده از کتابخانه ShazamIO قادر به تشخیص موسیقی از فایل‌های صوتی است.

**🔧 ویژگی‌ها:**
• تشخیص سریع و دقیق موسیقی
• پشتیبانی از فرمت‌های مختلف صوتی
• رابط کاربری ساده و کاربرپسند
• پردازش ناهمگام برای سرعت بالا

**🛠️ تکنولوژی‌های استفاده شده:**
• **ShazamIO**: کتابخانه تشخیص موسیقی
• **python-telegram-bot**: فریمورک ربات تلگرام
• **AsyncIO**: پردازش ناهمگام
• **PyDub**: پردازش فایل‌های صوتی

**📄 مجوز:**
این ربات تحت مجوز MIT منتشر شده است.

**👨‍💻 توسعه‌دهنده:**
ساخته شده با ❤️ توسط تیم توسعه

**🔗 لینک‌ها:**
• [سورس کد](https://github.com/shazamio/ShazamIO)
• [مستندات](https://shazamio.readthedocs.io)
        """
        
        keyboard = [
            [InlineKeyboardButton("🏠 خانه", callback_data="start"),
             InlineKeyboardButton("📖 راهنما", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            about_text,
            reply_markup=reply_markup,
            parse_mode='Markdown'
        )
    
    async def handle_audio(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle audio file messages"""
        try:
            message = update.message
            audio_file = message.audio
            
            # Check if user is already processing
            user_id = message.from_user.id
            if user_id in self.user_states and self.user_states[user_id]:
                await message.reply_text("⏳ لطفاً تا پایان پردازش فایل قبلی صبر کنید...")
                return
            
            self.user_states[user_id] = True
            
            # Send progress message
            progress_msg = await message.reply_text("🔍 در حال تحلیل موسیقی...")
            
            # Download audio file
            audio_file_path = await self.utils.download_file(audio_file, user_id)
            
            if not audio_file_path:
                await progress_msg.edit_text("❌ خطا در دانلود فایل صوتی")
                self.user_states[user_id] = False
                return
            
            # Recognize music
            result = await self.recognize_music(audio_file_path, progress_msg)
            
            # Send result
            if result:
                await self.send_music_result(message, result)
            else:
                await progress_msg.edit_text("❌ متأسفانه نتوانستم موسیقی را تشخیص دهم.\n\n💡 ممکن است به دلایل زیر باشد:\n• کیفیت صدا پایین است\n• موسیقی در پایگاه داده Shazam وجود ندارد\n• فایل خیلی کوتاه یا بلند است")
            
            # Clean up
            self.utils.cleanup_file(audio_file_path)
            self.user_states[user_id] = False
            
        except Exception as e:
            logger.error(f"Error handling audio: {e}")
            user_id = update.message.from_user.id
            self.user_states[user_id] = False
            await update.message.reply_text("❌ خطایی در پردازش فایل صوتی رخ داد.")
    
    async def handle_voice(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle voice messages"""
        try:
            message = update.message
            voice_file = message.voice
            
            # Check if user is already processing
            user_id = message.from_user.id
            if user_id in self.user_states and self.user_states[user_id]:
                await message.reply_text("⏳ لطفاً تا پایان پردازش فایل قبلی صبر کنید...")
                return
            
            self.user_states[user_id] = True
            
            # Send progress message
            progress_msg = await message.reply_text("🔍 در حال تحلیل صدای ضبط شده...")
            
            # Download voice file
            voice_file_path = await self.utils.download_file(voice_file, user_id)
            
            if not voice_file_path:
                await progress_msg.edit_text("❌ خطا در دانلود فایل صوتی")
                self.user_states[user_id] = False
                return
            
            # Convert voice to MP3 if needed
            mp3_path = await self.utils.convert_to_mp3(voice_file_path)
            
            # Recognize music
            result = await self.recognize_music(mp3_path, progress_msg)
            
            # Send result
            if result:
                await self.send_music_result(message, result)
            else:
                await progress_msg.edit_text("❌ متأسفانه نتوانستم موسیقی را تشخیص دهم.\n\n💡 ممکن است به دلایل زیر باشد:\n• کیفیت صدای ضبط شده پایین است\n• موسیقی در پایگاه داده Shazam وجود ندارد\n• مدت زمان ضبط خیلی کوتاه است")
            
            # Clean up
            self.utils.cleanup_file(voice_file_path)
            if mp3_path != voice_file_path:
                self.utils.cleanup_file(mp3_path)
            self.user_states[user_id] = False
            
        except Exception as e:
            logger.error(f"Error handling voice: {e}")
            user_id = update.message.from_user.id
            self.user_states[user_id] = False
            await update.message.reply_text("❌ خطایی در پردازش پیام صوتی رخ داد.")
    
    async def recognize_music(self, file_path: str, progress_msg: Message) -> Optional[Dict[str, Any]]:
        """Recognize music using ShazamIO"""
        try:
            # Update progress message
            await progress_msg.edit_text("🔍 در حال ارسال به Shazam...")
            
            # Recognize music
            result = await self.shazam.recognize_song(file_path)
            
            if result and result.get('track'):
                await progress_msg.edit_text("✅ موسیقی تشخیص داده شد!")
                return result
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error recognizing music: {e}")
            return None
    
    async def send_music_result(self, message: Message, result: Dict[str, Any]):
        """Send formatted music recognition result"""
        try:
            track = result.get('track', {})
            
            # Extract track information
            title = track.get('title', 'نامشخص')
            artist = track.get('subtitle', 'هنرمند نامشخص')
            album = track.get('sections', [{}])[0].get('metadata', [{}])[0].get('text', 'آلبوم نامشخص')
            
            # Get images
            images = track.get('images', {})
            cover_url = images.get('coverarthq', images.get('coverart', ''))
            
            # Get additional info
            genres = track.get('genres', {}).get('primary', [])
            genre_text = ', '.join(genres) if genres else 'نامشخص'
            
            # Create message text
            message_text = f"""
🎵 **موسیقی تشخیص داده شد!**

🎼 **عنوان:** {title}
🎤 **هنرمند:** {artist}
💿 **آلبوم:** {album}
🎭 **ژانر:** {genre_text}

✅ با موفقیت توسط Shazam تشخیص داده شد!
            """
            
            # Create keyboard with options
            keyboard = [
                [InlineKeyboardButton("🔍 جستجو در Spotify", callback_data=f"spotify_{title}_{artist}")],
                [InlineKeyboardButton("🎵 شنیدن در YouTube", callback_data=f"youtube_{title}_{artist}")],
                [InlineKeyboardButton("📋 اطلاعات بیشتر", callback_data=f"more_{title}_{artist}")]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            # Send message with cover image if available
            if cover_url:
                await message.reply_photo(
                    photo=cover_url,
                    caption=message_text,
                    reply_markup=reply_markup,
                    parse_mode='Markdown'
                )
            else:
                await message.reply_text(
                    message_text,
                    reply_markup=reply_markup,
                    parse_mode='Markdown'
                )
                
        except Exception as e:
            logger.error(f"Error sending music result: {e}")
            await message.reply_text("❌ خطا در ارسال نتیجه تشخیص موسیقی")
    
    async def handle_callback_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle inline keyboard callbacks"""
        try:
            query = update.callback_query
            await query.answer()
            
            data = query.data
            user_id = query.from_user.id
            
            if data == "start":
                await self.start_command(update, context)
            elif data == "help":
                await self.help_command(update, context)
            elif data == "about":
                await self.about_command(update, context)
            elif data.startswith("spotify_"):
                parts = data.split("_", 2)
                if len(parts) >= 3:
                    title = parts[1]
                    artist = parts[2]
                    await query.edit_message_text(
                        f"🔍 در حال جستجو '{title}' توسط '{artist}' در Spotify...\n\n"
                        f"📱 می‌توانید مستقیماً در Spotify جستجو کنید:\n"
                        f"https://open.spotify.com/search/{title.replace(' ', '%20')}%20{artist.replace(' ', '%20')}"
                    )
            elif data.startswith("youtube_"):
                parts = data.split("_", 2)
                if len(parts) >= 3:
                    title = parts[1]
                    artist = parts[2]
                    await query.edit_message_text(
                        f"🎵 در حال جستجو '{title}' توسط '{artist}' در YouTube...\n\n"
                        f"📺 می‌توانید مستقیماً در YouTube جستجو کنید:\n"
                        f"https://www.youtube.com/results?search_query={title.replace(' ', '+')}+{artist.replace(' ', '+')}"
                    )
            elif data.startswith("more_"):
                parts = data.split("_", 2)
                if len(parts) >= 3:
                    title = parts[1]
                    artist = parts[2]
                    await query.edit_message_text(
                        f"📋 **اطلاعات بیشتر درباره '{title}'**\n\n"
                        f"🎤 هنرمند: {artist}\n"
                        f"🎼 عنوان: {title}\n\n"
                        f"ℹ️ برای اطلاعات بیشتر می‌توانید از موتورهای جستجو استفاده کنید یا در پلتفرم‌های موسیقی جستجو نمایید."
                    )
                    
        except Exception as e:
            logger.error(f"Error handling callback query: {e}")
            try:
                await update.callback_query.answer("❌ خطایی رخ داد", show_alert=True)
            except:
                pass