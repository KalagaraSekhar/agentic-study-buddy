
import re
import sqlite3

import pytest
import study_buddy.quiz_generator as quiz_module

from study_buddy.quiz_generator import (
    QUESTIONS,
    quiz_generator,
    adaptive_quiz_generator,
    evaluate_quiz,
)
from study_buddy.performance import (
    get_quiz_session,
    save_quiz_session,
    save_quiz_result,
)


def extract_quiz_id(output):
    match = re.search(r"Quiz ID:\s*([a-f0-9-]+)", output)
    assert match, f"Quiz ID not found in output:\n{output}"
    return match.group(1)


def get_question_numbers(output):
    return re.findall(r"Q\d+\.", output)


# --------------------------------------------------
# NORMAL QUIZ GENERATION
# --------------------------------------------------

@pytest.mark.parametrize("subject", ["Python", "Java", "SQL"])
def test_normal_quiz_generation(subject, isolated_database):
    output = quiz_generator.invoke({
        "topic": subject,
        "number_of_questions": 5,
        "difficulty": "mixed",
    })

    assert "PLACEMENT QUIZ" in output
    assert len(get_question_numbers(output)) == 5

    quiz_id = extract_quiz_id(output)
    session = get_quiz_session(quiz_id)

    assert session is not None
    assert session["topic"] == subject.lower()
    assert len(session["questions"]) == 5


def test_normal_quiz_respects_easy_difficulty(isolated_database):
    output = quiz_generator.invoke({
        "topic": "Python",
        "number_of_questions": 5,
        "difficulty": "easy",
    })

    quiz_id = extract_quiz_id(output)
    session = get_quiz_session(quiz_id)

    assert all(
        question["difficulty"] == "easy"
        for question in session["questions"]
    )


def test_normal_quiz_rejects_unsupported_subject(isolated_database):
    output = quiz_generator.invoke({
        "topic": "C++",
        "number_of_questions": 5,
        "difficulty": "mixed",
    })

    assert "Supported subjects" in output


def test_normal_quiz_rejects_invalid_question_count(isolated_database):
    output = quiz_generator.invoke({
        "topic": "Java",
        "number_of_questions": 15,
        "difficulty": "mixed",
    })

    assert "Choose between 1 and 10 questions" in output


def test_normal_quiz_rejects_invalid_difficulty(isolated_database):
    output = quiz_generator.invoke({
        "topic": "Java",
        "number_of_questions": 5,
        "difficulty": "extreme",
    })

    assert "Difficulty must be" in output


# --------------------------------------------------
# ADAPTIVE QUIZ GENERATION
# --------------------------------------------------

@pytest.mark.parametrize("subject", ["Python", "Java", "SQL"])
def test_adaptive_quiz_generation(subject, isolated_database):
    output = adaptive_quiz_generator.invoke({
        "topic": subject,
        "number_of_questions": 5,
    })

    assert "ADAPTIVE PLACEMENT QUIZ" in output
    assert len(get_question_numbers(output)) == 5

    quiz_id = extract_quiz_id(output)
    session = get_quiz_session(quiz_id)

    assert session is not None
    assert session["topic"] == subject.lower()
    assert len(session["questions"]) == 5


def test_adaptive_quiz_contains_valid_difficulties(isolated_database):
    output = adaptive_quiz_generator.invoke({
        "topic": "Java",
        "number_of_questions": 10,
    })

    quiz_id = extract_quiz_id(output)
    session = get_quiz_session(quiz_id)

    valid_difficulties = {"easy", "medium", "hard"}

    assert all(
        question["difficulty"] in valid_difficulties
        for question in session["questions"]
    )


def test_adaptive_quiz_rejects_invalid_subject(isolated_database):
    output = adaptive_quiz_generator.invoke({
        "topic": "C++",
        "number_of_questions": 5,
    })

    assert "Supported subjects" in output


def test_adaptive_quiz_rejects_invalid_question_count(isolated_database):
    output = adaptive_quiz_generator.invoke({
        "topic": "Python",
        "number_of_questions": 20,
    })

    assert "Choose between 1 and 10 questions" in output


# --------------------------------------------------
# QUIZ EVALUATION
# --------------------------------------------------

def create_test_quiz():
    questions = QUESTIONS["java"][:3]
    quiz_id = save_quiz_session("java", questions)
    return quiz_id, questions


def test_evaluate_all_correct_answers(isolated_database):
    quiz_id, questions = create_test_quiz()

    answers = ", ".join(
        f"{number}-{question['answer']}"
        for number, question in enumerate(questions, 1)
    )

    output = evaluate_quiz.invoke({
        "quiz_id": quiz_id,
        "answers": answers,
    })

    assert "Final score: 3/3" in output
    assert "Accuracy: 100.0%" in output
    assert "Quiz summary saved to SQLite." in output

    with sqlite3.connect(isolated_database) as connection:
        result = connection.execute(
            "SELECT total_questions, correct_answers, score_percent "
            "FROM quiz_results WHERE quiz_id = ?",
            (quiz_id,),
        ).fetchone()

        assert result == (3, 3, 100.0)

        count = connection.execute(
            "SELECT COUNT(*) FROM question_performance WHERE quiz_id = ?",
            (quiz_id,),
        ).fetchone()[0]

        assert count == 3


def test_evaluate_incorrect_answers(isolated_database):
    quiz_id, questions = create_test_quiz()

    answers = ", ".join(
        f"{number}-{'A' if question['answer'] != 'A' else 'B'}"
        for number, question in enumerate(questions, 1)
    )

    output = evaluate_quiz.invoke({
        "quiz_id": quiz_id,
        "answers": answers,
    })

    assert "Final score: 0/3" in output
    assert "Accuracy: 0.0%" in output


def test_evaluate_partial_answers(isolated_database):
    quiz_id, questions = create_test_quiz()

    answers = f"1-{questions[0]['answer']}"

    output = evaluate_quiz.invoke({
        "quiz_id": quiz_id,
        "answers": answers,
    })

    assert "Final score: 1/3" in output
    assert "Not answered" in output


def test_evaluate_rejects_unknown_quiz_id(isolated_database):
    output = evaluate_quiz.invoke({
        "quiz_id": "unknown-quiz-id",
        "answers": "1-A",
    })

    assert "Quiz session not found" in output


def test_evaluate_rejects_invalid_answer_format(isolated_database):
    quiz_id, _ = create_test_quiz()

    output = evaluate_quiz.invoke({
        "quiz_id": quiz_id,
        "answers": "one-A",
    })

    assert "Use the format" in output


def test_evaluate_rejects_duplicate_answers(isolated_database):
    quiz_id, _ = create_test_quiz()

    output = evaluate_quiz.invoke({
        "quiz_id": quiz_id,
        "answers": "1-A, 1-B",
    })

    assert "Duplicate answer" in output


def test_evaluate_rejects_invalid_question_number(isolated_database):
    quiz_id, _ = create_test_quiz()

    output = evaluate_quiz.invoke({
        "quiz_id": quiz_id,
        "answers": "10-A",
    })

    assert "Invalid question number" in output


# --------------------------------------------------
# DATABASE PERSISTENCE
# --------------------------------------------------

def test_quiz_session_persistence(isolated_database):
    questions = QUESTIONS["python"][:2]

    quiz_id = save_quiz_session("python", questions)
    retrieved = get_quiz_session(quiz_id)

    assert retrieved is not None
    assert retrieved["quiz_id"] == quiz_id
    assert retrieved["topic"] == "python"
    assert retrieved["questions"] == questions


def test_missing_quiz_session_returns_none(isolated_database):
    assert get_quiz_session("nonexistent-id") is None


# --------------------------------------------------
# NORMAL QUIZ EDGE CASES
# --------------------------------------------------

def test_normal_quiz_tracks_previous_question_history(isolated_database):
    previous_questions = QUESTIONS["java"][:3]

    save_quiz_session("java", previous_questions)

    output = quiz_generator.invoke({
        "topic": "Java",
        "number_of_questions": 5,
        "difficulty": "mixed",
    })

    assert "PLACEMENT QUIZ" in output
    assert len(get_question_numbers(output)) == 5


def test_normal_quiz_handles_insufficient_difficulty_questions(
    monkeypatch,
    isolated_database,
):
    limited_questions = [
        question
        for question in QUESTIONS["java"]
        if question["difficulty"] == "easy"
    ][:1]

    monkeypatch.setitem(
        quiz_module.QUESTIONS,
        "java",
        limited_questions,
    )

    output = quiz_generator.invoke({
        "topic": "Java",
        "number_of_questions": 2,
        "difficulty": "easy",
    })

    assert "Only 1 easy questions are available" in output


def test_normal_quiz_handles_session_storage_failure(
    monkeypatch,
    isolated_database,
):
    def fail_to_save(*args, **kwargs):
        raise RuntimeError("Database unavailable")

    monkeypatch.setattr(
        quiz_module,
        "save_quiz_session",
        fail_to_save,
    )

    output = quiz_generator.invoke({
        "topic": "Java",
        "number_of_questions": 5,
        "difficulty": "mixed",
    })

    assert "Could not create quiz session" in output
    assert "Database unavailable" in output


def record_topic_performance(
    subject,
    question_topic,
    correct_count,
    total=3,
):
    questions = [
        {
            "question": f"{question_topic} question {i}",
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


# --------------------------------------------------
# ADAPTIVE QUIZ EDGE CASES
# --------------------------------------------------

def test_adaptive_quiz_handles_insufficient_questions(
    monkeypatch,
    isolated_database,
):
    monkeypatch.setitem(
        quiz_module.QUESTIONS,
        "java",
        QUESTIONS["java"][:2],
    )

    output = adaptive_quiz_generator.invoke({
        "topic": "Java",
        "number_of_questions": 5,
    })

    assert "Only 2 questions are available" in output


def test_adaptive_quiz_handles_session_storage_failure(
    monkeypatch,
    isolated_database,
):
    def fail_to_save(*args, **kwargs):
        raise RuntimeError("Database unavailable")

    monkeypatch.setattr(
        quiz_module,
        "save_quiz_session",
        fail_to_save,
    )

    output = adaptive_quiz_generator.invoke({
        "topic": "Java",
        "number_of_questions": 5,
    })

    assert "Could not create adaptive quiz" in output
    assert "Database unavailable" in output


def test_adaptive_quiz_uses_weak_topic_priority(isolated_database):
    record_topic_performance("java", "Collections", 0, 3)

    output = adaptive_quiz_generator.invoke({
        "topic": "Java",
        "number_of_questions": 5,
    })

    quiz_id = extract_quiz_id(output)
    session = get_quiz_session(quiz_id)

    assert "Weak topics: 1" in output
    assert any(
        question["topic"] == "Collections"
        for question in session["questions"]
    )


def test_adaptive_quiz_uses_developing_topic_priority(isolated_database):
    record_topic_performance("java", "Collections", 2, 3)

    output = adaptive_quiz_generator.invoke({
        "topic": "Java",
        "number_of_questions": 5,
    })

    quiz_id = extract_quiz_id(output)
    session = get_quiz_session(quiz_id)

    assert "Developing topics: 1" in output
    assert any(
        question["topic"] == "Collections"
        for question in session["questions"]
    )


def test_adaptive_quiz_uses_strong_topic_priority(isolated_database):
    record_topic_performance("java", "Collections", 3, 3)

    output = adaptive_quiz_generator.invoke({
        "topic": "Java",
        "number_of_questions": 5,
    })

    quiz_id = extract_quiz_id(output)
    session = get_quiz_session(quiz_id)

    assert "Strong topics: 1" in output
    assert any(
        question["topic"] == "Collections"
        for question in session["questions"]
    )
