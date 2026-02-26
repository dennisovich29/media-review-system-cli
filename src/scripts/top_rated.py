"""Show top rated media script."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from registry.service_registry import ServiceRegistry


def main():
    review_service = ServiceRegistry.get_review_service()
    
    print("\nSelect media type:")
    print("  1) Movies")
    print("  2) Songs")
    print("  3) Webshows")
    print("  4) All")
    choice = input("Choose an option [1-4]: ").strip()
    
    media_type_map = {
        "1": "movie",
        "2": "song",
        "3": "webshow",
        "4": None,
    }
    
    media_type = media_type_map.get(choice)
    if media_type is None and choice not in media_type_map:
        print("✘ Invalid choice, showing all media types.")
    
    # Get number of results
    try:
        n = int(input("\nHow many results? (default=10): ").strip() or "10")
    except ValueError:
        n = 10
    
    # Get top rated
    top_rated = review_service.get_top_rated(n=n, media_type=media_type)
    
    if not top_rated:
        print("\n✘ No reviews found.")
        return
    
    print(f"\n{'='*60}")
    print(f"🏆 Top {len(top_rated)} Rated Media")
    print(f"{'='*60}\n")
    
    print(f"{'#':<4} {'Media':<35} {'Avg Rating':<10}")
    print("-" * 60)
    
    for i, item in enumerate(top_rated, 1):
        media_name = item[0]
        avg_rating = float(item[1])
        print(f"{i:<4} {media_name:<35} {avg_rating:<10.2f}")
    
    print()


if __name__ == "__main__":
    main()
