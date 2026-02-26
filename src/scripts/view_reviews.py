"""View all reviews for a media item with vote information."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from registry.service_registry import ServiceRegistry
from utils.display_helpers import display_reviews


def main():
    review_service = ServiceRegistry.get_review_service()
    media_service = ServiceRegistry.get_media_service()

    # Ask for media name
    media_name = input("Enter media name to view reviews: ").strip()

    if not media_name:
        print("✘ Media name cannot be empty.")
        return

    # Check if media exists
    media = media_service.search_by_title(media_name)
    if not media:
        print(f"✘ No media found matching '{media_name}'")
        return

    # Get reviews
    reviews = review_service.get_reviews_for_media(media_name)

    if not reviews:
        print(f"✘ No reviews found for '{media_name}'")
        return

    print(f"\n✔ Reviews for '{media_name}' ({len(reviews)} total):")
    display_reviews(reviews)


if __name__ == "__main__":
    main()
