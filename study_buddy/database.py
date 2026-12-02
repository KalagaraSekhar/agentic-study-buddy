"""Database connection helpers for local SQLite and Railway PostgreSQL.

SQLite remains the default for local development and the existing test suite.
Set DATABASE_URL to a PostgreSQL connection string in production.
"""
import os
import re
import sqlite3
from pathlib import Path
from typing import Any


def is_postgres() -> bool:
    return bool(os.getenv("DATABASE_URL", "").strip())


class HybridRow(dict):
    """A row supporting both mapping keys and positional indexes."""

    def __getitem__(self, key):
        if isinstance(key, int):
            return tuple(self.values())[key]
        return super().__getitem__(key)


def _hybrid_row(cursor):
    names = [column.name for column in cursor.description]
    def make_row(values):
        return HybridRow(zip(names, values))
    return make_row


class PostgresConnection:
    """Small DB-API compatibility wrapper for the application's SQL."""

    def __init__(self, connection):
        self._connection = connection

    def execute(self, sql: str, parameters: Any = ()):
        # Translate SQLite's positional placeholders and NULL-safe equality.
        statement = sql.replace(" IS ?", " IS NOT DISTINCT FROM %s")
        statement = statement.replace("?", "%s")
        statement = re.sub(
            r"INSERT\s+OR\s+IGNORE\s+INTO",
            "INSERT INTO",
            statement,
            flags=re.IGNORECASE,
        )
        if re.search(r"INSERT\s+INTO", statement, flags=re.IGNORECASE) and "OR IGNORE" in sql.upper():
            statement = statement.rstrip().rstrip(";") + " ON CONFLICT DO NOTHING"
        return self._connection.execute(statement, parameters)

    def __enter__(self):
        self._connection.__enter__()
        return self

    def __exit__(self, exc_type, exc, traceback):
        return self._connection.__exit__(exc_type, exc, traceback)

    def commit(self):
        return self._connection.commit()

    def rollback(self):
        return self._connection.rollback()

    def close(self):
        return self._connection.close()


def connect_database(sqlite_path: str | Path):
    """Open the configured database, preserving SQLite test isolation."""
    database_url = os.getenv("DATABASE_URL", "").strip()
    if not database_url:
        path = Path(sqlite_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection

    import psycopg
    connection = psycopg.connect(database_url, row_factory=_hybrid_row)
    return PostgresConnection(connection)


def is_integrity_error(error: Exception) -> bool:
    if isinstance(error, sqlite3.IntegrityError):
        return True
    try:
        import psycopg
        return isinstance(error, psycopg.IntegrityError)
    except ImportError:
        return False


def is_database_error(error: Exception) -> bool:
    if isinstance(error, sqlite3.Error):
        return True
    try:
        import psycopg
        return isinstance(error, psycopg.Error)
    except ImportError:
        return False
