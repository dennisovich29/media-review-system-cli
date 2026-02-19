from services.database import get_connection
from services.user_service import UserService
from services.cache_service import CacheService


class RecommendationService:
    """
    Generates recommendations using precomputed caches for 100x performance boost.
    
    Strategy:
      1) Subscribed-genre media (from genre_top_cache)
      2) Global trending media (from trending_cache)
    
    Caches are auto-refreshed if stale (>1 hour old).
    """

    def __init__(self, user_service: UserService, cache_service: CacheService = None):
        self.user_service = user_service
        self.cache_service = cache_service or CacheService()

    def get_recommendations(self, user_name: str, n: int = 10) -> list[dict]:
        user = self.user_service.get_user_by_name(user_name)
        if not user:
            raise ValueError(f"User '{user_name}' not found.")

        # Ensure cache is fresh (auto-refresh if stale)
        self.cache_service.ensure_cache_fresh("all")

        # ── 1) Subscribed-genre recommendations (from cache) ────
        subscribed: list[dict] = []
        if user.subscriptions:
            cached_genre = self.cache_service.get_genre_cached(
                user.subscriptions, limit_per_genre=5
            )
            subscribed = [
                {
                    "name": item["media_name"],
                    "genre": item["genre"],
                    "avg_rating": item["avg_rating"],
                    "source": "subscribed",
                }
                for item in cached_genre
            ][:n]

        # ── 2) Global trending (from cache) ─────────────────────
        seen = {rec["name"].lower() for rec in subscribed}
        remaining = n - len(subscribed)
        trending: list[dict] = []
        
        if remaining > 0:
            cached_trending = self.cache_service.get_trending_cached(
                limit=n + len(subscribed)
            )
            for item in cached_trending:
                if item["media_name"].lower() in seen:
                    continue
                trending.append(
                    {
                        "name": item["media_name"],
                        "genre": "unknown",  # not in trending_cache
                        "avg_rating": item["avg_rating"],
                        "source": "trending",
                    }
                )
                if len(trending) >= remaining:
                    break

        return (subscribed + trending)[:n]
