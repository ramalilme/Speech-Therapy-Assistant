import sqlite3

conn = sqlite3.connect("speech.db")

cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS results (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    target_word TEXT,
    recognized_word TEXT,
    score REAL,
    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
""")

def save_result(target, spoken, score):

    conn = sqlite3.connect("speech.db")

    cursor = conn.cursor()

def get_results():

    conn = sqlite3.connect("speech.db")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT target_word,
               recognized_word,
               score,
               date
        FROM results
        ORDER BY date DESC
    """)

    results = cursor.fetchall()

    conn.close()

    return results

    cursor.execute("""
        INSERT INTO results
        (target_word, recognized_word, score)
        VALUES (?, ?, ?)
    """, (target, spoken, score))



    conn.commit()

    conn.close()

conn.commit()

conn.close()