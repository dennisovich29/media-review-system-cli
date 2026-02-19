from services.database import get_connection
from services.user_service import UserService


class RecommendationService:
    """
    Generates recommendations by querying PostgreSQL directly with optimized queries.
    
    Strategy:
      1) Subscribed-genre media (query reviews grouped by genre)
      2) Global trending media (query top-rated across all media)
    
    Uses PostgreSQL indexes for fast aggregation.
    """

    def __init__(self, user_service: UserService):
        self.user_service = user_service

    def get_recommendations(
        self, user_name: str, n: int = 10, media_type: str | None = None
    ) -> list[dict]:
        user = self.user_service.get_user_by_name(user_name)
        if not user:
            raise ValueError(f"User '{user_name}' not found.")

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

        return subscribed + trending

    def _get_genre_recommendations(
        self, genres: list[str], limit_per_genre: int = 5, media_type: str | None = None
    ) -> list[dict]:
        """Get top-rated media for subscribed genres directly from PostgreSQL."""
        conn = get_connection()
        cur = conn.cursor()
        
        # Build genre placeholders
        placeholders = ", ".join(["%s"] * len(genres))
        params = [g.lower() for g in genres]
        
        if media_type:
            query = f"""
                SELECT m.genre, m.name AS media_name, 
                       ROUND(AVG(r.rating)::numeric, 2) AS avg_rating,
                       COUNT(r.id) AS review_count
                FROM media_all m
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
                FROM media_all m
                JOIN reviews r ON m.name = r.media_name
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
        """Get trending (top-rated) media directly from PostgreSQL."""
        conn = get_connection()
        cur = conn.cursor()
        
        if media_type:
            query = """
                SELECT m.name, m.genre, ROUND(AVG(r.rating)::numeric, 2) AS avg_rating,
                       COUNT(r.id) AS review_count
                FROM media_all m
                JOIN reviews r ON m.name = r.media_name
                WHERE m.media_type = %s
                GROUP BY m.name, m.genre
                HAVING COUNT(r.id) >= 3
                ORDER BY avg_rating DESC, review_count DESC
                LIMIT %s
            """
            params = (media_type, limit)
        else:
            query = """
                SELECT m.name, m.genre, ROUND(AVG(r.rating)::numeric, 2) AS avg_rating,
                       COUNT(r.id) AS review_count
                FROM media_all m
                JOIN reviews r ON m.name = r.media_name
                GROUP BY m.name, m.genre
                HAVING COUNT(r.id) >= 3
                ORDER BY avg_rating DESC, review_count DESC
                LIMIT %s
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
