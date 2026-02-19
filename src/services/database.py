"""
Central PostgreSQL database connection and schema management.
All tables are created once on first import / instantiation.
"""

import psycopg
from psycopg.rows import dict_row
import os
from . import redis as redis_service

# Connection string - set via environment variable or use default
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://reviewuser:yourpassword@localhost:5432/reviewdb"
)


def get_connection() -> psycopg.Connection:
    """Return a connection to PostgreSQL database."""
    conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)
    return conn


# ═══════════════════════════════════════════════════════════════
# CACHED LOOKUPS - Redis-backed caching for frequently accessed data
# ═══════════════════════════════════════════════════════════════

def _query_user_id(user_name: str) -> int | None:
    """Database query for user ID by name."""
    conn = get_connection()
    cur = conn.cursor()
    row = cur.execute("SELECT id FROM users WHERE name = %s", (user_name,)).fetchone()
    conn.close()
    return row["id"] if row else None


def _query_media_genre(media_name: str) -> str | None:
    """Database query for media genre by name."""
    conn = get_connection()
    cur = conn.cursor()
    row = cur.execute("SELECT genre FROM media_all WHERE name = %s", (media_name,)).fetchone()
    conn.close()
    return row["genre"] if row else None


def get_user_id_by_name(user_name: str) -> int | None:
    """
    Redis cached lookup for user ID by name.
    Falls back to database query on cache miss.
    """
    return redis_service.get_user_id_by_name(user_name, _query_user_id)


def get_media_genre(media_name: str) -> str | None:
    """
    Redis cached lookup for media genre by name.
    Falls back to database query on cache miss.
    """
    return redis_service.get_media_genre(media_name, _query_media_genre)


def clear_lookup_cache():
    """Clear Redis cached lookups when data changes."""
    redis_service.clear_lookup_cache()


def init_db():
    """Create all tables if they don't exist yet."""
    conn = get_connection()
    cur = conn.cursor()

    # Enable case-insensitive text extension
    cur.execute("CREATE EXTENSION IF NOT EXISTS citext")

    # Create tables
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id   SERIAL PRIMARY KEY,
            name CITEXT NOT NULL UNIQUE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_subscriptions (
            id       SERIAL PRIMARY KEY,
            user_id  INTEGER NOT NULL,
            genre    CITEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE (user_id, genre)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            id           SERIAL PRIMARY KEY,
            name         CITEXT NOT NULL UNIQUE,
            genre        CITEXT NOT NULL,
            creator      CITEXT NOT NULL DEFAULT '',
            studio       CITEXT NOT NULL DEFAULT '',
            release_year INTEGER NOT NULL DEFAULT 0,
            seasons      INTEGER NOT NULL DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS songs (
            id           SERIAL PRIMARY KEY,
            name         CITEXT NOT NULL UNIQUE,
            genre        CITEXT NOT NULL,
            creator      CITEXT NOT NULL DEFAULT '',
            studio       CITEXT NOT NULL DEFAULT '',
            release_year INTEGER NOT NULL DEFAULT 0,
            seasons      INTEGER NOT NULL DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS webshows (
            id           SERIAL PRIMARY KEY,
            name         CITEXT NOT NULL UNIQUE,
            genre        CITEXT NOT NULL,
            creator      CITEXT NOT NULL DEFAULT '',
            studio       CITEXT NOT NULL DEFAULT '',
            release_year INTEGER NOT NULL DEFAULT 0,
            seasons      INTEGER NOT NULL DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id         SERIAL PRIMARY KEY,
            media_name CITEXT NOT NULL,
            user_name  CITEXT NOT NULL,
            rating     NUMERIC(3,1) NOT NULL CHECK (rating >= 1 AND rating <= 5),
            comment    TEXT NOT NULL,
            created_at TIMESTAMP NOT NULL DEFAULT NOW()
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id         SERIAL PRIMARY KEY,
            user_id    INTEGER NOT NULL,
            message    TEXT NOT NULL,
            media_name CITEXT NOT NULL,
            is_read    BOOLEAN NOT NULL DEFAULT FALSE,
            created_at TIMESTAMP NOT NULL DEFAULT NOW(),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # Create view
    cur.execute("""
        CREATE OR REPLACE VIEW media_all AS
            SELECT id, name, genre, 'movie'::TEXT AS media_type, creator, studio, release_year, seasons
            FROM movies
            UNION ALL
            SELECT id, name, genre, 'song'::TEXT AS media_type, creator, studio, release_year, seasons
            FROM songs
            UNION ALL
            SELECT id, name, genre, 'webshow'::TEXT AS media_type, creator, studio, release_year, seasons
            FROM webshows
    """)

    # Create indexes for performance
    cur.execute("CREATE INDEX IF NOT EXISTS idx_reviews_media_name ON reviews(media_name)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_reviews_user_name ON reviews(user_name)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_reviews_rating ON reviews(rating)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON notifications(is_read)")
    
    # Full-text search indexes for fast LIKE-style queries
    cur.execute("CREATE INDEX IF NOT EXISTS idx_movies_name_fts ON movies USING gin(to_tsvector('english', name))")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_songs_name_fts ON songs USING gin(to_tsvector('english', name))")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_webshows_name_fts ON webshows USING gin(to_tsvector('english', name))")

    conn.commit()
    conn.close()


# Auto-initialise the schema on first import.
init_db()
