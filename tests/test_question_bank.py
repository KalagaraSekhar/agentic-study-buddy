
from collections import Counter

import pytest

from study_buddy.quiz_generator import QUESTIONS


@pytest.mark.parametrize("subject", ["python", "java", "sql"])
def test_each_subject_has_50_questions(subject):
    assert len(QUESTIONS[subject]) == 50


@pytest.mark.parametrize("subject", ["python", "java", "sql"])
def test_questions_are_unique(subject):
    questions = QUESTIONS[subject]
    question_texts = [q["question"].strip().lower() for q in questions]

    assert len(question_texts) == len(set(question_texts))


@pytest.mark.parametrize("subject", ["python", "java", "sql"])
def test_each_question_has_four_options(subject):
    for question in QUESTIONS[subject]:
        assert len(question["options"]) == 4


@pytest.mark.parametrize("subject", ["python", "java", "sql"])
def test_every_answer_is_valid(subject):
    for question in QUESTIONS[subject]:
        assert question["answer"] in ["A", "B", "C", "D"]


@pytest.mark.parametrize("subject", ["python", "java", "sql"])
def test_every_question_has_required_fields(subject):
    required_fields = {
        "question",
        "options",
        "answer",
        "explanation",
        "topic",
        "difficulty",
    }

    for question in QUESTIONS[subject]:
        assert required_fields.issubset(question.keys())

        for field in required_fields:
            assert question[field] is not None
            assert str(question[field]).strip() != ""


@pytest.mark.parametrize("subject", ["python", "java", "sql"])
def test_difficulty_values_are_valid(subject):
    valid_difficulties = {"easy", "medium", "hard"}

    for question in QUESTIONS[subject]:
        assert question["difficulty"] in valid_difficulties


@pytest.mark.parametrize("subject", ["python", "java", "sql"])
def test_difficulty_distribution(subject):
    distribution = Counter(
        question["difficulty"]
        for question in QUESTIONS[subject]
    )

    assert sum(distribution.values()) == 50
    assert distribution["easy"] > 0
    assert distribution["medium"] > 0
    assert distribution["hard"] > 0


@pytest.mark.parametrize("subject", ["python", "java", "sql"])
def test_every_question_has_topic(subject):
    for question in QUESTIONS[subject]:
        assert isinstance(question["topic"], str)
        assert question["topic"].strip() != ""


def test_total_question_bank_size():
    total = sum(len(questions) for questions in QUESTIONS.values())

    assert total == 150


def test_supported_subjects():
    assert set(QUESTIONS.keys()) == {"python", "java", "sql"}
