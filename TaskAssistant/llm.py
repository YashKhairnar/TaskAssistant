# app/llm.py
import os
import json
from typing import List, Optional
import httpx

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")
USE_LLM = bool(GEMINI_API_KEY)

API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"

async def _gemini_json(system: str, user: str) -> str:
    """Call Gemini and ask for JSON output. Returns raw text (should be JSON)."""
    if not USE_LLM:
        raise RuntimeError("GEMINI_API_KEY not set")
    params = {"key": GEMINI_API_KEY}
    body = {
        "system_instruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {
            # Strongly nudge JSON-only output
            "response_mime_type": "application/json"
        }
    }
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(API_URL, params=params, json=body)
        r.raise_for_status()
        data = r.json()
        text = data["candidates"][0]["content"]["parts"][0]["text"]
        return text

async def llm_plan_subtasks(title: str, description: Optional[str] = None) -> List[dict]:
    if not USE_LLM:
        # heuristic fallback: 3 simple steps
        steps = [
            f"Clarify requirements for: {title}",
            f"Do the core work: {title}",
            f"Review & deliver: {title}"
        ]
        return [{"title": s, "estimate_mins": 30} for s in steps]

    sys = (
        "You split a task into 3-6 concrete subtasks, each 15-45 minutes. "
        "Return a JSON array; items like {\"title\": string, \"estimate_mins\": integer}."
    )
    user = f"Task: {title}. Description: {description or ''}."
    try:
        raw = await _gemini_json(sys, user)
        return json.loads(raw)
    except Exception:
        # Fallback if parsing fails
        return [
            {"title": f"Clarify requirements for: {title}", "estimate_mins": 20},
            {"title": f"Do the core work: {title}", "estimate_mins": 40},
            {"title": f"Review & deliver: {title}", "estimate_mins": 20}
        ]

async def llm_standup(yesterday: List[str], today: List[str], blockers: List[str]) -> dict:
    if not USE_LLM:
        return {"yesterday": yesterday[:5], "today": today[:5], "blockers": blockers[:3]}

    sys = (
        "Format a concise stand-up with clean bullet phrases (no verbose sentences). "
        "Return a JSON object with keys: yesterday[], today[], blockers[]."
    )
    user = json.dumps({"yesterday": yesterday, "today": today, "blockers": blockers})
    try:
        raw = await _gemini_json(sys, user)
        data = json.loads(raw)
        # shape guard
        return {
            "yesterday": list(map(str, data.get("yesterday", yesterday)))[:5],
            "today": list(map(str, data.get("today", today)))[:5],
            "blockers": list(map(str, data.get("blockers", blockers)))[:3]
        }
    except Exception:
        return {"yesterday": yesterday[:5], "today": today[:5], "blockers": blockers[:3]}
