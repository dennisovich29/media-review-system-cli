"""Get recommendations script."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.recommendation_service import RecommendationService
from services.user_service import UserService


def _prompt_media_type():
    print("\nSelect media type:")
    print("  1) Movies")
    print("  2) Songs")
    print("  3) Webshows")
    print("  4) All")
    choice = input("Choose an option [1-4]: ").strip().lower()
    mapping = {
        "1": "movie",
        "2": "song",
        "3": "webshow",
        "4": None,
        "movie": "movie",
        "song": "song",
        "webshow": "webshow",
        "all": None,
    }
    return mapping.get(choice, None)


def main():
    user_service = UserService()
    recommendation_service = RecommendationService(user_service)

    # Ask for username
    user_name = input("Enter username for recommendations: ").strip()

    if not user_name:
        print("✘ Username cannot be empty.")
        return

    # Verify user exists
    user = user_service.get_user_by_name(user_name)
    if not user:
        print(f"✘ User '{user_name}' not found.")
        return

    print(f"✔ User found: ID={user.id}, Name={user.name}")
    print(f"   Subscriptions: {', '.join(user.subscriptions) or 'None'}\n")

    media_type = _prompt_media_type()

    try:
        recs = recommendation_service.get_recommendations(user_name, media_type=media_type)
        if not recs:
            print("No recommendations available yet. Add more reviews!")
            return

        print(f"Recommendations for '{user_name}':\n")
        print(f"{'#':<4} {'Media':<30} {'Genre':<15} {'Avg':<6} {'Source'}")
        print("-" * 70)
        for i, r in enumerate(recs, 1):
            print(
                f"{i:<4} {r['name']:<30} {r['genre']:<15} "
                f"{r['avg_rating']:<6} {r['source']}"
            )
    except ValueError as e:
        print(f"✘ {e}")


if __name__ == "__main__":
    main()
