import asyncio
from unittest.mock import Mock

import first_agent


class FakeFabric:
    async def run(self, *args, **kwargs):
        raise AssertionError(
            "Fabric should not run for deterministic requests."
        )


def run_agent(monkeypatch, inputs):
    monkeypatch.setattr(first_agent, "Fabric", FakeFabric)

    input_mock = Mock(side_effect=inputs)

    monkeypatch.setattr(
        first_agent,
        "read_multiline_input",
        input_mock,
    )

    asyncio.run(first_agent.main())


def test_study_plan_workflow(monkeypatch):
    memory_mock = Mock(return_value="Student memory retrieved")
    planner_mock = Mock(return_value="Study plan generated")

    monkeypatch.setattr(
        first_agent.search_memory,
        "func",
        memory_mock,
    )

    monkeypatch.setattr(
        first_agent.study_planner,
        "func",
        planner_mock,
    )

    run_agent(
        monkeypatch,
        [
            "Create a 7-day study plan with 3 hours per day.\n"
            "Topics: DSA, Java, SQL",
            "exit",
        ],
    )

    memory_mock.assert_called_once()
    planner_mock.assert_called_once_with(
        days=7,
        hours_per_day=3.0,
        topics="DSA, Java, SQL",
    )


def test_topic_performance_workflow(monkeypatch):
    topic_mock = Mock(return_value="Topic report generated")

    monkeypatch.setattr(
        first_agent.topic_performance_report,
        "func",
        topic_mock,
    )

    run_agent(
        monkeypatch,
        [
            "Show my weak topics",
            "exit",
        ],
    )

    topic_mock.assert_called_once_with(topic="")


def test_subject_performance_workflow(monkeypatch):
    subject_mock = Mock(return_value="Subject report generated")

    monkeypatch.setattr(
        first_agent.performance_report,
        "func",
        subject_mock,
    )

    run_agent(
        monkeypatch,
        [
            "Show my quiz history",
            "exit",
        ],
    )

    subject_mock.assert_called_once_with()


def test_complete_performance_workflow(monkeypatch):
    subject_mock = Mock(return_value="Subject report generated")
    topic_mock = Mock(return_value="Topic report generated")

    monkeypatch.setattr(
        first_agent.performance_report,
        "func",
        subject_mock,
    )

    monkeypatch.setattr(
        first_agent.topic_performance_report,
        "func",
        topic_mock,
    )

    run_agent(
        monkeypatch,
        [
            "Show my complete performance report",
            "exit",
        ],
    )

    subject_mock.assert_called_once_with()
    topic_mock.assert_called_once_with(topic="")



def test_topic_performance_with_subject(monkeypatch):
    topic_mock = Mock(return_value="Java topic report")

    monkeypatch.setattr(
        first_agent.topic_performance_report,
        "func",
        topic_mock,
    )

    run_agent(
        monkeypatch,
        [
            "Show my topic performance for Java",
            "exit",
        ],
    )

    topic_mock.assert_called_once_with(topic="Java")



def test_empty_input_continues(monkeypatch, capsys):
    run_agent(
        monkeypatch,
        [
            "",
            "exit",
        ],
    )

    output = capsys.readouterr().out

    assert "Study Buddy: Keep learning and keep growing!" in output
    assert "Goodbye!" in output



def test_read_multiline_input_until_end(monkeypatch):
    inputs = iter([
        "Create a study plan",
        "Topics: Java, SQL",
        "END",
    ])

    monkeypatch.setattr(
        "builtins.input",
        lambda: next(inputs),
    )

    result = first_agent.read_multiline_input()

    assert result == "Create a study plan\nTopics: Java, SQL"


def test_read_multiline_input_handles_eof(monkeypatch):
    inputs = iter([
        "Explain Python",
        "Explain Java",
    ])

    def fake_input():
        try:
            return next(inputs)
        except StopIteration:
            raise EOFError

    monkeypatch.setattr(
        "builtins.input",
        fake_input,
    )

    result = first_agent.read_multiline_input()

    assert result == "Explain Python\nExplain Java"



def test_keyboard_interrupt_handling(monkeypatch, capsys):
    monkeypatch.setattr(first_agent, "Fabric", FakeFabric)

    input_mock = Mock(
        side_effect=[
            KeyboardInterrupt,
        ]
    )

    monkeypatch.setattr(
        first_agent,
        "read_multiline_input",
        input_mock,
    )

    asyncio.run(first_agent.main())

    output = capsys.readouterr().out

    assert "Study Buddy stopped by user." in output
    input_mock.assert_called_once()
