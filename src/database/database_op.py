"""
Central SQLite database schema management.
Imports helper functions from utils for backward compatibility.
"""

# Import helper functions from utils and re-export for backward compatibility
from utils.database_helpers import get_connection, get_user_id_by_name, get_media_genre


def init_db():
    """Create all tables and views if they don't exist yet."""
    conn = get_connection()
    cur = conn.cursor()

    # --- Users ---
    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id   INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE COLLATE NOCASE
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS user_subscriptions (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id  INTEGER NOT NULL,
            genre    TEXT NOT NULL COLLATE NOCASE,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE (user_id, genre)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS movies (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT NOT NULL UNIQUE COLLATE NOCASE,
            genre        TEXT NOT NULL COLLATE NOCASE,
            creator      TEXT NOT NULL DEFAULT '',
            studio       TEXT NOT NULL DEFAULT '',
            release_year INTEGER NOT NULL DEFAULT 0,
            seasons      INTEGER NOT NULL DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS songs (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT NOT NULL UNIQUE COLLATE NOCASE,
            genre        TEXT NOT NULL COLLATE NOCASE,
            creator      TEXT NOT NULL DEFAULT '',
            studio       TEXT NOT NULL DEFAULT '',
            release_year INTEGER NOT NULL DEFAULT 0,
            seasons      INTEGER NOT NULL DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS webshows (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            name         TEXT NOT NULL UNIQUE COLLATE NOCASE,
            genre        TEXT NOT NULL COLLATE NOCASE,
            creator      TEXT NOT NULL DEFAULT '',
            studio       TEXT NOT NULL DEFAULT '',
            release_year INTEGER NOT NULL DEFAULT 0,
            seasons      INTEGER NOT NULL DEFAULT 0
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS reviews (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            media_name TEXT NOT NULL COLLATE NOCASE,
            user_name  TEXT NOT NULL COLLATE NOCASE,
            rating     REAL NOT NULL CHECK (rating >= 1 AND rating <= 5),
            comment    TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (DATETIME('now')),
            upvotes    INTEGER NOT NULL DEFAULT 0,
            downvotes  INTEGER NOT NULL DEFAULT 0,
            UNIQUE (media_name, user_name)
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS notifications (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            message    TEXT NOT NULL,
            media_name TEXT NOT NULL COLLATE NOCASE,
            is_read    INTEGER NOT NULL DEFAULT 0,
            created_at TEXT NOT NULL DEFAULT (DATETIME('now')),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    """)

    # review_votes table for up/down votes on reviews.
    # Note: upvotes/downvotes counters on reviews are updated by application logic
    # in VoteService (no database triggers needed in SQLite).
    cur.execute("""
        CREATE TABLE IF NOT EXISTS review_votes (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            review_id  INTEGER NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
            user_name  TEXT NOT NULL COLLATE NOCASE,
            vote_type  TEXT NOT NULL CHECK (vote_type IN ('upvote', 'downvote')),
            voted_at   TEXT NOT NULL DEFAULT (DATETIME('now')),
            UNIQUE (review_id, user_name)
        )
    """)

    # Create indexes for performance
    cur.execute("CREATE INDEX IF NOT EXISTS idx_reviews_media_name ON reviews(media_name)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_reviews_user_name ON reviews(user_name)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_reviews_rating ON reviews(rating)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON notifications(is_read)")

    # Genre indexes on individual media tables
    cur.execute("CREATE INDEX IF NOT EXISTS idx_movies_genre ON movies(genre)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_songs_genre ON songs(genre)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_webshows_genre ON webshows(genre)")

    cur.execute("CREATE INDEX IF NOT EXISTS idx_review_votes_review_id ON review_votes(review_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_review_votes_user_name ON review_votes(user_name)")

    conn.commit()
    conn.close()


# Note: init_db() should be called explicitly when needed (e.g., in main.py or setup scripts)
# Do not call at module level to avoid connection issues during imports/testing
if __name__ == "__main__":
    init_db()
