"""SQLite persistence for portfolio analysis history."""
import json
import os
import sqlite3
from pathlib import Path
from typing import Any


def database_path() -> Path:
    """Return the configured database path (defaults to the project root)."""
    configured = os.getenv("DEVRADAR_DATABASE_PATH", "devradar.db")
    return Path(configured)


def get_connection() -> sqlite3.Connection:
    path = database_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(path)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database() -> None:
    """Create the history table when the application starts."""
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                name TEXT,
                avatar_url TEXT NOT NULL,
                profile_url TEXT NOT NULL,
                public_repositories INTEGER NOT NULL,
                followers INTEGER NOT NULL,
                score INTEGER NOT NULL,
                grade TEXT NOT NULL,
                signals_json TEXT NOT NULL,
                recommendations_json TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def save_analysis(analysis: dict[str, Any]) -> int:
    """Save one analysis and return its database ID."""
    initialize_database()
    with get_connection() as connection:
        cursor = connection.execute(
            """
            INSERT INTO analyses (
                username, name, avatar_url, profile_url, public_repositories,
                followers, score, grade, signals_json, recommendations_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                analysis["username"],
                analysis.get("name"),
                analysis["avatar_url"],
                analysis["profile_url"],
                analysis["public_repositories"],
                analysis["followers"],
                analysis["score"],
                analysis["grade"],
                json.dumps(analysis["signals"]),
                json.dumps(analysis["recommendations"]),
            ),
        )
        return int(cursor.lastrowid)


def list_analyses(limit: int = 10) -> list[dict[str, Any]]:
    """Return the latest analyses, newest first."""
    initialize_database()
    safe_limit = max(1, min(limit, 50))
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT id, username, name, avatar_url, profile_url,
                   public_repositories, followers, score, grade,
                   signals_json, recommendations_json, created_at
            FROM analyses
            ORDER BY id DESC
            LIMIT ?
            """,
            (safe_limit,),
        ).fetchall()

    return [
        {
            "id": row["id"],
            "username": row["username"],
            "name": row["name"],
            "avatar_url": row["avatar_url"],
            "profile_url": row["profile_url"],
            "public_repositories": row["public_repositories"],
            "followers": row["followers"],
            "score": row["score"],
            "grade": row["grade"],
            "signals": json.loads(row["signals_json"]),
            "recommendations": json.loads(row["recommendations_json"]),
            "created_at": row["created_at"],
        }
        for row in rows
    ]
