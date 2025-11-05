# 🚀 Running SprintSage

## Quick Start

### Start Both Servers (Recommended)
```bash
./run.sh
```

This will:
- ✅ Start Backend on port 8000
- ✅ Start Frontend on port 3000 (or 3001/3002 if busy)
- ✅ Show you the URLs and log locations
- ✅ Keep both servers running until you press Ctrl+C

### Stop All Servers
```bash
./stop_servers.sh
```

## Manual Start (Alternative)

### Start Backend Only
```bash
source venv/bin/activate
uvicorn TaskAssistant.main:app --reload --host 0.0.0.0 --port 8000
```

### Start Frontend Only
```bash
cd frontend
npm run dev
```

## URLs

Once running:
- **Frontend**: http://localhost:3000 (or 3001/3002)
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Logs

When using `run.sh`, logs are saved to:
- **Backend**: `/tmp/sprintsage_backend.log`
- **Frontend**: `/tmp/sprintsage_frontend.log`

View logs:
```bash
# Backend logs
tail -f /tmp/sprintsage_backend.log

# Frontend logs
tail -f /tmp/sprintsage_frontend.log
```

## Troubleshooting

### Port Already in Use
```bash
# Stop existing servers
./stop_servers.sh

# Or manually kill processes
lsof -ti:8000,3000,3001,3002 | xargs kill -9
```

### Check What's Running
```bash
# Check backend
lsof -ti:8000

# Check frontend
lsof -ti:3000,3001,3002
```

### Verify Servers Are Running
```bash
# Test backend
curl http://localhost:8000/tasks

# Test frontend
curl http://localhost:3000
```

