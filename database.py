import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent / "speech.db"


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target_word TEXT,
                recognized_word TEXT,
                score REAL,
                date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_result(target, spoken, score):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO results (
                target_word,
                recognized_word,
                score
            )
            VALUES (?, ?, ?)
        """, (target, spoken, score))


def get_results(limit=None):
    query = """
        SELECT target_word, recognized_word, score, date
        FROM results
        ORDER BY date DESC, rowid DESC
    """

    params = ()

    if limit is not None:
        query += " LIMIT ?"
        params = (int(limit),)

    with get_connection() as conn:
        return conn.execute(query, params).fetchall()


def get_dashboard_stats():
    with get_connection() as conn:
        summary = conn.execute("""
            SELECT
                COUNT(*) AS total_attempts,
                ROUND(AVG(score), 2) AS average_score,
                MAX(score) AS best_score,
                COUNT(DISTINCT LOWER(target_word))
                    AS words_practised
            FROM results
        """).fetchone()

        word_stats = conn.execute("""
            SELECT
                target_word,
                COUNT(*) AS attempts,
                ROUND(AVG(score), 2) AS average_score,
                MAX(score) AS best_score
            FROM results
            GROUP BY LOWER(target_word)
            ORDER BY target_word COLLATE NOCASE
        """).fetchall()

        recent_results = conn.execute("""
            SELECT target_word, recognized_word, score, date
            FROM results
            ORDER BY date DESC, rowid DESC
            LIMIT 10
        """).fetchall()

        chart_results = conn.execute("""
            SELECT target_word, score, date
            FROM results
            ORDER BY date ASC, rowid ASC
        """).fetchall()

    return summary, word_stats, recent_results, chart_results


init_db()