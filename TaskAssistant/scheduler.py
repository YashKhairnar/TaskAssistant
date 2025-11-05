from datetime import datetime, timedelta
from dateutil import tz
from typing import List
from sqlalchemy.orm import Session
from .models import Task, Subtask, Schedule
from .google_calendar import freebusy, create_event

def _now_tz(tzname: str) -> datetime:
    return datetime.now(tz.gettz(tzname))

def _iso(dt: datetime) -> str:
    return dt.isoformat()

async def schedule_high_priority(db: Session, access_token: str, horizon_minutes: int, calendar_id: str, tzname: str = "America/Los_Angeles") -> List[Schedule]:
    q = (db.query(Subtask, Task)
         .join(Task, Subtask.task_id == Task.id)
         .filter(Subtask.status == "todo")
         .order_by(Task.priority.asc(), Subtask.estimate_mins.asc()))
    pairs = q.all()
    if not pairs:
        return []

    now = _now_tz(tzname); end = now + timedelta(minutes=horizon_minutes)
    busy = await freebusy(access_token, _iso(now), _iso(end), calendar_id)

    free_windows, cursor = [], now
    for b in busy:
        b_start = datetime.fromisoformat(b["start"]).astimezone(tz.gettz(tzname))
        b_end = datetime.fromisoformat(b["end"]).astimezone(tz.gettz(tzname))
        if b_start > cursor: free_windows.append((cursor, min(b_start, end)))
        cursor = max(cursor, b_end)
        if cursor >= end: break
    if cursor < end: free_windows.append((cursor, end))

    schedules = []
    for sub, task in pairs:
        remaining = timedelta(minutes=sub.estimate_mins); win_idx = 0
        while remaining > timedelta(0) and win_idx < len(free_windows):
            ws, we = free_windows[win_idx]; block = we - ws
            if block <= timedelta(0): win_idx += 1; continue
            slot = min(block, remaining); slot_start = ws; slot_end = ws + slot

            evt = await create_event(access_token, calendar_id, f"SprintSage: {sub.title}", _iso(slot_start), _iso(slot_end), f"Parent task: {task.title} (priority {task.priority})")
            sch = Schedule(task_id=task.id, subtask_id=sub.id, start_iso=_iso(slot_start), end_iso=_iso(slot_end), confidence=0.8, gcal_event_id=evt.get("id"))
            db.add(sch); schedules.append(sch)

            new_ws = slot_end; free_windows[win_idx] = (new_ws, we); remaining -= slot
            if new_ws >= we: win_idx += 1
        if remaining <= timedelta(0): sub.status = "in-progress"

    db.commit(); [db.refresh(s) for s in schedules]; return schedules
