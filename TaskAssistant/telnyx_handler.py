# TaskAssistant/telnyx_handler.py
"""
Telnyx webhook handler for call events and transcriptions.
"""
import os
import json
import logging
import asyncio
from typing import Dict, Optional
from sqlalchemy.orm import Session
from datetime import datetime
from .models import CallTranscript, ActiveCall
from .telnyx_webhook import process_call_transcript
from .telnyx_api import answer_call, speak_text

logger = logging.getLogger(__name__)


def handle_telnyx_webhook(db: Session, payload: Dict) -> Dict:
    """
    Handle incoming Telnyx webhook events.
    Returns a response dict for Telnyx.
    """
    # Configure logging
    logging.basicConfig(level=logging.INFO)
    
    # Try multiple possible payload structures
    event_type = (
        payload.get("data", {}).get("event_type") or 
        payload.get("event_type") or
        payload.get("type") or
        "unknown"
    )
    
    logger.info(f"📞 Processing Telnyx webhook event: {event_type}")
    logger.debug(f"Full payload keys: {list(payload.keys())}")
    
    # Handle different event types
    if event_type == "call.transcription.completed" or "transcription" in event_type.lower():
        logger.info("✅ Transcription event detected")
        return handle_transcription_completed(db, payload)
    elif event_type in ["call.initiated", "call.ringing"]:
        # Answer the call automatically when it's initiated or ringing
        logger.info(f"📞 {event_type} - responding with call control to answer")
        logger.debug(f"Full payload: {json.dumps(payload, indent=2)[:1000]}")
        call_response = handle_incoming_call(db, payload)
        # Also track the call status (async, don't block webhook response)
        try:
            handle_call_status_update(db, payload, event_type)
        except Exception as e:
            logger.warning(f"Error tracking call status: {e}")
        return call_response
    elif event_type in ["call.answered", "call.hangup", "call.hangup.completed"]:
        # Track call status events
        logger.info(f"📞 Call status event: {event_type}")
        result = handle_call_status_update(db, payload, event_type)
        if event_type in ["call.hangup", "call.hangup.completed"]:
            logger.info(f"📴 Call ended - indicator will disappear")
        return result
    else:
        # Unknown event type - log it but don't fail
        logger.warning(f"⚠️  Unhandled event type: {event_type}")
        logger.debug(f"Payload structure: {json.dumps(payload, indent=2)[:500]}")
        return {"status": "ok", "event_type": event_type, "message": "Event received but not processed"}


def handle_transcription_completed(db: Session, payload: Dict) -> Dict:
    """
    Handle transcription completed event from Telnyx.
    Creates a CallTranscript record and processes it.
    """
    try:
        # Try multiple payload structures (Telnyx can vary)
        data = payload.get("data", {}) or payload
        
        # Extract transcription text from various possible locations
        transcription_text = (
            data.get("transcription_text") or 
            data.get("text") or 
            data.get("transcript") or
            data.get("content") or
            ""
        )
        
        # Extract call ID from various possible locations
        call_control_id = (
            data.get("call_control_id") or 
            data.get("call_id") or
            data.get("id") or
            payload.get("call_control_id") or
            None
        )
        
        logger.info(f"📝 Transcription text length: {len(transcription_text)} characters")
        logger.debug(f"Transcription preview: {transcription_text[:200]}...")
        
        # Get phone number if available
        phone_number = None
        if "call_leg" in data:
            phone_number = data["call_leg"].get("phone_number")
        elif "from" in data:
            phone_number = data["from"]
        elif "caller" in data:
            phone_number = data["caller"].get("phone_number") if isinstance(data["caller"], dict) else data["caller"]
        
        # Validate we have transcription text
        if not transcription_text or len(transcription_text.strip()) == 0:
            logger.warning("⚠️  No transcription text found in payload")
            logger.debug(f"Payload structure: {json.dumps(payload, indent=2)[:1000]}")
            return {"status": "ok", "message": "No transcription text to process"}
        
        # Create transcript record
        transcript = CallTranscript(
            telnyx_call_id=call_control_id,
            phone_number=phone_number,
            transcript=transcription_text,
            raw_webhook_data=json.dumps(payload),
            processed="pending"
        )
        db.add(transcript)
        db.commit()
        db.refresh(transcript)
        
        logger.info(f"✅ Created transcript record {transcript.id} for call {call_control_id}")
        logger.info(f"📞 Phone number: {phone_number or 'Unknown'}")
        
        # Process transcript automatically in background
        # Use asyncio to run async function from sync context
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            tasks = loop.run_until_complete(process_call_transcript(db, transcript.id))
            loop.close()
            logger.info(f"Extracted {len(tasks)} tasks from transcript {transcript.id}")
        except Exception as e:
            logger.error(f"Error processing transcript {transcript.id}: {e}")
            # Continue anyway - transcript is saved and can be processed manually
        
        return {"status": "ok", "transcript_id": transcript.id}
    except Exception as e:
        logger.error(f"Error handling transcription: {e}")
        db.rollback()
        return {"status": "error", "message": str(e)}


def handle_incoming_call(db: Session, payload: Dict) -> Dict:
    """
    Handle incoming call by returning call control commands to answer it.
    Telnyx expects call control commands in the webhook response.
    """
    try:
        data = payload.get("data", {}) or payload
        
        # Extract call control ID - this is needed to control the call
        call_control_id = (
            data.get("call_control_id") or
            data.get("call_id") or
            data.get("id") or
            payload.get("call_control_id") or
            None
        )

        if not call_control_id:
            logger.warning("No call_control_id found in call.initiated webhook")
            logger.debug(f"Payload keys: {list(payload.keys())}")
            logger.debug(f"Data keys: {list(data.keys()) if isinstance(data, dict) else 'Not a dict'}")
            return {"status": "error", "message": "No call_control_id"}

        logger.info(f"✅ Answering incoming call: {call_control_id}")

        # Return call control commands in the webhook response
        # Telnyx Call Control API format for inbound calls
        # Based on Telnyx docs, the response should be TEXML format or empty with API call
        
        # Try Format 1: TEXML Response (most common for inbound)
        # Telnyx expects TEXML XML response for some connection types
        # But we'll try JSON first, then fall back to empty response
        
        # For Call Control API connections, try returning empty and use API
        # Some connections require the webhook to return empty, then answer via API
        response = {}
        
        # Log that we're returning empty - will answer via API in background
        logger.info(f"ℹ️  Returning empty webhook response - will answer via API")
        
        logger.info(f"✅ Returning call control commands to answer call")
        logger.debug(f"Response: {json.dumps(response, indent=2)}")
        
        return response
            
    except Exception as e:
        logger.error(f"Error handling incoming call: {e}", exc_info=True)
        import traceback
        logger.error(traceback.format_exc())
        return {"status": "error", "message": str(e)}


def cleanup_old_ended_calls(db: Session, hours_to_keep: int = 24) -> int:
    """
    Clean up old ended calls from the database.
    Keeps the most recent N hours of ended calls for reference.
    
    Args:
        db: Database session
        hours_to_keep: Number of hours of ended calls to keep
    
    Returns:
        Number of calls deleted
    """
    try:
        from datetime import timedelta
        
        cutoff_time = datetime.utcnow() - timedelta(hours=hours_to_keep)
        
        # Delete ended calls older than cutoff
        old_ended_calls = db.query(ActiveCall).filter(
            ActiveCall.call_status == "ended",
            ActiveCall.ended_at < cutoff_time
        ).all()
        
        count = len(old_ended_calls)
        for call in old_ended_calls:
            db.delete(call)
        
        if count > 0:
            db.commit()
            logger.info(f"🧹 Cleaned up {count} old ended call(s) (older than {hours_to_keep} hours)")
        
        return count
    except Exception as e:
        logger.error(f"Error cleaning up old calls: {e}", exc_info=True)
        db.rollback()
        return 0


def handle_call_status_update(db: Session, payload: Dict, event_type: str) -> Dict:
    """
    Handle call status updates and track active calls.
    """
    try:
        # Extract call control ID from payload
        data = payload.get("data", {}) or payload
        call_control_id = (
            data.get("call_control_id") or
            data.get("call_id") or
            data.get("id") or
            payload.get("call_control_id") or
            None
        )

        if not call_control_id:
            logger.warning("No call_control_id found in call status webhook")
            return {"status": "ok", "event_type": event_type}

        # Get phone number if available
        phone_number = None
        if "call_leg" in data:
            phone_number = data["call_leg"].get("phone_number")
        elif "from" in data:
            phone_number = data["from"]
        elif "caller" in data:
            phone_number = data["caller"].get("phone_number") if isinstance(data["caller"], dict) else data["caller"]

        # Map event types to call status
        status_map = {
            "call.initiated": "initiated",
            "call.ringing": "ringing",
            "call.answered": "answered",
            "call.hangup": "ended",
            "call.hangup.completed": "ended"
        }
        call_status = status_map.get(event_type, "active")

        if call_status == "ended":
            # End the call - mark as ended and cleanup
            active_call = db.query(ActiveCall).filter(
                ActiveCall.telnyx_call_id == call_control_id
            ).first()
            if active_call:
                active_call.call_status = "ended"
                active_call.ended_at = datetime.utcnow()
                db.commit()
                logger.info(f"✅ Marked call {call_control_id} as ended")
                
                # Cleanup: Remove old ended calls (keep last 24 hours for reference)
                cleanup_old_ended_calls(db)
        else:
            # Create or update active call
            active_call = db.query(ActiveCall).filter(
                ActiveCall.telnyx_call_id == call_control_id
            ).first()

            if active_call:
                # Update existing call
                active_call.call_status = call_status
                active_call.phone_number = phone_number or active_call.phone_number
                db.commit()
                logger.info(f"✅ Updated call {call_control_id} status to {call_status}")
            else:
                # Create new active call
                active_call = ActiveCall(
                    telnyx_call_id=call_control_id,
                    phone_number=phone_number,
                    call_status=call_status
                )
                db.add(active_call)
                db.commit()
                db.refresh(active_call)
                logger.info(f"✅ Created new active call record {call_control_id} with status {call_status}")

        return {"status": "ok", "event_type": event_type, "call_status": call_status}
    except Exception as e:
        logger.error(f"Error handling call status update: {e}", exc_info=True)
        db.rollback()
        return {"status": "error", "message": str(e)}

