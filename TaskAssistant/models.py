from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from .db import Base


class Task(Base):
    __tablename__ = "tasks"
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String, nullable=True)
    priority = Column(Integer, default=3) # 1 urgent, 4 low
    status = Column(String, default="todo") # todo | in-progress | done
    due_date = Column(String, nullable=True) # ISO date (YYYY-MM-DD)
    estimate_mins = Column(Integer, nullable=True) # rolled-up estimate
    created_at = Column(DateTime, default=datetime.utcnow)


    subtasks = relationship("Subtask", back_populates="task", cascade="all, delete-orphan")
    schedules = relationship("Schedule", back_populates="task", cascade="all, delete-orphan")


class Subtask(Base):
    __tablename__ = "subtasks"
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id", ondelete="CASCADE"))
    title = Column(String, nullable=False)
    estimate_mins = Column(Integer, default=30)
    status = Column(String, default="todo")


    task = relationship("Task", back_populates="subtasks")


class Schedule(Base):
    __tablename__ = "schedule"
    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey("tasks.id", ondelete="CASCADE"))
    subtask_id = Column(Integer, ForeignKey("subtasks.id", ondelete="SET NULL"), nullable=True)
    start_iso = Column(String, nullable=False)
    end_iso = Column(String, nullable=False)
    confidence = Column(Float, default=0.7)
    gcal_event_id = Column(String, nullable=True)


    task = relationship("Task", back_populates="schedules")


class CallTranscript(Base):
    __tablename__ = "call_transcripts"
    id = Column(Integer, primary_key=True, index=True)
    telnyx_call_id = Column(String, nullable=True, index=True)  # Telnyx call control ID
    phone_number = Column(String, nullable=True)  # Caller's phone number
    transcript = Column(String, nullable=False)  # Full transcription text
    raw_webhook_data = Column(String, nullable=True)  # JSON string of webhook payload
    created_at = Column(DateTime, default=datetime.utcnow)
    processed = Column(String, default="pending")  # pending | processed | failed


class ActiveCall(Base):
    __tablename__ = "active_calls"
    id = Column(Integer, primary_key=True, index=True)
    telnyx_call_id = Column(String, nullable=False, unique=True, index=True)  # Telnyx call control ID
    phone_number = Column(String, nullable=True)  # Caller's phone number
    call_status = Column(String, default="initiated")  # initiated | ringing | answered | active | ended
    started_at = Column(DateTime, default=datetime.utcnow)
    ended_at = Column(DateTime, nullable=True)