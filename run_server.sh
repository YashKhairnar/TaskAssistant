#!/bin/bash
# Activate virtual environment and run the FastAPI server
cd "$(dirname "$0")"
source venv/bin/activate
uvicorn TaskAssistant.main:app --reload --host 0.0.0.0 --port 8000

