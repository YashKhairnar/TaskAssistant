# TaskAssistant/telnyx_webhook.py
import os
import json
import logging
from typing import List, Optional, Dict
from sqlalchemy.orm import Session
from .models import CallTranscript, Task
from .llm import _gemini_json, USE_LLM

logger = logging.getLogger(__name__)


async def extract_tasks_from_transcript(transcript: str) -> List[Dict]:
    """
    Extract tasks from a call transcript using LLM.
    Returns a list of task dictionaries with title, description, priority, due_date.
    """
    if not USE_LLM:
        # Fallback: simple heuristic extraction
        # Look for common task patterns
        tasks = []
        lines = transcript.split('\n')
        for line in lines:
            line = line.strip()
            if any(keyword in line.lower() for keyword in ['need to', 'todo', 'task', 'should', 'must']):
                if len(line) > 10:
                    tasks.append({
                        "title": line[:100],  # Truncate long lines
                        "description": line,
                        "priority": 3,
                        "status": "todo"
                    })
        return tasks[:5]  # Limit to 5 tasks

    system_prompt = (
        "You are a task extraction assistant. Extract actionable tasks from a phone call transcript. "
        "Return a JSON array of tasks. Each task should have: "
        '{"title": string (concise task title), '
        '"description": string (full context from transcript), '
        '"priority": integer (1=urgent, 2=high, 3=medium, 4=low), '
        '"due_date": string (YYYY-MM-DD format if mentioned, or null), '
        '"status": "todo"}'
        "\nExtract only real, actionable tasks. Ignore greetings, small talk, and non-actionable statements."
    )

    try:
        raw = await _gemini_json(system_prompt, transcript)
        data = json.loads(raw)
        
        # Ensure it's a list
        if isinstance(data, dict) and "tasks" in data:
            tasks = data["tasks"]
        elif isinstance(data, list):
            tasks = data
        else:
            tasks = []
        
        # Validate and clean tasks
        cleaned_tasks = []
        for task in tasks:
            if isinstance(task, dict) and "title" in task:
                cleaned_tasks.append({
                    "title": str(task.get("title", "Untitled Task"))[:200],
                    "description": str(task.get("description", ""))[:1000],
                    "priority": int(task.get("priority", 3)),
                    "due_date": task.get("due_date") if task.get("due_date") else None,
                    "status": "todo"
                })
        
        return cleaned_tasks
    except Exception as e:
        logger.error(f"Error extracting tasks from transcript: {e}")
        # Fallback to simple extraction
        return [{
            "title": "Task from call transcript",
            "description": transcript[:500],
            "priority": 3,
            "status": "todo"
        }]


async def process_call_transcript(db: Session, transcript_id: int) -> List[Task]:
    """
    Process a call transcript: extract tasks and create them in the database.
    Returns the list of created tasks.
    """
    call_record = db.query(CallTranscript).filter(CallTranscript.id == transcript_id).first()
    if not call_record:
        raise ValueError("Call transcript not found")
    
    if call_record.processed != "pending":
        # Already processed
        return []
    
    try:
        # Extract tasks from transcript
        tasks_data = await extract_tasks_from_transcript(call_record.transcript)
        
        created_tasks = []
        for task_data in tasks_data:
            task = Task(
                title=task_data["title"],
                description=task_data.get("description"),
                priority=task_data.get("priority", 3),
                status=task_data.get("status", "todo"),
                due_date=task_data.get("due_date")
            )
            db.add(task)
            created_tasks.append(task)
        
        # Mark transcript as processed
        call_record.processed = "processed"
        db.commit()
        
        # Refresh all tasks
        for task in created_tasks:
            db.refresh(task)
        
        return created_tasks
    except Exception as e:
        logger.error(f"Error processing transcript {transcript_id}: {e}")
        call_record.processed = "failed"
        db.commit()
        raise

