from types import SimpleNamespace
from unittest.mock import Mock

import first_agent


class FakeFabric:
    def __init__(self, result=None, error=None):
        self.result = result
        self.error = error
        self.received_config = None
        self.received_request = None

    async def run(self, config, request):
        self.received_config = config
        self.received_request = request

        if self.error:
            raise self.error

        return self.result


def run_agent(monkeypatch, fake_fabric, inputs):
    monkeypatch.setattr(
        first_agent,
        "Fabric",
        lambda: fake_fabric,
    )

    monkeypatch.setattr(
        first_agent,
        "read_multiline_input",
        Mock(side_effect=inputs),
    )

    import asyncio
    asyncio.run(first_agent.main())


def test_fabric_successful_execution(monkeypatch, capsys):
    result = SimpleNamespace(
        status="succeeded",
        output=SimpleNamespace(
            response="The answer is 4.",
            _data={
                "event_count": 1,
                "message_count": 2,
                "events": [
                    {"nodes": ["agent", "calculator"]}
                ],
                "messages": [
                    {
                        "tool_calls": [
                            {
                                "name": "calculator",
                                "args": {"expression": "2 + 2"},
                            }
                        ]
                    }
                ],
            },
        ),
        error=None,
    )

    fake_fabric = FakeFabric(result=result)

    run_agent(
        monkeypatch,
        fake_fabric,
        ["Calculate 2 + 2", "exit"],
    )

    output = capsys.readouterr().out

    assert "The answer is 4." in output
    assert "Total Events: 1" in output
    assert "Total Messages: 2" in output
    assert "calculator" in output

    assert fake_fabric.received_config is first_agent.config
    assert fake_fabric.received_request.input == "Calculate 2 + 2"
    assert fake_fabric.received_request.request_id


def test_fabric_failed_execution(monkeypatch, capsys):
    result = SimpleNamespace(
        status="failed",
        output=None,
        error="Model execution failed",
    )

    fake_fabric = FakeFabric(result=result)

    run_agent(
        monkeypatch,
        fake_fabric,
        ["Explain binary search", "exit"],
    )

    output = capsys.readouterr().out

    assert "Agent execution failed." in output
    assert "Model execution failed" in output


def test_fabric_exception_handling(monkeypatch, capsys):
    fake_fabric = FakeFabric(
        error=RuntimeError("Fabric connection error")
    )

    run_agent(
        monkeypatch,
        fake_fabric,
        ["Explain Java OOP", "exit"],
    )

    output = capsys.readouterr().out

    assert "Execution Error:" in output
    assert "Fabric connection error" in output