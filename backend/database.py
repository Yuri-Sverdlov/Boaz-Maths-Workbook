import sqlite3
import json
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import contextmanager
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "math_trainer.db")


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        cursor = conn.cursor()
        
        # Таблица ответов
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS answers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                example_id TEXT NOT NULL,
                expression TEXT NOT NULL,
                correct_answer INTEGER NOT NULL,
                selected_answer INTEGER NOT NULL,
                is_correct BOOLEAN NOT NULL,
                time_spent_ms INTEGER NOT NULL,
                timer_enabled BOOLEAN NOT NULL,
                timer_limit_sec INTEGER,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                factor_1 INTEGER NOT NULL,
                factor_2 INTEGER NOT NULL,
                operation TEXT NOT NULL
            )
        """)
        
        # Таблица настроек
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
        """)
        
        # Индексы для статистики
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_answers_created_at ON answers(created_at)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_answers_operation ON answers(operation)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_answers_is_correct ON answers(is_correct)")
        
        # Настройки по умолчанию
        default_settings = {
            "reward_levels": json.dumps([
                {"streak_threshold": 2, "animation": "confetti"},
                {"streak_threshold": 5, "animation": "fireworks"},
                {"streak_threshold": 10, "animation": "star_explosion"}
            ]),
            "sound_enabled": "true"
        }
        
        for key, value in default_settings.items():
            cursor.execute(
                "INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)",
                (key, value)
            )
        
        conn.commit()


def save_answer(
    example_id: str,
    expression: str,
    correct_answer: int,
    selected_answer: int,
    is_correct: bool,
    time_spent_ms: int,
    timer_enabled: bool,
    timer_limit_sec: Optional[int],
    factor_1: int,
    factor_2: int,
    operation: str
) -> int:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO answers 
            (example_id, expression, correct_answer, selected_answer, is_correct, 
             time_spent_ms, timer_enabled, timer_limit_sec, factor_1, factor_2, operation)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            example_id, expression, correct_answer, selected_answer, is_correct,
            time_spent_ms, timer_enabled, timer_limit_sec, factor_1, factor_2, operation
        ))
        conn.commit()
        return cursor.lastrowid


def get_stats(date_from: Optional[str] = None, date_to: Optional[str] = None) -> Dict[str, Any]:
    with get_db() as conn:
        cursor = conn.cursor()
        
        query = "SELECT * FROM answers WHERE 1=1"
        params = []
        
        if date_from:
            query += " AND created_at >= ?"
            params.append(date_from)
        if date_to:
            query += " AND created_at <= ?"
            params.append(date_to + " 23:59:59")
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        
        if not rows:
            return {
                "total_examples": 0,
                "correct_count": 0,
                "correct_percent": 0,
                "incorrect_count": 0,
                "incorrect_percent": 0,
                "avg_time_correct_ms": 0,
                "avg_time_incorrect_ms": 0,
                "factor_distribution": {},
                "best_streak": 0
            }
        
        total = len(rows)
        correct = sum(1 for r in rows if r["is_correct"])
        incorrect = total - correct
        
        correct_times = [r["time_spent_ms"] for r in rows if r["is_correct"]]
        incorrect_times = [r["time_spent_ms"] for r in rows if not r["is_correct"]]
        
        # Распределение по числам
        factor_dist = {str(i): {"correct": 0, "incorrect": 0} for i in range(3, 10)}
        for r in rows:
            f1, f2 = str(r["factor_1"]), str(r["factor_2"])
            if f1 in factor_dist:
                factor_dist[f1]["correct" if r["is_correct"] else "incorrect"] += 1
            if f2 in factor_dist:
                factor_dist[f2]["correct" if r["is_correct"] else "incorrect"] += 1
        
        # Вычисление лучшего streak
        current_streak = 0
        best_streak = 0
        for r in rows:
            if r["is_correct"]:
                current_streak += 1
                best_streak = max(best_streak, current_streak)
            else:
                current_streak = 0
        
        return {
            "total_examples": total,
            "correct_count": correct,
            "correct_percent": round(correct / total * 100, 1) if total > 0 else 0,
            "incorrect_count": incorrect,
            "incorrect_percent": round(incorrect / total * 100, 1) if total > 0 else 0,
            "avg_time_correct_ms": round(sum(correct_times) / len(correct_times)) if correct_times else 0,
            "avg_time_incorrect_ms": round(sum(incorrect_times) / len(incorrect_times)) if incorrect_times else 0,
            "factor_distribution": factor_dist,
            "best_streak": best_streak
        }


def get_settings() -> Dict[str, Any]:
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT key, value FROM settings")
        rows = cursor.fetchall()
        return {r["key"]: json.loads(r["value"]) if r["key"] == "reward_levels" else r["value"] == "true" 
                for r in rows}


def update_settings(key: str, value: Any):
    with get_db() as conn:
        cursor = conn.cursor()
        if isinstance(value, (list, dict)):
            value = json.dumps(value)
        elif isinstance(value, bool):
            value = "true" if value else "false"
        cursor.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))
        conn.commit()