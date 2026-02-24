"""
Background scheduler that keeps the Redis recommendation cache warm.
SQLite has no materialized views, so this script simply invalidates
Redis cache keys on a schedule so stale entries are refreshed on next
request.  Run as an optional daemon process.
"""
import sys
import os
import time
import signal
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from utils.cache_config import CACHE_TTL_MINUTES


# Global flag for graceful shutdown
running = True


def signal_handler(signum, frame):
    """Handle CTRL+C gracefully."""
    global running
    print("\n Stopping cache refresher...")
    running = False


def refresh_loop(interval_minutes: int = CACHE_TTL_MINUTES):
    """
    Periodically invalidate Redis cache keys so stale entries are evicted.
    With SQLite the data source is always current, so the Redis TTL (2 min)
    already handles staleness; this daemon is optional.

    Args:
        interval_minutes: Minutes between eviction cycles (default: 2)
    """
    interval_seconds = interval_minutes * 60
    
    print(f" Cache Refresher started (SQLite mode — Redis TTL invalidation only)")
    print(f"   Refresh interval: {interval_minutes} minutes")
    print(f"   Press CTRL+C to stop\n")
    
    # Lazy import so Redis failures don't crash the daemon
    try:
        from utils.redis_helpers import get_redis
        redis_client = get_redis()
    except Exception:
        redis_client = None
    
    iteration = 0
    
    while running:
        iteration += 1
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        try:
            print(f"[{timestamp}] Refresh #{iteration} - Starting...")
            if redis_client:
                # Flush recommendation cache keys so next request rebuilds them
                keys = list(redis_client.scan_iter("rec:*"))
                if keys:
                    redis_client.delete(*keys)
                    print(f"[{timestamp}] Refresh #{iteration} -  Evicted {len(keys)} Redis key(s)")
                else:
                    print(f"[{timestamp}] Refresh #{iteration} -  No stale keys found")
            else:
                print(f"[{timestamp}] Refresh #{iteration} -  Redis unavailable, skipping")
        except Exception as e:
            print(f"[{timestamp}] Refresh #{iteration} -  Error: {e}")
        
        # Sleep in 1-second intervals to allow responsive CTRL+C handling
        for _ in range(interval_seconds):
            if not running:
                break
            time.sleep(1)
    
    print(" Cache refresher stopped gracefully")


def main():
    """Run the cache refresher daemon."""
    signal.signal(signal.SIGINT, signal_handler)
    
    interval = CACHE_TTL_MINUTES
    if len(sys.argv) > 1:
        try:
            interval = int(sys.argv[1])
            if interval < 1:
                print(" Interval must be at least 1 minute")
                return
        except ValueError:
            print(f" Invalid interval. Using default: {CACHE_TTL_MINUTES} minutes")
            interval = CACHE_TTL_MINUTES
    
    try:
        refresh_loop(interval)
    except Exception as e:
        print(f" Fatal error: {e}")


if __name__ == "__main__":
    main()
