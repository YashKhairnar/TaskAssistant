#!/bin/bash

# Setup script for ngrok and Telnyx webhook

echo "🚀 SprintSage Telnyx Setup"
echo "=========================="
echo ""

# Check if ngrok is installed
if ! command -v ngrok &> /dev/null; then
    echo "❌ ngrok is not installed"
    echo ""
    echo "Install it with:"
    echo "  brew install ngrok"
    echo ""
    echo "OR download from: https://ngrok.com/download"
    exit 1
fi

echo "✅ ngrok is installed"
echo ""

# Check if backend is running
if ! curl -s http://localhost:8000/tasks > /dev/null 2>&1; then
    echo "⚠️  Backend server doesn't seem to be running on port 8000"
    echo "   Start it with:"
    echo "   cd /Users/tejaschakkarwar/Documents/SprintSage"
    echo "   source venv/bin/activate"
    echo "   uvicorn TaskAssistant.main:app --reload --host 0.0.0.0 --port 8000"
    echo ""
    read -p "Continue anyway? (y/n) " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
else
    echo "✅ Backend server is running"
fi

echo ""
echo "Starting ngrok..."
echo ""
echo "📋 Next steps:"
echo "1. Copy the HTTPS URL shown below (e.g., https://abc123.ngrok.io)"
echo "2. Go to Telnyx Dashboard → Telephony Applications"
echo "3. Find your voice application (or create one)"
echo "4. Set Inbound Webhook URL to: https://your-ngrok-url.ngrok.io/webhook/telnyx"
echo "5. Set Webhook Method to: POST"
echo "6. Save"
echo ""
echo "Press Ctrl+C to stop ngrok"
echo ""
echo "Starting ngrok tunnel..."
echo ""

# Start ngrok
ngrok http 8000

