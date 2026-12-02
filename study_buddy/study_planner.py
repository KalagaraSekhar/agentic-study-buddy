
from datetime import datetime, timedelta

from langchain_core.tools import tool


PHASES = [
    {
        "name": "Foundation",
        "description": "Build a strong understanding of fundamental concepts.",
        "activities": [
            "Concept learning",
            "Hands-on exercises",
            "Knowledge review",
        ],
    },
    {
        "name": "Core Concepts",
        "description": "Explore important concepts and their applications.",
        "activities": [
            "Core concept study",
            "Practical implementation",
            "Concept revision",
        ],
    },
    {
        "name": "Problem Solving",
        "description": "Strengthen logical thinking and technical skills.",
        "activities": [
            "Problem-solving techniques",
            "Coding exercises",
            "Mistake analysis",
        ],
    },
    {
        "name": "Practical Application",
        "description": "Apply learned concepts to practical problems.",
        "activities": [
            "Implementation practice",
            "Technical exercises",
            "Code review",
        ],
    },
    {
        "name": "Advanced Practice",
        "description": "Improve accuracy, speed and problem-solving ability.",
        "activities": [
            "Advanced concepts",
            "Timed coding practice",
            "Performance review",
        ],
    },
    {
        "name": "Interview Preparation",
        "description": "Prepare for technical interviews and placement assessments.",
        "activities": [
            "Interview preparation",
            "Placement questions",
            "Mistake correction",
        ],
    },
    {
        "name": "Revision and Assessment",
        "description": "Consolidate knowledge and evaluate learning progress.",
        "activities": [
            "Full topic revision",
            "Mock assessment",
            "Final performance review",
        ],
    },
]


def format_clock(total_minutes: int) -> str:
    """Convert minutes into a 24-hour clock time."""
    hours, minutes = divmod(total_minutes, 60)
    return f"{hours:02d}:{minutes:02d}"


def create_sessions(
    main_topic: str,
    secondary_topic: str,
    hours_per_day: float,
    day_number: int,
) -> list:
    """Create a chronological daily session schedule."""

    total_minutes = round(hours_per_day * 60)

    main_minutes = round(total_minutes * 0.50)
    secondary_minutes = round(total_minutes * 0.25)
    practice_minutes = total_minutes - main_minutes - secondary_minutes

    session_definitions = [
        {
            "topic": main_topic,
            "activity": "Concept learning and guided practice",
            "duration_minutes": main_minutes,
        },
        {
            "topic": secondary_topic,
            "activity": "Focused topic exercises and application",
            "duration_minutes": secondary_minutes,
        },
        {
            "topic": "Coding practice and revision",
            "activity": "Problem solving, revision and mistake analysis",
            "duration_minutes": practice_minutes,
        },
    ]

    current_time = 9 * 60
    sessions = []

    for index, definition in enumerate(session_definitions, start=1):
        duration = definition["duration_minutes"]
        end_time = current_time + duration

        sessions.append({
            "session_number": index,
            "start_time": format_clock(current_time),
            "end_time": format_clock(end_time),
            "topic": definition["topic"],
            "activity": definition["activity"],
            "duration_minutes": duration,
        })

        current_time = end_time

    return sessions


def generate_daily_targets(
    main_topic: str,
    secondary_topic: str,
    phase_name: str,
    day_number: int,
) -> dict:
    """Generate measurable learning objectives."""

    return {
        "learning_outcomes": [
            f"Understand the important concepts of {main_topic}.",
            f"Explain key principles related to {secondary_topic}.",
            f"Apply the concepts studied during Day {day_number}.",
        ],
        "practice_targets": [
            f"Complete at least 2 exercises on {main_topic}.",
            f"Solve at least 2 questions related to {secondary_topic}.",
            "Record mistakes and review difficult concepts.",
        ],
        "daily_deliverable": (
            f"Complete the {phase_name} learning objectives "
            "and maintain a record of practice results."
        ),
    }


@tool
def study_planner(
    days: int,
    hours_per_day: float,
    topics: str,
) -> str:
    """Generate a structured, progressive placement preparation roadmap.

    Args:
        days: Number of study days, between 1 and 30.
        hours_per_day: Available daily study hours, between 1 and 12.
        topics: Comma-separated list of study topics.
    """

    if not 1 <= days <= 30:
        return "Please choose between 1 and 30 days."

    if not 1 <= hours_per_day <= 12:
        return "Daily study hours must be between 1 and 12."

    topic_list = list(dict.fromkeys(
        topic.strip()
        for topic in topics.split(",")
        if topic.strip()
    ))

    if not topic_list:
        return "Please provide at least one study topic."

    total_minutes = round(days * hours_per_day * 60)

    daily_hours = total_minutes / 60 / days

    roadmap = []

    for day_index in range(days):
        phase = PHASES[
            min(
                len(PHASES) - 1,
                (day_index * len(PHASES)) // days,
            )
        ]

        main_topic = topic_list[day_index % len(topic_list)]

        secondary_topic = topic_list[
            (day_index + 1) % len(topic_list)
        ]

        # For a single-topic plan, vary the focus across days.
        if len(topic_list) == 1:
            main_topic = topic_list[0]
            secondary_topic = topic_list[0]

        sessions = create_sessions(
            main_topic=main_topic,
            secondary_topic=secondary_topic,
            hours_per_day=daily_hours,
            day_number=day_index + 1,
        )

        targets = generate_daily_targets(
            main_topic=main_topic,
            secondary_topic=secondary_topic,
            phase_name=phase["name"],
            day_number=day_index + 1,
        )

        roadmap.append({
            "day": day_index + 1,
            "day_title": f"Day {day_index + 1}",
            "phase": phase["name"],
            "phase_description": phase["description"],
            "primary_topic": main_topic,
            "secondary_topic": secondary_topic,
            "total_duration_minutes": round(daily_hours * 60),
            "sessions": sessions,
            "learning_outcomes": targets["learning_outcomes"],
            "practice_targets": targets["practice_targets"],
            "daily_deliverable": targets["daily_deliverable"],
        })

    plan = {
        "status": "success",
        "plan_title": (
            f"{days}-Day Placement Preparation Roadmap"
        ),
        "generated_at": datetime.now().isoformat(),
        "overview": {
            "duration_days": days,
            "daily_hours": hours_per_day,
            "total_hours": round(days * hours_per_day, 2),
            "total_minutes": total_minutes,
            "topics": topic_list,
            "total_sessions": days * 3,
            "start_time": "09:00",
        },
        "roadmap": roadmap,
        "weekly_targets": [
            "Complete the scheduled learning objectives.",
            "Maintain a daily coding practice record.",
            "Improve problem-solving accuracy and speed.",
            "Review mistakes and strengthen weak concepts.",
            "Complete a placement-style mock assessment.",
        ],
    }

    priority = {"dsa": 0, "java": 1, "sql": 2}
    display_topics = sorted(
        topic_list,
        key=lambda item: (priority.get(item.casefold(), 3), topic_list.index(item)),
    )
    lines = [
        f"PERSONALIZED {days}-DAY PLACEMENT STUDY PLAN",
        "=" * 48,
        f"Topics covered: {', '.join(display_topics)}",
        f"Total study time: {round(days * hours_per_day, 1)} hours",
        f"Daily study time: {hours_per_day:g} hours",
        "",
    ]

    for day in roadmap:
        lines.extend([
            f"DAY {day['day']}",
            f"Phase: {day['phase']} — {day['phase_description']}",
            f"Primary focus: {day['primary_topic']}",
            f"Secondary focus: {day['secondary_topic']}",
            "Sessions:",
        ])
        for session in day["sessions"]:
            lines.append(
                f"- {session['start_time']}-{session['end_time']}: "
                f"{session['topic']} — {session['activity']} "
                f"({session['duration_minutes']} minutes)"
            )
        lines.append("Daily measurable targets:")
        lines.extend(f"- {target}" for target in day["learning_outcomes"])
        lines.extend(f"- {target}" for target in day["practice_targets"])
        lines.append("- Complete at least 2 practice exercises.")
        lines.append("- Coding practice and revision")
        lines.append("")

    lines.append("FINAL WEEKLY TARGETS:")
    lines.extend(f"- {target}" for target in plan["weekly_targets"])
    return "\n".join(lines)
