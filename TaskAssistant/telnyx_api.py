# TaskAssistant/telnyx_api.py
"""
Telnyx API client for interacting with Telnyx services.
"""
import os
import httpx
from typing import Optional, Dict, List
import logging

logger = logging.getLogger(__name__)

TELNYX_BASE_URL = "https://api.telnyx.com/v2"


def get_telnyx_api_key() -> str:
    """Get Telnyx API key from environment variables."""
    api_key = os.getenv("TELNYX_API_KEY")
    if not api_key:
        raise ValueError("TELNYX_API_KEY not set in environment variables")
    return api_key


def get_telnyx_voice_app_id() -> str:
    """Get Telnyx Voice App ID from environment variables."""
    return os.getenv("TELNYX_VOICE_APP_ID", "")


def get_telnyx_headers() -> Dict[str, str]:
    """Get headers for Telnyx API requests."""
    api_key = get_telnyx_api_key()
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }


async def create_call(
    to: str,
    from_: str,
    webhook_url: Optional[str] = None,
    record: bool = True,
    transcription_enabled: bool = True
) -> Dict:
    """
    Create an outbound call using Telnyx API.
    
    Args:
        to: Phone number to call (E.164 format)
        from_: Your Telnyx phone number (E.164 format)
        webhook_url: Optional webhook URL override
        record: Whether to record the call
        transcription_enabled: Whether to enable transcription
    
    Returns:
        Call creation response from Telnyx
    """
    voice_app_id = get_telnyx_voice_app_id()
    if not voice_app_id:
        raise ValueError("TELNYX_VOICE_APP_ID not set")
    
    webhook = webhook_url or os.getenv("TELNYX_WEBHOOK_URL")
    
    payload = {
        "connection_id": get_telnyx_voice_app_id(),
        "to": to,
        "from": from_,
        "record": record,
        "transcription": {
            "enabled": transcription_enabled,
            "provider": "google",
            "language": "en"
        }
    }
    
    if webhook:
        payload["webhook_url"] = webhook
        payload["webhook_url_method"] = "POST"
    
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"{TELNYX_BASE_URL}/calls",
            headers=get_telnyx_headers(),
            json=payload
        )
        response.raise_for_status()
        return response.json()


async def get_call_status(call_control_id: str) -> Dict:
    """
    Get the status of a call.
    
    Args:
        call_control_id: The call control ID from Telnyx
    
    Returns:
        Call status information
    """
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.get(
            f"{TELNYX_BASE_URL}/calls/{call_control_id}",
            headers=get_telnyx_headers()
        )
        response.raise_for_status()
        return response.json()


async def answer_call(call_control_id: str) -> Dict:
    """
    Answer an incoming call using Telnyx Call Control API.
    
    Note: For inbound calls, Telnyx typically expects the answer command
    in the webhook response, not via API. This API endpoint may only work
    for outbound calls or calls in specific states.
    
    Args:
        call_control_id: The call control ID from Telnyx
    
    Returns:
        Call answer response
    """
    async with httpx.AsyncClient(timeout=30) as client:
        # Try without JSON body first (some APIs don't need it)
        try:
            response = await client.post(
                f"{TELNYX_BASE_URL}/calls/{call_control_id}/actions/answer",
                headers=get_telnyx_headers()
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 422:
                # 422 usually means the call can't be answered via API
                # This is expected for inbound calls - webhook response should handle it
                logger.warning(f"Answer API returned 422 - call may need to be answered via webhook response only")
                raise ValueError("Call cannot be answered via API (use webhook response instead)")
            raise


async def speak_text(call_control_id: str, text: str, voice: str = "female", language: str = "en-US") -> Dict:
    """
    Make the call speak text using Telnyx Call Control API.
    
    Args:
        call_control_id: The call control ID from Telnyx
        text: Text to speak
        voice: Voice to use (male/female)
        language: Language code
    
    Returns:
        Speak response
    """
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"{TELNYX_BASE_URL}/calls/{call_control_id}/actions/speak",
            headers=get_telnyx_headers(),
            json={
                "payload": text,
                "voice": voice,
                "language": language
            }
        )
        response.raise_for_status()
        return response.json()


async def hangup_call(call_control_id: str) -> Dict:
    """
    Hang up an active call.
    
    Args:
        call_control_id: The call control ID from Telnyx
    
    Returns:
        Hangup response
    """
    async with httpx.AsyncClient(timeout=30) as client:
        response = await client.post(
            f"{TELNYX_BASE_URL}/calls/{call_control_id}/actions/hangup",
            headers=get_telnyx_headers()
        )
        response.raise_for_status()
        return response.json()


async def get_transcription(call_control_id: str) -> Optional[Dict]:
    """
    Get transcription for a completed call.
    
    Args:
        call_control_id: The call control ID from Telnyx
    
    Returns:
        Transcription data if available
    """
    try:
        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.get(
                f"{TELNYX_BASE_URL}/calls/{call_control_id}/transcriptions",
                headers=get_telnyx_headers()
            )
            response.raise_for_status()
            data = response.json()
            # Return the most recent transcription if multiple exist
            transcriptions = data.get("data", [])
            if transcriptions:
                return transcriptions[0]
            return None
    except httpx.HTTPStatusError as e:
        if e.response.status_code == 404:
            logger.info(f"No transcription found for call {call_control_id}")
            return None
        raise

