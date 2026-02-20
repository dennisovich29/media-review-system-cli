"""
Redis helper functions for cache management.
Provides Redis client singleton for rating calculations.
"""

import os
import redis


# Redis connection - set via environment variable or use default
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Initialize Redis client (lazy connection)
_redis_client = None


def get_redis() -> redis.Redis | None:
    """Get Redis client (singleton pattern)."""
    global _redis_client
    if _redis_client is None:
        try:
            _redis_client = redis.from_url(REDIS_URL, decode_responses=True)
            _redis_client.ping()  # Test connection
        except (redis.ConnectionError, redis.TimeoutError):
            print("⚠️  Redis unavailable, rating calculations will be slower")
            _redis_client = None  # Fallback gracefully
    return _redis_client


# ═══════════════════════════════════════════════════════════════
# REDIS CACHE: Rating Calculations Only
# Purpose: Cache expensive SQL aggregations with credibility weighting
# TTL: 5 minutes (ratings change frequently with new reviews/votes)
# ═══════════════════════════════════════════════════════════════
