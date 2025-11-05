#!/bin/bash

echo "🔍 Checking Webhook Setup"
echo "========================="
echo ""

# Check backend
echo "1. Backend Server:"
if lsof -ti:8000 > /dev/null 2>&1; then
    echo "   ✅ Backend is running on port 8000"
    BACKEND_RUNNING=true
else
    echo "   ❌ Backend is NOT running"
    echo "      Start it with: ./run.sh"
    BACKEND_RUNNING=false
fi

echo ""

# Check webhook endpoint
echo "2. Webhook Endpoint:"
if [ "$BACKEND_RUNNING" = true ]; then
    RESPONSE=$(curl -s http://localhost:8000/webhook/telnyx/test -X POST -H "Content-Type: application/json" -d '{"test": "data"}' 2>&1)
    if echo "$RESPONSE" | grep -q "success"; then
        echo "   ✅ Webhook endpoint is accessible locally"
    else
        echo "   ⚠️  Webhook endpoint returned: $RESPONSE"
    fi
else
    echo "   ⚠️  Cannot test (backend not running)"
fi

echo ""

# Check ngrok
echo "3. ngrok (for local webhook):"
if command -v ngrok > /dev/null 2>&1; then
    echo "   ✅ ngrok is installed"
    
    NGROK_PID=$(ps aux | grep ngrok | grep -v grep | awk '{print $2}')
    if [ -n "$NGROK_PID" ]; then
        echo "   ✅ ngrok is running (PID: $NGROK_PID)"
        
        # Try to get ngrok URL
        NGROK_URL=$(curl -s http://localhost:4040/api/tunnels 2>/dev/null | python3 -c "import sys, json; data = json.load(sys.stdin); print(data['tunnels'][0]['public_url'] if data.get('tunnels') else '')" 2>/dev/null)
        if [ -n "$NGROK_URL" ]; then
            echo "   ✅ ngrok URL: $NGROK_URL"
            echo "   → Webhook URL should be: ${NGROK_URL}/webhook/telnyx"
        else
            echo "   ⚠️  Could not get ngrok URL (check ngrok dashboard at http://localhost:4040)"
        fi
    else
        echo "   ❌ ngrok is NOT running"
        echo "      Start it with: ./setup_ngrok.sh"
        echo "      Or manually: ngrok http 8000"
    fi
else
    echo "   ❌ ngrok is NOT installed"
    echo "      Install with: brew install ngrok"
    echo "      Or download from: https://ngrok.com"
fi

echo ""

# Check Telnyx configuration
echo "4. Telnyx Configuration:"
if [ -f "TaskAssistant/.env" ]; then
    if grep -q "TELNYX_VOICE_APP_ID" TaskAssistant/.env; then
        VOICE_APP_ID=$(grep "TELNYX_VOICE_APP_ID" TaskAssistant/.env | cut -d'=' -f2)
        echo "   ✅ Voice App ID: $VOICE_APP_ID"
    else
        echo "   ❌ TELNYX_VOICE_APP_ID not found in .env"
    fi
    
    if grep -q "TELNYX_WEBHOOK_URL" TaskAssistant/.env; then
        WEBHOOK_URL=$(grep "TELNYX_WEBHOOK_URL" TaskAssistant/.env | cut -d'=' -f2)
        echo "   ℹ️  Webhook URL in .env: $WEBHOOK_URL"
        if [[ "$WEBHOOK_URL" == *"webhook.site"* ]]; then
            echo "   ⚠️  Using webhook.site (test service) - need to update to ngrok URL"
        fi
    fi
else
    echo "   ❌ .env file not found"
fi

echo ""
echo "========================="
echo "📋 Next Steps:"
echo ""

if [ "$BACKEND_RUNNING" = false ]; then
    echo "1. Start backend: ./run.sh"
    echo ""
fi

if [ -z "$NGROK_PID" ]; then
    echo "2. Start ngrok: ./setup_ngrok.sh"
    echo ""
fi

if [ -n "$NGROK_URL" ]; then
    echo "3. Update Telnyx Dashboard:"
    echo "   - Go to: https://portal.telnyx.com/"
    echo "   - Navigate to: Call Control → Connections"
    echo "   - Find your connection"
    echo "   - Set Inbound Webhook URL to: ${NGROK_URL}/webhook/telnyx"
    echo "   - Set Webhook Method to: POST"
    echo "   - Save"
    echo ""
fi

echo "4. Make a test call and check server logs:"
echo "   tail -f /tmp/sprintsage_backend.log"
echo ""

