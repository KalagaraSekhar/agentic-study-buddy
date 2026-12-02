
import sqlite3

import pytest
import runpy
from pathlib import Path
from unittest.mock import Mock

import study_buddy.performance as performance

from study_buddy.performance import (
    performance_report,
    topic_performance_report,
    save_quiz_session,
    save_quiz_result,
    get_performance_history,
    get_quiz_session,
)


def record_quiz(subject, question_topic, correct_count, total=3):
    questions = [
        {
            "question": f"Test question {i}",
            "options": ["A", "B", "C", "D"],
            "answer": "A",
            "explanation": "Test explanation",
            "topic": question_topic,
            "difficulty": "medium",
        }
        for i in range(total)
    ]

    quiz_id = save_quiz_session(subject, questions)

    records = [
        {
            "question_number": i + 1,
            "question_topic": question_topic,
            "difficulty": "medium",
            "user_answer": "A" if i < correct_count else "B",
            "correct_answer": "A",
            "is_correct": i < correct_count,
        }
        for i in range(total)
    ]

    save_quiz_result(
        quiz_id=quiz_id,
        topic=subject,
        total_questions=total,
        correct_answers=correct_count,
        submitted_answers={},
        question_records=records,
    )

    return quiz_id


# --------------------------------------------------
# SUBJECT-LEVEL PERFORMANCE
# --------------------------------------------------

def test_performance_report_with_no_history(isolated_database):
    output = performance_report.invoke({})

    assert "No quiz performance data available" in output


def test_performance_report_calculates_accuracy(isolated_database):
    record_quiz("java", "Collections", 2, 3)

    output = performance_report.invoke({})

    assert "Subject: JAVA" in output
    assert "Quiz attempts: 1" in output
    assert "Questions attempted: 3" in output
    assert "Correct answers: 2" in output
    assert "Overall accuracy: 66.67%" in output


def test_performance_report_insufficient_data(isolated_database):
    record_quiz("python", "Functions", 3, 3)

    output = performance_report.invoke({})

    assert "Collect more quiz attempts" in output


def test_performance_report_developing_recommendation(isolated_database):
    for _ in range(3):
        record_quiz("java", "Collections", 6, 9)

    output = performance_report.invoke({})

    assert "Developing" in output


def test_performance_report_strong_recommendation(isolated_database):
    for _ in range(3):
        record_quiz("python", "Functions", 9, 9)

    output = performance_report.invoke({})

    assert "Strong performance" in output


def test_performance_report_needs_improvement(isolated_database):
    for _ in range(3):
        record_quiz("sql", "Joins", 3, 9)

    output = performance_report.invoke({})

    assert "Needs improvement" in output


# --------------------------------------------------
# TOPIC-LEVEL PERFORMANCE
# --------------------------------------------------

def test_topic_report_with_no_history(isolated_database):
    output = topic_performance_report.invoke({"topic": ""})

    assert "No question-level performance data available" in output


def test_topic_report_calculates_accuracy(isolated_database):
    record_quiz("java", "Collections", 2, 3)

    output = topic_performance_report.invoke({"topic": "java"})

    assert "TOPIC-WISE PERFORMANCE ANALYSIS" in output
    assert "Topic: Collections" in output
    assert "Questions attempted: 3" in output
    assert "Accuracy: 66.67%" in output


def test_topic_report_insufficient_evidence(isolated_database):
    record_quiz("java", "Inheritance", 2, 2)

    output = topic_performance_report.invoke({"topic": "java"})

    assert "Insufficient data" in output


def test_topic_report_needs_improvement(isolated_database):
    record_quiz("java", "Polymorphism", 1, 3)

    output = topic_performance_report.invoke({"topic": "java"})

    assert "Needs improvement" in output


def test_topic_report_developing_status(isolated_database):
    record_quiz("java", "Collections", 2, 3)

    output = topic_performance_report.invoke({"topic": "java"})

    assert "Developing" in output


def test_topic_report_strong_status(isolated_database):
    record_quiz("java", "Inheritance", 3, 3)

    output = topic_performance_report.invoke({"topic": "java"})

    assert "Strong" in output


def test_topic_report_filters_by_subject(isolated_database):
    record_quiz("java", "Collections", 2, 3)
    record_quiz("python", "Functions", 3, 3)

    output = topic_performance_report.invoke({"topic": "java"})

    assert "Subject: JAVA" in output
    assert "Subject: PYTHON" not in output


# --------------------------------------------------
# PERFORMANCE HISTORY
# --------------------------------------------------

def test_get_performance_history_returns_records(isolated_database):
    record_quiz("java", "Collections", 2, 3)

    history = get_performance_history()

    assert len(history) == 1
    assert history[0]["topic"] == "java"
    assert history[0]["total_questions"] == 3
    assert history[0]["correct_answers"] == 2


def test_get_performance_history_filters_subject(isolated_database):
    record_quiz("java", "Collections", 2, 3)
    record_quiz("python", "Functions", 3, 3)

    history = get_performance_history("java")

    assert len(history) == 1
    assert history[0]["topic"] == "java"


# --------------------------------------------------
# DATABASE INTEGRITY
# --------------------------------------------------

def test_performance_records_are_persisted(isolated_database):
    quiz_id = record_quiz("sql", "Joins", 2, 3)

    with sqlite3.connect(isolated_database) as connection:
        result = connection.execute(
            """
            SELECT total_questions, correct_answers, score_percent
            FROM quiz_results
            WHERE quiz_id = ?
            """,
            (quiz_id,),
        ).fetchone()

        question_count = connection.execute(
            """
            SELECT COUNT(*)
            FROM question_performance
            WHERE quiz_id = ?
            """,
            (quiz_id,),
        ).fetchone()[0]

    assert result == (3, 2, 66.67)
    assert question_count == 3


# --------------------------------------------------
# PERFORMANCE ERROR HANDLING
# --------------------------------------------------

def test_save_quiz_session_handles_database_error(monkeypatch):
    monkeypatch.setattr(
        performance,
        "get_connection",
        Mock(
            side_effect=sqlite3.OperationalError(
                "Database unavailable"
            )
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="Could not save quiz session",
    ):
        save_quiz_session("java", [])


def test_save_quiz_result_rejects_zero_questions():
    with pytest.raises(
        ValueError,
        match="Total questions must be positive",
    ):
        save_quiz_result(
            quiz_id="test-id",
            topic="java",
            total_questions=0,
            correct_answers=0,
            submitted_answers={},
        )


def test_save_quiz_result_handles_duplicate_result(isolated_database):
    quiz_id = save_quiz_session("java", [])

    save_quiz_result(
        quiz_id=quiz_id,
        topic="java",
        total_questions=1,
        correct_answers=1,
        submitted_answers={},
    )

    with pytest.raises(
        RuntimeError,
        match="Quiz result or question performance already exists",
    ):
        save_quiz_result(
            quiz_id=quiz_id,
            topic="java",
            total_questions=1,
            correct_answers=1,
            submitted_answers={},
        )


def test_save_quiz_result_handles_database_error(monkeypatch):
    monkeypatch.setattr(
        performance,
        "get_connection",
        Mock(
            side_effect=sqlite3.OperationalError(
                "Database unavailable"
            )
        ),
    )

    with pytest.raises(
        RuntimeError,
        match="Could not save quiz performance",
    ):
        save_quiz_result(
            quiz_id="test-id",
            topic="java",
            total_questions=1,
            correct_answers=1,
            submitted_answers={},
        )


def test_performance_database_script_entry_point(
    monkeypatch,
    capsys,
):
    original_connect = sqlite3.connect

    monkeypatch.setattr(
        sqlite3,
        "connect",
        lambda *args, **kwargs: original_connect(":memory:"),
    )

    runpy.run_path(
        str(Path(performance.__file__)),
        run_name="__main__",
    )

    output = capsys.readouterr().out

    assert "Performance database initialized:" in output


# --------------------------------------------------
# QUIZ SESSION RETRIEVAL
# --------------------------------------------------

def test_get_quiz_session_returns_saved_session(isolated_database):
    questions = [
        {
            "question": "What is Java?",
            "options": ["Language", "Database", "OS", "Browser"],
            "answer": "A",
            "explanation": "Java is a programming language.",
            "topic": "Basics",
            "difficulty": "easy",
        }
    ]

    quiz_id = save_quiz_session("java", questions)

    session = get_quiz_session(quiz_id)

    assert session is not None
    assert session["quiz_id"] == quiz_id
    assert session["topic"] == "java"
    assert session["questions"] == questions


def test_get_quiz_session_returns_none_for_unknown_id(isolated_database):
    session = get_quiz_session("non-existent-quiz-id")

    assert session is None
