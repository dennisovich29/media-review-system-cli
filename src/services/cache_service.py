"""
CacheService: Maintains precomputed recommendation caches for performance.

Implements a materialized view pattern with TTL-based refresh.
"""

from datetime import datetime, timedelta
from typing import Optional
from .database import get_connection


class CacheService:
    """Manages precomputed caches for trending and genre-based recommendations."""

    CACHE_TTL_SECONDS = 3600  # 1 hour

    @staticmethod
    def is_cache_stale(table_name: str) -> bool:
        """Check if cache hasn't been updated in the last TTL period."""
        conn = get_connection()
        cur = conn.cursor()
        
        row = cur.execute(
            f"SELECT MAX(last_updated) as latest FROM {table_name}"
        ).fetchone()
        conn.close()

        if not row or not row["latest"]:
            return True
        
        last_updated = datetime.fromisoformat(row["latest"])
        age = datetime.now() - last_updated
        return age.total_seconds() > CacheService.CACHE_TTL_SECONDS

    @staticmethod
    def refresh_trending_cache() -> int:
        """
        Recompute the trending_cache table with top-rated media.
        Returns number of entries cached.
        """
        conn = get_connection()
        cur = conn.cursor()
        
        # Clear old cache
        cur.execute("DELETE FROM trending_cache")
        
        # Recompute from reviews
        cur.execute("""
            INSERT INTO trending_cache (media_name, avg_rating, review_count, last_updated)
            SELECT 
                media_name,
                ROUND(AVG(rating), 2) as avg_rating,
                COUNT(*) as review_count,
                datetime('now', 'localtime')
            FROM reviews
            GROUP BY media_name COLLATE NOCASE
            HAVING COUNT(*) >= 1
            ORDER BY avg_rating DESC, review_count DESC
            LIMIT 50
        """)
        
        count = cur.rowcount
        conn.commit()
        conn.close()
        return count

    @staticmethod
    def refresh_genre_cache() -> int:
        """
        Recompute the genre_top_cache table with top-rated media per genre.
        Returns number of entries cached.
        """
        conn = get_connection()
        cur = conn.cursor()
        
        # Clear old cache
        cur.execute("DELETE FROM genre_top_cache")
        
        # Recompute from reviews + media
        cur.execute("""
            INSERT INTO genre_top_cache (genre, media_name, avg_rating, review_count, last_updated)
            SELECT 
                m.genre,
                r.media_name,
                ROUND(AVG(r.rating), 2) as avg_rating,
                COUNT(*) as review_count,
                datetime('now', 'localtime')
            FROM reviews r
            JOIN media m ON r.media_name = m.name COLLATE NOCASE
            GROUP BY m.genre COLLATE NOCASE, r.media_name COLLATE NOCASE
            HAVING COUNT(*) >= 1
        """)
        
        count = cur.rowcount
        conn.commit()
        conn.close()
        return count

    @staticmethod
    def ensure_cache_fresh(cache_type: str = "all") -> tuple[bool, str]:
        """
        Ensure cache is fresh, refreshing if stale.
        
        Args:
            cache_type: "trending", "genre", or "all"
            
        Returns:
            (was_refreshed, message)
        """
        refreshed = False
        messages = []
        
        if cache_type in ("trending", "all"):
            if CacheService.is_cache_stale("trending_cache"):
                count = CacheService.refresh_trending_cache()
                messages.append(f"Refreshed trending cache ({count} entries)")
                refreshed = True
        
        if cache_type in ("genre", "all"):
            if CacheService.is_cache_stale("genre_top_cache"):
                count = CacheService.refresh_genre_cache()
                messages.append(f"Refreshed genre cache ({count} entries)")
                refreshed = True
        
        if not refreshed:
            return False, "Cache is fresh"
        
        return True, "; ".join(messages)

    @staticmethod
    def get_trending_cached(limit: int = 10) -> list[dict]:
        """Get trending media from cache."""
        conn = get_connection()
        cur = conn.cursor()
        
        rows = cur.execute("""
            SELECT media_name, avg_rating, review_count
            FROM trending_cache
            ORDER BY avg_rating DESC, review_count DESC
            LIMIT ?
        """, (limit,)).fetchall()
        
        conn.close()
        return [dict(row) for row in rows]

    @staticmethod
    def get_genre_cached(genres: list[str], limit_per_genre: int = 5) -> list[dict]:
        """Get top media for specific genres from cache."""
        if not genres:
            return []
        
        conn = get_connection()
        cur = conn.cursor()
        
        placeholders = ", ".join("?" * len(genres))
        query = f"""
            SELECT genre, media_name, avg_rating, review_count
            FROM genre_top_cache
            WHERE LOWER(genre) IN ({placeholders})
            ORDER BY genre, avg_rating DESC, review_count DESC
        """
        
        rows = cur.execute(query, [g.lower() for g in genres]).fetchall()
        conn.close()
        
        # Limit per genre
        result = []
        genre_counts = {}
        for row in rows:
            genre = row["genre"].lower()
            if genre_counts.get(genre, 0) < limit_per_genre:
                result.append(dict(row))
                genre_counts[genre] = genre_counts.get(genre, 0) + 1
        
        return result
