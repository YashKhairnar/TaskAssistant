# TaskAssistant/telnyx_debug.py
"""
Debugging utilities for Telnyx configuration
"""
import os
import httpx
from typing import Dict, Optional

TELNYX_BASE_URL = "https://api.telnyx.com/v2"


def get_telnyx_api_key() -> str:
    """Get Telnyx API key from environment."""
    return os.getenv("TELNYX_API_KEY", "")


def get_telnyx_voice_app_id() -> str:
    """Get Telnyx Voice App ID from environment."""
    return os.getenv("TELNYX_VOICE_APP_ID", "")


def get_telnyx_headers() -> Dict[str, str]:
    """Get headers for Telnyx API requests."""
    api_key = get_telnyx_api_key()
    if not api_key:
        raise ValueError("TELNYX_API_KEY not set in environment variables")
    return {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }


async def get_voice_app_info() -> Dict:
    """
    Get information about the configured voice application.
    """
    voice_app_id = get_telnyx_voice_app_id()
    if not voice_app_id:
        return {"error": "TELNYX_VOICE_APP_ID not set"}
    
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.get(
                f"{TELNYX_BASE_URL}/telephony_applications/{voice_app_id}",
                headers=get_telnyx_headers()
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}


async def list_voice_apps() -> Dict:
    """
    List all voice applications in the Telnyx account.
    """
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.get(
                f"{TELNYX_BASE_URL}/telephony_applications",
                headers=get_telnyx_headers()
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}


async def get_phone_number_info(phone_number: str) -> Dict:
    """
    Get information about a phone number and its configuration.
    """
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.get(
                f"{TELNYX_BASE_URL}/phone_numbers",
                headers=get_telnyx_headers(),
                params={"filter[phone_number]": phone_number}
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}


async def list_phone_numbers() -> Dict:
    """
    List all phone numbers in the Telnyx account.
    """
    async with httpx.AsyncClient(timeout=30) as client:
        try:
            response = await client.get(
                f"{TELNYX_BASE_URL}/phone_numbers",
                headers=get_telnyx_headers()
            )
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP {e.response.status_code}: {e.response.text}"}

