"""
Redis cache service for distributed caching.
Provides user and media lookup caching with TTL.
"""

import os
import redis
from typing import Callable, Any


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
            print("⚠️  Redis unavailable, queries will hit database directly")
            _redis_client = None  # Fallback gracefully
    return _redis_client


# ═══════════════════════════════════════════════════════════════
# REDIS CACHE: Single-Tier Caching Strategy
# L2: Redis (distributed, fast, ~1ms, persistent across restarts)
# L3: PostgreSQL (source of truth, ~10ms)
# ═══════════════════════════════════════════════════════════════

def get_user_id_by_name(user_name: str, db_query: Callable[[str], int | None]) -> int | None:
    """
    Redis cached lookup for user ID by name.
    
    Cache hierarchy:
    1. L2 (Redis): ~1ms lookup
    2. Database: ~10ms query (via db_query callback)
    
    Args:
        user_name: Username to lookup
        db_query: Database query function to call on cache miss
    
    Returns:
        User ID or None if not found
    """
    cache_key = f"user_id:{user_name.lower()}"
    
    # Check L2 cache (Redis)
    r = get_redis()
    if r:
        try:
            redis_value = r.get(cache_key)
            if redis_value:
                return int(redis_value)
        except (redis.RedisError, ValueError):
            pass  # Fall through to database
    
    # Query database via callback
    user_id = db_query(user_name)
    
    if user_id is None:
        return None
    
    # Store in L2 (Redis) with 1 hour TTL
    if r:
        try:
            r.setex(cache_key, 3600, user_id)
        except redis.RedisError:
            pass  # Graceful degradation
    
    return user_id


def get_media_genre(media_name: str, db_query: Callable[[str], str | None]) -> str | None:
    """
    Redis cached lookup for media genre by name.
    
    Cache hierarchy:
    1. L2 (Redis): ~1ms lookup
    2. Database: ~10ms query (via db_query callback)
    
    Args:
        media_name: Media name to lookup
        db_query: Database query function to call on cache miss
    
    Returns:
        Media genre or None if not found
    """
    cache_key = f"media_genre:{media_name.lower()}"
    
    # Check L2 cache (Redis)
    r = get_redis()
    if r:
        try:
            redis_value = r.get(cache_key)
            if redis_value:
                return redis_value
        except redis.RedisError:
            pass
    
    # Query database via callback
    genre = db_query(media_name)
    
    if genre is None:
        return None
    
    # Store in L2 (Redis) with 1 hour TTL
    if r:
        try:
            r.setex(cache_key, 3600, genre)
        except redis.RedisError:
            pass
    
    return genre


def clear_lookup_cache():
    """Clear Redis cached lookups when data changes (e.g., new user created)."""
    # Clear L2 (Redis) - pattern-based deletion
    r = get_redis()
    if r:
        try:
            # Delete all user_id:* and media_genre:* keys
            for pattern in ["user_id:*", "media_genre:*"]:
                keys = r.keys(pattern)
                if keys:
                    r.delete(*keys)
        except redis.RedisError:
            pass  # Graceful degradation
