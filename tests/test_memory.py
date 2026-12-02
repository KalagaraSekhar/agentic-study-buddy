
import sqlite3

from study_buddy.memory import save_memory, search_memory
import runpy
from pathlib import Path
from unittest.mock import Mock

import study_buddy.memory as memory


# --------------------------------------------------
# MEMORY SAVING
# --------------------------------------------------

def test_save_memory_success(isolated_memory_database):
    output = save_memory.invoke({
        "category": "goals",
        "information": "Preparing for software engineering placements",
    })

    assert "Memory saved successfully" in output


def test_save_memory_normalizes_category(isolated_memory_database):
    output = save_memory.invoke({
        "category": "  GOALS  ",
        "information": "Learn Java",
    })

    assert "Memory saved successfully" in output

    with sqlite3.connect(isolated_memory_database) as connection:
        row = connection.execute(
            "SELECT category FROM student_memories"
        ).fetchone()

    assert row[0] == "goals"


def test_save_memory_rejects_empty_category(isolated_memory_database):
    output = save_memory.invoke({
        "category": " ",
        "information": "Learn Python",
    })

    assert "cannot be empty" in output


def test_save_memory_rejects_empty_information(isolated_memory_database):
    output = save_memory.invoke({
        "category": "goals",
        "information": " ",
    })

    assert "cannot be empty" in output


def test_save_memory_rejects_long_category(isolated_memory_database):
    output = save_memory.invoke({
        "category": "g" * 101,
        "information": "Learn Python",
    })

    assert "exceeds the allowed length" in output


def test_save_memory_rejects_long_information(isolated_memory_database):
    output = save_memory.invoke({
        "category": "goals",
        "information": "x" * 2001,
    })

    assert "exceeds the allowed length" in output


def test_save_memory_prevents_duplicates(isolated_memory_database):
    data = {
        "category": "goals",
        "information": "Prepare for placements",
    }

    first = save_memory.invoke(data)
    second = save_memory.invoke(data)

    assert "saved successfully" in first
    assert "already exists" in second

    with sqlite3.connect(isolated_memory_database) as connection:
        count = connection.execute(
            "SELECT COUNT(*) FROM student_memories"
        ).fetchone()[0]

    assert count == 1


# --------------------------------------------------
# MEMORY SEARCH
# --------------------------------------------------

def test_search_memory_finds_matching_information(isolated_memory_database):
    save_memory.invoke({
        "category": "preferences",
        "information": "Prefers learning Java programming",
    })

    output = search_memory.invoke({"query": "Java"})

    assert "RECALLED STUDENT MEMORIES" in output
    assert "Java programming" in output


def test_search_memory_finds_matching_category(isolated_memory_database):
    save_memory.invoke({
        "category": "goals",
        "information": "Complete coding practice",
    })

    output = search_memory.invoke({"query": "goals"})

    assert "Complete coding practice" in output


def test_search_memory_supports_multiple_keywords(isolated_memory_database):
    save_memory.invoke({
        "category": "goals",
        "information": "Prepare for software placements",
    })

    output = search_memory.invoke({
        "query": "software placements"
    })

    assert "Prepare for software placements" in output


def test_search_memory_returns_no_match(isolated_memory_database):
    output = search_memory.invoke({
        "query": "NVIDIA"
    })

    assert "No matching student memories" in output


def test_search_memory_rejects_empty_query(isolated_memory_database):
    output = search_memory.invoke({"query": " "})

    assert "Please provide a search query" in output


def test_search_memory_rejects_long_query(isolated_memory_database):
    output = search_memory.invoke({
        "query": "x" * 201
    })

    assert "Search query is too long" in output


# --------------------------------------------------
# MEMORY PERSISTENCE
# --------------------------------------------------

def test_memory_persists_in_database(isolated_memory_database):
    save_memory.invoke({
        "category": "completed_topics",
        "information": "Completed Java Collections",
    })

    with sqlite3.connect(isolated_memory_database) as connection:
        row = connection.execute(
            """
            SELECT category, information
            FROM student_memories
            """
        ).fetchone()

    assert row == (
        "completed_topics",
        "Completed Java Collections",
    )


def test_memory_search_returns_recent_records_first(isolated_memory_database):
    save_memory.invoke({
        "category": "goals",
        "information": "First study goal",
    })

    save_memory.invoke({
        "category": "goals",
        "information": "Second study goal",
    })

    output = search_memory.invoke({"query": "study goal"})

    assert output.index("Second study goal") < output.index(
        "First study goal"
    )


# --------------------------------------------------
# MEMORY ERROR HANDLING
# --------------------------------------------------

def test_save_memory_handles_sqlite_error(monkeypatch):
    monkeypatch.setattr(
        memory,
        "get_connection",
        Mock(side_effect=sqlite3.OperationalError("Database unavailable")),
    )

    output = save_memory.invoke({
        "category": "goals",
        "information": "Prepare for placements",
    })

    assert "Memory storage error" in output
    assert "Database unavailable" in output


def test_search_memory_handles_sqlite_error(monkeypatch):
    monkeypatch.setattr(
        memory,
        "get_connection",
        Mock(side_effect=sqlite3.OperationalError("Database unavailable")),
    )

    output = search_memory.invoke({
        "query": "Java",
    })

    assert "Memory retrieval error" in output
    assert "Database unavailable" in output


# --------------------------------------------------
# DATABASE INITIALIZATION ENTRY POINT
# --------------------------------------------------

def test_memory_database_script_entry_point(monkeypatch, capsys):
    original_connect = sqlite3.connect

    monkeypatch.setattr(
        sqlite3,
        "connect",
        lambda *args, **kwargs: original_connect(":memory:"),
    )

    runpy.run_path(
        str(Path(memory.__file__)),
        run_name="__main__",
    )

    output = capsys.readouterr().out

    assert "Memory database initialized:" in output

