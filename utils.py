"""
Utility functions for Shazam Telegram Bot
"""

import os
import asyncio
import tempfile
import logging
from typing import Optional, Dict, Any
from pathlib import Path

from telegram import Audio, Voice, Message
from pydub import AudioSegment
from pydub.exceptions import CouldntDecodeError

logger = logging.getLogger(__name__)

class BotUtils:
    """Utility functions for the bot"""
    
    def __init__(self):
        self.temp_dir = tempfile.gettempdir()
        self.downloaded_files = {}
    
    async def download_file(self, file_obj: Audio or Voice, user_id: int) -> Optional[str]:
        """Download audio file from Telegram"""
        try:
            # Create user-specific temp directory
            user_temp_dir = os.path.join(self.temp_dir, f"telegram_bot_{user_id}")
            os.makedirs(user_temp_dir, exist_ok=True)
            
            # Generate file path
            file_ext = self._get_file_extension(file_obj)
            file_path = os.path.join(user_temp_dir, f"audio_{file_obj.file_unique_id}.{file_ext}")
            
            # Download file
            file = await file_obj.get_file()
            await file.download_to_drive(file_path)
            
            # Store file path for cleanup
            if user_id not in self.downloaded_files:
                self.downloaded_files[user_id] = []
            self.downloaded_files[user_id].append(file_path)
            
            logger.info(f"Downloaded file to: {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"Error downloading file: {e}")
            return None
    
    def _get_file_extension(self, file_obj: Audio or Voice) -> str:
        """Get file extension based on file type"""
        if hasattr(file_obj, 'mime_type'):
            mime_type = file_obj.mime_type
            if mime_type == 'audio/mpeg':
                return 'mp3'
            elif mime_type == 'audio/mp4':
                return 'm4a'
            elif mime_type == 'audio/wav':
                return 'wav'
            elif mime_type == 'audio/ogg':
                return 'ogg'
            elif mime_type == 'audio/x-wav':
                return 'wav'
            elif mime_type == 'audio/flac':
                return 'flac'
        
        # Default extension
        return 'mp3'
    
    async def convert_to_mp3(self, input_path: str) -> str:
        """Convert audio file to MP3 format"""
        try:
            # Check if already MP3
            if input_path.lower().endswith('.mp3'):
                return input_path
            
            # Generate output path
            output_path = input_path.rsplit('.', 1)[0] + '.mp3'
            
            # Convert using pydub
            audio = AudioSegment.from_file(input_path)
            
            # Export as MP3
            audio.export(output_path, format='mp3', bitrate='192k')
            
            # Store new file path for cleanup
            user_id = self._extract_user_id_from_path(input_path)
            if user_id and user_id not in self.downloaded_files:
                self.downloaded_files[user_id] = []
            if user_id:
                self.downloaded_files[user_id].append(output_path)
            
            logger.info(f"Converted {input_path} to {output_path}")
            return output_path
            
        except CouldntDecodeError as e:
            logger.error(f"Could not decode audio file: {e}")
            return input_path  # Return original path if conversion fails
        except Exception as e:
            logger.error(f"Error converting to MP3: {e}")
            return input_path  # Return original path if conversion fails
    
    def _extract_user_id_from_path(self, file_path: str) -> Optional[int]:
        """Extract user ID from file path"""
        try:
            # Path format: /tmp/telegram_bot_{user_id}/audio_{file_id}.{ext}
            parts = file_path.split(os.sep)
            for part in parts:
                if part.startswith('telegram_bot_'):
                    user_id_str = part.replace('telegram_bot_', '')
                    return int(user_id_str)
        except (ValueError, IndexError):
            pass
        return None
    
    def cleanup_file(self, file_path: str):
        """Clean up temporary file"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Cleaned up file: {file_path}")
        except Exception as e:
            logger.error(f"Error cleaning up file {file_path}: {e}")
    
    def cleanup_user_files(self, user_id: int):
        """Clean up all files for a specific user"""
        try:
            if user_id in self.downloaded_files:
                for file_path in self.downloaded_files[user_id]:
                    self.cleanup_file(file_path)
                del self.downloaded_files[user_id]
                logger.info(f"Cleaned up all files for user {user_id}")
        except Exception as e:
            logger.error(f"Error cleaning up user files: {e}")
    
    def cleanup_all_files(self):
        """Clean up all temporary files"""
        try:
            for user_id in list(self.downloaded_files.keys()):
                self.cleanup_user_files(user_id)
            logger.info("Cleaned up all temporary files")
        except Exception as e:
            logger.error(f"Error cleaning up all files: {e}")
    
    def validate_audio_file(self, file_path: str) -> bool:
        """Validate audio file"""
        try:
            if not os.path.exists(file_path):
                return False
            
            # Check file size (max 20MB)
            file_size = os.path.getsize(file_path)
            if file_size > 20 * 1024 * 1024:  # 20MB
                return False
            
            # Check file extension
            valid_extensions = ['.mp3', '.m4a', '.wav', '.ogg', '.flac']
            if not any(file_path.lower().endswith(ext) for ext in valid_extensions):
                return False
            
            # Try to load the file to verify it's valid audio
            try:
                AudioSegment.from_file(file_path)
                return True
            except CouldntDecodeError:
                return False
                
        except Exception as e:
            logger.error(f"Error validating audio file: {e}")
            return False
    
    def get_file_info(self, file_path: str) -> Dict[str, Any]:
        """Get information about audio file"""
        try:
            if not os.path.exists(file_path):
                return {}
            
            # Get basic file info
            file_size = os.path.getsize(file_path)
            file_ext = os.path.splitext(file_path)[1].lower()
            
            # Get audio info
            audio = AudioSegment.from_file(file_path)
            duration_seconds = len(audio) / 1000  # Convert milliseconds to seconds
            duration_minutes = int(duration_seconds // 60)
            duration_seconds_remainder = int(duration_seconds % 60)
            
            # Get format info
            channels = audio.channels
            sample_rate = audio.frame_rate
            frame_count = audio.frame_count()
            
            return {
                'file_size': file_size,
                'file_size_mb': round(file_size / (1024 * 1024), 2),
                'file_extension': file_ext,
                'duration_seconds': duration_seconds,
                'duration_formatted': f"{duration_minutes}:{duration_seconds_remainder:02d}",
                'channels': channels,
                'sample_rate': sample_rate,
                'frame_count': frame_count,
                'bitrate': audio.frame_rate * audio.frame_width * audio.channels * 8
            }
            
        except Exception as e:
            logger.error(f"Error getting file info: {e}")
            return {}
    
    def format_file_size(self, size_bytes: int) -> str:
        """Format file size in human readable format"""
        if size_bytes == 0:
            return "0B"
        
        size_names = ["B", "KB", "MB", "GB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.1f}{size_names[i]}"
    
    def format_duration(self, duration_seconds: float) -> str:
        """Format duration in human readable format"""
        if duration_seconds < 60:
            return f"{int(duration_seconds)}s"
        elif duration_seconds < 3600:
            minutes = int(duration_seconds // 60)
            seconds = int(duration_seconds % 60)
            return f"{minutes}:{seconds:02d}"
        else:
            hours = int(duration_seconds // 3600)
            minutes = int((duration_seconds % 3600) // 60)
            seconds = int(duration_seconds % 60)
            return f"{hours}:{minutes:02d}:{seconds:02d}"
    
    async def optimize_audio_for_recognition(self, input_path: str) -> Optional[str]:
        """Optimize audio file for better recognition"""
        try:
            # Load audio file
            audio = AudioSegment.from_file(input_path)
            
            # Convert to mono (better for recognition)
            if audio.channels > 1:
                audio = audio.set_channels(1)
            
            # Set sample rate to 44100 Hz (standard for music recognition)
            if audio.frame_rate != 44100:
                audio = audio.set_frame_rate(44100)
            
            # Normalize audio (adjust volume)
            target_dBFS = -20.0
            change_in_dBFS = target_dBFS - audio.dBFS
            audio = audio.apply_gain(change_in_dBFS)
            
            # Generate output path
            output_path = input_path.rsplit('.', 1)[0] + '_optimized.mp3'
            
            # Export optimized audio
            audio.export(output_path, format='mp3', bitrate='192k')
            
            # Store new file path for cleanup
            user_id = self._extract_user_id_from_path(input_path)
            if user_id and user_id not in self.downloaded_files:
                self.downloaded_files[user_id] = []
            if user_id:
                self.downloaded_files[user_id].append(output_path)
            
            logger.info(f"Optimized audio file: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error optimizing audio: {e}")
            return None
    
    def is_music_content(self, file_path: str) -> bool:
        """Simple check if file contains music content"""
        try:
            audio = AudioSegment.from_file(file_path)
            
            # Basic checks
            duration = len(audio) / 1000  # Convert to seconds
            
            # Music is typically between 30 seconds and 10 minutes
            if duration < 5 or duration > 600:
                return False
            
            # Check if audio has significant volume variations (typical in music)
            if hasattr(audio, 'dBFS'):
                # This is a very basic check
                return True
            
            return True
            
        except Exception as e:
            logger.error(f"Error checking music content: {e}")
            return False