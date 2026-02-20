"""
Background scheduler to refresh materialized views periodically.
Runs as a daemon process to keep recommendation cache fresh.
"""
import sys
import os
import time
import signal
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.database import refresh_media_cache
from utils.cache_config import MATERIALIZED_VIEW_REFRESH_MINUTES


# Global flag for graceful shutdown
running = True


def signal_handler(signum, frame):
    """Handle CTRL+C gracefully."""
    global running
    print("\n🛑 Stopping cache refresher...")
    running = False


def refresh_loop(interval_minutes: int = MATERIALIZED_VIEW_REFRESH_MINUTES):
    """
    Continuously refresh materialized view at specified interval.
    
    Args:
        interval_minutes: Minutes between refreshes (default: 10, matches cache TTL)
    """
    interval_seconds = interval_minutes * 60
    
    print(f"🔄 Cache Refresher started")
    print(f"   Refresh interval: {interval_minutes} minutes")
    print(f"   Press CTRL+C to stop\n")
    
    iteration = 0
    
    while running:
        iteration += 1
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        try:
            print(f"[{timestamp}] Refresh #{iteration} - Starting...")
            refresh_media_cache()
            print(f"[{timestamp}] Refresh #{iteration} - ✓ Complete")
        except Exception as e:
            print(f"[{timestamp}] Refresh #{iteration} - ✗ Error: {e}")
        
        # Sleep in 1-second intervals to allow responsive CTRL+C handling
        for _ in range(interval_seconds):
            if not running:
                break
            time.sleep(1)
    
    print("✓ Cache refresher stopped gracefully")


def main():
    """Run the cache refresher daemon."""
    # Register signal handler for CTRL+C
    signal.signal(signal.SIGINT, signal_handler)
    
    # Get interval from command line or use default
    interval = MATERIALIZED_VIEW_REFRESH_MINUTES
    if len(sys.argv) > 1:
        try:
            interval = int(sys.argv[1])
            if interval < 1:
                print("✘ Interval must be at least 1 minute")
                return
        except ValueError:
            print(f"✘ Invalid interval. Using default: {MATERIALIZED_VIEW_REFRESH_MINUTES} minutes")
            interval = MATERIALIZED_VIEW_REFRESH_MINUTES
    
    try:
        refresh_loop(interval)
    except Exception as e:
        print(f"✘ Fatal error: {e}")


if __name__ == "__main__":
    main()
