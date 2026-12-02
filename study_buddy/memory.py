
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

from langchain_core.tools import tool

from study_buddy.database import connect_database, is_postgres, is_database_error, is_database_error


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATABASE_PATH = PROJECT_ROOT / "data" / "study_buddy_memory.db"


def get_connection():
    """Create a connection to the persistent SQLite database."""

    return connect_database(DATABASE_PATH)


# ==========================================
# DATABASE MIGRATION
# ==========================================

def initialize_memory_database():
    """
    Initialize or migrate the student memory database.

    Removes the old global UNIQUE(category, information)
    constraint and replaces it with user-specific uniqueness.

    Existing records are preserved.
    Historical records without an owner remain NULL.
    """

    if is_postgres():
        with get_connection() as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS student_memories (
                    id BIGSERIAL PRIMARY KEY,
                    category TEXT NOT NULL,
                    information TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    user_id BIGINT REFERENCES users(id),
                    UNIQUE(user_id, category, information)
                )
            """)
            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_student_memories_user_id
                ON student_memories(user_id)
            """)
            connection.execute("""
                CREATE INDEX IF NOT EXISTS idx_student_memories_user_category
                ON student_memories(user_id, category)
            """)
        return "Student memory database initialized successfully."

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS student_memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                information TEXT NOT NULL,
                created_at TEXT NOT NULL,
                user_id INTEGER REFERENCES users(id),
                UNIQUE(user_id, category, information)
            )
        """)

        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(student_memories)"
            ).fetchall()
        }

        # Detect the old global unique constraint.
        unique_indexes = connection.execute(
            "PRAGMA index_list(student_memories)"
        ).fetchall()

        old_global_constraint = False

        for index in unique_indexes:
            if index["unique"]:
                index_name = index["name"]

                index_columns = [
                    row["name"]
                    for row in connection.execute(
                        f'PRAGMA index_info("{index_name}")'
                    ).fetchall()
                ]

                if index_columns == ["category", "information"]:
                    old_global_constraint = True
                    break

        if "user_id" not in columns or old_global_constraint:

            connection.execute("PRAGMA foreign_keys = OFF")
            connection.execute("BEGIN IMMEDIATE")

            try:
                connection.execute("""
                    CREATE TABLE student_memories_new (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        category TEXT NOT NULL,
                        information TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        user_id INTEGER REFERENCES users(id),
                        UNIQUE(user_id, category, information)
                    )
                """)

                if "user_id" in columns:
                    connection.execute("""
                        INSERT INTO student_memories_new
                        (id, category, information, created_at, user_id)
                        SELECT
                            id,
                            category,
                            information,
                            created_at,
                            user_id
                        FROM student_memories
                    """)
                else:
                    connection.execute("""
                        INSERT INTO student_memories_new
                        (id, category, information, created_at, user_id)
                        SELECT
                            id,
                            category,
                            information,
                            created_at,
                            NULL
                        FROM student_memories
                    """)

                connection.execute(
                    "DROP TABLE student_memories"
                )

                connection.execute("""
                    ALTER TABLE student_memories_new
                    RENAME TO student_memories
                """)

                connection.commit()

            except Exception:
                connection.rollback()
                raise

            finally:
                connection.execute("PRAGMA foreign_keys = ON")

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_student_memories_user_id
            ON student_memories(user_id)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_student_memories_user_category
            ON student_memories(user_id, category)
        """)

    return "Student memory database initialized successfully."


# ==========================================
# MEMORY VALIDATION
# ==========================================

def validate_memory(category: str, information: str):
    """Validate and normalize memory information."""

    category = category.strip().lower()
    information = information.strip()

    if not category or not information:
        raise ValueError(
            "Category and information cannot be empty."
        )

    if len(category) > 100 or len(information) > 2000:
        raise ValueError(
            "Memory information exceeds the allowed length."
        )

    return category, information


# ==========================================
# USER-SPECIFIC MEMORY SAVING
# ==========================================

def save_memory_for_user(
    user_id: int | None,
    category: str,
    information: str,
) -> str:
    """Save a memory belonging to a specific user."""

    try:
        category, information = validate_memory(
            category,
            information,
        )

        with get_connection() as connection:

            # SQLite UNIQUE constraints treat NULL values as distinct.
            # The unassigned LangChain memory tool uses user_id=None, so
            # explicitly check for an existing unassigned memory first.
            if user_id is None:
                existing = connection.execute("""
                    SELECT 1
                    FROM student_memories
                    WHERE user_id IS NULL
                      AND category = ?
                      AND information = ?
                    LIMIT 1
                """, (category, information)).fetchone()

                if existing:
                    return "This memory already exists."

            cursor = connection.execute("""
                INSERT OR IGNORE INTO student_memories
                (user_id, category, information, created_at)
                VALUES (?, ?, ?, ?)
            """, (
                user_id,
                category,
                information,
                datetime.now(timezone.utc).isoformat(),
            ))

            if cursor.rowcount == 0:
                return "This memory already exists."

        return (
            f"Memory saved successfully under '{category}'."
        )

    except ValueError as error:
        return str(error)

    except Exception as error:
        if not is_database_error(error):
            raise
        return f"Memory storage error: {error}"


# ==========================================
# USER-SPECIFIC MEMORY SEARCH
# ==========================================

def search_memory_for_user(
    user_id: int | None,
    query: str,
) -> str:
    """Search only memories belonging to the specified user."""

    query = query.strip()

    if not query:
        return "Please provide a search query."

    if len(query) > 200:
        return "Search query is too long."

    try:
        terms = [
            term.strip()
            for term in query.split()
            if term.strip()
        ]

        if not terms:
            return "Please provide a valid search query."

        conditions = " OR ".join(
            [
                "information LIKE ? OR category LIKE ?"
                for _ in terms
            ]
        )

        parameters = [user_id]

        for term in terms:
            pattern = f"%{term}%"
            parameters.extend([pattern, pattern])

        with get_connection() as connection:

            rows = connection.execute(f"""
                SELECT category, information, created_at
                FROM student_memories
                WHERE user_id IS ?
                AND ({conditions})
                ORDER BY id DESC
                LIMIT 20
            """, parameters).fetchall()

        if not rows:
            return "No matching student memories were found."

        results = ["RECALLED STUDENT MEMORIES:\n"]

        for row in rows:
            results.append(
                f"Category: {row['category']}\n"
                f"Information: {row['information']}\n"
                f"Saved at: {row['created_at']}\n"
            )

        return "\n".join(results)

    except Exception as error:
        if not is_database_error(error):
            raise
        return f"Memory retrieval error: {error}"


# ==========================================
# AUTHENTICATED USER MEMORY CONTEXT
# ==========================================

def get_user_memories(
    user_id: int,
    limit: int = 20,
) -> str:
    """
    Retrieve recent memories belonging exclusively
    to one authenticated user.

    Used by the NVIDIA API agent.
    """

    if not isinstance(user_id, int) or user_id <= 0:
        raise ValueError("A valid user ID is required.")

    limit = max(1, min(limit, 50))

    try:
        with get_connection() as connection:

            rows = connection.execute("""
                SELECT category, information, created_at
                FROM student_memories
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT ?
            """, (
                user_id,
                limit,
            )).fetchall()

        if not rows:
            return "No saved personal memories are available."

        results = []

        for row in rows:
            results.append(
                f"Category: {row['category']}\n"
                f"Information: {row['information']}\n"
                f"Saved at: {row['created_at']}"
            )

        return "\n\n".join(results)

    except Exception as error:
        if not is_database_error(error):
            raise
        raise RuntimeError(
            "Could not retrieve personal memories."
        ) from error


def list_memories_for_user(user_id: int, limit: int = 100) -> list[dict]:
    """Return structured memories belonging to one authenticated user."""

    if not isinstance(user_id, int) or user_id <= 0:
        raise ValueError("A valid user ID is required.")

    limit = max(1, min(limit, 200))

    try:
        with get_connection() as connection:
            rows = connection.execute(
                """
                SELECT id, category, information, created_at
                FROM student_memories
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (user_id, limit),
            ).fetchall()

        return [dict(row) for row in rows]

    except Exception as error:
        if not is_database_error(error):
            raise
        raise RuntimeError("Could not list personal memories.") from error


def delete_memory_for_user(user_id: int, memory_id: int) -> bool:
    """Delete one memory only when it belongs to the authenticated user."""

    if not isinstance(user_id, int) or user_id <= 0:
        raise ValueError("A valid user ID is required.")

    if not isinstance(memory_id, int) or memory_id <= 0:
        raise ValueError("A valid memory ID is required.")

    try:
        with get_connection() as connection:
            cursor = connection.execute(
                """
                DELETE FROM student_memories
                WHERE id = ? AND user_id = ?
                """,
                (memory_id, user_id),
            )

            return cursor.rowcount > 0

    except Exception as error:
        if not is_database_error(error):
            raise
        raise RuntimeError("Could not delete personal memory.") from error


# ==========================================
# LANGCHAIN TOOL 1: SAVE MEMORY
# ==========================================

@tool
def save_memory(category: str, information: str) -> str:
    """Save useful unassigned student information permanently.

    Args:
        category: Memory category such as goals, preferences,
                  completed_topics, or weak_topics.
        information: Information that should be remembered.
    """

    return save_memory_for_user(
        user_id=None,
        category=category,
        information=information,
    )


# ==========================================
# LANGCHAIN TOOL 2: SEARCH MEMORY
# ==========================================

@tool
def search_memory(query: str) -> str:
    """Search previously saved unassigned student memories.

    Args:
        query: Keyword or topic to search for.
    """

    return search_memory_for_user(
        user_id=None,
        query=query,
    )


# ==========================================
# DATABASE INITIALIZATION
# ==========================================

if __name__ == "__main__":

    print("Memory database initialized:")
    print(initialize_memory_database())
