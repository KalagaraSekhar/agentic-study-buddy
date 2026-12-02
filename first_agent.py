
import asyncio
from uuid import uuid4
import re

from study_buddy.memory import search_memory
from study_buddy.study_planner import study_planner
from study_buddy.performance import performance_report
from study_buddy.performance import topic_performance_report
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent
load_dotenv(PROJECT_ROOT / ".env", override=True)

from nemo_fabric import (
    EnvironmentConfig,
    Fabric,
    FabricConfig,
    HarnessConfig,
    MetadataConfig,
    ModelConfig,
    RunRequest,
    ToolsConfig,
    ToolDefinitionConfig,
    InstructionsConfig,
    InstructionConfig,
)

from study_buddy.instructions import STUDY_BUDDY_INSTRUCTIONS


# ==========================================
# 1. NVIDIA AGENTIC STUDY BUDDY CONFIGURATION
# ==========================================

config = FabricConfig(
    metadata=MetadataConfig(
        name="nvidia-study-buddy"
    ),

    harness=HarnessConfig(
        adapter_id="nvidia.fabric.langchain.deepagents"
    ),

    instructions=InstructionsConfig(
        system=InstructionConfig(
            content=STUDY_BUDDY_INSTRUCTIONS,
            mode="replace",
        )
    ),

    models={
        "default": ModelConfig(
            provider="nvidia",
            model="nvidia/nemotron-3-nano-omni-30b-a3b-reasoning",
            api_key_env="NVIDIA_API_KEY",
            base_url="https://integrate.api.nvidia.com/v1",
            temperature=0.6,
            max_tokens=2048,
        )
    },

    environment=EnvironmentConfig(
        provider="local",
        workspace="."
    ),

    # ==========================================
    # 2. REGISTER NINE CUSTOM PYTHON TOOLS
    # ==========================================

    tools=ToolsConfig(
        definitions={

            "calculator": ToolDefinitionConfig(
                kind="python",
                ref="study_buddy.calculator:calculator",
            ),

            "study_planner": ToolDefinitionConfig(
                kind="python",
                ref="study_buddy.study_planner:study_planner",
            ),

            "quiz_generator": ToolDefinitionConfig(
                kind="python",
                ref="study_buddy.quiz_generator:quiz_generator",
            ),

            "evaluate_quiz": ToolDefinitionConfig(
                kind="python",
                ref="study_buddy.quiz_generator:evaluate_quiz",
            ),

            "save_memory": ToolDefinitionConfig(
    kind="python",
    ref="study_buddy.memory:save_memory",
),
"search_memory": ToolDefinitionConfig(
    kind="python",
    ref="study_buddy.memory:search_memory",
),
"performance_report": ToolDefinitionConfig(
    kind="python",
    ref="study_buddy.performance:performance_report",
),
"topic_performance_report": ToolDefinitionConfig(
    kind="python",
    ref="study_buddy.performance:topic_performance_report",
),
"adaptive_quiz_generator": ToolDefinitionConfig(
    kind="python",
    ref="study_buddy.quiz_generator:adaptive_quiz_generator",
),
        },

        enabled=[
            "calculator",
            "study_planner",
            "quiz_generator",
            "evaluate_quiz",
            "save_memory",
            "search_memory",
            "performance_report",
            "topic_performance_report",
            "adaptive_quiz_generator",
        ],
    ),
)


# ==========================================
# API-SPECIFIC AGENT CONFIGURATION
# ==========================================

api_config = config.model_copy(
    update={
        "tools": ToolsConfig(
            definitions={
                "calculator": ToolDefinitionConfig(
                    kind="python",
                    ref="study_buddy.calculator:calculator",
                ),
                "study_planner": ToolDefinitionConfig(
                    kind="python",
                    ref="study_buddy.study_planner:study_planner",
                ),
            },
            enabled=[
                "calculator",
                "study_planner",
            ],
        )
    }
)



# ==========================================
# 3. CONVERSATIONAL AGENT
# ==========================================

# ==========================================
# STUDY PLAN REQUEST DETECTION
# ==========================================

def extract_study_plan_request(user_input):
    """Extract study-plan parameters from the user's message."""

    if not re.search(
        r"\b(study plan|study schedule|placement plan)\b",
        user_input,
        re.IGNORECASE,
    ):
        return None

    days_match = re.search(
        r"\b(\d{1,2})\s*[- ]?days?\b",
        user_input,
        re.IGNORECASE,
    )

    if not days_match:
        days_match = re.search(
            r"\bdays?\s*[:=]\s*(\d{1,2})\b",
            user_input,
            re.IGNORECASE,
        )

    hours_match = re.search(
        r"\b(\d+(?:\.\d+)?)\s*(?:hours?|hrs?)\s*(?:per|/)\s*day\b",
        user_input,
        re.IGNORECASE,
    )

    if not hours_match:
        hours_match = re.search(
            r"\bdaily study hours\s*[:=]\s*(\d+(?:\.\d+)?)",
            user_input,
            re.IGNORECASE,
        )

    topics_match = re.search(
        r"^\s*(?:study\s+)?topics\s*:\s*(.+)$",
        user_input,
        re.IGNORECASE | re.MULTILINE,
    )

    if not days_match or not hours_match or not topics_match:
        return None

    return {
        "days": int(days_match.group(1)),
        "hours_per_day": float(hours_match.group(1)),
        "topics": topics_match.group(1).strip(),
    }

def detect_performance_request(user_input):
    """Identify the type of performance analysis requested."""

    text = user_input.lower()

    complete_patterns = [
        r"\bcomplete\b.*\b(performance|analysis|report)\b",
        r"\boverall\b.*\b(performance|analysis|report)\b",
        r"\bfull\b.*\b(performance|analysis|report)\b",
        r"\ball\b.*\b(quiz|performance)\b.*\b(history|analysis|report)\b",
    ]

    topic_patterns = [
        r"\btopic[- ]wise\b",
        r"\bweak topics?\b",
        r"\bwhich topics\b",
        r"\btopics?.*\b(practice|improve|weak|accuracy)\b",
        r"\btopic.*performance\b",
    ]

    subject_patterns = [
        r"\bquiz history\b",
        r"\bsubject[- ]wise\b",
        r"\bsubject performance\b",
        r"\bquiz scores?\b",
        r"\boverall accuracy\b",
        r"\bquiz performance\b",
    ]

    if any(re.search(pattern, text) for pattern in complete_patterns):
        return "complete"

    if any(re.search(pattern, text) for pattern in topic_patterns):
        return "topic"

    if any(re.search(pattern, text) for pattern in subject_patterns):
        return "subject"

    return None

def read_multiline_input():
    """Read a complete multiline request until END is entered."""

    print("\nYou (type END on a new line to submit):")

    lines = []

    while True:
        try:
            line = input()

            if line.strip().upper() == "END":
                break

            lines.append(line)

        except EOFError:
            break

    return "\n".join(lines).strip()

async def main():

    fabric = Fabric()

    print("\n" + "=" * 55)
    print("          NVIDIA AGENTIC STUDY BUDDY")
    print("=" * 55)

    print("\nWelcome! Your AI Study Buddy is ready.")
    print("\nAvailable capabilities:")
    print("1. Calculator")
    print("2. Personalized Study Planner")
    print("3. Placement Quiz Generator")
    print("4. Quiz Evaluator")
    print("5. Performance Analysis")

    print("\nType 'exit' or 'quit' to stop.")
    print("-" * 55)

    # ==========================================
    # 4. CONTINUOUS USER INPUT
    # ==========================================

    while True:

        try:
            user_input = read_multiline_input()

            if user_input.lower() in ("exit", "quit"):
                print("\nStudy Buddy: Keep learning and keep growing!")
                print("Goodbye!")
                break

            if not user_input:
                continue


                        # ==========================================
            # DETERMINISTIC STUDY PLAN WORKFLOW
            # ==========================================

            plan_request = extract_study_plan_request(user_input)

            if plan_request:

                print("\nStudy Buddy: Retrieving your learning profile...")

                memory_result = search_memory.invoke({
                    "query": "preferences goals completed_topics weak_topics"
                })

                print("\n--- RETRIEVED STUDENT MEMORY ---")
                print(memory_result)

                print("\nStudy Buddy: Generating your study plan...")

                plan_result = study_planner.invoke(plan_request)

                print("\n" + "=" * 55)
                print("PERSONALIZED STUDY PLAN")
                print("=" * 55)
                print(plan_result)

                print("\n--- DETERMINISTIC EXECUTION SUMMARY ---")
                print("Tool: search_memory")
                print("Arguments: preferences, goals, completed_topics, weak_topics")
                print("Tool: study_planner")
                print("Arguments:", plan_request)
                print("Status: Completed")
                print("=" * 55)

                continue

                        # ==========================================
            # DETERMINISTIC PERFORMANCE ANALYSIS
            # ==========================================

            performance_request = detect_performance_request(user_input)

            if performance_request:

                print("\nStudy Buddy: Analyzing your saved quiz performance...")

                print("\n" + "=" * 55)
                print("STUDENT PERFORMANCE ANALYSIS")
                print("=" * 55)

                if performance_request in ("subject", "complete"):

                    subject_result = performance_report.invoke({})

                    print("\n--- SUBJECT-LEVEL PERFORMANCE ---")
                    print(subject_result)

                if performance_request in ("topic", "complete"):

                    topic_match = re.search(
                        r"\b(?:for|in)\s+(Java|Python|SQL)\b",
                        user_input,
                        re.IGNORECASE,
                    )

                    if topic_match:
                        topic_result = topic_performance_report.invoke({
                            "topic": topic_match.group(1)
                        })
                    else:
                        topic_result = topic_performance_report.invoke({})

                    print("\n--- TOPIC-LEVEL PERFORMANCE ---")
                    print(topic_result)

                print("\n--- DETERMINISTIC EXECUTION SUMMARY ---")

                if performance_request == "complete":
                    print("Tool: performance_report")
                    print("Tool: topic_performance_report")

                elif performance_request == "topic":
                    print("Tool: topic_performance_report")

                else:
                    print("Tool: performance_report")

                print("Status: Completed")
                print("=" * 55)

                continue

            # ==========================================
            # 5. EXECUTE AGENT
            # ==========================================

            result = await fabric.run(
                config,

                request=RunRequest(
                    input=user_input,
                    request_id=str(uuid4()),
                ),
            )

            print("\n" + "-" * 55)

            if result.status == "succeeded":

                print("Study Buddy:\n")
                print(result.output.response)

                # ==========================================
                # 6. DISPLAY TOOL EXECUTION DETAILS
                # ==========================================

                output_data = result.output._data

                print("\n--- EXECUTION SUMMARY ---")

                print(
                    "Total Events:",
                    output_data.get("event_count", 0)
                )

                print(
                    "Total Messages:",
                    output_data.get("message_count", 0)
                )

                print("\nExecuted Nodes:")

                for event in output_data.get("events", ()):
                    print(" -", event.get("nodes", ()))

                print("\nTool Calls:")

                tool_found = False

                for message in output_data.get("messages", ()):

                    for tool_call in message.get("tool_calls", ()):

                        tool_found = True

                        print(
                            "Tool:",
                            tool_call.get("name")
                        )

                        print(
                            "Arguments:",
                            dict(tool_call.get("args", {}))
                        )

                if not tool_found:
                    print("No tools were called in this request.")

            else:

                print("Agent execution failed.")
                print("Error:", result.error)

            print("-" * 55)

        except KeyboardInterrupt:

            print("\n\nStudy Buddy stopped by user.")
            break

        except Exception as error:

            print("\nExecution Error:", error)


# ==========================================
# 7. APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":
    asyncio.run(main())
