#!/usr/bin/env python3
"""
Setup script for Shazam Telegram Bot
Automated installation and configuration
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def print_banner():
    """Print setup banner"""
    banner = """
╔══════════════════════════════════════════════════════════════╗
║                    🎵 Shazam Telegram Bot Setup                ║
║                      نصب و راه‌اندازی خودکار ربات              ║
╚══════════════════════════════════════════════════════════════╝
"""
    print(banner)

def check_python_version():
    """Check if Python version is compatible"""
    print("🔍 بررسی نسخه پایتون...")
    
    if sys.version_info < (3, 8):
        print("❌ خطا: این ربات به پایتون 3.8 یا بالاتر نیاز دارد")
        print(f"   نسخه فعلی: {sys.version}")
        return False
    
    print(f"✅ نسخه پایتون مناسب است: {sys.version_info.major}.{sys.version_info.minor}")
    return True

def check_pip():
    """Check if pip is available"""
    print("🔍 بررسی pip...")
    
    try:
        result = subprocess.run([sys.executable, "-m", "pip", "--version"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ pip نصب شده است")
            return True
    except FileNotFoundError:
        pass
    
    print("❌ pip نصب نشده است")
    return False

def install_dependencies():
    """Install required dependencies"""
    print("📦 نصب وابستگی‌ها...")
    
    try:
        # Install from requirements.txt
        result = subprocess.run([
            sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
        ], capture_output=True, text=True)
        
        if result.returncode == 0:
            print("✅ وابستگی‌ها با موفقیت نصب شدند")
            return True
        else:
            print("❌ خطا در نصب وابستگی‌ها:")
            print(result.stderr)
            return False
            
    except Exception as e:
        print(f"❌ خطا در نصب وابستگی‌ها: {e}")
        return False

def check_ffmpeg():
    """Check if ffmpeg is installed"""
    print("🔍 بررسی ffmpeg...")
    
    try:
        result = subprocess.run(["ffmpeg", "-version"], 
                              capture_output=True, text=True)
        if result.returncode == 0:
            print("✅ ffmpeg نصب شده است")
            return True
    except FileNotFoundError:
        pass
    
    print("❌ ffmpeg نصب نشده است")
    print("   لطفاً ffmpeg را نصب کنید:")
    print("   • Ubuntu/Debian: sudo apt install ffmpeg")
    print("   • macOS: brew install ffmpeg")
    print("   • Windows: دانلود از https://ffmpeg.org/download.html")
    return False

def setup_environment():
    """Setup environment file"""
    print("🔧 تنظیم فایل محیطی...")
    
    if os.path.exists(".env"):
        print("ℹ️  فایل .env از قبل وجود دارد")
        overwrite = input("آیا می‌خواهید آن را بازنویسی کنید؟ (y/N): ").lower()
        if overwrite != 'y':
            print("✅ از فایل .env موجود استفاده می‌شود")
            return True
    
    # The config.py will create the .env file automatically with defaults
    print("✅ فایل .env به طور خودکار هنگام اجرای ربات ایجاد خواهد شد")
    print("⚠️  لطفاً پس از اجرای ربات، فایل .env را ویرایش کرده و TELEGRAM_TOKEN را تنظیم کنید")
    return True

def create_directories():
    """Create necessary directories"""
    print("📁 ایجاد دایرکتوری‌های لازم...")
    
    directories = ["temp", "logs"]
    
    for directory in directories:
        try:
            os.makedirs(directory, exist_ok=True)
            print(f"✅ دایرکتوری {directory} ایجاد شد")
        except Exception as e:
            print(f"❌ خطا در ایجاد دایرکتوری {directory}: {e}")
            return False
    
    return True

def run_bot():
    """Run the bot"""
    print("🚀 آماده اجرای ربات...")
    
    # Check if token is set
    if not os.getenv('TELEGRAM_TOKEN'):
        print("❌ توکن ربات تنظیم نشده است")
        print("   لطفاً فایل .env را ویرایش کرده و TELEGRAM_TOKEN را تنظیم کنید")
        print("   سپس ربات را با دستور زیر اجرا کنید:")
        print("   python bot.py")
        return False
    
    print("✅ ربات آماده اجراست")
    print("   برای اجرای ربات، دستور زیر را وارد کنید:")
    print("   python bot.py")
    return True

def main():
    """Main setup function"""
    print_banner()
    
    # Check requirements
    if not check_python_version():
        return False
    
    if not check_pip():
        return False
    
    # Install dependencies
    if not install_dependencies():
        return False
    
    # Check ffmpeg
    if not check_ffmpeg():
        print("⚠️  هشدار: ffmpeg نصب نشده است. برخی قابلیت‌ها ممکن است کار نکنند")
    
    # Setup environment
    if not setup_environment():
        return False
    
    # Create directories
    if not create_directories():
        return False
    
    # Success message
    print("\n" + "="*60)
    print("🎉 نصب با موفقیت انجام شد!")
    print("="*60)
    print("\nمراحل بعدی:")
    print("1. فایل .env را باز کرده و TELEGRAM_TOKEN را تنظیم کنید")
    print("2. اگر ffmpeg نصب نشده، آن را نصب کنید")
    print("3. ربات را با دستور 'python bot.py' اجرا کنید")
    print("\n📖 برای اطلاعات بیشتر، فایل README-BOT.md را مطالعه کنید")
    
    return True

if __name__ == "__main__":
    try:
        success = main()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n❌ نصب توسط کاربر لغو شد")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n❌ خطای غیرمنتظره: {e}")
        sys.exit(1)