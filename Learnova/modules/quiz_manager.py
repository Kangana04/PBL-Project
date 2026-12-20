"""
modules/quiz_manager.py
Interactive Quiz Manager for EduBot.

Manages:
  - Loading quiz questions into session state
  - Tracking answers and scoring
  - Computing final results
"""

import random
from modules.mcq_generator import generate_mcqs, SUBJECT_LIST, DIFFICULTY_LIST


def start_quiz(subject: str, difficulty: str, num_questions: int) -> dict:
    """
    Prepare and return a quiz session dict.

    Returns:
        {
          "questions": [...],  # list of MCQ dicts
          "subject": str,
          "difficulty": str,
          "total": int,
          "current_index": 0,
          "answers": {},       # {index: selected_option}
          "submitted": False,
          "mode": str          # 'api' or 'bank'
        }
    """
    result = generate_mcqs(subject, difficulty, num_questions, use_api=True)
    questions = result["questions"]

    # Shuffle options for each question (keep answer reference consistent)
    for q in questions:
        opts = q["options"][:]
        random.shuffle(opts)
        q["options"] = opts

    return {
        "questions": questions,
        "subject": subject,
        "difficulty": difficulty,
        "total": len(questions),
        "current_index": 0,
        "answers": {},          # {question_index: chosen_option_string}
        "submitted": False,
        "mode": result["mode"],
    }


def record_answer(quiz: dict, question_index: int, chosen_option: str) -> dict:
    """Store the student's answer for a question."""
    quiz["answers"][question_index] = chosen_option
    return quiz


def next_question(quiz: dict) -> dict:
    """Advance to the next question."""
    if quiz["current_index"] < quiz["total"] - 1:
        quiz["current_index"] += 1
    return quiz


def prev_question(quiz: dict) -> dict:
    """Go back to the previous question."""
    if quiz["current_index"] > 0:
        quiz["current_index"] -= 1
    return quiz


def submit_quiz(quiz: dict) -> dict:
    """
    Mark quiz as submitted and calculate score.
    Adds 'score', 'score_pct', 'result_detail' to the quiz dict.
    """
    quiz["submitted"] = True
    correct = 0
    result_detail = []

    for i, question in enumerate(quiz["questions"]):
        chosen   = quiz["answers"].get(i, None)
        expected = question["answer"]
        is_correct = chosen == expected
        if is_correct:
            correct += 1
        result_detail.append({
            "index":       i + 1,
            "question":    question["question"],
            "chosen":      chosen,
            "correct":     expected,
            "is_correct":  is_correct,
            "explanation": question.get("explanation", ""),
            "options":     question["options"],
        })

    quiz["score"]         = correct
    quiz["score_pct"]     = round((correct / quiz["total"]) * 100, 1) if quiz["total"] else 0
    quiz["result_detail"] = result_detail
    return quiz


def get_grade(score_pct: float) -> str:
    """Return a letter grade based on percentage."""
    if score_pct >= 90:
        return "A+"
    elif score_pct >= 80:
        return "A"
    elif score_pct >= 70:
        return "B"
    elif score_pct >= 60:
        return "C"
    elif score_pct >= 50:
        return "D"
    else:
        return "F"


def get_performance_message(score_pct: float) -> str:
    """Return an encouraging performance message."""
    if score_pct >= 90:
        return "🏆 Excellent! Outstanding performance!"
    elif score_pct >= 75:
        return "🎉 Great job! You have a strong understanding."
    elif score_pct >= 60:
        return "👍 Good effort! Keep practising to improve."
    elif score_pct >= 40:
        return "📚 Needs improvement. Review the topics and try again."
    else:
        return "💪 Don't give up! Study the material and retry."


def is_quiz_complete(quiz: dict) -> bool:
    """Return True if all questions have been answered."""
    return len(quiz["answers"]) == quiz["total"]


def get_unanswered_indices(quiz: dict) -> list:
    """Return list of question indices that have not been answered."""
    return [i for i in range(quiz["total"]) if i not in quiz["answers"]]
