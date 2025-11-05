# TaskAssistant/schemas.py
from pydantic import BaseModel, ConfigDict
from typing import Optional, List

class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    priority: Optional[int] = 3
    status: Optional[str] = "todo"
    due_date: Optional[str] = None  # YYYY-MM-DD
    estimate_mins: Optional[int] = None

class TaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: Optional[str]
    priority: int
    status: str
    due_date: Optional[str]
    estimate_mins: Optional[int]

class SubtaskCreate(BaseModel):
    title: str
    estimate_mins: int

class SubtaskOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int
    title: str
    estimate_mins: int
    status: str

class ScheduleReq(BaseModel):
    horizon_minutes: int = 180
    calendar_id: str = "primary"

class ScheduleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    task_id: int
    subtask_id: Optional[int]
    start_iso: str
    end_iso: str
    confidence: float
    gcal_event_id: Optional[str]

class StandupOut(BaseModel):
    yesterday: List[str]
    today: List[str]
    blockers: List[str]

class CallTranscriptOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    
    id: int
    telnyx_call_id: Optional[str]
    phone_number: Optional[str]
    transcript: str
    processed: str
    created_at: str
