
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, VerificationError

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "study_buddy_memory.db"

password_hasher = PasswordHasher()


def get_auth_connection():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_auth_database():
    with get_auth_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

    return "Authentication database initialized successfully."


def register_user(username: str, email: str, password: str):
    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        raise ValueError("All fields are required.")

    if len(username) < 3 or len(username) > 50:
        raise ValueError("Username must contain 3 to 50 characters.")

    if len(email) > 254 or "@" not in email:
        raise ValueError("Please provide a valid email address.")

    if len(password) < 8 or len(password) > 128:
        raise ValueError("Password must contain 8 to 128 characters.")

    password_hash = password_hasher.hash(password)

    try:
        with get_auth_connection() as connection:
            cursor = connection.execute(
                """
                INSERT INTO users (
                    username, email, password_hash, created_at
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    username,
                    email,
                    password_hash,
                    datetime.now(timezone.utc).isoformat(),
                ),
            )

            user_id = cursor.fetchone()["id"] if is_postgres() else cursor.lastrowid

        return {
            "id": user_id,
            "username": username,
            "email": email,
        }

    except sqlite3.IntegrityError as error:
        raise ValueError(
            "Username or email is already registered."
        ) from error


def authenticate_user(email: str, password: str):
    email = email.strip().lower()

    with get_auth_connection() as connection:
        user = connection.execute(
            """
            SELECT id, username, email, password_hash
            FROM users
            WHERE email = ?
            """,
            (email,),
        ).fetchone()

    if user is None:
        return None

    try:
        password_hasher.verify(user["password_hash"], password)

        if password_hasher.check_needs_rehash(user["password_hash"]):
            updated_hash = password_hasher.hash(password)

            with get_auth_connection() as connection:
                connection.execute(
                    "UPDATE users SET password_hash = ? WHERE id = ?",
                    (updated_hash, user["id"]),
                )

        return {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
        }

    except (VerifyMismatchError, VerificationError):
        return None


if __name__ == "__main__":
    print(initialize_auth_database())
