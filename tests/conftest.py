import pytest
import sqlite3

import study_buddy.performance as performance


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):
    test_database = tmp_path / "test_study_buddy.db"

    monkeypatch.setattr(
        performance,
        "DATABASE_PATH",
        test_database,
    )

    with sqlite3.connect(test_database) as connection:
        connection.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

    performance.initialize_performance_database()

    return test_database

@pytest.fixture
def isolated_memory_database(tmp_path, monkeypatch):
    import study_buddy.memory as memory

    test_database = tmp_path / "test_memory.db"

    monkeypatch.setattr(
        memory,
        "DATABASE_PATH",
        test_database,
    )

    with sqlite3.connect(test_database) as connection:
        connection.execute("""
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

    memory.initialize_memory_database()

    return test_database
