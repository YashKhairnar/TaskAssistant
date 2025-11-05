from sqlalchemy.orm import Session
from typing import List
from .models import Task, Subtask
from .llm import llm_plan_subtasks

async def plan_task(db: Session, task_id: int) -> List[Subtask]:
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise ValueError("Task not found")
    subtasks_json = await llm_plan_subtasks(task.title, task.description)
    created = []
    for st in subtasks_json:
        sub = Subtask(task_id=task.id, title=st["title"].strip(), estimate_mins=int(st["estimate_mins"]))
        db.add(sub)
        created.append(sub)
    task.estimate_mins = sum(s.estimate_mins for s in created)
    db.commit(); [db.refresh(s) for s in created]; db.refresh(task)
    return created
