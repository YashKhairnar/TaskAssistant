#!/bin/bash

echo "🛑 Stopping SprintSage Servers"
echo "=============================="
echo ""

# Stop Backend (port 8000)
echo "Stopping Backend (port 8000)..."
BACKEND_PIDS=$(lsof -ti:8000 2>/dev/null)
if [ -n "$BACKEND_PIDS" ]; then
    echo "$BACKEND_PIDS" | xargs kill -9 2>/dev/null
    echo "✅ Backend stopped"
else
    echo "ℹ️  No backend process found on port 8000"
fi

echo ""

# Stop Frontend (ports 3000, 3001, 3002)
echo "Stopping Frontend (ports 3000, 3001, 3002)..."
for port in 3000 3001 3002; do
    FRONTEND_PIDS=$(lsof -ti:$port 2>/dev/null)
    if [ -n "$FRONTEND_PIDS" ]; then
        echo "$FRONTEND_PIDS" | xargs kill -9 2>/dev/null
        echo "✅ Stopped processes on port $port"
    fi
done

echo ""
echo "Verifying..."
sleep 1

# Verify all stopped
REMAINING=$(lsof -ti:8000,3000,3001,3002 2>/dev/null)
if [ -z "$REMAINING" ]; then
    echo "✅ All servers stopped successfully"
else
    echo "⚠️  Some processes may still be running:"
    echo "$REMAINING"
fi

