"""
modules/study_planner.py
Study Planner helper functions for EduBot.

Wraps database operations and provides business logic for the planner UI.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from database.db_manager import (
    add_study_task,
    get_all_tasks,
    toggle_task,
    delete_task,
    get_task_stats,
)
from datetime import datetime, date


SUBJECTS = [
    "Python", "Java", "C Programming", "HTML", "CSS", "JavaScript",
    "Database Management", "Computer Networks", "AI & Machine Learning",
    "Data Structures", "Algorithms", "Operating Systems", "Other",
]


def add_task(subject: str, topic: str, study_date: str, daily_goal: str = "") -> bool:
    """
    Validate and add a new study task.
    Returns True on success, raises ValueError on invalid input.
    """
    if not subject.strip():
        raise ValueError("Subject cannot be empty.")
    if not topic.strip():
        raise ValueError("Topic cannot be empty.")
    if not study_date:
        raise ValueError("Study date cannot be empty.")

    add_study_task(subject.strip(), topic.strip(), study_date, daily_goal.strip())
    return True


def fetch_tasks() -> list:
    """Return all study tasks as a list of dicts."""
    return get_all_tasks()


def mark_complete(task_id: int, completed: bool):
    """Toggle the completed state of a task."""
    toggle_task(task_id, completed)


def remove_task(task_id: int):
    """Delete a task permanently."""
    delete_task(task_id)


def get_stats() -> dict:
    """Return planner statistics."""
    stats = get_task_stats()
    total  = stats.get("total", 0) or 0
    done   = stats.get("done", 0)  or 0
    pending = stats.get("pending", 0) or 0

    # Safe int conversion
    total   = int(total)
    done    = int(done)
    pending = int(pending)

    pct = round((done / total) * 100, 1) if total > 0 else 0
    return {
        "total":   total,
        "done":    done,
        "pending": pending,
        "pct":     pct,
    }


def get_upcoming_tasks(days_ahead: int = 7) -> list:
    """Return tasks scheduled within the next `days_ahead` days."""
    today = date.today()
    tasks = fetch_tasks()
    upcoming = []
    for t in tasks:
        try:
            task_date = date.fromisoformat(t["study_date"])
            delta = (task_date - today).days
            if 0 <= delta <= days_ahead:
                t["days_until"] = delta
                upcoming.append(t)
        except (ValueError, TypeError):
            pass
    return sorted(upcoming, key=lambda x: x["study_date"])


def get_overdue_tasks() -> list:
    """Return incomplete tasks whose date has passed."""
    today = date.today()
    tasks = fetch_tasks()
    overdue = []
    for t in tasks:
        if t["completed"]:
            continue
        try:
            task_date = date.fromisoformat(t["study_date"])
            if task_date < today:
                overdue.append(t)
        except (ValueError, TypeError):
            pass
    return overdue


def group_tasks_by_subject(tasks: list) -> dict:
    """Group tasks into a dict: { subject: [tasks] }."""
    grouped = {}
    for t in tasks:
        grouped.setdefault(t["subject"], []).append(t)
    return grouped


def get_subject_progress(tasks: list) -> list:
    """
    For each subject, compute completion %.
    Returns list of { subject, total, done, pct }.
    """
    grouped = group_tasks_by_subject(tasks)
    progress = []
    for subject, t_list in grouped.items():
        total = len(t_list)
        done  = sum(1 for t in t_list if t["completed"])
        pct   = round((done / total) * 100, 1) if total > 0 else 0
        progress.append({"subject": subject, "total": total, "done": done, "pct": pct})
    return sorted(progress, key=lambda x: x["pct"], reverse=True)
