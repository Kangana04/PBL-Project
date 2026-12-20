"""
tests/test_modules.py
Basic unit tests for EduBot modules.

Run with:
    cd EduBot
    python -m pytest tests/ -v
"""

import sys
import os

# Add EduBot root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import pytest


# ─── Database ─────────────────────────────────────────────────────────────────

class TestDatabase:
    def test_init_creates_tables(self):
        from database.db_manager import init_db, get_connection
        init_db()
        conn = get_connection()
        tables = {r[0] for r in conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        ).fetchall()}
        conn.close()
        assert "quiz_history"  in tables
        assert "study_tasks"   in tables
        assert "analytics"     in tables

    def test_save_and_retrieve_quiz(self):
        from database.db_manager import save_quiz_result, get_quiz_history
        save_quiz_result("Python", "Easy", 5, 4)
        history = get_quiz_history(limit=1)
        assert len(history) >= 1
        last = history[0]
        assert last["subject"] == "Python"
        assert last["score_pct"] == 80.0

    def test_add_and_toggle_task(self):
        from database.db_manager import add_study_task, get_all_tasks, toggle_task, delete_task
        add_study_task("Python", "Test Topic", "2025-12-31", "Study 1 hour")
        tasks = get_all_tasks()
        assert any(t["topic"] == "Test Topic" for t in tasks)
        task_id = next(t["id"] for t in tasks if t["topic"] == "Test Topic")
        toggle_task(task_id, True)
        tasks = get_all_tasks()
        task = next(t for t in tasks if t["id"] == task_id)
        assert task["completed"] == 1
        delete_task(task_id)

    def test_log_and_count_events(self):
        from database.db_manager import log_event, get_event_counts
        log_event("test_event", "detail")
        counts = get_event_counts()
        assert "test_event" in counts
        assert counts["test_event"] >= 1


# ─── Chatbot ──────────────────────────────────────────────────────────────────

class TestChatbot:
    def test_get_api_mode_returns_string(self):
        from modules.chatbot import get_api_mode
        mode = get_api_mode()
        assert mode in ("openai", "groq", "demo")

    def test_demo_response_returns_string(self):
        from modules.chatbot import get_response
        resp = get_response("What is a Python list?", [])
        assert isinstance(resp, str)
        assert len(resp) > 20

    def test_demo_response_for_java(self):
        from modules.chatbot import get_response
        resp = get_response("Explain Java inheritance", [])
        assert isinstance(resp, str)

    def test_unknown_topic_gives_intro(self):
        from modules.chatbot import get_response
        resp = get_response("zzzzunknownxxx topic gibberish", [])
        assert isinstance(resp, str)


# ─── Summarizer ───────────────────────────────────────────────────────────────

class TestSummarizer:
    SAMPLE = (
        "Machine learning is a subset of artificial intelligence. "
        "It allows systems to learn from data. Supervised learning uses labelled data. "
        "Unsupervised learning finds patterns in unlabelled data. "
        "Reinforcement learning uses rewards and penalties. "
        "Neural networks are inspired by the human brain. "
        "Deep learning uses many hidden layers for complex tasks. "
        "Common algorithms include regression, decision trees, and SVMs. "
        "Feature engineering is important for model performance. "
        "Overfitting occurs when a model memorises training data."
    )

    def test_extractive_summary_returns_dict(self):
        from modules.summarizer import extractive_summary
        result = extractive_summary(self.SAMPLE, num_sentences=3)
        assert "summary"    in result
        assert "keywords"   in result
        assert "key_points" in result
        assert len(result["key_points"]) <= 3

    def test_keywords_not_stopwords(self):
        from modules.summarizer import extract_keywords, STOPWORDS
        keywords = extract_keywords(self.SAMPLE, top_n=5)
        for kw in keywords:
            assert kw not in STOPWORDS

    def test_summarize_full_pipeline(self):
        from modules.summarizer import summarize
        result = summarize(self.SAMPLE)
        assert result["mode"] in ("api", "offline")
        assert isinstance(result["summary"], str)
        assert len(result["summary"]) > 0

    def test_empty_input(self):
        from modules.summarizer import summarize
        result = summarize("   ")
        assert "Please paste" in result["summary"]


# ─── MCQ Generator ────────────────────────────────────────────────────────────

class TestMCQGenerator:
    def test_get_questions_returns_list(self):
        from modules.mcq_generator import get_questions
        qs = get_questions("Python", "Easy", 3)
        assert isinstance(qs, list)
        assert len(qs) > 0

    def test_question_has_required_fields(self):
        from modules.mcq_generator import get_questions
        qs = get_questions("Python", "Easy", 2)
        for q in qs:
            assert "question"    in q
            assert "options"     in q
            assert "answer"      in q
            assert "explanation" in q
            assert len(q["options"]) == 4

    def test_generate_mcqs_bank_mode(self):
        from modules.mcq_generator import generate_mcqs
        result = generate_mcqs("HTML", "Easy", 3, use_api=False)
        assert result["mode"] == "bank"
        assert len(result["questions"]) > 0

    def test_all_subjects_have_questions(self):
        from modules.mcq_generator import QUESTION_BANK, SUBJECT_LIST
        for subject in SUBJECT_LIST:
            total = sum(len(v) for v in QUESTION_BANK.get(subject, {}).values())
            assert total > 0, f"No questions for subject: {subject}"


# ─── Quiz Manager ─────────────────────────────────────────────────────────────

class TestQuizManager:
    def test_start_quiz(self):
        from modules.quiz_manager import start_quiz
        quiz = start_quiz("Python", "Easy", 3)
        assert quiz["total"] > 0
        assert quiz["current_index"] == 0
        assert not quiz["submitted"]

    def test_record_answer(self):
        from modules.quiz_manager import start_quiz, record_answer
        quiz = start_quiz("Python", "Easy", 3)
        first_option = quiz["questions"][0]["options"][0]
        quiz = record_answer(quiz, 0, first_option)
        assert quiz["answers"][0] == first_option

    def test_submit_quiz_calculates_score(self):
        from modules.quiz_manager import start_quiz, record_answer, submit_quiz
        quiz = start_quiz("Python", "Easy", 3)
        # Answer all questions correctly
        for i, q in enumerate(quiz["questions"]):
            quiz = record_answer(quiz, i, q["answer"])
        quiz = submit_quiz(quiz)
        assert quiz["submitted"]
        assert quiz["score"] == quiz["total"]
        assert quiz["score_pct"] == 100.0

    def test_grade(self):
        from modules.quiz_manager import get_grade
        assert get_grade(95) == "A+"
        assert get_grade(85) == "A"
        assert get_grade(45) == "F"

    def test_is_complete(self):
        from modules.quiz_manager import start_quiz, record_answer, is_quiz_complete
        quiz = start_quiz("Python", "Easy", 2)
        assert not is_quiz_complete(quiz)
        for i, q in enumerate(quiz["questions"]):
            quiz = record_answer(quiz, i, q["options"][0])
        assert is_quiz_complete(quiz)


# ─── Study Planner ────────────────────────────────────────────────────────────

class TestStudyPlanner:
    def test_add_and_fetch_task(self):
        from modules.study_planner import add_task, fetch_tasks, remove_task
        add_task("Python", "Test Task Unit", "2025-12-31", "1 hour")
        tasks = fetch_tasks()
        assert any(t["topic"] == "Test Task Unit" for t in tasks)
        # Cleanup
        tid = next(t["id"] for t in tasks if t["topic"] == "Test Task Unit")
        remove_task(tid)

    def test_invalid_task_raises(self):
        from modules.study_planner import add_task
        with pytest.raises(ValueError):
            add_task("", "topic", "2025-12-31")

    def test_get_stats_returns_dict(self):
        from modules.study_planner import get_stats
        stats = get_stats()
        assert "total"   in stats
        assert "done"    in stats
        assert "pending" in stats
        assert "pct"     in stats


# ─── Analytics ────────────────────────────────────────────────────────────────

class TestAnalytics:
    def test_dashboard_summary_keys(self):
        from modules.analytics import get_dashboard_summary
        summary = get_dashboard_summary()
        required = [
            "total_questions_asked", "quizzes_attempted",
            "avg_quiz_score", "completed_tasks", "pending_tasks",
        ]
        for key in required:
            assert key in summary

    def test_quiz_history_df_returns_dataframe(self):
        from modules.analytics import get_quiz_history_df
        import pandas as pd
        df = get_quiz_history_df()
        assert isinstance(df, pd.DataFrame)

    def test_record_events(self):
        from modules.analytics import (
            record_chat_question, record_quiz_start,
            record_summary_generated, record_mcq_generated,
        )
        # Should not raise
        record_chat_question("test question")
        record_quiz_start("Python", "Easy")
        record_summary_generated()
        record_mcq_generated("Python")
