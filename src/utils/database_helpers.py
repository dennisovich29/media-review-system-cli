"""
Database helper functions for common database operations.
Provides connection management and indexed lookup queries.
"""

import psycopg
from psycopg.rows import dict_row
import os

# Connection string - set via environment variable or use default
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://reviewuser:yourpassword@localhost:5433/reviewdb"
)


def get_connection() -> psycopg.Connection:
    """Return a connection to PostgreSQL database."""
    conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)
    return conn


# ═══════════════════════════════════════════════════════════════
# INDEX-BASED LOOKUPS - Direct PostgreSQL queries with indexes
# Uses B-tree indexes on CITEXT columns for fast lookups (~1-2ms)
# ═══════════════════════════════════════════════════════════════

def get_user_id_by_name(user_name: str) -> int | None:
    """
    Get user ID by name using indexed query.
    Uses B-tree index on users.name (CITEXT) for fast lookup.
    
    Performance: ~1-2ms with index
    """
    conn = get_connection()
    cur = conn.cursor()
    row = cur.execute("SELECT id FROM users WHERE name = %s", (user_name,)).fetchone()
    conn.close()
    return row["id"] if row else None


def get_media_genre(media_name: str) -> str | None:
    """
    Get media genre by name using indexed query.
    Uses B-tree index on media table names (CITEXT) for fast lookup.
    
    Performance: ~1-2ms with index
    """
    conn = get_connection()
    cur = conn.cursor()
    row = cur.execute("SELECT genre FROM media_all WHERE name = %s", (media_name,)).fetchone()
    conn.close()
    return row["genre"] if row else None
