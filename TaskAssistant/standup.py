from sqlalchemy.orm import Session
from datetime import datetime, timedelta
from dateutil import tz
from .models import Task, Subtask, Schedule
from .llm import llm_standup

async def build_standup(db: Session, tzname: str = "America/Los_Angeles") -> dict:
    now = datetime.now(tz.gettz(tzname))
    y_start = (now - timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)
    y_end   = (now - timedelta(days=1)).replace(hour=23, minute=59, second=59, microsecond=0)

    y_sched = (db.query(Schedule, Task).join(Task, Schedule.task_id == Task.id)
               .filter(Schedule.end_iso >= y_start.isoformat(), Schedule.end_iso <= y_end.isoformat()).all())
    yesterday = [f"Wrapped: {t.title} ({s.end_iso[11:16]})" for s, t in y_sched]
    yesterday += [f"Closed: {t.title}" for t in db.query(Task).filter(Task.status=="done").all()]

    t_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    t_end   = now.replace(hour=23, minute=59, second=59, microsecond=0)
    t_sched = (db.query(Schedule, Task).join(Task, Schedule.task_id == Task.id)
               .filter(Schedule.start_iso >= t_start.isoformat(), Schedule.start_iso <= t_end.isoformat()).all())
    today = [f"{s.start_iso[11:16]}–{s.end_iso[11:16]} {t.title}" for s, t in t_sched]

    blockers = []
    overdue = db.query(Task).filter(Task.due_date != None, Task.status != "done").all()
    for t in overdue: blockers.append(f"Due {t.due_date}: {t.title} — need owner/next step")
    unplanned = db.query(Task).filter(Task.estimate_mins == None).all()
    for t in unplanned: blockers.append(f"No plan: {t.title} — run Auto-Plan")

    return await llm_standup(yesterday, today, blockers)
