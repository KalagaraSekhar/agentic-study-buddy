from study_buddy.auth import DATABASE_PATH
from study_buddy.database import connect_database, is_postgres


def migrate_user_ownership():
    """Ensure user ownership indexes exist for the configured database.

    The current PostgreSQL schemas create user_id columns up front. For
    existing SQLite installations, preserve the legacy additive migration.
    """
    tables = [
        "student_memories",
        "quiz_sessions",
        "quiz_results",
        "question_performance",
    ]

    with connect_database(DATABASE_PATH) as connection:
        if is_postgres():
            for table in tables:
                connection.execute(
                    f"CREATE INDEX IF NOT EXISTS idx_{table}_user ON {table}(user_id)"
                )
            return "PostgreSQL user ownership indexes verified successfully."

        for table in tables:
            columns = {
                row[1]
                for row in connection.execute(
                    f"PRAGMA table_info({table})"
                ).fetchall()
            }

            if "user_id" not in columns:
                connection.execute(
                    f"""
                    ALTER TABLE {table}
                    ADD COLUMN user_id INTEGER
                    REFERENCES users(id)
                    """
                )

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_student_memories_user
            ON student_memories(user_id)
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_quiz_sessions_user
            ON quiz_sessions(user_id)
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_quiz_results_user
            ON quiz_results(user_id)
        """)
        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_question_performance_user
            ON question_performance(user_id)
        """)

    return "User ownership migration completed successfully."


if __name__ == "__main__":
    print(migrate_user_ownership())
