"""
Central PostgreSQL database schema management.
Imports helper functions from utils for backward compatibility.
"""

# Import helper functions from utils and re-export for backward compatibility
from utils.database_helpers import get_connection, get_user_id_by_name, get_media_genre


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
            created_at TIMESTAMP NOT NULL DEFAULT NOW(),
            upvotes    INTEGER NOT NULL DEFAULT 0,
            downvotes  INTEGER NOT NULL DEFAULT 0,
            UNIQUE (media_name, user_name)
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

    # review_votes table for up/down votes on reviews
    cur.execute("""
        CREATE TABLE IF NOT EXISTS review_votes (
            id         SERIAL PRIMARY KEY,
            review_id  INTEGER NOT NULL REFERENCES reviews(id) ON DELETE CASCADE,
            user_name  CITEXT NOT NULL,
            vote_type  TEXT NOT NULL CHECK (vote_type IN ('upvote', 'downvote')),
            voted_at   TIMESTAMP NOT NULL DEFAULT NOW(),
            UNIQUE (review_id, user_name)
        )
    """)
    
    # Trigger functions to keep reviews.upvotes/downvotes counters in sync
    cur.execute("""
        CREATE OR REPLACE FUNCTION review_votes_after_insert() RETURNS trigger AS $$
        BEGIN
            IF NEW.vote_type = 'upvote' THEN
                UPDATE reviews SET upvotes = upvotes + 1 WHERE id = NEW.review_id;
            ELSIF NEW.vote_type = 'downvote' THEN
                UPDATE reviews SET downvotes = downvotes + 1 WHERE id = NEW.review_id;
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    cur.execute("""
        CREATE OR REPLACE FUNCTION review_votes_after_delete() RETURNS trigger AS $$
        BEGIN
            IF OLD.vote_type = 'upvote' THEN
                UPDATE reviews SET upvotes = GREATEST(upvotes - 1, 0) WHERE id = OLD.review_id;
            ELSIF OLD.vote_type = 'downvote' THEN
                UPDATE reviews SET downvotes = GREATEST(downvotes - 1, 0) WHERE id = OLD.review_id;
            END IF;
            RETURN OLD;
        END;
        $$ LANGUAGE plpgsql;
    """)

    cur.execute("""
        CREATE OR REPLACE FUNCTION review_votes_after_update() RETURNS trigger AS $$
        BEGIN
            IF OLD.vote_type = NEW.vote_type THEN
                RETURN NEW;
            END IF;
            -- decrement old
            IF OLD.vote_type = 'upvote' THEN
                UPDATE reviews SET upvotes = GREATEST(upvotes - 1, 0) WHERE id = OLD.review_id;
            ELSIF OLD.vote_type = 'downvote' THEN
                UPDATE reviews SET downvotes = GREATEST(downvotes - 1, 0) WHERE id = OLD.review_id;
            END IF;
            -- increment new
            IF NEW.vote_type = 'upvote' THEN
                UPDATE reviews SET upvotes = upvotes + 1 WHERE id = NEW.review_id;
            ELSIF NEW.vote_type = 'downvote' THEN
                UPDATE reviews SET downvotes = downvotes + 1 WHERE id = NEW.review_id;
            END IF;
            RETURN NEW;
        END;
        $$ LANGUAGE plpgsql;
    """)

    # Create triggers (drop if exist to allow re-run)
    cur.execute("DROP TRIGGER IF EXISTS trg_review_vote_insert ON review_votes")
    cur.execute("CREATE TRIGGER trg_review_vote_insert AFTER INSERT ON review_votes FOR EACH ROW EXECUTE FUNCTION review_votes_after_insert()")
    cur.execute("DROP TRIGGER IF EXISTS trg_review_vote_delete ON review_votes")
    cur.execute("CREATE TRIGGER trg_review_vote_delete AFTER DELETE ON review_votes FOR EACH ROW EXECUTE FUNCTION review_votes_after_delete()")
    cur.execute("DROP TRIGGER IF EXISTS trg_review_vote_update ON review_votes")
    cur.execute("CREATE TRIGGER trg_review_vote_update AFTER UPDATE ON review_votes FOR EACH ROW EXECUTE FUNCTION review_votes_after_update()")
    

    # Create regular view (fallback)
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

    # Create materialized view (cached, for fast recommendations)
    cur.execute("""
        CREATE MATERIALIZED VIEW IF NOT EXISTS media_all_cached AS
            SELECT id, name, genre, 'movie'::TEXT AS media_type, creator, studio, release_year, seasons
            FROM movies
            UNION ALL
            SELECT id, name, genre, 'song'::TEXT AS media_type, creator, studio, release_year, seasons
            FROM songs
            UNION ALL
            SELECT id, name, genre, 'webshow'::TEXT AS media_type, creator, studio, release_year, seasons
            FROM webshows
    """)

    # Create indexes for performance - Reviews
    cur.execute("CREATE INDEX IF NOT EXISTS idx_reviews_media_name ON reviews(media_name)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_reviews_user_name ON reviews(user_name)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_reviews_rating ON reviews(rating)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_notifications_user_id ON notifications(user_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_notifications_is_read ON notifications(is_read)")
    
    # Genre indexes on individual media tables (for fallback queries)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_movies_genre ON movies(genre)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_songs_genre ON songs(genre)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_webshows_genre ON webshows(genre)")
    
    # Indexes on materialized view (for fast recommendation queries)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_media_cached_genre ON media_all_cached(genre)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_media_cached_name ON media_all_cached(name)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_media_cached_type ON media_all_cached(media_type)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_media_cached_genre_name ON media_all_cached(genre, name)")
    
    # Full-text search indexes for fast LIKE-style queries
    cur.execute("CREATE INDEX IF NOT EXISTS idx_movies_name_fts ON movies USING gin(to_tsvector('english', name))")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_songs_name_fts ON songs USING gin(to_tsvector('english', name))")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_webshows_name_fts ON webshows USING gin(to_tsvector('english', name))")

    cur.execute("CREATE INDEX IF NOT EXISTS idx_review_votes_review_id ON review_votes(review_id)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_review_votes_user_name ON review_votes(user_name)")

    conn.commit()
    conn.close()


def refresh_media_cache():
    """
    Refresh the materialized view after bulk media operations.
    Call this after:
    - Bulk media imports
    - Bulk review imports (if recommendations need immediate update)
    - Periodically via cron/scheduler
    """
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("REFRESH MATERIALIZED VIEW CONCURRENTLY media_all_cached")
        conn.commit()
        print("✔ Materialized view refreshed")
    except Exception as e:
        # Fallback to non-concurrent refresh if concurrent not supported
        cur.execute("REFRESH MATERIALIZED VIEW media_all_cached")
        conn.commit()
        print("✔ Materialized view refreshed (non-concurrent)")
    finally:
        conn.close()


# Note: init_db() should be called explicitly when needed (e.g., in main.py or setup scripts)
# Do not call at module level to avoid connection issues during imports/testing
if __name__ == "__main__":
    init_db()
