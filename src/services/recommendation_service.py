import json
from services.database import get_connection
from services.user_service import UserService
from utils.redis_helpers import get_redis
from utils.cache_config import CACHE_TTL_SECONDS, CACHE_PREFIX_RECOMMENDATIONS


class RecommendationService:
    """
    Generates recommendations using 3-tier caching strategy:
    
    Tier 1: Redis cache (1-2ms, TTL: 10 min)
    Tier 2: Materialized view (10-30ms, pre-computed UNION)
    Tier 3: Real-time fallback (50-100ms, queries actual tables)
    
    Strategy:
      1) Subscribed-genre media (70% of results)
      2) Global trending media (30% of results)
    """

    def __init__(self, user_service: UserService):
        self.user_service = user_service
        self.redis_client = get_redis()

    def get_recommendations(
        self, user_name: str, n: int = 10, media_type: str | None = None
    ) -> list[dict]:
        user = self.user_service.get_user_by_name(user_name)
        if not user:
            raise ValueError(f"User '{user_name}' not found.")

        # ═══════════════════════════════════════════════════════════════
        # TIER 1: Redis Cache (fastest, 1-2ms)
        # ═══════════════════════════════════════════════════════════════
        cache_key = f"{CACHE_PREFIX_RECOMMENDATIONS}:{user_name}:{n}:{media_type or 'all'}"
        
        if self.redis_client:
            try:
                cached = self.redis_client.get(cache_key)
                if cached:
                    return json.loads(cached)
            except Exception as e:
                print(f"⚠️  Redis cache miss: {e}")

        # ═══════════════════════════════════════════════════════════════
        # TIER 2 & 3: Compute from database (materialized view or fallback)
        # ═══════════════════════════════════════════════════════════════
        
        # ── 1) Subscribed-genre recommendations (70% of results) ────
        subscribed: list[dict] = []
        subscribed_limit = int(n * 0.7)  # Reserve 70% for subscribed
        
        if user.subscriptions:
            subscribed = self._get_genre_recommendations(
                user.subscriptions, limit_per_genre=5, media_type=media_type
            )[:subscribed_limit]

        # ── 2) Global trending (remaining 30% + fill gaps) ─────────────────────
        seen = {rec["name"].lower() for rec in subscribed}
        remaining = n - len(subscribed)
        trending: list[dict] = []
        
        if remaining > 0:
            all_trending = self._get_trending(limit=n * 2, media_type=media_type)
            for item in all_trending:
                if item["name"].lower() in seen:
                    continue
                trending.append(item)
                if len(trending) >= remaining:
                    break

        results = subscribed + trending
        
        # ═══════════════════════════════════════════════════════════════
        # Cache results in Redis (TTL: 10 minutes)
        # ═══════════════════════════════════════════════════════════════
        if self.redis_client:
            try:
                self.redis_client.setex(cache_key, CACHE_TTL_SECONDS, json.dumps(results))
            except Exception as e:
                print(f"⚠️  Redis cache write failed: {e}")
        
        return results

    def _get_genre_recommendations(
        self, genres: list[str], limit_per_genre: int = 5, media_type: str | None = None
    ) -> list[dict]:
        """
        Get top-rated media for subscribed genres.
        Uses materialized view (Tier 2) with fallback to regular view (Tier 3).
        """
        conn = get_connection()
        cur = conn.cursor()
        
        # Build genre placeholders
        placeholders = ", ".join(["%s"] * len(genres))
        params = [g.lower() for g in genres]
        
        # Try materialized view first (Tier 2: 10-30ms)
        view_name = "media_all_cached"
        
        if media_type:
            query = f"""
                SELECT m.genre, m.name AS media_name, 
                       ROUND(AVG(r.rating)::numeric, 2) AS avg_rating,
                       COUNT(r.id) AS review_count
                FROM {view_name} m
                JOIN reviews r ON m.name = r.media_name
                WHERE LOWER(m.genre) IN ({placeholders})
                  AND m.media_type = %s
                GROUP BY m.genre, m.name
                HAVING COUNT(r.id) >= 2
                ORDER BY m.genre, avg_rating DESC, review_count DESC
            """
            params.append(media_type)
        else:
            query = f"""
                SELECT m.genre, m.name AS media_name,
                       ROUND(AVG(r.rating)::numeric, 2) AS avg_rating,
                       COUNT(r.id) AS review_count
                FROM {view_name} m
                JOIN reviews r ON m.name = r.media_name
                WHERE LOWER(m.genre) IN ({placeholders})
                GROUP BY m.genre, m.name
                HAVING COUNT(r.id) >= 2
                ORDER BY m.genre, avg_rating DESC, review_count DESC
            """
        
        try:
            rows = cur.execute(query, params).fetchall()
        except Exception as e:
            # Fallback to regular view if materialized view fails (Tier 3)
            print(f"⚠️  Materialized view unavailable, falling back: {e}")
            query = query.replace(view_name, "media_all")
            rows = cur.execute(query, params).fetchall()
        
        conn.close()
        
        # Limit per genre
        result = []
        genre_count = {}
        for row in rows:
            genre = row["genre"]
            if genre_count.get(genre, 0) >= limit_per_genre:
                continue
            result.append({
                "name": row["media_name"],
                "genre": row["genre"],
                "avg_rating": float(row["avg_rating"]),
                "source": "subscribed"
            })
            genre_count[genre] = genre_count.get(genre, 0) + 1
        
        return result

    def _get_trending(self, limit: int = 20, media_type: str | None = None) -> list[dict]:
        """
        Get trending (top-rated) media.
        Uses materialized view (Tier 2) with fallback to regular view (Tier 3).
        """
        conn = get_connection()
        cur = conn.cursor()
        
        # Try materialized view first (Tier 2: 10-30ms)
        view_name = "media_all_cached"
        
        if media_type:
            query = f"""
                SELECT m.name, m.genre, ROUND(AVG(r.rating)::numeric, 2) AS avg_rating,
                       COUNT(r.id) AS review_count
                FROM {view_name} m
                JOIN reviews r ON m.name = r.media_name
                WHERE m.media_type = %s
                GROUP BY m.name, m.genre
                HAVING COUNT(r.id) >= 3
                ORDER BY avg_rating DESC, review_count DESC
                LIMIT %s
            """
            params = (media_type, limit)
        else:
            query = f"""
                SELECT m.name, m.genre, ROUND(AVG(r.rating)::numeric, 2) AS avg_rating,
                       COUNT(r.id) AS review_count
                FROM {view_name} m
                JOIN reviews r ON m.name = r.media_name
                GROUP BY m.name, m.genre
                HAVING COUNT(r.id) >= 3
                ORDER BY avg_rating DESC, review_count DESC
                LIMIT %s
            """
            params = (limit,)
        
        try:
            rows = cur.execute(query, params).fetchall()
        except Exception as e:
            # Fallback to regular view if materialized view fails (Tier 3)
            print(f"⚠️  Materialized view unavailable, falling back: {e}")
            query = query.replace(view_name, "media_all")
            rows = cur.execute(query, params).fetchall()
        
        conn.close()
        
        return [
            {
                "name": row["name"],
                "genre": row["genre"],
                "avg_rating": float(row["avg_rating"]),
                "source": "trending"
            }
            for row in rows
        ]
