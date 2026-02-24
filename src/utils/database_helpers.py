"""
Database helper functions for common database operations.
Provides connection management and indexed lookup queries.
"""

import sqlite3
import os

# Database file path - set via environment variable or use default
DB_PATH = os.getenv("SQLITE_DB_PATH", "review_system.db")


def get_connection() -> sqlite3.Connection:
    """Return a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")   # Better concurrent read performance
    conn.execute("PRAGMA foreign_keys=ON")    # Enforce FK constraints
    return conn


# ═══════════════════════════════════════════════════════════════
# INDEX-BASED LOOKUPS - Direct SQLite queries with indexes
# Uses indexes on TEXT COLLATE NOCASE columns for fast lookups
# ═══════════════════════════════════════════════════════════════

def get_user_id_by_name(user_name: str) -> int | None:
    """
    Get user ID by name using indexed query.
    Uses index on users.name (TEXT COLLATE NOCASE) for case-insensitive lookup.
    """
    conn = get_connection()
    cur = conn.cursor()
    row = cur.execute(
        "SELECT id FROM users WHERE name = ? COLLATE NOCASE", (user_name,)
    ).fetchone()
    conn.close()
    return row["id"] if row else None


def get_media_genre(media_name: str) -> str | None:
    """
    Get media genre by name.
    Searches movies, songs, and webshows tables directly (no view).
    """
    conn = get_connection()
    cur = conn.cursor()
    row = cur.execute("""
        SELECT genre FROM movies WHERE name = ? COLLATE NOCASE
        UNION ALL
        SELECT genre FROM songs WHERE name = ? COLLATE NOCASE
        UNION ALL
        SELECT genre FROM webshows WHERE name = ? COLLATE NOCASE
        LIMIT 1
    """, (media_name, media_name, media_name)).fetchone()
    conn.close()
    return row["genre"] if row else None
