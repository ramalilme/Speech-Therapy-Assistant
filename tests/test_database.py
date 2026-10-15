import sys
from pathlib import Path

import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import database


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    """Give each test an isolated SQLite database."""
    temporary_db = tmp_path / "test_speech.db"

    monkeypatch.setattr(database, "DATABASE_PATH", temporary_db)
    database.init_db()

    return temporary_db


def test_init_db_creates_results_table(test_db):
    with database.get_connection() as conn:
        result = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name = 'results'
        """).fetchone()

    assert result is not None
    assert result["name"] == "results"


def test_save_result_stores_attempt(test_db):
    database.save_result("Apple", "Apple", 100.0)

    results = database.get_results()

    assert len(results) == 1
    assert results[0]["target_word"] == "Apple"
    assert results[0]["recognized_word"] == "Apple"
    assert results[0]["score"] == 100.0


def test_get_results_returns_newest_first(test_db):
    database.save_result("Apple", "Apple", 100.0)
    database.save_result("Banana", "Bana", 66.67)

    results = database.get_results()

    assert len(results) == 2
    assert results[0]["target_word"] == "Banana"
    assert results[1]["target_word"] == "Apple"


def test_get_results_respects_limit(test_db):
    database.save_result("Apple", "Apple", 100.0)
    database.save_result("Banana", "Bana", 66.67)
    database.save_result("Therapy", "Therapy", 100.0)

    results = database.get_results(limit=2)

    assert len(results) == 2


def test_get_results_returns_empty_list_for_empty_database(test_db):
    results = database.get_results()

    assert results == []


def test_dashboard_summary_calculates_correct_statistics(test_db):
    database.save_result("Apple", "Apple", 100.0)
    database.save_result("Banana", "Bana", 60.0)
    database.save_result("Apple", "Appl", 80.0)

    summary, word_stats, recent_results, chart_results = (
        database.get_dashboard_stats()
    )

    assert summary["total_attempts"] == 3
    assert summary["average_score"] == 80.0
    assert summary["best_score"] == 100.0
    assert summary["words_practised"] == 2


def test_dashboard_groups_word_statistics_case_insensitively(test_db):
    database.save_result("Apple", "Apple", 100.0)
    database.save_result("apple", "Appl", 60.0)

    summary, word_stats, recent_results, chart_results = (
        database.get_dashboard_stats()
    )

    assert summary["total_attempts"] == 2
    assert summary["words_practised"] == 1
    assert len(word_stats) == 1
    assert word_stats[0]["attempts"] == 2
    assert word_stats[0]["average_score"] == 80.0
    assert word_stats[0]["best_score"] == 100.0


def test_dashboard_returns_recent_results_and_chart_data(test_db):
    database.save_result("Apple", "Apple", 100.0)
    database.save_result("Banana", "Bana", 60.0)

    summary, word_stats, recent_results, chart_results = (
        database.get_dashboard_stats()
    )

    assert len(recent_results) == 2
    assert len(chart_results) == 2

    assert recent_results[0]["target_word"] == "Banana"
    assert chart_results[0]["target_word"] == "Apple"


def test_dashboard_handles_empty_database(test_db):
    summary, word_stats, recent_results, chart_results = (
        database.get_dashboard_stats()
    )

    assert summary["total_attempts"] == 0
    assert summary["average_score"] is None
    assert summary["best_score"] is None
    assert summary["words_practised"] == 0

    assert word_stats == []
    assert recent_results == []
    assert chart_results == []
