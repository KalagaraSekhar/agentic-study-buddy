
import json
import sqlite3
from datetime import datetime, timezone

from study_buddy.auth import DATABASE_PATH


DEFAULT_SETTINGS = {
    "theme": "dark",
    "language": "English",
    "defaultSubject": "Python",
    "studyGoal": 2,
    "difficulty": "Intermediate",
    "dailyReminders": True,
    "quizNotifications": True,
    "progressNotifications": True,
    "soundEffects": False,
}


def get_settings_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_settings_database():
    with get_settings_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS user_settings (
                user_id INTEGER PRIMARY KEY,
                settings_json TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
                    ON DELETE CASCADE
            )
            """
        )


def get_user_settings(user_id: int) -> dict:
    with get_settings_connection() as connection:
        row = connection.execute(
            """
            SELECT settings_json, updated_at
            FROM user_settings
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchone()

    if row is None:
        return {
            "settings": DEFAULT_SETTINGS.copy(),
            "updated_at": None,
        }

    try:
        stored = json.loads(row["settings_json"])
    except (TypeError, json.JSONDecodeError):
        stored = {}

    settings = {**DEFAULT_SETTINGS, **stored}

    return {
        "settings": settings,
        "updated_at": row["updated_at"],
    }


def save_user_settings(user_id: int, settings: dict) -> dict:
    now = datetime.now(timezone.utc).isoformat()
    settings_json = json.dumps(settings)

    with get_settings_connection() as connection:
        connection.execute(
            """
            INSERT INTO user_settings (user_id, settings_json, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id)
            DO UPDATE SET
                settings_json = excluded.settings_json,
                updated_at = excluded.updated_at
            """,
            (user_id, settings_json, now),
        )

    return {
        "settings": settings,
        "updated_at": now,
    }


def reset_user_settings(user_id: int) -> dict:
    return save_user_settings(user_id, DEFAULT_SETTINGS.copy())
