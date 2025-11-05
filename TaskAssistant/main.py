from fastapi import FastAPI, Depends, Header, HTTPException, Request, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from typing import Optional, List
from .db import Base, engine, get_db
from . import models
from .schemas import TaskCreate, TaskOut, SubtaskOut, ScheduleReq, ScheduleOut, StandupOut
from .agents import plan_task
from .scheduler import schedule_high_priority
from .standup import build_standup
from .google_calendar import freebusy
from .telnyx_handler import handle_telnyx_webhook
from .telnyx_api import create_call, get_call_status, hangup_call, get_transcription
from .telnyx_debug import get_voice_app_info, list_voice_apps, get_phone_number_info, list_phone_numbers
import os
import json
from datetime import datetime
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from TaskAssistant/.env
env_path = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=env_path)
# Also try loading from root directory
load_dotenv()


# init tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="SprintSage Backend", version="0.1.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Next.js default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Helper: seed tasks ---
@app.post("/tasks", response_model=TaskOut)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    t = models.Task(**task.model_dump())
    db.add(t)
    db.commit()
    db.refresh(t)
    return t

@app.get("/tasks", response_model=List[TaskOut])
def list_tasks(db: Session = Depends(get_db)):
    return db.query(models.Task).order_by(models.Task.created_at.desc()).all()

@app.get("/tasks/{task_id}/subtasks", response_model=List[SubtaskOut])
def list_subtasks(task_id: int, db: Session = Depends(get_db)):
    return db.query(models.Subtask).filter(models.Subtask.task_id == task_id).all()

# --- Auto-Planning Agent ---
@app.post("/plan/{task_id}", response_model=List[SubtaskOut])
async def plan(task_id: int, db: Session = Depends(get_db)):
    try:
        subs = await plan_task(db, task_id)
        return subs
    except ValueError:
        raise HTTPException(status_code=404, detail="Task not found")

# --- Smart Scheduling with Google Calendar ---
@app.post("/schedule", response_model=List[ScheduleOut])
async def schedule(req: ScheduleReq, db: Session = Depends(get_db), x_google_access_token: Optional[str] = Header(default=None)):
    if not x_google_access_token:
        raise HTTPException(status_code=400, detail="Missing X-Google-Access-Token header")
    items = await schedule_high_priority(
        db=db,
        access_token=x_google_access_token,
        horizon_minutes=req.horizon_minutes,
        calendar_id=req.calendar_id,
        tzname=os.getenv("TZ", "America/Los_Angeles")
    )
    return items

# --- Stand-Up ---
@app.get("/standup", response_model=StandupOut)
async def standup(db: Session = Depends(get_db)):
    return await build_standup(db, tzname=os.getenv("TZ", "America/Los_Angeles"))

# --- Tools (mock) ---
@app.post("/tool/github")
def tool_github(payload: dict):
    return {"status": "logged", "payload": payload}

@app.post("/tool/email")
def tool_email(payload: dict):
    return {"status": "logged", "payload": payload}

# --- Google freebusy debug ---
@app.get("/google/freebusy")
async def fb(horizon_minutes: int = 180, calendar_id: str = "primary", x_google_access_token: Optional[str] = Header(default=None)):
    from datetime import datetime, timedelta
    from dateutil import tz
    if not x_google_access_token:
        raise HTTPException(status_code=400, detail="Missing X-Google-Access-Token header")
    now = datetime.now(tz.gettz(os.getenv("TZ", "America/Los_Angeles")))
    end = now + timedelta(minutes=horizon_minutes)
    return {
        "busy": await freebusy(x_google_access_token, now.isoformat(), end.isoformat(), calendar_id)
    }

# --- Telnyx Webhook Handler ---
@app.post("/webhook/telnyx")
async def telnyx_webhook(request: Request, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """
    Handle Telnyx webhook events (call transcriptions, call status, etc.)
    """
    import logging
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)
    
    try:
        # Get the raw JSON payload
        payload = await request.json()
        
        # Log incoming webhook for debugging
        event_type = payload.get("data", {}).get("event_type") or payload.get("event_type")
        logger.info(f"📞 Received Telnyx webhook: {event_type}")
        logger.debug(f"Webhook payload: {json.dumps(payload, indent=2)}")
        
        # Handle the webhook
        result = handle_telnyx_webhook(db, payload)
        
        # If this is a call.initiated event, try to answer via API in background
        # Some Telnyx connections need empty webhook response, then API answer
        event_type = payload.get("data", {}).get("event_type") or payload.get("event_type")
        if event_type == "call.initiated":
            data = payload.get("data", {}) or payload
            call_control_id = (
                data.get("call_control_id") or
                data.get("call_id") or
                data.get("id") or
                payload.get("call_control_id") or
                None
            )
            
            if call_control_id and os.getenv("TELNYX_API_KEY"):
                from dotenv import load_dotenv
                from pathlib import Path
                import asyncio
                
                async def answer_via_api_after_webhook():
                    try:
                        # Reload env vars
                        env_path = Path(__file__).parent / ".env"
                        load_dotenv(dotenv_path=env_path)
                        load_dotenv()
                        
                        # Re-import telnyx_api with fresh env vars
                        import importlib
                        from . import telnyx_api
                        importlib.reload(telnyx_api)
                        
                        # Wait a moment for webhook response to be sent
                        await asyncio.sleep(0.3)
                        
                        # Try to answer via API
                        try:
                            await telnyx_api.answer_call(call_control_id)
                            logger.info(f"✅ Call answered via API: {call_control_id}")
                            
                            # Wait before speaking
                            await asyncio.sleep(0.5)
                            await telnyx_api.speak_text(
                                call_control_id,
                                "Hello! I'm your SprintSage assistant. Please tell me about the tasks you'd like to add. I'm listening...",
                                voice="female",
                                language="en-US"
                            )
                            logger.info(f"✅ Greeting sent via API")
                        except Exception as api_err:
                            logger.warning(f"API answer failed (may need Studio): {api_err}")
                            logger.info(f"ℹ️  Consider using Telnyx Studio instead - see FIX_CALL_ANSWER.md")
                    except Exception as e:
                        logger.warning(f"Background answer task failed: {e}")
                
                background_tasks.add_task(answer_via_api_after_webhook)
        
        logger.info(f"✅ Webhook processed successfully: {result}")
        
        # Return Telnyx-compatible response
        return JSONResponse(content=result, status_code=200)
    except Exception as e:
        # Log error but return 200 to Telnyx (they'll retry if needed)
        logger.error(f"❌ Error handling Telnyx webhook: {e}", exc_info=True)
        return JSONResponse(content={"status": "error", "message": str(e)}, status_code=200)

# --- Manual transcript processing ---
@app.post("/telnyx/transcripts/{transcript_id}/process")
async def process_transcript(transcript_id: int, db: Session = Depends(get_db)):
    """
    Manually trigger processing of a call transcript to extract tasks.
    """
    from .telnyx_webhook import process_call_transcript
    try:
        tasks = await process_call_transcript(db, transcript_id)
        return {
            "status": "success",
            "tasks_created": len(tasks),
            "tasks": [{"id": t.id, "title": t.title} for t in tasks]
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing transcript: {str(e)}")

# --- List call transcripts ---
@app.get("/telnyx/transcripts")
def list_transcripts(db: Session = Depends(get_db), limit: int = 20):
    """
    List recent call transcripts.
    """
    transcripts = db.query(models.CallTranscript).order_by(
        models.CallTranscript.created_at.desc()
    ).limit(limit).all()
    
    return [
        {
            "id": t.id,
            "telnyx_call_id": t.telnyx_call_id,
            "phone_number": t.phone_number,
            "transcript_preview": t.transcript[:200] + "..." if len(t.transcript) > 200 else t.transcript,
            "transcript_length": len(t.transcript),
            "processed": t.processed,
            "created_at": t.created_at.isoformat() if t.created_at else None
        }
        for t in transcripts
    ]

# --- Get full transcript details ---
@app.get("/telnyx/transcripts/{transcript_id}")
def get_transcript(transcript_id: int, db: Session = Depends(get_db)):
    """
    Get full details of a specific transcript including full text.
    """
    transcript = db.query(models.CallTranscript).filter(
        models.CallTranscript.id == transcript_id
    ).first()
    
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")
    
    return {
        "id": transcript.id,
        "telnyx_call_id": transcript.telnyx_call_id,
        "phone_number": transcript.phone_number,
        "transcript": transcript.transcript,
        "processed": transcript.processed,
        "created_at": transcript.created_at.isoformat() if transcript.created_at else None,
        "raw_webhook_data": json.loads(transcript.raw_webhook_data) if transcript.raw_webhook_data else None
    }

# --- Test webhook endpoint ---
@app.post("/webhook/telnyx/test")
async def test_telnyx_webhook(request: Request):
    """
    Test endpoint to verify webhook is accessible.
    Returns the received payload for debugging.
    """
    try:
        payload = await request.json()
        return {
            "status": "success",
            "message": "Webhook endpoint is accessible",
            "received_payload": payload,
            "event_type": payload.get("data", {}).get("event_type") or payload.get("event_type")
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }

# --- Telnyx API Endpoints ---
@app.post("/telnyx/calls/create")
async def create_telnyx_call(
    to: str,
    from_: str = None,
    webhook_url: Optional[str] = None
):
    """
    Create an outbound call using Telnyx API.
    
    Note: You need to provide your Telnyx phone number in 'from_' parameter.
    """
    try:
        if not from_:
            raise HTTPException(
                status_code=400,
                detail="'from_' parameter (your Telnyx phone number) is required"
            )
        
        result = await create_call(
            to=to,
            from_=from_,
            webhook_url=webhook_url
        )
        return {
            "status": "success",
            "call_control_id": result.get("data", {}).get("call_control_id"),
            "call_session_id": result.get("data", {}).get("call_session_id"),
            "message": "Call initiated successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating call: {str(e)}")


@app.get("/telnyx/calls/{call_control_id}/status")
async def get_telnyx_call_status(call_control_id: str):
    """
    Get the status of a Telnyx call.
    """
    try:
        result = await get_call_status(call_control_id)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting call status: {str(e)}")


@app.post("/telnyx/calls/{call_control_id}/hangup")
async def hangup_telnyx_call(call_control_id: str):
    """
    Hang up an active Telnyx call.
    """
    try:
        result = await hangup_call(call_control_id)
        return {
            "status": "success",
            "message": "Call hung up successfully"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error hanging up call: {str(e)}")


@app.get("/telnyx/calls/{call_control_id}/transcription")
async def get_telnyx_transcription(call_control_id: str):
    """
    Get transcription for a completed call.
    """
    try:
        transcription = await get_transcription(call_control_id)
        if transcription:
            return transcription
        else:
            raise HTTPException(status_code=404, detail="Transcription not found for this call")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting transcription: {str(e)}")

# --- Telnyx Debug/Configuration Endpoints ---
@app.get("/telnyx/debug/voice-app")
async def debug_voice_app():
    """
    Debug: Get information about the configured voice application.
    """
    try:
        info = await get_voice_app_info()
        return info
    except Exception as e:
        return {"error": str(e)}


@app.get("/telnyx/debug/voice-apps")
async def debug_list_voice_apps():
    """
    Debug: List all voice applications in the account.
    """
    try:
        apps = await list_voice_apps()
        return apps
    except Exception as e:
        return {"error": str(e)}


@app.get("/telnyx/debug/phone-numbers")
async def debug_list_phone_numbers():
    """
    Debug: List all phone numbers in the account.
    """
    try:
        numbers = await list_phone_numbers()
        return numbers
    except Exception as e:
        return {"error": str(e)}


@app.get("/telnyx/debug/config")
async def debug_telnyx_config():
    """
    Debug: Show current Telnyx configuration.
    """
    return {
        "api_key_set": bool(os.getenv("TELNYX_API_KEY")),
        "api_key_prefix": os.getenv("TELNYX_API_KEY", "")[:20] + "..." if os.getenv("TELNYX_API_KEY") else None,
        "voice_app_id": os.getenv("TELNYX_VOICE_APP_ID"),
        "webhook_url": os.getenv("TELNYX_WEBHOOK_URL"),
        "voice_app_info": await get_voice_app_info() if os.getenv("TELNYX_VOICE_APP_ID") else {"error": "Voice app ID not set"}
    }

# --- Active Call Status ---
@app.get("/telnyx/calls/active")
def get_active_calls(db: Session = Depends(get_db)):
    """
    Get currently active calls.
    """
    active_calls = db.query(models.ActiveCall).filter(
        models.ActiveCall.call_status.in_(["initiated", "ringing", "answered", "active"])
    ).all()

    return [
        {
            "id": call.id,
            "telnyx_call_id": call.telnyx_call_id,
            "phone_number": call.phone_number,
            "status": call.call_status,
            "started_at": call.started_at.isoformat() if call.started_at else None,
            "duration_seconds": int((datetime.utcnow() - call.started_at).total_seconds()) if call.started_at else 0
        }
        for call in active_calls
    ]


@app.get("/telnyx/calls/status")
def get_call_status_endpoint(db: Session = Depends(get_db)):
    """
    Get overall call status - whether there's an active call.
    Also cleans up stale calls (older than 1 hour) and old ended calls.
    """
    from datetime import datetime, timedelta
    from .telnyx_handler import cleanup_old_ended_calls
    
    # Clean up stale calls (older than 1 hour without ending)
    one_hour_ago = datetime.utcnow() - timedelta(hours=1)
    stale_calls = db.query(models.ActiveCall).filter(
        models.ActiveCall.call_status.in_(["initiated", "ringing", "answered", "active"]),
        models.ActiveCall.started_at < one_hour_ago
    ).all()
    
    for call in stale_calls:
        call.call_status = "ended"
        call.ended_at = datetime.utcnow()
    
    if stale_calls:
        db.commit()
        # After marking stale calls as ended, cleanup old ended calls
        cleanup_old_ended_calls(db)
    
    # Also cleanup old ended calls periodically (every time status is checked)
    cleanup_old_ended_calls(db, hours_to_keep=24)
    
    # Get truly active calls
    active_calls = db.query(models.ActiveCall).filter(
        models.ActiveCall.call_status.in_(["initiated", "ringing", "answered", "active"])
    ).count()

    return {
        "is_active": active_calls > 0,
        "active_call_count": active_calls,
        "status": "active" if active_calls > 0 else "idle"
    }
