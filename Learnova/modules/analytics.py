"""
modules/analytics.py
Analytics and dashboard data aggregation for EduBot.
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from database.db_manager import (
    get_quiz_history,
    get_quiz_stats,
    get_task_stats,
    get_event_counts,
    log_event,
)
import pandas as pd


def get_dashboard_summary() -> dict:
    """
    Collect all KPIs for the student dashboard.
    Returns a dict with keys:
      - total_questions_asked
      - quizzes_attempted
      - avg_quiz_score
      - completed_tasks
      - pending_tasks
      - event_counts
    """
    quiz_stats  = get_quiz_stats()
    task_stats  = get_task_stats()
    event_counts = get_event_counts()

    return {
        "total_questions_asked": event_counts.get("chat_question", 0),
        "quizzes_attempted":     int(quiz_stats.get("total_quizzes", 0)),
        "avg_quiz_score":        round(float(quiz_stats.get("avg_score", 0)), 1),
        "completed_tasks":       int(task_stats.get("done", 0) or 0),
        "pending_tasks":         int(task_stats.get("pending", 0) or 0),
        "event_counts":          event_counts,
    }


def get_quiz_history_df(limit: int = 20) -> pd.DataFrame:
    """Return quiz history as a Pandas DataFrame."""
    rows = get_quiz_history(limit)
    if not rows:
        return pd.DataFrame(columns=[
            "id", "subject", "difficulty", "total_q", "correct_q",
            "score_pct", "attempted_at"
        ])
    df = pd.DataFrame(rows)
    df["attempted_at"] = pd.to_datetime(df["attempted_at"])
    df["date"] = df["attempted_at"].dt.date
    return df


def get_score_trend(limit: int = 10) -> pd.DataFrame:
    """Return last N quiz scores for a trend line chart."""
    df = get_quiz_history_df(limit)
    if df.empty:
        return pd.DataFrame({"Quiz": [], "Score (%)": []})
    df = df.sort_values("attempted_at").reset_index(drop=True)
    df["Quiz"] = [f"Quiz {i+1}" for i in range(len(df))]
    return df[["Quiz", "score_pct", "subject"]].rename(columns={"score_pct": "Score (%)"})


def get_subject_distribution() -> pd.DataFrame:
    """Return quiz counts per subject for a pie/bar chart."""
    df = get_quiz_history_df(100)
    if df.empty:
        return pd.DataFrame({"Subject": [], "Count": []})
    dist = df.groupby("subject").size().reset_index(name="Count")
    dist.rename(columns={"subject": "Subject"}, inplace=True)
    return dist


def get_difficulty_breakdown() -> pd.DataFrame:
    """Return quiz counts per difficulty level."""
    df = get_quiz_history_df(100)
    if df.empty:
        return pd.DataFrame({"Difficulty": [], "Count": []})
    dist = df.groupby("difficulty").size().reset_index(name="Count")
    dist.rename(columns={"difficulty": "Difficulty"}, inplace=True)
    return dist


def record_chat_question(detail: str = ""):
    """Log that the user asked a chat question."""
    log_event("chat_question", detail)


def record_quiz_start(subject: str, difficulty: str):
    """Log quiz start event."""
    log_event("quiz_start", f"{subject}|{difficulty}")


def record_summary_generated():
    """Log notes summary event."""
    log_event("summary_generated", "")


def record_mcq_generated(subject: str):
    """Log MCQ generation event."""
    log_event("mcq_generated", subject)
