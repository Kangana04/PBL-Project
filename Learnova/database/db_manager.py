"""
database/db_manager.py
Handles all SQLite database operations for Learnova.
Tables: quiz_history, study_tasks, chat_sessions
"""

import sqlite3
import os
from datetime import datetime

# Path to the SQLite database file
DB_PATH = os.path.join(os.path.dirname(__file__), "learnova.db")


def get_connection():
    """Return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # access columns by name
    return conn


def init_db():
    """Create all required tables if they do not exist."""
    conn = get_connection()
    cur = conn.cursor()

    # Quiz history table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS quiz_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            subject     TEXT    NOT NULL,
            difficulty  TEXT    NOT NULL,
            total_q     INTEGER NOT NULL,
            correct_q   INTEGER NOT NULL,
            score_pct   REAL    NOT NULL,
            attempted_at TEXT   NOT NULL
        )
    """)

    # Study tasks / planner table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS study_tasks (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            subject     TEXT    NOT NULL,
            topic       TEXT    NOT NULL,
            study_date  TEXT    NOT NULL,
            daily_goal  TEXT,
            completed   INTEGER NOT NULL DEFAULT 0,
            created_at  TEXT    NOT NULL
        )
    """)

    # Simple analytics counter table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS analytics (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            event_type  TEXT    NOT NULL,
            detail      TEXT,
            created_at  TEXT    NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# ─── Quiz History ─────────────────────────────────────────────────────────────

def save_quiz_result(subject: str, difficulty: str, total_q: int, correct_q: int):
    """Persist a completed quiz result."""
    score_pct = round((correct_q / total_q) * 100, 2) if total_q > 0 else 0
    conn = get_connection()
    conn.execute("""
        INSERT INTO quiz_history (subject, difficulty, total_q, correct_q, score_pct, attempted_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (subject, difficulty, total_q, correct_q, score_pct, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_quiz_history(limit: int = 50):
    """Return recent quiz history rows as a list of dicts."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT * FROM quiz_history ORDER BY attempted_at DESC LIMIT ?
    """, (limit,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_quiz_stats():
    """Return aggregate quiz statistics."""
    conn = get_connection()
    row = conn.execute("""
        SELECT COUNT(*) AS total_quizzes,
               COALESCE(AVG(score_pct), 0) AS avg_score,
               COALESCE(SUM(total_q), 0)  AS total_questions
        FROM quiz_history
    """).fetchone()
    conn.close()
    return dict(row)


# ─── Study Tasks ──────────────────────────────────────────────────────────────

def add_study_task(subject: str, topic: str, study_date: str, daily_goal: str = ""):
    """Insert a new study task."""
    conn = get_connection()
    conn.execute("""
        INSERT INTO study_tasks (subject, topic, study_date, daily_goal, completed, created_at)
        VALUES (?, ?, ?, ?, 0, ?)
    """, (subject, topic, study_date, daily_goal, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_all_tasks():
    """Fetch all study tasks ordered by date."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT * FROM study_tasks ORDER BY study_date ASC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def toggle_task(task_id: int, completed: bool):
    """Mark a task as completed or pending."""
    conn = get_connection()
    conn.execute("""
        UPDATE study_tasks SET completed = ? WHERE id = ?
    """, (1 if completed else 0, task_id))
    conn.commit()
    conn.close()


def delete_task(task_id: int):
    """Delete a study task by id."""
    conn = get_connection()
    conn.execute("DELETE FROM study_tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()


def get_task_stats():
    """Return completed and pending task counts."""
    conn = get_connection()
    row = conn.execute("""
        SELECT
            COUNT(*) AS total,
            SUM(completed) AS done,
            COUNT(*) - SUM(completed) AS pending
        FROM study_tasks
    """).fetchone()
    conn.close()
    return dict(row)


# ─── Analytics Events ─────────────────────────────────────────────────────────

def log_event(event_type: str, detail: str = ""):
    """Log a user action event (chat question asked, quiz started, etc.)."""
    conn = get_connection()
    conn.execute("""
        INSERT INTO analytics (event_type, detail, created_at)
        VALUES (?, ?, ?)
    """, (event_type, detail, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_event_counts():
    """Return event type counts for the dashboard."""
    conn = get_connection()
    rows = conn.execute("""
        SELECT event_type, COUNT(*) AS cnt
        FROM analytics
        GROUP BY event_type
    """).fetchall()
    conn.close()
    return {r["event_type"]: r["cnt"] for r in rows}


# Initialise DB on import so tables always exist
init_db()
