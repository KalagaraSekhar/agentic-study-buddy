import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4
from langchain_core.tools import tool

from study_buddy.database import connect_database, is_postgres, is_database_error, is_integrity_error



PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATABASE_PATH = PROJECT_ROOT / "data" / "study_buddy_memory.db"



def get_connection():
    connection = connect_database(DATABASE_PATH)

    if is_postgres():
        connection.execute("""
            CREATE TABLE IF NOT EXISTS quiz_sessions (
                quiz_id TEXT PRIMARY KEY,
                topic TEXT NOT NULL,
                questions_json TEXT NOT NULL,
                user_id BIGINT REFERENCES users(id),
                created_at TEXT NOT NULL
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS quiz_results (
                id BIGSERIAL PRIMARY KEY,
                quiz_id TEXT NOT NULL UNIQUE REFERENCES quiz_sessions(quiz_id),
                topic TEXT NOT NULL,
                total_questions INTEGER NOT NULL,
                correct_answers INTEGER NOT NULL,
                score_percent DOUBLE PRECISION NOT NULL,
                submitted_answers TEXT NOT NULL,
                created_at TEXT NOT NULL,
                user_id BIGINT REFERENCES users(id)
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS question_performance (
                id BIGSERIAL PRIMARY KEY,
                quiz_id TEXT NOT NULL REFERENCES quiz_sessions(quiz_id),
                topic TEXT NOT NULL,
                question_topic TEXT NOT NULL,
                difficulty TEXT NOT NULL,
                question_number INTEGER NOT NULL,
                user_answer TEXT,
                correct_answer TEXT NOT NULL,
                is_correct INTEGER NOT NULL,
                user_id BIGINT REFERENCES users(id),
                created_at TEXT NOT NULL,
                UNIQUE (quiz_id, question_number)
            )
        """)
        return connection

    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("""
        CREATE TABLE IF NOT EXISTS quiz_sessions (
            quiz_id TEXT PRIMARY KEY,
            topic TEXT NOT NULL,
            questions_json TEXT NOT NULL,
            user_id INTEGER REFERENCES users(id),
            created_at TEXT NOT NULL
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_id TEXT NOT NULL UNIQUE,
            topic TEXT NOT NULL,
            total_questions INTEGER NOT NULL,
            correct_answers INTEGER NOT NULL,
            score_percent REAL NOT NULL,
            submitted_answers TEXT NOT NULL,
            created_at TEXT NOT NULL,
            user_id INTEGER REFERENCES users(id),
            FOREIGN KEY (quiz_id) REFERENCES quiz_sessions(quiz_id)
        )
    """)
    connection.execute("""
        CREATE TABLE IF NOT EXISTS question_performance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quiz_id TEXT NOT NULL,
            topic TEXT NOT NULL,
            question_topic TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            question_number INTEGER NOT NULL,
            user_answer TEXT,
            correct_answer TEXT NOT NULL,
            is_correct INTEGER NOT NULL,
            user_id INTEGER REFERENCES users(id),
            created_at TEXT NOT NULL,
            FOREIGN KEY (quiz_id) REFERENCES quiz_sessions(quiz_id),
            UNIQUE (quiz_id, question_number)
        )
    """)
    connection.commit()
    return connection



def save_quiz_session(topic, questions, user_id=None):
    """Save a quiz session and associate it with its owner."""

    quiz_id = str(uuid4())

    try:
        with get_connection() as connection:
            connection.execute(
                """
                INSERT INTO quiz_sessions
                (quiz_id, topic, questions_json, created_at, user_id)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    quiz_id,
                    topic.lower(),
                    json.dumps(questions),
                    datetime.now(timezone.utc).isoformat(),
                    user_id,
                ),
            )

        return quiz_id

    except Exception as error:
        if not is_database_error(error):
            raise
        raise RuntimeError(f"Could not save quiz session: {error}") from error


def get_quiz_session(quiz_id, user_id=None):
    """Retrieve a quiz only when it belongs to the requested user."""

    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT quiz_id, topic, questions_json
            FROM quiz_sessions
            WHERE quiz_id = ? AND user_id IS ?
            """,
            (quiz_id, user_id),
        ).fetchone()

    if not row:
        return None

    return {
        "quiz_id": row[0],
        "topic": row[1],
        "questions": json.loads(row[2]),
    }


def save_quiz_result(
    quiz_id,
    topic,
    total_questions,
    correct_answers,
    submitted_answers,
    question_records=None,
    user_id=None,
):
    """Save quiz results and individual question performance for its owner."""

    if total_questions <= 0:
        raise ValueError("Total questions must be positive.")

    score_percent = round(
        (correct_answers / total_questions) * 100, 2
    )

    question_records = question_records or []
    timestamp = datetime.now(timezone.utc).isoformat()

    try:
        with get_connection() as connection:

            session = connection.execute(
                """
                SELECT quiz_id
                FROM quiz_sessions
                WHERE quiz_id = ? AND user_id IS ?
                """,
                (quiz_id, user_id),
            ).fetchone()

            if session is None:
                raise ValueError(
                    "Quiz session not found or does not belong to this user."
                )

            connection.execute(
                """
                INSERT INTO quiz_results (
                    quiz_id,
                    topic,
                    total_questions,
                    correct_answers,
                    score_percent,
                    submitted_answers,
                    created_at,
                    user_id
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    quiz_id,
                    topic.lower(),
                    total_questions,
                    correct_answers,
                    score_percent,
                    json.dumps(submitted_answers),
                    timestamp,
                    user_id,
                ),
            )

            for record in question_records:
                connection.execute(
                    """
                    INSERT INTO question_performance (
                        quiz_id,
                        topic,
                        question_topic,
                        difficulty,
                        question_number,
                        user_answer,
                        correct_answer,
                        is_correct,
                        created_at,
                        user_id
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        quiz_id,
                        topic.lower(),
                        record["question_topic"],
                        record["difficulty"],
                        record["question_number"],
                        record["user_answer"],
                        record["correct_answer"],
                        int(record["is_correct"]),
                        timestamp,
                        user_id,
                    ),
                )

        return score_percent

    except ValueError:
        raise

    except Exception as error:
        if not is_integrity_error(error):
            if not is_database_error(error):
                raise
            raise RuntimeError(f"Could not save quiz performance: {error}") from error
        raise RuntimeError(
            "Quiz result or question performance already exists, "
            "or the quiz session is invalid."
        ) from error



def get_performance_history(topic=None, user_id=None):
    """Retrieve quiz history belonging only to the requested user."""

    query = """
        SELECT topic, total_questions, correct_answers,
               score_percent, created_at
        FROM quiz_results
        WHERE user_id IS ?
    """

    parameters = [user_id]

    if topic:
        query += " AND topic = ?"
        parameters.append(topic.strip().lower())

    query += " ORDER BY id DESC LIMIT 50"

    with get_connection() as connection:
        rows = connection.execute(
            query, parameters
        ).fetchall()

    return [
        {
            "topic": row[0],
            "total_questions": row[1],
            "correct_answers": row[2],
            "score_percent": row[3],
            "created_at": row[4],
        }
        for row in rows
    ]


def initialize_performance_database():
    with get_connection():
        pass

    return "Performance database initialized successfully."



def performance_report_for_user(user_id: int | None) -> str:
    """Generate an overall performance report for one user."""

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                topic,
                COUNT(*) AS attempts,
                SUM(total_questions) AS total_questions,
                SUM(correct_answers) AS correct_answers,
                ROUND(
                    SUM(correct_answers) * 100.0 /
                    NULLIF(SUM(total_questions), 0), 2
                ) AS accuracy
            FROM quiz_results
            WHERE user_id IS ?
            GROUP BY topic
            ORDER BY accuracy ASC
        """, (user_id,)).fetchall()

    if not rows:
        return "No quiz performance data available yet. Complete a quiz first."

    report = ["STUDENT PERFORMANCE REPORT", "=" * 35]

    for topic, attempts, total, correct, accuracy in rows:
        report.append(
            f"\nSubject: {topic.upper()}\n"
            f"Quiz attempts: {attempts}\n"
            f"Questions attempted: {total}\n"
            f"Correct answers: {correct}\n"
            f"Overall accuracy: {accuracy}%"
        )

        if attempts >= 3 and total >= 9:
            if accuracy < 50:
                recommendation = "Needs improvement — revise fundamentals and practice easier questions."
            elif accuracy < 75:
                recommendation = "Developing — practice more questions and review mistakes."
            else:
                recommendation = "Strong performance — try more challenging questions."
        else:
            recommendation = "Collect more quiz attempts before assessing this subject."

        report.append(f"Recommendation: {recommendation}")
        report.append("-" * 35)

    return "\n".join(report)


@tool
def performance_report() -> str:
    """Generate a performance report for unassigned CLI quiz records."""
    return performance_report_for_user(user_id=None)


def topic_performance_report_for_user(
    user_id: int | None,
    topic: str = "",
) -> str:
    """Analyze topic-level performance for one user."""

    query = """
        SELECT
            topic,
            question_topic,
            COUNT(*) AS questions_attempted,
            SUM(is_correct) AS correct_answers,
            ROUND(AVG(is_correct) * 100.0, 2) AS accuracy
        FROM question_performance
        WHERE user_id IS ?
    """

    parameters = [user_id]

    if topic.strip():
        query += " AND topic = ?"
        parameters.append(topic.strip().lower())

    query += """
        GROUP BY topic, question_topic
        ORDER BY accuracy ASC
    """

    with get_connection() as connection:
        rows = connection.execute(query, parameters).fetchall()

    if not rows:
        return "No question-level performance data available yet. Complete a quiz first."

    report = [
        "TOPIC-WISE PERFORMANCE ANALYSIS",
        "=" * 40
    ]

    for subject, question_topic, attempts, correct, accuracy in rows:
        report.append(
            f"\nSubject: {subject.upper()}\n"
            f"Topic: {question_topic}\n"
            f"Questions attempted: {attempts}\n"
            f"Correct answers: {correct}\n"
            f"Accuracy: {accuracy}%"
        )

        if attempts < 3:
            status = "Insufficient data — attempt at least 3 questions."
        elif accuracy < 60:
            status = "Needs improvement — revise this topic and practice more."
        elif accuracy < 80:
            status = "Developing — review mistakes and continue practicing."
        else:
            status = "Strong — try more challenging questions."

        report.append(f"Assessment: {status}")
        report.append("-" * 40)

    return "\n".join(report)


@tool
def topic_performance_report(topic: str = "") -> str:
    """Analyze topic-level performance for unassigned CLI quiz records."""
    return topic_performance_report_for_user(
        user_id=None,
        topic=topic,
    )


def performance_dashboard_for_user(user_id: int) -> dict:
    """Return structured quiz analytics for one authenticated user."""

    with get_connection() as connection:
        summary = connection.execute(
            """
            SELECT
                COUNT(*) AS total_quizzes,
                COALESCE(SUM(total_questions), 0) AS total_questions,
                COALESCE(SUM(correct_answers), 0) AS correct_answers,
                COALESCE(
                    ROUND(
                        SUM(correct_answers) * 100.0 /
                        NULLIF(SUM(total_questions), 0),
                        2
                    ),
                    0
                ) AS overall_accuracy,
                COUNT(DISTINCT topic) AS subjects_practiced
            FROM quiz_results
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

        subject_rows = connection.execute(
            """
            SELECT
                topic,
                COUNT(*) AS quiz_attempts,
                SUM(total_questions) AS total_questions,
                SUM(correct_answers) AS correct_answers,
                COALESCE(
                    ROUND(
                        SUM(correct_answers) * 100.0 /
                        NULLIF(SUM(total_questions), 0),
                        2
                    ),
                    0
                ) AS accuracy
            FROM quiz_results
            WHERE user_id = ?
            GROUP BY topic
            ORDER BY accuracy DESC
            """,
            (user_id,),
        ).fetchall()

        recent_rows = connection.execute(
            """
            SELECT
                topic,
                total_questions,
                correct_answers,
                score_percent,
                created_at
            FROM quiz_results
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT 5
            """,
            (user_id,),
        ).fetchall()

    return {
        "total_quizzes": summary[0],
        "total_questions": summary[1],
        "correct_answers": summary[2],
        "overall_accuracy": summary[3],
        "subjects_practiced": summary[4],
        "subjects": [
            {
                "topic": row[0],
                "quiz_attempts": row[1],
                "total_questions": row[2],
                "correct_answers": row[3],
                "accuracy": row[4],
            }
            for row in subject_rows
        ],
        "recent_quizzes": [
            {
                "topic": row[0],
                "total_questions": row[1],
                "correct_answers": row[2],
                "score_percent": row[3],
                "created_at": row[4],
            }
            for row in recent_rows
        ],
    }


if __name__ == "__main__":
    print("Performance database initialized:")
    print(initialize_performance_database())
