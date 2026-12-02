import pytest

import study_buddy.performance as performance


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):
    test_database = tmp_path / "test_study_buddy.db"

    monkeypatch.setattr(
        performance,
        "DATABASE_PATH",
        test_database,
    )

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

    memory.initialize_memory_database()

    return test_database
