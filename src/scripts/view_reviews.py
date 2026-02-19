"""View all reviews for a media item with vote information."""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from services.review_service import ReviewService
from services.media_service import MediaService


def display_reviews(reviews):
    """Display reviews with vote information."""
    if not reviews:
        print("No reviews found.")
        return

    print(f"\n{'='*80}")
    for i, review in enumerate(reviews, 1):
        stars = '⭐' * int(review.rating)
        net_score_display = f"{review.net_score:+d}" if review.net_score != 0 else "0"
        
        print(f"\n[Review #{review.id}] by {review.user_name}")
        print(f"Rating: {stars} ({review.rating}/5)")
        print(f"Comment: {review.comment}")
        print(f"Votes: ↑ {review.upvotes}  ↓ {review.downvotes}  │  Net Score: {net_score_display}")
        print(f"Posted: {review.created_at.strftime('%Y-%m-%d %H:%M')}")
        
        if i < len(reviews):
            print(f"{'-'*80}")
    
    print(f"{'='*80}\n")


def main():
    review_service = ReviewService()
    media_service = MediaService()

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
