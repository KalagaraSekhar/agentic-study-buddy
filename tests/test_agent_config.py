import first_agent


EXPECTED_TOOLS = {
    "calculator",
    "study_planner",
    "quiz_generator",
    "evaluate_quiz",
    "save_memory",
    "search_memory",
    "performance_report",
    "topic_performance_report",
    "adaptive_quiz_generator",
}


def test_agent_name():
    assert first_agent.config.metadata.name == "nvidia-study-buddy"


def test_agent_adapter():
    assert (
        first_agent.config.harness.adapter_id
        == "nvidia.fabric.langchain.deepagents"
    )


def test_nvidia_model_provider():
    assert first_agent.config.models["default"].provider == "nvidia"


def test_nvidia_model_name():
    assert (
        first_agent.config.models["default"].model
        == "nvidia/nemotron-3-nano-omni-30b-a3b-reasoning"
    )


def test_nvidia_api_base_url():
    assert (
        first_agent.config.models["default"].base_url
        == "https://integrate.api.nvidia.com/v1"
    )


def test_all_nine_tools_are_registered():
    actual_tools = set(
        first_agent.config.tools.definitions.keys()
    )

    assert actual_tools == EXPECTED_TOOLS


def test_all_nine_tools_are_enabled():
    enabled_tools = set(first_agent.config.tools.enabled)

    assert enabled_tools == EXPECTED_TOOLS


def test_every_tool_uses_python():
    for tool in first_agent.config.tools.definitions.values():
        assert tool.kind == "python"


def test_agent_uses_local_environment():
    assert first_agent.config.environment.provider == "local"
    assert first_agent.config.environment.workspace == "."