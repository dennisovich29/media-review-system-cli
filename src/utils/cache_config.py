"""
Redis and cache configuration constants.
Centralizes all TTL and cache-related settings.
"""

# ═══════════════════════════════════════════════════════════════
# STANDARD CACHE TTL (Time To Live)
# ═══════════════════════════════════════════════════════════════
# All caches use a unified 10-minute TTL for consistency:
# - Recommendations: Personalized lists change with new reviews
# - Media ratings: Credibility scores update with votes
# - Media listings: Media additions are infrequent
# - User reports: Activity data changes gradually
# 
# Why 10 minutes?
# - Balances freshness with performance
# - Reduces database load (6 refreshes per hour)
# - Users see updates within acceptable timeframe
# - Aligns with materialized view refresh interval
# ═══════════════════════════════════════════════════════════════

CACHE_TTL_SECONDS = 600  # 10 minutes (standard for all caches)

# Convenience constants
CACHE_TTL_MINUTES = CACHE_TTL_SECONDS // 60  # 10 minutes
MATERIALIZED_VIEW_REFRESH_MINUTES = CACHE_TTL_MINUTES  # 10 minutes (matches cache TTL)


# ═══════════════════════════════════════════════════════════════
# CACHE KEY PREFIXES
# ═══════════════════════════════════════════════════════════════
# Standardized key naming for easy cache invalidation

CACHE_PREFIX_RECOMMENDATIONS = "rec"           # rec:{username}:{limit}:{type}
CACHE_PREFIX_RATING = "rating"                 # rating:{media_name}
CACHE_PREFIX_MEDIA_LIST = "media_list"         # media_list:{type}
CACHE_PREFIX_USER_REPORT = "user_report"       # user_report:{username}


# ═══════════════════════════════════════════════════════════════
# REDIS CONNECTION
# ═══════════════════════════════════════════════════════════════

REDIS_URL = "redis://localhost:6379/0"
REDIS_DECODE_RESPONSES = True
REDIS_SOCKET_TIMEOUT = 5  # seconds
REDIS_SOCKET_CONNECT_TIMEOUT = 5  # seconds


# ═══════════════════════════════════════════════════════════════
# USAGE EXAMPLE
# ═══════════════════════════════════════════════════════════════
"""
from utils.cache_config import CACHE_TTL_SECONDS, CACHE_PREFIX_RATING

# Set cache with standard TTL
cache_key = f"{CACHE_PREFIX_RATING}:{media_name}"
redis_client.setex(cache_key, CACHE_TTL_SECONDS, json.dumps(data))
"""
