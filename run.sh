#!/bin/bash

# SprintSage - Start Backend and Frontend Servers
# This script starts both servers and keeps them running

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "🚀 Starting SprintSage Servers"
echo "==============================="
echo ""

# Check if ports are already in use
if lsof -ti:8000 > /dev/null 2>&1; then
    echo "⚠️  Port 8000 (Backend) is already in use"
    echo "   Run ./stop_servers.sh first to stop existing servers"
    exit 1
fi

if lsof -ti:3000 > /dev/null 2>&1; then
    echo "ℹ️  Port 3000 is in use, frontend will use 3001 or 3002"
fi

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down servers..."
    kill $BACKEND_PID 2>/dev/null || true
    kill $FRONTEND_PID 2>/dev/null || true
    wait $BACKEND_PID 2>/dev/null || true
    wait $FRONTEND_PID 2>/dev/null || true
    echo "✅ Servers stopped"
    exit 0
}

# Trap Ctrl+C and cleanup
trap cleanup SIGINT SIGTERM

# Start Backend
echo "📦 Starting Backend (FastAPI)..."
source venv/bin/activate
uvicorn TaskAssistant.main:app --reload --host 0.0.0.0 --port 8000 > /tmp/sprintsage_backend.log 2>&1 &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 2

# Check if backend started successfully
if ! kill -0 $BACKEND_PID 2>/dev/null; then
    echo "❌ Backend failed to start. Check /tmp/sprintsage_backend.log"
    exit 1
fi

echo "✅ Backend started (PID: $BACKEND_PID)"
echo "   API: http://localhost:8000"
echo "   Docs: http://localhost:8000/docs"
echo "   Logs: /tmp/sprintsage_backend.log"
echo ""

# Start Frontend
echo "🎨 Starting Frontend (Next.js)..."
cd frontend
npm run dev > /tmp/sprintsage_frontend.log 2>&1 &
FRONTEND_PID=$!

# Wait a moment for frontend to start
sleep 3

# Check if frontend started successfully
if ! kill -0 $FRONTEND_PID 2>/dev/null; then
    echo "❌ Frontend failed to start. Check /tmp/sprintsage_frontend.log"
    kill $BACKEND_PID 2>/dev/null || true
    exit 1
fi

# Determine which port frontend is using
sleep 2
if lsof -ti:3000 > /dev/null 2>&1; then
    FRONTEND_PORT="3000"
elif lsof -ti:3001 > /dev/null 2>&1; then
    FRONTEND_PORT="3001"
elif lsof -ti:3002 > /dev/null 2>&1; then
    FRONTEND_PORT="3002"
else
    FRONTEND_PORT="3000"
fi

echo "✅ Frontend started (PID: $FRONTEND_PID)"
echo "   URL: http://localhost:${FRONTEND_PORT}"
echo "   Logs: /tmp/sprintsage_frontend.log"
echo ""

echo "==============================="
echo "✅ Both servers are running!"
echo ""
echo "📊 Server Status:"
echo "   Backend:  http://localhost:8000"
echo "   Frontend: http://localhost:${FRONTEND_PORT}"
echo ""
echo "📝 Logs:"
echo "   Backend:  tail -f /tmp/sprintsage_backend.log"
echo "   Frontend: tail -f /tmp/sprintsage_frontend.log"
echo ""
echo "🛑 To stop: Press Ctrl+C or run ./stop_servers.sh"
echo ""
echo "==============================="
echo ""

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID

