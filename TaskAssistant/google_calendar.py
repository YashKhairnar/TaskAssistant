# TaskAssistant/google_calendar.py
from __future__ import annotations

import os
from typing import Optional
import httpx

DEFAULT_CAL_ID = os.getenv("GOOGLE_CALENDAR_ID", "primary")


async def freebusy(
    access_token: str,
    time_min_iso: str,
    time_max_iso: str,
    calendar_id: Optional[str] = None,
):
    """Call Google FreeBusy endpoint for the given window."""
    cal_id = calendar_id or DEFAULT_CAL_ID
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    body = {
        "timeMin": time_min_iso,
        "timeMax": time_max_iso,
        "items": [{"id": cal_id}],
    }
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(
            "https://www.googleapis.com/calendar/v3/freeBusy",
            headers=headers,
            json=body,
        )
        r.raise_for_status()
        data = r.json()
        return data["calendars"][cal_id]["busy"]


async def create_event(
    access_token: str,
    calendar_id: str,
    summary: str,
    start_iso: str,
    end_iso: str,
    description: str = "",
):
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json",
    }
    body = {
        "summary": summary,
        "description": description,
        "start": {"dateTime": start_iso},
        "end": {"dateTime": end_iso},
    }
    async with httpx.AsyncClient(timeout=30) as client:
        r = await client.post(
            f"https://www.googleapis.com/calendar/v3/calendars/{calendar_id}/events",
            headers=headers,
            json=body,
        )
        r.raise_for_status()
        return r.json()
