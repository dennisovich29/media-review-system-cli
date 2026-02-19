"""
Central SQLite database connection and schema management.
All tables are created once on first import / instantiation.
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "media_review.db")


def get_connection() -> sqlite3.Connection:
    """Return a connection to the shared SQLite database."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # rows behave like dicts
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they don't exist yet."""
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT    NOT NULL UNIQUE COLLATE NOCASE
        );

        CREATE TABLE IF NOT EXISTS user_subscriptions (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id  INTEGER NOT NULL,
            genre    TEXT    NOT NULL COLLATE NOCASE,
            FOREIGN KEY (user_id) REFERENCES users(id),
            UNIQUE (user_id, genre)
        );

        CREATE TABLE IF NOT EXISTS media (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT    NOT NULL UNIQUE COLLATE NOCASE,
            genre        TEXT    NOT NULL COLLATE NOCASE,
            media_type   TEXT    NOT NULL DEFAULT 'movie' COLLATE NOCASE,
            creator      TEXT    NOT NULL DEFAULT '' COLLATE NOCASE,
            studio       TEXT    NOT NULL DEFAULT '' COLLATE NOCASE,
            release_year INTEGER NOT NULL DEFAULT 0,
            seasons      INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS reviews (
            id         INTEGER  PRIMARY KEY AUTOINCREMENT,
            media_name TEXT     NOT NULL COLLATE NOCASE,
            user_name  TEXT     NOT NULL COLLATE NOCASE,
            rating     REAL     NOT NULL CHECK (rating >= 1 AND rating <= 5),
            comment    TEXT     NOT NULL,
            created_at DATETIME NOT NULL DEFAULT (datetime('now', 'localtime'))
        );

        CREATE TABLE IF NOT EXISTS notifications (
            id         INTEGER  PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER  NOT NULL,
            message    TEXT     NOT NULL,
            media_name TEXT     NOT NULL COLLATE NOCASE,
            is_read    INTEGER  NOT NULL DEFAULT 0,
            created_at DATETIME NOT NULL DEFAULT (datetime('now', 'localtime')),
            FOREIGN KEY (user_id) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS trending_cache (
            media_name TEXT     PRIMARY KEY COLLATE NOCASE,
            avg_rating REAL     NOT NULL,
            review_count INTEGER NOT NULL,
            last_updated DATETIME NOT NULL DEFAULT (datetime('now', 'localtime'))
        );

        CREATE TABLE IF NOT EXISTS genre_top_cache (
            genre      TEXT     NOT NULL COLLATE NOCASE,
            media_name TEXT     NOT NULL COLLATE NOCASE,
            avg_rating REAL     NOT NULL,
            review_count INTEGER NOT NULL,
            last_updated DATETIME NOT NULL DEFAULT (datetime('now', 'localtime')),
            PRIMARY KEY (genre, media_name)
        );
        """
    )
    conn.commit()
    conn.close()


# Auto-initialise the schema on first import.
init_db()
