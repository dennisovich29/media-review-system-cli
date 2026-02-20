"""
Redis cache service - imports helper from utils for backward compatibility.
"""

# Import Redis helper and re-export for backward compatibility
from utils.redis_helpers import get_redis

__all__ = ['get_redis']
