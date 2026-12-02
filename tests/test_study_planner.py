import pytest

from study_buddy.study_planner import study_planner


def test_study_planner_generates_seven_day_plan():
    output = study_planner.invoke({
        "days": 7,
        "hours_per_day": 3,
        "topics": "DSA, Java, SQL",
    })

    assert "PERSONALIZED 7-DAY PLACEMENT STUDY PLAN" in output
    assert "DAY 1" in output
    assert "DAY 7" in output
    assert "Total study time: 21.0 hours" in output


def test_study_planner_generates_correct_number_of_days():
    output = study_planner.invoke({
        "days": 5,
        "hours_per_day": 2,
        "topics": "Python, SQL",
    })

    assert sum(
        1 for line in output.splitlines()
        if line.startswith("DAY ")
    ) == 5


def test_study_planner_rejects_zero_days():
    output = study_planner.invoke({
        "days": 0,
        "hours_per_day": 3,
        "topics": "Java",
    })

    assert "between 1 and 30 days" in output


def test_study_planner_rejects_more_than_30_days():
    output = study_planner.invoke({
        "days": 31,
        "hours_per_day": 3,
        "topics": "Java",
    })

    assert "between 1 and 30 days" in output


def test_study_planner_rejects_less_than_one_hour():
    output = study_planner.invoke({
        "days": 7,
        "hours_per_day": 0.5,
        "topics": "Java",
    })

    assert "between 1 and 12" in output


def test_study_planner_rejects_more_than_12_hours():
    output = study_planner.invoke({
        "days": 7,
        "hours_per_day": 13,
        "topics": "Java",
    })

    assert "between 1 and 12" in output


def test_study_planner_rejects_empty_topics():
    output = study_planner.invoke({
        "days": 7,
        "hours_per_day": 3,
        "topics": " , , ",
    })

    assert "at least one study topic" in output


def test_study_planner_removes_duplicate_topics():
    output = study_planner.invoke({
        "days": 2,
        "hours_per_day": 3,
        "topics": "Java, SQL, Java",
    })

    assert "Topics covered: Java, SQL" in output


def test_study_planner_prioritizes_dsa_and_java():
    output = study_planner.invoke({
        "days": 2,
        "hours_per_day": 3,
        "topics": "SQL, Java, DSA",
    })

    topics_line = next(
        line for line in output.splitlines()
        if line.startswith("Topics covered:")
    )

    assert topics_line.index("DSA") < topics_line.index("Java")
    assert topics_line.index("Java") < topics_line.index("SQL")


def test_study_planner_includes_daily_targets():
    output = study_planner.invoke({
        "days": 3,
        "hours_per_day": 2,
        "topics": "Python",
    })

    assert "Daily measurable targets:" in output
    assert "Complete at least 2 practice exercises" in output
    assert "Coding practice and revision" in output
    assert "FINAL WEEKLY TARGETS:" in output