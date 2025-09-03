#!/bin/bash

# Shazam Telegram Bot Runner Script
# This script runs the bot with proper environment setup

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if required files exist
check_requirements() {
    print_status "Checking requirements..."
    
    # Check if bot.py exists
    if [ ! -f "bot.py" ]; then
        print_error "bot.py not found!"
        exit 1
    fi
    
    # Check if requirements.txt exists
    if [ ! -f "requirements.txt" ]; then
        print_error "requirements.txt not found!"
        exit 1
    fi
    
    # Check if .env exists
    if [ ! -f ".env" ]; then
        print_warning ".env file not found. The bot will create it automatically with default values."
        print_warning "Please edit the .env file after the first run and set your TELEGRAM_TOKEN"
    fi
    
    # Check if virtual environment exists
    if [ ! -d "venv" ]; then
        print_warning "Virtual environment not found. Creating one..."
        python3 -m venv venv
        if [ $? -eq 0 ]; then
            print_success "Virtual environment created"
        else
            print_error "Failed to create virtual environment"
            exit 1
        fi
    fi
    
    print_success "All requirements checked"
}

# Function to activate virtual environment and install dependencies
setup_environment() {
    print_status "Setting up environment..."
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Install/upgrade dependencies
    print_status "Installing/upgrading dependencies..."
    pip install -r requirements.txt
    
    if [ $? -eq 0 ]; then
        print_success "Dependencies installed successfully"
    else
        print_error "Failed to install dependencies"
        exit 1
    fi
}

# Function to check if Telegram token is set
check_token() {
    print_status "Checking Telegram token..."
    
    # Source environment file
    source .env
    
    if [ -z "$TELEGRAM_TOKEN" ]; then
        print_error "TELEGRAM_TOKEN is not set in .env file"
        print_status "Please edit .env file and set your TELEGRAM_TOKEN"
        exit 1
    fi
    
    print_success "Telegram token is set"
}

# Function to run the bot
run_bot() {
    print_status "Starting Shazam Telegram Bot..."
    
    # Activate virtual environment
    source venv/bin/activate
    
    # Set environment variables
    source .env
    
    # Run the bot
    python bot.py
}

# Function to handle cleanup
cleanup() {
    print_status "Cleaning up..."
    # Add any cleanup tasks here
    exit 0
}

# Trap signals for graceful shutdown
trap cleanup SIGINT SIGTERM

# Main execution
main() {
    echo "🎵 Shazam Telegram Bot Runner"
    echo "================================"
    
    # Check requirements
    check_requirements
    
    # Setup environment
    setup_environment
    
    # Check token
    check_token
    
    # Run the bot
    run_bot
}

# Run main function
main