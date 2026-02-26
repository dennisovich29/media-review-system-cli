import json
from database.database_op import get_connection
from services.user_service import UserService
from utils.redis_helpers import get_redis
from utils.cache_config import CACHE_TTL_SECONDS, CACHE_PREFIX_RECOMMENDATIONS


class RecommendationService:
    """
    Generates recommendations using Redis caching (Tier 1 only).

    Strategy:
      1) Check Redis cache -> return immediately on hit (1-2ms, TTL: 2 min)
      2) Cache miss -> query SQLite directly (movies/songs/webshows tables)
         - Subscribed-genre media (70% of results)
         - Global trending media (30% of results)
      3) Store result in Redis for subsequent requests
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

        # 
        # TIER 1: Redis Cache (1-2ms, TTL: 2 min)
        # 
        cache_key = f"{CACHE_PREFIX_RECOMMENDATIONS}:{user_name}:{n}:{media_type or 'all'}"
        
        if self.redis_client:
            try:
                cached = self.redis_client.get(cache_key)
                if cached:
                    return json.loads(cached)
            except Exception as e:
                print(f"  Redis cache miss: {e}")

        # 
        # Cache miss - query SQLite directly
        # 
        
        #  1) Subscribed-genre recommendations (70% of results) 
        subscribed: list[dict] = []
        subscribed_limit = int(n * 0.7)  # Reserve 70% for subscribed
        
        if user.subscriptions:
            subscribed = self._get_genre_recommendations(
                user.subscriptions, limit_per_genre=5, media_type=media_type
            )[:subscribed_limit]

        #  2) Global trending (remaining 30% + fill gaps) 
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
        
        # 
        # Store in Redis (TTL: 2 minutes)
        # 
        if self.redis_client:
            try:
                self.redis_client.setex(cache_key, CACHE_TTL_SECONDS, json.dumps(results))
            except Exception as e:
                print(f"  Redis cache write failed: {e}")
        
        return results

    def _get_genre_recommendations(
        self, genres: list[str], limit_per_genre: int = 5, media_type: str | None = None
    ) -> list[dict]:
        """
        Get top-rated media for subscribed genres, querying tables directly.
        """
        conn = get_connection()
        cur = conn.cursor()

        placeholders = ", ".join(["?"] * len(genres))
        params = [g.lower() for g in genres]

        media_union = """
            (SELECT name, genre, 'movie' AS media_type FROM movies
             UNION ALL
             SELECT name, genre, 'song' AS media_type FROM songs
             UNION ALL
             SELECT name, genre, 'webshow' AS media_type FROM webshows)
        """

        if media_type:
            query = f"""
                SELECT m.genre, m.name AS media_name,
                       ROUND(AVG(r.rating), 2) AS avg_rating,
                       COUNT(r.id) AS review_count
                FROM {media_union} m
                JOIN reviews r ON LOWER(m.name) = LOWER(r.media_name)
                WHERE LOWER(m.genre) IN ({placeholders})
                  AND m.media_type = ?
                GROUP BY m.genre, m.name
                HAVING COUNT(r.id) >= 2
                ORDER BY m.genre, avg_rating DESC, review_count DESC
            """
            params.append(media_type)
        else:
            query = f"""
                SELECT m.genre, m.name AS media_name,
                       ROUND(AVG(r.rating), 2) AS avg_rating,
                       COUNT(r.id) AS review_count
                FROM {media_union} m
                JOIN reviews r ON LOWER(m.name) = LOWER(r.media_name)
                WHERE LOWER(m.genre) IN ({placeholders})
                GROUP BY m.genre, m.name
                HAVING COUNT(r.id) >= 2
                ORDER BY m.genre, avg_rating DESC, review_count DESC
            """
        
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
        Get trending (top-rated) media, querying tables directly.
        """
        conn = get_connection()
        cur = conn.cursor()

        media_union = """
            (SELECT name, genre, 'movie' AS media_type FROM movies
             UNION ALL
             SELECT name, genre, 'song' AS media_type FROM songs
             UNION ALL
             SELECT name, genre, 'webshow' AS media_type FROM webshows)
        """

        if media_type:
            query = f"""
                SELECT m.name, m.genre, ROUND(AVG(r.rating), 2) AS avg_rating,
                       COUNT(r.id) AS review_count
                FROM {media_union} m
                JOIN reviews r ON LOWER(m.name) = LOWER(r.media_name)
                WHERE m.media_type = ?
                GROUP BY m.name, m.genre
                HAVING COUNT(r.id) >= 3
                ORDER BY avg_rating DESC, review_count DESC
                LIMIT ?
            """
            params = (media_type, limit)
        else:
            query = f"""
                SELECT m.name, m.genre, ROUND(AVG(r.rating), 2) AS avg_rating,
                       COUNT(r.id) AS review_count
                FROM {media_union} m
                JOIN reviews r ON LOWER(m.name) = LOWER(r.media_name)
                GROUP BY m.name, m.genre
                HAVING COUNT(r.id) >= 3
                ORDER BY avg_rating DESC, review_count DESC
                LIMIT ?
            """
            params = (limit,)
        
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
