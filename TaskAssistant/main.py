from fastapi import FastAPI, Depends, Header, HTTPException
from sqlalchemy.orm import Session
from .db import Base, engine, get_db
from . import models
from .schemas import TaskCreate, TaskOut, SubtaskOut, ScheduleReq, ScheduleOut, StandupOut
from .agents import plan_task
from .scheduler import schedule_high_priority
from .standup import build_standup
from .google_calendar import freebusy
import os


# init tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="SprintSage Backend", version="0.1.0")

# --- Helper: seed tasks ---
@app.post("/tasks", response_model=TaskOut)
def create_task(task: TaskCreate, db: Session = Depends(get_db)):
    t = models.Task(**task.model_dump())
    db.add(t)
    db.commit()
    db.refresh(t)
    return t

@app.get("/tasks", response_model=list[TaskOut])
def list_tasks(db: Session = Depends(get_db)):
    return db.query(models.Task).order_by(models.Task.created_at.desc()).all()

@app.get("/tasks/{task_id}/subtasks", response_model=list[SubtaskOut])
def list_subtasks(task_id: int, db: Session = Depends(get_db)):
    return db.query(models.Subtask).filter(models.Subtask.task_id == task_id).all()

# --- Auto-Planning Agent ---
@app.post("/plan/{task_id}", response_model=list[SubtaskOut])
async def plan(task_id: int, db: Session = Depends(get_db)):
    try:
        subs = await plan_task(db, task_id)
        return subs
    except ValueError:
        raise HTTPException(status_code=404, detail="Task not found")

# --- Smart Scheduling with Google Calendar ---
@app.post("/schedule", response_model=list[ScheduleOut])
async def schedule(req: ScheduleReq, db: Session = Depends(get_db), x_google_access_token: str | None = Header(default=None)):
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
async def fb(horizon_minutes: int = 180, calendar_id: str = "primary", x_google_access_token: str | None = Header(default=None)):
    from datetime import datetime, timedelta
    from dateutil import tz
    if not x_google_access_token:
        raise HTTPException(status_code=400, detail="Missing X-Google-Access-Token header")
    now = datetime.now(tz.gettz(os.getenv("TZ", "America/Los_Angeles")))
    end = now + timedelta(minutes=horizon_minutes)
    return {
        "busy": await freebusy(x_google_access_token, now.isoformat(), end.isoformat(), calendar_id)
    }
