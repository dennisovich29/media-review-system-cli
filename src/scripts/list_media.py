"""List all media with Redis caching."""
import sys
import os
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from factory.service_factory import ServiceFactory
from utils.redis_helpers import get_redis
from utils.cache_config import CACHE_TTL_SECONDS, CACHE_PREFIX_MEDIA_LIST


def main():
    media_service = ServiceFactory.get_media_service()
    redis_client = get_redis()
    
    # Prompt for media type filter
    print("\nFilter by media type:")
    print("  [1] All media")
    print("  [2] Movies only")
    print("  [3] Songs only")
    print("  [4] Web Shows only")
    
    choice = input("\nYour choice (default: 1): ").strip() or "1"
    
    media_type_map = {
        "1": None,
        "2": "movie",
        "3": "song",
        "4": "webshow"
    }
    
    media_type = media_type_map.get(choice)
    if media_type is None and choice != "1":
        print("✘ Invalid choice, showing all media")
        media_type = None
    
    # ═══════════════════════════════════════════════════════════════
    # Try Redis cache first (1-2ms)
    # ═══════════════════════════════════════════════════════════════
    cache_key = f"{CACHE_PREFIX_MEDIA_LIST}:{media_type or 'all'}"
    
    if redis_client:
        try:
            cached = redis_client.get(cache_key)
            if cached:
                media_list = json.loads(cached)
                print("\n📦 Retrieved from cache")
                _display_media_list(media_list, media_type)
                return
        except Exception as e:
            print(f"⚠️  Redis cache miss: {e}")
    
    # ═══════════════════════════════════════════════════════════════
    # Cache miss - Query from database
    # ═══════════════════════════════════════════════════════════════
    from services.database import get_connection
    
    conn = get_connection()
    cur = conn.cursor()
    
    if media_type:
        # Query specific media type
        table_map = {
            "movie": "movies",
            "song": "songs",
            "webshow": "webshows"
        }
        table = table_map[media_type]
        
        query = f"""
            SELECT id, name, genre, creator, studio, release_year, seasons,
                   '{media_type}'::TEXT as media_type
            FROM {table}
            ORDER BY name
        """
        rows = cur.execute(query).fetchall()
    else:
        # Query all media types using materialized view
        query = """
            SELECT id, name, genre, creator, studio, release_year, seasons, media_type
            FROM media_all_cached
            ORDER BY media_type, name
        """
        try:
            rows = cur.execute(query).fetchall()
        except Exception:
            # Fallback to regular view if materialized view unavailable
            query = """
                SELECT id, name, genre, creator, studio, release_year, seasons, media_type
                FROM media_all
                ORDER BY media_type, name
            """
            rows = cur.execute(query).fetchall()
    
    conn.close()
    
    # Convert to list of dicts
    media_list = [
        {
            "id": row["id"],
            "name": row["name"],
            "genre": row["genre"],
            "creator": row["creator"],
            "studio": row["studio"],
            "release_year": row["release_year"],
            "seasons": row["seasons"],
            "media_type": row["media_type"]
        }
        for row in rows
    ]
    
    # ═══════════════════════════════════════════════════════════════
    # Cache results in Redis (TTL: 10 minutes - unified with other caches)
    # ═══════════════════════════════════════════════════════════════
    if redis_client:
        try:
            redis_client.setex(cache_key, CACHE_TTL_SECONDS, json.dumps(media_list))
            print("\n💾 Cached for future requests")
        except Exception as e:
            print(f"⚠️  Redis cache write failed: {e}")
    
    _display_media_list(media_list, media_type)


def _display_media_list(media_list: list[dict], media_type: str | None):
    """Display formatted media list."""
    if not media_list:
        print("\n✘ No media found")
        return
    
    type_label = {
        "movie": "Movies",
        "song": "Songs",
        "webshow": "Web Shows",
        None: "All Media"
    }
    
    print(f"\n{'='*80}")
    print(f"📚 {type_label.get(media_type)} ({len(media_list)} total)")
    print(f"{'='*80}\n")
    
    # Group by media type if showing all
    if media_type is None:
        current_type = None
        for media in media_list:
            if media["media_type"] != current_type:
                current_type = media["media_type"]
                type_name = current_type.upper()
                print(f"\n{'─'*80}")
                print(f"  {type_name}S")
                print(f"{'─'*80}")
            
            _print_media_item(media)
    else:
        for media in media_list:
            _print_media_item(media)
    
    print(f"\n{'='*80}")
    print(f"Total: {len(media_list)} media items")
    print(f"{'='*80}\n")


def _print_media_item(media: dict):
    """Print a single media item."""
    print(f"\n  [{media['id']}] {media['name']}")
    print(f"      Genre: {media['genre']}")
    
    if media["media_type"] == "movie":
        print(f"      Director: {media['creator']}")
        print(f"      Studio: {media['studio']}")
    elif media["media_type"] == "song":
        print(f"      Artist: {media['creator']}")
        print(f"      Album: {media['studio']}")
    elif media["media_type"] == "webshow":
        print(f"      Showrunner: {media['creator']}")
        print(f"      Platform: {media['studio']}")
        if media["seasons"]:
            print(f"      Seasons: {media['seasons']}")
    
    print(f"      Year: {media['release_year']}")


if __name__ == "__main__":
    main()
