import pytest

from first_agent import (
    extract_study_plan_request,
    detect_performance_request,
)


# STUDY PLAN ROUTING TESTS

def test_extract_study_plan_request():
    result = extract_study_plan_request(
        "Create a 7-day study plan with 3 hours per day.\n"
        "Topics: DSA, Java, SQL"
    )

    assert result == {
        "days": 7,
        "hours_per_day": 3.0,
        "topics": "DSA, Java, SQL",
    }


def test_extract_study_plan_with_decimal_hours():
    result = extract_study_plan_request(
        "Create a 5-day study plan with 2.5 hours per day.\n"
        "Topics: Python, SQL"
    )

    assert result["days"] == 5
    assert result["hours_per_day"] == 2.5


def test_extract_study_plan_with_days_first():
    result = extract_study_plan_request(
        "I need a placement plan for 10 days, "
        "4 hours per day.\nTopics: Java, DSA"
    )

    assert result["days"] == 10
    assert result["hours_per_day"] == 4.0


def test_extract_study_plan_returns_none_without_duration():
    result = extract_study_plan_request(
        "Create a study plan with 3 hours per day.\n"
        "Topics: Java, SQL"
    )

    assert result is None


def test_extract_study_plan_returns_none_without_hours():
    result = extract_study_plan_request(
        "Create a 7-day study plan.\nTopics: Java, SQL"
    )

    assert result is None


def test_extract_study_plan_returns_none_without_topics():
    result = extract_study_plan_request(
        "Create a 7-day study plan with 3 hours per day."
    )

    assert result is None


def test_extract_study_plan_ignores_unrelated_request():
    result = extract_study_plan_request(
        "Explain the difference between Python and Java."
    )

    assert result is None


# PERFORMANCE REQUEST ROUTING TESTS

@pytest.mark.parametrize(
    "user_input",
    [
        "Show my complete performance report",
        "Show my overall performance analysis",
        "Give me a full performance report",
    ],
)
def test_detect_complete_performance_request(user_input):
    assert detect_performance_request(user_input) == "complete"


@pytest.mark.parametrize(
    "user_input",
    [
        "Show my weak topics",
        "Give me topic-wise performance",
        "Which topics should I practice?",
        "Show Java topic performance",
    ],
)
def test_detect_topic_performance_request(user_input):
    assert detect_performance_request(user_input) == "topic"


@pytest.mark.parametrize(
    "user_input",
    [
        "Show my quiz history",
        "Show my subject-wise performance",
        "What are my quiz scores?",
        "Show my overall accuracy",
    ],
)
def test_detect_subject_performance_request(user_input):
    assert detect_performance_request(user_input) == "subject"


def test_detect_performance_returns_none_for_unrelated_request():
    assert detect_performance_request(
        "Explain binary search with an example."
    ) is None