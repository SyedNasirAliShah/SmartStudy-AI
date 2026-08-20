# I am here stores quiz attempts in SQLite and computes per-topic mastery scores
import sqlite3
import os
from datetime import datetime
from config import DB_PATH
from utils.logger import get_logger

logger = get_logger(__name__)


def _get_connection():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = _get_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS quiz_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            doc_id TEXT NOT NULL,
            topic TEXT NOT NULL,
            score INTEGER NOT NULL,
            total INTEGER NOT NULL,
            attempted_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()
    logger.info("Database initialized.")


def save_attempt(doc_id: str, topic: str, score: int, total: int):
    conn = _get_connection()
    conn.execute(
        "INSERT INTO quiz_attempts (doc_id, topic, score, total, attempted_at) VALUES (?, ?, ?, ?, ?)",
        (doc_id, topic, score, total, datetime.now().isoformat()),
    )
    conn.commit()
    conn.close()
    logger.info(f"Saved quiz attempt: {topic} — {score}/{total}")


def get_mastery_by_topic(doc_id: str) -> list[dict]:
    """
    Returns [{"topic": str, "mastery_pct": float, "attempts": int}, ...]
    aggregated across all attempts for a document.
    """
    conn = _get_connection()
    rows = conn.execute(
        """
        SELECT topic,
               SUM(score) as total_score,
               SUM(total) as total_questions,
               COUNT(*) as attempts
        FROM quiz_attempts
        WHERE doc_id = ?
        GROUP BY topic
        """,
        (doc_id,),
    ).fetchall()
    conn.close()

    results = []
    for topic, total_score, total_questions, attempts in rows:
        mastery_pct = round((total_score / total_questions) * 100, 1) if total_questions else 0
        results.append({"topic": topic, "mastery_pct": mastery_pct, "attempts": attempts})
    return results


def get_attempt_history(doc_id: str) -> list[dict]:
    conn = _get_connection()
    rows = conn.execute(
        "SELECT topic, score, total, attempted_at FROM quiz_attempts WHERE doc_id = ? ORDER BY attempted_at DESC",
        (doc_id,),
    ).fetchall()
    conn.close()
    return [
        {"topic": t, "score": s, "total": tot, "attempted_at": at}
        for t, s, tot, at in rows
    ]
