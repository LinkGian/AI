#!/bin/bash
# Quick setup script for Samsung TV Screensaver

echo "Samsung TV Screensaver Setup"
echo "============================"
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed"
    echo "Please install Python 3 and try again"
    exit 1
fi

echo "Installing dependencies..."
pip3 install -r requirements.txt

echo ""
echo "Setup complete!"
echo ""
echo "To find and configure your Samsung TV, run:"
echo "  python3 main.py"
echo ""
echo "Or if you know your TV's IP address:"
echo "  python3 main.py <TV_IP_ADDRESS>"
echo ""
